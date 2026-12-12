import type { Page } from "@playwright/test";
import {
  test,
  expect,
  open,
  campaigns,
  command,
  dashboard,
  drafts,
  passConsent,
  roundsOf,
} from "../harness";

// The operator's run acts, pressed on a phone in the offline world: Start launches the run's own
// process inside the world the server holds (`scripts/offline_world.py::held`), so the round is
// watched live, paused, resumed and forked, every bill the world's own. Each step leaves its screenshot.

const DATASET = "email-tagging";

test.describe.configure({ mode: "serial" });
test.use({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });

async function shot(page: Page, name: string) {
  await page.screenshot({ path: test.info().outputPath(`${name}.png`) });
}

test.afterAll(async ({ request }) => {
  // A run still going is paused, so the next spec's world holds none in flight.
  for (const c of await campaigns(request).catch(() => [])) {
    await command(request, "pause", { campaign_id: c.id, cycle_id: c.cycleId });
  }
});

test("Start runs the round live, and it pauses, resumes and forks", async ({ page, request }) => {
  test.setTimeout(300_000);
  const known = new Set((await drafts(request)).map((d) => d.draftId));
  const minted = (await campaigns(request)).length;
  await open(page);
  await passConsent(page);
  // A world with a campaign follows it; a cold one opens on the entry list.
  const entry = page.getByText(/Start a campaign/);
  const plus = page.getByRole("button", { name: "+ New campaign" });
  await expect(entry.or(plus).first()).toBeVisible({ timeout: 60_000 });
  if (!(await entry.isVisible())) await plus.click();
  await page
    .locator(".ingest-picklist-group", { hasText: "Datasets" })
    .getByRole("button", { name: new RegExp(`^${DATASET}\\b`) })
    .click({ timeout: 60_000 });
  await expect.poll(async () => (await drafts(request)).some((d) => !known.has(d.draftId))).toBeTruthy();

  // Enabled once the check-in's resolver turn, the world's optimizer answering it, lets go of the draft.
  const start = page.getByRole("button", { name: /Start campaign/ });
  await expect(start).toBeEnabled({ timeout: 120_000 });
  await shot(page, "01-checkin");
  await start.click();
  await expect.poll(async () => (await campaigns(request)).length, { timeout: 120_000 }).toBeGreaterThan(minted);

  const pause = page.getByRole("button", { name: "Pause run" });
  const resume = page.getByRole("button", { name: "Resume run" });
  await expect(pause, "the launched round is never live").toBeVisible({ timeout: 120_000 });
  await expect(page.getByText("Running").first()).toBeVisible();
  await shot(page, "02-live");

  await pause.click();
  await expect(resume, "a pause pressed mid-round never landed").toBeVisible({ timeout: 120_000 });
  await shot(page, "03-paused");

  // The resumed run walks on: live, or already past the rounds it paused at, since the offline world
  // can close the last rounds before the dock renders "Pause run".
  const [run] = await campaigns(request);
  const closed = async () => roundsOf(await dashboard(request, run!)).length;
  const pausedAt = await closed();
  await resume.click();
  await expect
    .poll(async () => (await pause.isVisible()) || (await closed()) > pausedAt, {
      message: "the resumed run never walked on",
      timeout: 120_000,
    })
    .toBeTruthy();
  await shot(page, "04-resumed");

  // A fork off a candidate the ended run measured: the campaign's tree gains it, and it runs its round.
  // Ended as its served stop says: a resume answers its job before that job's run shows "Pause run".
  const tree = async () => (await request.get(`/api/v1/hierarchy/${run!.id}`)).text();
  await expect
    .poll(tree, { message: "the resumed run never ended its rounds", timeout: 300_000 })
    .toMatch(/"stop_reason":"rounds_budget"/);
  await expect(pause).toBeHidden({ timeout: 120_000 });
  await page.getByRole("button", { name: "Dashboard" }).click();
  await page.getByRole("button", { name: /^Candidate C1\.\d/ }).first().click();
  // The picked candidate's own Document: Leader's draws its point's fork too.
  await page.getByRole("region", { name: /^Scoring · C1\.\d/ }).getByRole("button", { name: "Steer & fork" }).click();
  await shot(page, "05-steer");
  const answered = page.waitForResponse((r) => r.url().includes("/api/v1/commands/fork-cycle"));
  await page.getByRole("button", { name: "Confirm steered fork" }).click();
  const answer = await answered;
  expect(answer.ok(), `the steered fork was refused: ${await answer.text()}`).toBeTruthy();
  await expect.poll(tree, { message: "the steered fork cut no cycle", timeout: 120_000 }).toMatch(/_fork_/);
  const fork = { ...run!, cycleId: (await tree()).match(/cycle_[0-9a-f]+_fork_[0-9a-f]+/)![0] };
  await expect
    .poll(async () => roundsOf(await dashboard(request, fork)).length, {
      message: "the fork never closed a round of its own",
      timeout: 120_000,
    })
    .toBeGreaterThan(0);
  await shot(page, "06-forked");
});

