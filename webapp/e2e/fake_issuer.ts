import { spawn } from "node:child_process";
import { randomBytes } from "node:crypto";
import { appendFileSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";

// `--auth=on` closes `deps.py::auth_is_open`; a session is a file minted directly.

const WEBAPP = path.resolve(import.meta.dirname, "..");

export type FakeIssuer = {
  baseURL: string;
  mintSession(opts: { tenantId: string; email: string | null }): string;
  /** `0` leaves the account's coupon used up with nothing spent, which a check-in's draft serves as a `launch_refusal`. */
  seedCouponFace(tenantId: string, usd: number): void;
  blockEmails(emails: string[]): void;
  stop(): Promise<void>;
};

export async function startFakeIssuer(
  port = process.env.PP_E2E_FAKEAUTH_PORT || "8125",
): Promise<FakeIssuer> {
  const home = mkdtempSync(path.join(os.tmpdir(), "promptpotter-e2e-fakeauth-"));
  const identityDir = path.join(home, "identity");
  mkdirSync(path.join(identityDir, "sessions"), { recursive: true });

  const baseURL = `http://127.0.0.1:${port}`;
  // A provider for `/me` to list; nothing dials out.
  writeFileSync(
    path.join(identityDir, "oidc.json"),
    JSON.stringify({
      google: {
        client_id: "e2e-fake",
        client_secret: "e2e-fake",
        redirect_uri: `${baseURL}/api/v1/auth/callback/google`,
      },
    }),
  );

  // Annotated: the ambient `process.env` is narrowed, so its spread has no `delete`-able members.
  const env: NodeJS.ProcessEnv = { ...process.env, PP_E2E_PORT: port, PROMPTPOTTER_HOME: home };
  // Deleted, not inherited: the runner's own shell may carry them, and this server mints its own world.
  delete env.PP_E2E_RESET;
  delete env.PP_E2E_WALK_WORLD;
  const proc = spawn("node", [path.join(WEBAPP, "e2e", "serve.mjs"), "--auth=on", "--backend=offline"], {
    cwd: WEBAPP,
    stdio: ["ignore", "pipe", "pipe"],
    env,
  });
  // Relayed as it comes, and its start kept for the error: a runner piping its output (the gate) files
  // the child's stderr after all of its own stdout, far from the failure it explains.
  let start: string[] | null = [];
  for (const [from, to] of [
    [proc.stdout, process.stdout],
    [proc.stderr, process.stderr],
  ] as const) {
    from.on("data", (chunk: Buffer) => {
      to.write(chunk);
      start?.push(chunk.toString());
    });
  }

  let died: number | null = null;
  proc.on("exit", (code) => (died = code ?? 1));
  // `close` follows `exit` once its pipes are read to their end.
  const closed = new Promise((resolve) => proc.once("close", resolve));
  try {
    await waitForHealth(`${baseURL}/api/v1/health`, () => died);
  } catch (error) {
    await closed;
    throw new Error(`${(error as Error).message}, saying:\n${start.join("")}`);
  }
  start = null;

  return {
    baseURL,

    mintSession({ tenantId, email }) {
      const sessionId = randomBytes(32).toString("base64url");
      const now = Math.floor(Date.now() / 1000);
      writeFileSync(
        path.join(identityDir, "sessions", `${sessionId}.json`),
        JSON.stringify({
          user_id: tenantId,
          tenant_id: tenantId,
          // A session file names its issuer (`identity/oidc.py::SessionData`); nothing dials out to it.
          issuer: "https://fake-issuer.e2e.test/",
          subject: `sub-${tenantId}`,
          email,
          provider: "google",
          created_at: now,
          expires_at: now + 7 * 24 * 3600,
        }),
      );
      return sessionId;
    },

    seedCouponFace(tenantId, usd) {
      const dir = path.join(home, "projects", tenantId);
      mkdirSync(dir, { recursive: true });
      // `wallet_store.py::CouponGrant`: a named-null `tokens` lifts that axis, so USD alone binds. Its face is read
      // off the account's book, as `wallet_store.py::ChargeBook.grant` files it (`records/money.py::Granted`).
      const face = { usd, tokens: "unbounded" };
      const at = new Date().toISOString();
      writeFileSync(path.join(dir, "grant.json"), JSON.stringify({ face, granted_at: at }));
      const granted = { record_type: "granted", face, since: at, timestamp: at };
      appendFileSync(path.join(dir, "money_book.jsonl"), `${JSON.stringify(granted)}\n`);
    },

    blockEmails(emails) {
      writeFileSync(path.join(identityDir, "blocklist.json"), JSON.stringify({ emails }));
    },

    async stop() {
      proc.kill();
      await new Promise((resolve) => proc.once("exit", resolve));
      rmSync(home, { recursive: true, force: true });
    },
  };
}

/** Up once its health answers, down once its process exits: a server still starting is waited on no
 *  clock of its own, since a desk's load slows a start; the caller's hook timeout says one never comes. */
async function waitForHealth(url: string, exitCode: () => number | null): Promise<void> {
  for (;;) {
    const code = exitCode();
    if (code !== null) throw new Error(`e2e/serve.mjs exited ${code}`);
    try {
      const res = await fetch(url);
      if (res.ok) return;
    } catch {
      // Not up yet.
    }
    await new Promise((resolve) => setTimeout(resolve, 300));
  }
}
