import { useState } from "react";
import { AccountSection } from "./AccountSection";
import { Button, Chip, ChipGroup, CommitInput, Empty, FailureLine, ReadState } from "@/components/ui";
import { ACCOUNT, apiTokensRead, commands } from "@/lib/api";
import type { AccountTokens, MintedToken, TokenEntry } from "@/lib/api/types";
import { fmtAgo } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useRead } from "@/lib/hooks/useRead";

type TokenVerb = "mint" | "revoke";

// The listing is a read its reader's rung answers: a reader who may not list is answered gone and draws nothing.
export function ApiTokens() {
  const files = useFiles("account");
  const cmd = useCommand<TokenVerb>("account-tokens", ACCOUNT);
  const [minted, setMinted] = useState<MintedToken | null>(null);
  const [scopes, setScopes] = useState<ReadonlySet<string> | null>(null);
  const read = useRead(apiTokensRead());
  const busy = cmd.pending !== null;

  return (
    <ReadState read={read} subject="your API tokens" gone={false}>
      {(held: AccountTokens) => {
        const chosen = scopes ?? new Set(held.grantable);
        const toggle = (scope: string) =>
          setScopes(chosen.has(scope) ? new Set([...chosen].filter((s) => s !== scope)) : new Set([...chosen, scope]));
        // The token's text rides this answer alone; the listing names it by id, name and scopes.
        const mint = (name: string) =>
          void cmd.run("mint", () => commands["mint-api-token"]({ name, scopes: [...chosen] }), setMinted);
        const revoke = (token: TokenEntry) =>
          void cmd.run("revoke", () => commands["revoke-api-token"]({ token_id: token.id }));
        return (
          <AccountSection
            title="Your API tokens"
            lede="A token lets a program act as your account over the API, within the scopes you give it."
          >
            {minted !== null && (
              <p className="account-token-minted" role="status">
                <span>
                  Copy <strong>{minted.token.name}</strong> now: it is shown this once.
                </span>
                <code aria-label="The new token">{minted.secret}</code>
              </p>
            )}
            {held.grantable.length > 0 && files("mint-api-token") && (
              <div className="account-token-mint">
                <ChipGroup label="Scopes">
                  {held.grantable.map((scope) => (
                    <Chip key={scope} on={chosen.has(scope)} disabled={busy} onClick={() => toggle(scope)}>
                      {scope}
                    </Chip>
                  ))}
                </ChipGroup>
                <CommitInput
                  key={minted?.token.id}
                  className="account-key-input"
                  value=""
                  disabled={busy || chosen.size === 0}
                  placeholder="Name a new token, then Enter"
                  aria-label="New token name"
                  validate={(draft) => draft.trim() !== ""}
                  onCommit={(name) => mint(name.trim())}
                />
              </div>
            )}
            {held.tokens.length === 0 ? (
              <Empty>No token yet.</Empty>
            ) : (
              <ul className="account-keys">
                {held.tokens.map((token) => (
                  <li key={token.id} className="account-key">
                    <span className="account-key-provider">{token.name}</span>
                    <span className="account-key-held">
                      <span>{token.scopes.join(", ")}</span>
                      <span className="account-note">
                        {token.revoked_at === null
                          ? `minted ${fmtAgo(token.created_at)}`
                          : `revoked ${fmtAgo(token.revoked_at)}`}
                      </span>
                    </span>
                    {token.revoked_at === null && files("revoke-api-token") && (
                      <Button
                        variant="danger"
                        disabled={busy}
                        aria-label={`Revoke the ${token.name} token`}
                        onClick={() => revoke(token)}
                      >
                        Revoke
                      </Button>
                    )}
                  </li>
                ))}
              </ul>
            )}
            <FailureLine failure={cmd.failure} />
          </AccountSection>
        );
      }}
    </ReadState>
  );
}