test("a resume, an applied lens and a steered fork refused at their money admission say so on their pane", async ({
  page,
  request,
}) => {
  test.setTimeout(180_000);
  // The campaign's token ceiling under what it billed: its handler still acks a launch, and the job's
  // own money admission refuses it (`campaign_ceiling_held`) on its END line.
  const [run] = await campaigns(request);
  const at = { campaign_id: run!.id, cycle_id: run!.cycleId };
  expect((await command(request, "set-limits", { ...at, budget: { tokens: 1 } })).status).toBe(200);
  await open(page, run!.addr);
  const used = /This campaign's ceiling .* is used up/;

  const acked = page.waitForResponse((r) => r.url().includes("/api/v1/commands/start-run"));
  await page.getByRole("button", { name: /^(Resume|Start) run$/ }).click({ timeout: 60_000 });
  expect((await acked).ok(), "the resume was refused before its ack").toBeTruthy();
  // Said once, by the cycle's served last claim, with the act its code names.
  await expect(page.getByText(used)).toHaveCount(1, { timeout: 120_000 });
  await expect(page.getByText(used)).toContainText(/set-limits|limit|ceiling/i);
  await shot(page, "07-resume-refused");

  await page.getByRole("button", { name: "Dashboard" }).click();
  // A lens applied as a fork: the same refusal, on the panel under the mask.
  await page.getByRole("button", { name: "More candidate options" }).click();
  await page.getByRole("menuitemcheckbox", { name: "Scoring mask" }).click();
  // Tokens: the one cost term the offline world's origin measured above 0.
  const dial = page.getByRole("textbox", { name: "tokens importance, percent" });
  await dial.fill("20");
  await dial.press("Tab");
  const scenario = page.locator(".mask-apply");
  const apply = scenario.getByRole("button", { name: /apply from round \d+/i });
  await expect(apply).toBeVisible({ timeout: 60_000 });
  const applied = page.waitForResponse((r) => r.url().includes("/api/v1/commands/fork-cycle"));
  await apply.click();
  expect((await applied).ok(), "the applied lens was refused before its ack").toBeTruthy();
  await expect(scenario.getByText(used)).toBeVisible({ timeout: 120_000 });
  await expect(apply, "the panel still waits on a job that ended").toBeEnabled();
  await shot(page, "08-apply-refused");

  await page.getByRole("button", { name: /^Candidate C1\.\d/ }).first().click();
  // The picked candidate's own Document: Leader's draws its point's fork too.
  await page.getByRole("region", { name: /^Scoring · C1\.\d/ }).getByRole("button", { name: "Steer & fork" }).click();
  const panel = page.locator(".steer-fork");
  const confirm = panel.getByRole("button", { name: /Confirm steered fork|Stop & steer-fork/ });
  await expect(confirm).toBeVisible({ timeout: 60_000 });
  const forked = page.waitForResponse((r) => r.url().includes("/api/v1/commands/fork-cycle"));
  await confirm.click();
  expect((await forked).ok(), "the fork was refused before its ack").toBeTruthy();
  await expect(panel.getByText(used)).toBeVisible({ timeout: 120_000 });
  await expect(confirm, "the panel still waits on a job that ended").toBeEnabled();
  await shot(page, "08-fork-refused");
});
