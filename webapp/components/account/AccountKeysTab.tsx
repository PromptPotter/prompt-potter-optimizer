import { AccountSection } from "./AccountSection";
import { ApiTokens } from "./ApiTokens";
import { useState } from "react";
import { Badge, Button, CommitInput, Dialog, Empty, FailureLine, ReadState, Select } from "@/components/ui";
import { ACCOUNT, commands, read } from "@/lib/api";
import { type AccountKey, type CouponStatus } from "@/lib/api/types";
import { fmtAgo } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useAccountFiles } from "@/lib/hooks/useAccountFiles";
import { useRead } from "@/lib/hooks/useRead";
import { useAuth } from "@/lib/state/auth";

export function AccountKeysTab() {
  const served = useRead(read("coupon"));
  return (
    <ReadState read={served} subject="your provider keys">
      {(coupon) => (
        <>
          <ProviderKeys coupon={coupon} />
          <ApiTokens />
        </>
      )}
    </ReadState>
  );
}

type KeyVerb = "save-key" | "default-key" | "remove-key";

export function ProviderKeys({ coupon }: { coupon: CouponStatus }) {
  const cmd = useCommand<KeyVerb>("account-keys", ACCOUNT);
  const files = useAccountFiles();
  const busy = cmd.pending !== null;

  // The secret goes out once; every read after names its last four characters alone.
  const save = (key: string, secret: string) =>
    void cmd.run("save-key", () => commands["set-api-key"]({ key, secret }));
  const start = (key: string) =>
    void cmd.run("default-key", () => commands["set-api-key"]({ key, default: true }));
  const remove = (key: string) => void cmd.run("remove-key", () => commands["remove-api-key"]({ key }));

  return (
    <AccountSection
      title="Your provider keys"
      lede="A new campaign pays on each provider's default; its setup may pick another, for all of it or for a part. Your own keys draw nothing from the host's allowance."
    >
      {coupon.keys.length === 0 ? (
        <Empty>No key yet: nothing can send.</Empty>
      ) : (
        <ul className="stack-6">
          {coupon.keys.map((held) => (
            <KeyRow
              key={held.key}
              held={held}
              busy={busy}
              onDefault={files("set-api-key") && !held.default ? () => start(held.key) : null}
              onRemove={files("remove-api-key") && held.last4 !== null ? () => remove(held.key) : null}
            />
          ))}
        </ul>
      )}
      {files("set-api-key") && <AddKey providers={coupon.providers} busy={busy} onSave={save} />}
      <FailureLine failure={cmd.failure} />
      <p className="account-note">
        A key is kept on this server and sent only to its provider, which judges it at the first
        send. Only its last four characters are ever shown again. The same name again replaces it.
      </p>
    </AccountSection>
  );
}

function AddKey({
  providers,
  busy,
  onSave,
}: {
  providers: string[];
  busy: boolean;
  onSave: (key: string, secret: string) => void;
}) {
  const [provider, setProvider] = useState("");
  const [name, setName] = useState("");
  return (
    <div className="account-key">
      <Select
        value={provider}
        placeholder="Add a key for…"
        aria-label="Provider"
        disabled={busy}
        options={providers.map((p) => ({ value: p, label: p }))}
        onChange={setProvider}
      />
      {provider !== "" && (
        <>
          <CommitInput
            className="account-key-name"
            value={name}
            disabled={busy}
            placeholder="Name (optional)"
            aria-label="Key name"
            onCommit={(typed) => setName(typed.trim())}
          />
          <CommitInput
            className="account-key-input"
            type="password"
            value=""
            disabled={busy}
            placeholder="Paste a key, then Enter"
            aria-label={`${provider} API key`}
            required
            onCommit={(secret) => {
              onSave(name === "" ? provider : `${provider}/${name}`, secret);
              setProvider("");
              setName("");
            }}
          />
        </>
      )}
    </div>
  );
}

function KeyRow({
  held,
  busy,
  onDefault,
  onRemove,
}: {
  held: AccountKey;
  busy: boolean;
  // Null where its reader may not file the act, or it would change nothing.
  onDefault: (() => void) | null;
  onRemove: (() => void) | null;
}) {
  const [asking, setAsking] = useState(false);
  const { me } = useAuth();
  const used = held.last_sent_at === null ? "never used" : `used ${fmtAgo(held.last_sent_at)}`;
  return (
    <li className="account-key">
      <span className="account-key-provider">
        {held.key} {held.default && <Badge>default</Badge>} {held.refused && <Badge tone="danger">refused</Badge>}
      </span>
      <span className="account-key-held">
        {held.last4 !== null && <code aria-label={`${held.key} ending ${held.last4}`}>…{held.last4}</code>}
        <span className="account-note">
          {held.paid === null ? (me && !me.provider ? "yours, set on this machine" : "the host's, on your allowance") : `paid ${held.paid.bill} · ${used}`}
        </span>
      </span>
      {onDefault && (
        <Button disabled={busy} aria-label={`Make ${held.key} the default`} onClick={onDefault}>
          Make default
        </Button>
      )}
      {onRemove && (
        <Button
          variant="danger"
          disabled={busy}
          aria-label={`Remove the key ${held.key}`}
          onClick={() => setAsking(true)}
        >
          Remove
        </Button>
      )}
      {/* Only the last four ever come back, so the one unrecoverable press asks once. */}
      <Dialog
        open={asking}
        title={`Remove the key ${held.key} …${held.last4}?`}
        onClose={() => setAsking(false)}
        footer={
          <>
            <Button onClick={() => setAsking(false)}>Cancel</Button>
            <Button
              variant="danger"
              onClick={() => {
                setAsking(false);
                onRemove?.();
              }}
            >
              Remove
            </Button>
          </>
        }
      >
        <p>A campaign that names it sends nothing more. Adding it back means pasting the whole key again.</p>
      </Dialog>
    </li>
  );
}
