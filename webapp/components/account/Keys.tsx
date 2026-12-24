// The keys that pay a provider, and the tokens that act as this account.

import { useState } from "react";
import { ACCOUNT, apiTokensRead, couponRead, deleteApiKey, mintApiToken, putApiKey, revokeApiToken } from "@/lib/api";
import { KEY_SOURCE_LABELS, type MintedToken, type ProviderRoute } from "@/lib/api/types";
import { fmtAgo } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useRead } from "@/lib/hooks/useRead";
import { Button, Check, CommitInput, Copy, Dialog, FailureLine, ReadState, Rows } from "@/components/ui";

export function ProviderKeys() {
  const cmd = useCommand<"save-key" | "remove-key">("account-keys", ACCOUNT);
  const files = useFiles("account");
  const [asking, setAsking] = useState<ProviderRoute | null>(null);
  const busy = cmd.pending !== null;
  return (
    <section>
      <h2>Keys that pay a provider</h2>
      <p>A key you hold pays every call on its provider and draws nothing from the host&rsquo;s allowance. It stays on this server and goes only to its provider; you will only ever see its last four characters again.</p>
      <ReadState read={useRead(couponRead())} subject="your provider keys">
        {(coupon) => (
          <Rows
            empty="This server names no provider a key could be held for."
            items={coupon.routes.map((r) =>
              r.key !== null
                ? { key: r.provider, label: r.provider, note: <><span className="mono">…{r.key.last4}</span> added {fmtAgo(r.key.added_at)}</>, act: files("remove-api-key") ? <Button variant="danger" disabled={busy} aria-label={`Remove the ${r.provider} key`} onClick={() => setAsking(r)}>Remove</Button> : undefined }
                : {
                    key: r.provider,
                    label: r.provider,
                    note: r.payer === null ? "No key: nothing can be asked of it." : `Runs on the ${KEY_SOURCE_LABELS[r.payer]}.`,
                    act: files("set-api-key") ? <CommitInput type="password" value="" disabled={busy} placeholder="Paste a key" aria-label={`${r.provider} API key`} validate={(draft) => draft !== ""} onCommit={(secret) => void cmd.run("save-key", () => putApiKey(r.provider, secret))} /> : undefined,
                  },
            )}
          />
        )}
      </ReadState>
      <FailureLine failure={cmd.failure} />
      {/* Only the last four ever come back, so the one unrecoverable press asks once. */}
      <Dialog
        open={asking !== null}
        title={`Remove the ${asking?.provider ?? ""} key …${asking?.key?.last4 ?? ""}?`}
        onClose={() => setAsking(null)}
        footer={
          <>
            <Button onClick={() => setAsking(null)}>Cancel</Button>
            <Button variant="danger" onClick={() => { if (asking) void cmd.run("remove-key", () => deleteApiKey(asking.provider)); setAsking(null); }}>Remove</Button>
          </>
        }
      >
        <p>Adding it back means pasting the whole key again.</p>
      </Dialog>
    </section>
  );
}

// The listing is a read its reader's rung answers: a reader who may not list is answered gone and draws nothing.
export function ApiTokens() {
  const files = useFiles("account");
  const cmd = useCommand<"mint" | "revoke">("account-tokens", ACCOUNT);
  const [minted, setMinted] = useState<MintedToken | null>(null);
  const [scopes, setScopes] = useState<ReadonlySet<string> | null>(null);
  const busy = cmd.pending !== null;
  return (
    <ReadState read={useRead(apiTokensRead())} subject="your API tokens" gone={false}>
      {(held) => {
        const chosen = scopes ?? new Set(held.grantable);
        const toggle = (s: string) => setScopes(new Set(chosen.has(s) ? [...chosen].filter((x) => x !== s) : [...chosen, s]));
        return (
          <section>
            <h2>Tokens for programs</h2>
            <p>A token lets a program act as your account, within what you allow it here.</p>
            {minted !== null && (
              <div className="sheet" role="status">
                <p>Copy <b>{minted.token.name}</b> now: it is shown this once.</p>
                <pre className="raw" aria-label="The new token">{minted.secret}</pre>
                <Copy data={minted.secret}>Copy the token</Copy>
              </div>
            )}
            {held.grantable.length > 0 && files("mint-api-token") && (
              <div className="form">
                <div className="ticks">{held.grantable.map((s) => <Check key={s} checked={chosen.has(s)} disabled={busy} onChange={() => toggle(s)}>{s}</Check>)}</div>
                <CommitInput key={minted?.token.id} value="" disabled={busy || chosen.size === 0} placeholder="Name a new token, then Enter" aria-label="New token name" validate={(d) => d.trim() !== ""} onCommit={(name) => void cmd.run("mint", () => mintApiToken(name.trim(), [...chosen]), setMinted)} />
              </div>
            )}
            <Rows
              empty="No token yet."
              items={held.tokens.map((t) => ({
                key: t.id,
                label: t.name,
                note: `${t.scopes.join(", ")}; ${t.revoked_at === null ? `made ${fmtAgo(t.created_at)}` : `revoked ${fmtAgo(t.revoked_at)}`}`,
                act: t.revoked_at === null && files("revoke-api-token") ? <Button variant="danger" disabled={busy} aria-label={`Revoke the ${t.name} token`} onClick={() => void cmd.run("revoke", () => revokeApiToken(t.id))}>Revoke</Button> : undefined,
              }))}
            />
            <FailureLine failure={cmd.failure} />
          </section>
        );
      }}
    </ReadState>
  );
}
