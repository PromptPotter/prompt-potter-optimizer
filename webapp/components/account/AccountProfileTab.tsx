import { useState } from "react";
import { AccountSection } from "./AccountSection";
import { PROVIDER_LABEL, ProviderIcon } from "./providers";
import { Badge, Button, CopyButton, Empty, FailureLine, ReadState } from "@/components/ui";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useRead } from "@/lib/hooks/useRead";
import { ACCOUNT, commands, meRead, postLogout } from "@/lib/api";
import type { MeResponse } from "@/lib/api/types";

export function AccountProfileTab() {
  return (
    <ReadState read={useRead(meRead())} subject="your profile">
      {(me) => (
        <>
          <IdentityCard me={me} />
          <EmailSection me={me} />
          <SignInSection me={me} />
          <PermissionsSection capabilities={me.capabilities} />
          <SessionSection me={me} />
          <DeletionSection me={me} />
        </>
      )}
    </ReadState>
  );
}

function providerName(provider: string): string {
  return PROVIDER_LABEL[provider] ?? provider;
}

function IdentityCard({ me }: { me: MeResponse }) {
  const display = me.name ?? me.email;
  const initials = (display ?? "")
    .split(/\s|@/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part.charAt(0).toUpperCase())
    .join("");
  return (
    <div className="account-identity">
      <div className="account-avatar" aria-hidden="true">
        {initials || <span className="account-avatar-glyph">&gt;_</span>}
      </div>
      <div className="account-identity-main">
        <span className="account-identity-name">{display ?? "Local workspace"}</span>
        <span className="account-identity-sub">
          {me.provider
            ? `Signed in with ${providerName(me.provider)}`
            : "Sign-in is off on this server"}
        </span>
        <span className="account-identity-id">
          <code>{me.user_id}</code>
          <CopyButton data={me.user_id} title="Copy the account id">
            Copy id
          </CopyButton>
        </span>
      </div>
      <div className="account-identity-side">
        <Badge tone={me.access_state === "active" ? "success" : "danger"}>
          {me.access_state === "active" ? "✓ Active" : "✕ Blocked"}
        </Badge>
      </div>
    </div>
  );
}

function EmailSection({ me }: { me: MeResponse }) {
  return (
    <AccountSection title="Email" lede="Where notices about this account go.">
      {me.email ? (
        <div className="account-line">
          <span className="account-strong">{me.email}</span>
          <Badge>Primary</Badge>
        </div>
      ) : (
        <Empty title="No email on this account">
          {me.provider
            ? `${providerName(me.provider)} did not share a verified address. Add one there and sign in again.`
            : "The local workspace has no sign-in, so there is no address to show. Turn sign-in on to give each person their own account."}
        </Empty>
      )}
    </AccountSection>
  );
}

function SignInSection({ me }: { me: MeResponse }) {
  return (
    <AccountSection title="Sign-in" lede="The provider that proves this account is you.">
      {me.connected_accounts.length > 0 ? (
        <ul className="account-providers">
          {me.connected_accounts.map((acc) => (
            <li key={acc.provider} className="account-provider">
              <ProviderIcon provider={acc.provider} />
              <span className="account-strong">{providerName(acc.provider)}</span>
              <span className="account-provider-email">{acc.email ?? "no address shared"}</span>
            </li>
          ))}
        </ul>
      ) : (
        <Empty title="No sign-in provider">
          This server runs with sign-in off, so whoever can reach it acts as this workspace. Put
          it behind Google or GitHub sign-in before sharing the address.
        </Empty>
      )}
      {me.provider && me.available_providers.length > 0 ? (
        <p className="account-note">
          Also offered here:{" "}
          {me.available_providers.map((name) => providerName(name)).join(", ")}. Accounts do not
          link: signing in with one of them opens a separate account.
        </p>
      ) : null}
    </AccountSection>
  );
}

function PermissionsSection({ capabilities }: { capabilities: string[] }) {
  return (
    <AccountSection
      title="Permissions"
      lede="What this session may ask the server to do. The server enforces them; this list reflects them."
    >
      {capabilities.length > 0 ? (
        <ul className="account-caps">
          {capabilities.map((cap) => (
            <li key={cap}>{cap}</li>
          ))}
        </ul>
      ) : (
        <Empty title="No permissions">
          This account can read what it already has but cannot start, steer or change anything.
          Whoever runs this server grants access.
        </Empty>
      )}
    </AccountSection>
  );
}

function SessionSection({ me }: { me: MeResponse }) {
  // Nothing polls the session; the navigation below is the read-back.
  const cmd = useCommand<"logout">("account-session", ACCOUNT);
  const signOut = () =>
    void cmd.run("logout", postLogout, () => {
      window.location.href = "/login";
    });

  if (!me.provider) {
    return (
      <AccountSection title="Session">
        <p className="account-note">
          There is no session to end: with sign-in off, this browser is the workspace.
        </p>
      </AccountSection>
    );
  }
  return (
    <AccountSection
      title="Session"
      lede="Signing out ends this browser's session. Running campaigns keep running."
      aside={
        <Button variant="danger" onClick={signOut} disabled={cmd.pending !== null}>
          {cmd.pending !== null ? "Signing out…" : "Sign out"}
        </Button>
      }
    >
      <FailureLine failure={cmd.failure} />
    </AccountSection>
  );
}

// Erasure on request: the account's own act, behind its address typed out; the host deletes any
// but its own.
function DeletionSection({ me }: { me: MeResponse }) {
  const deletes = useFiles("account")("delete-account");
  const cmd = useCommand<"delete">("account-deletion", ACCOUNT);
  const [typed, setTyped] = useState("");
  if (!me.provider || !me.deletable || !deletes) return null;
  const confirm = me.email ?? me.user_id;
  const busy = cmd.pending !== null;
  const erase = () =>
    void cmd.run(
      "delete",
      () => commands["delete-account"]({ user_id: me.user_id }),
      () => {
        window.location.href = "/login";
      },
    );
  return (
    <AccountSection
      title="Delete account"
      lede="Deleting erases this account for good: its campaigns, keys, bill, tokens and sign-ins. Stop its runs first."
      aside={
        <Button variant="danger" onClick={erase} disabled={busy || typed !== confirm}>
          {busy ? "Deleting…" : "Delete account"}
        </Button>
      }
    >
      <p className="account-note">
        If it used the free allowance, a scrambled fingerprint of this account and how much of the allowance it used are
        kept, so a new account goes on from there. If the host set it a limit of its own, that goes with it: a new
        account has this server&apos;s standard allowance. The host&apos;s own message and job logs, its record of
        delegations and blocks and, where it keeps one, its sign-up contact list can still name it. A copy of the
        server&apos;s data from before an update can still hold it, until a later update removes that copy.
      </p>
      <input
        className="account-key-input"
        value={typed}
        disabled={busy}
        spellCheck={false}
        autoComplete="off"
        placeholder={confirm}
        aria-label={`Type ${confirm} to confirm the deletion`}
        onChange={(e) => setTyped(e.target.value)}
      />
      <FailureLine failure={cmd.failure} />
    </AccountSection>
  );
}
