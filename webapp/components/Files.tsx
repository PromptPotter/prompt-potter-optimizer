import { useState } from "react";
import { Button, Copy, Fold, Line, Lines, Plain, Reading, Said, Section, Sheet } from "@/components/ui";
import { cycleFileRead, dashboardRead, earlierStepsRead, exportText, exportUrl, filesRead, stepsRead } from "@/lib/api";
import { EXPORT_TIER_INFO, type HierarchyStep } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { bytes, clock, count, secs, versionName, when } from "@/lib/format";
import { patch, useAddress } from "@/lib/nav";
import { fieldsOf, promptText, useAlong } from "@/lib/prompt";
import { leaderOf, useRun } from "@/lib/state/run";

const PAGE = 60;

function StepLine({ step, on }: { step: HierarchyStep; on: boolean }) {
  const { activity, gap_before_s, offset, ts } = step.facts;
  return (
    <Line
      mark={on ? "▸" : undefined}
      title={activity.label}
      sub={[activity.sub, activity.detail].filter(Boolean).join(" · ")}
      value={
        <span className="quiet num">
          {clock(ts)}
          {gap_before_s >= 5 && `, after ${secs(gap_before_s)}`}
        </span>
      }
      onPress={() => patch({ at: offset })}
    />
  );
}

const bare = (s: HierarchyStep["facts"]) => s.activity.label.replace(/\d+/g, "");

// Steps of one version in one round, or of one count going up, stand folded: a round is read as its versions, not as its answers.
function grouped(steps: readonly HierarchyStep[]): HierarchyStep[][] {
  const out: HierarchyStep[][] = [];
  for (const s of steps) {
    const last = out.at(-1);
    const [a, b] = [last?.[0]?.facts, s.facts];
    if (last && a && a.round === b.round && (b.arm !== null ? a.arm === b.arm : a.arm === null && bare(a) === bare(b))) last.push(s);
    else out.push([s]);
  }
  return out;
}

function StepsOf({ steps }: { steps: readonly HierarchyStep[] }) {
  const { activity, ts, arm } = steps[0]!.facts;
  return (
    <span className="knob">
      <span>
        {arm === null ? activity.label : versionName(activity.label.split(" ")[0] ?? arm)}, {count(steps.length, "step")}
        <span className="line-sub">
          up to {activity.label}
          {activity.sub ? `, ${activity.sub}` : ""}
        </span>
      </span>
      <span className="quiet num">{clock(ts)}</span>
    </span>
  );
}

/** Every step of the run, the newest first; a press shows the whole page as it stood then. */
export function LogSheet() {
  const run = useRun();
  const { at } = useAddress();
  const [back, setBack] = useState<{ anchor: string; pages: number } | null>(null);
  const read = useRead(stepsRead(run.address, PAGE, null));
  const early = shownData(useRead(back && earlierStepsRead(run.address, PAGE, back.anchor, { pages: back.pages })));
  return (
    <Sheet title="Everything it did" aside={at !== null ? <Button onClick={() => patch({ at: null })}>Back to now</Button> : undefined}>
      <Reading read={read} what="its log">
        {(head) => {
          const seen = new Set<string>();
          const steps = [...(early?.steps ?? []), ...head.steps].filter((s) => !seen.has(s.address) && seen.add(s.address)).reverse();
          const more = back ? (early?.cursor_prev ?? null) : head.cursor_prev;
          return (
            <>
              <p className="quiet">Press a step to see the whole page as it stood then.</p>
              <Lines label="Steps, the newest first">
                {grouped(steps).map((g) =>
                  g.length < 4 ? (
                    g.map((s) => <StepLine key={s.address} step={s} on={at === s.facts.offset} />)
                  ) : (
                    <li key={g[0]!.address}>
                      <Fold title={<StepsOf steps={g} />} open={g.some((s) => s.facts.offset === at)}>
                        <Lines>
                          {g.map((s) => (
                            <StepLine key={s.address} step={s} on={at === s.facts.offset} />
                          ))}
                        </Lines>
                      </Fold>
                    </li>
                  ),
                )}
              </Lines>
              {more !== null && <Button onClick={() => setBack((b) => (b ? { ...b, pages: b.pages + 1 } : { anchor: more, pages: 1 }))}>Earlier</Button>}
            </>
          );
        }}
      </Reading>
    </Sheet>
  );
}

function FileBody({ scope, path }: { scope: string; path: string }) {
  const run = useRun();
  const read = useRead(cycleFileRead(run.address, scope, path));
  return (
    <Reading read={read} what="the file">
      {(f) =>
        f.content === null ? (
          <Said label="This file is not text, or too large to show here." sub={bytes(f.size)} />
        ) : (
          <>
            <Copy text={f.content}>Copy it</Copy>
            <Plain mono text={f.content} />
          </>
        )
      }
    </Reading>
  );
}

// The dashboard is served, never read off its file.
function Board() {
  const run = useRun();
  return (
    <Reading read={useRead(dashboardRead(run.address, null, null))} what="the file">
      {(d) => {
        const text = JSON.stringify(d, null, 2);
        return (
          <>
            <Copy text={text}>Copy it</Copy>
            <Plain mono text={text} />
          </>
        );
      }}
    </Reading>
  );
}

const SCOPES = { cycle: "This run", campaign: "Shared by its branches" } as const;

/** The files as the run wrote them, one opened in its place. */
export function FilesSheet({ file }: { file: string | null }) {
  const run = useRun();
  const read = useRead(filesRead(run.address));
  const cut = file?.indexOf(":") ?? -1;
  if (file !== null && cut > 0) {
    const [scope, path] = [file.slice(0, cut), file.slice(cut + 1)];
    return <Sheet title={path}>{path === "dashboard.json" ? <Board /> : <FileBody scope={scope} path={path} />}</Sheet>;
  }
  return (
    <Sheet title="The files it wrote">
      <Reading read={read} what="its files">
        {({ entries }) =>
          (["cycle", "campaign"] as const).map((scope) => {
            const own = entries.filter((e) => e.scope === scope);
            return (
              own.length > 0 && (
                <Section key={scope} title={SCOPES[scope]}>
                  <Lines label={SCOPES[scope]}>
                    {own.map((e) => (
                      <Line key={e.path} title={<code>{e.path}</code>} sub={when(e.mtime)} value={bytes(e.size)} to={["files", `${scope}:${e.path}`]} />
                    ))}
                  </Lines>
                </Section>
              )
            );
          })
        }
      </Reading>
    </Sheet>
  );
}

/** The result in each form it leaves in: text to paste, or a file to save. */
export function TakeSheet() {
  const run = useRun();
  const { along } = useAlong(run, leaderOf(run));
  return (
    <Sheet title="Take it away">
      <Lines label="Forms">
        {along && <Line title="The prompt" sub="Its words alone, ready to paste" side={<Copy text={promptText(fieldsOf(along))}>Copy</Copy>} />}
        {wordRows(EXPORT_TIER_INFO).map(([tier, info]) => {
          const [name, what] = info.label.split(" — ");
          const url = info.pasted ? null : exportUrl(run.address, tier);
          return (
            <Line
              key={tier}
              title={name}
              sub={what}
              side={
                info.pasted ? (
                  <Copy text={() => exportText(run.address, tier)}>Copy</Copy>
                ) : url !== null ? (
                  <a className="btn" href={url} download>
                    Save
                  </a>
                ) : undefined
              }
            />
          );
        })}
      </Lines>
    </Sheet>
  );
}
