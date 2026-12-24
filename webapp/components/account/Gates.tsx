// What stands before the app: signing in, agreeing to the terms, and an account that is switched off.

import { useState } from "react";
import { ACCOUNT, acceptTerms, postLogout } from "@/lib/api";
import { SIGN_IN_REFUSAL_INFO } from "@/lib/api/types";
import { BRAND } from "@/lib/brand";
import { useCommand } from "@/lib/hooks/useCommand";
import { useAuth, type SignInRefusal } from "@/lib/state/auth";
import { Button, Check, Dialog, FailureLine, Said } from "@/components/ui";

const GOOGLE = "/api/v1/auth/login/google";
// The address rides the hash, which no request carries: the sign-in is told it, so it comes back here.
const backHere = () => `${GOOGLE}?${new URLSearchParams({ back: `/${window.location.hash}` }).toString()}`;

export function SignIn({ refusal = null }: { refusal?: SignInRefusal | null }) {
  return (
    <>
      {refusal && <Said said={SIGN_IN_REFUSAL_INFO[refusal]} full />}
      <a className="btn is-primary" href={GOOGLE} onClick={(e) => e.currentTarget.setAttribute("href", backHere())}>Continue with Google</a>
      <p className="quiet">An account opens an allowance on this server&rsquo;s keys, so you can try it without one of your own. Google is the only sign-in; no password is stored here.</p>
      <nav className="sign-foot" aria-label="Legal">
        <a href={BRAND.legal.terms}>Terms</a>
        <a href={BRAND.legal.privacy}>Privacy Policy</a>
        <a href={BRAND.legal.imprint}>Imprint</a>
      </nav>
    </>
  );
}

// Mounted once (app/page.tsx): every trigger calls `openAuthPrompt()`, never an `open` prop.
export function SignInDialog() {
  const { authPrompt, closeAuthPrompt } = useAuth();
  if (!authPrompt.open) return null;
  return (
    <Dialog open title="Sign in or sign up" onClose={closeAuthPrompt}>
      <p>By continuing, you agree to our <a href={BRAND.legal.privacy}>Privacy Policy</a>.</p>
      <SignIn refusal={authPrompt.refusal} />
    </Dialog>
  );
}

// Takes precedence over ConsentGate: a blocked account cannot submit, so has nothing to consent to.
export function AccessGate() {
  const { status, me } = useAuth();
  const cmd = useCommand<"logout">("access-gate", ACCOUNT);
  if (status !== "authed" || !me || me.access_state !== "blocked") return null;
  // Navigate either way: a failed logout must not strand them on a dead overlay.
  const signOut = () => void cmd.run("logout", postLogout).then(() => window.location.assign("/login"));
  return (
    <Dialog open title="This account is switched off" footer={<Button variant="primary" disabled={cmd.pending !== null} onClick={signOut}>{cmd.pending !== null ? "Signing out…" : "Sign out"}</Button>}>
      <p>{me.email ? <b>{me.email}</b> : "This account"} is signed in, but access to PromptPotter has been withdrawn for it. Nothing here will change that: whoever runs this instance has to switch it back on.</p>
    </Dialog>
  );
}

// Consent attaches only to someone about to submit data: anon visitors and non-active accounts are never gated.
export function ConsentGate() {
  const { status, me, refresh } = useAuth();
  const [checked, setChecked] = useState(false);
  const cmd = useCommand<"accept-terms">("consent-gate", ACCOUNT);
  if (status !== "authed" || !me || me.access_state !== "active" || me.terms_accepted_version === me.terms_version) return null;
  // A 409 means the displayed terms went stale mid-session; the re-probe pulls the current ones.
  const accept = () =>
    void cmd.run("accept-terms", () => acceptTerms(me.terms_version), refresh).then((r) => {
      if (!r.ok) refresh();
    });
  return (
    <Dialog open title="One thing before you start" footer={<Button variant="primary" disabled={!checked || cmd.pending !== null} onClick={accept}>{cmd.pending !== null ? "Recording…" : "Agree & continue"}</Button>}>
      <p>PromptPotter keeps the prompts you submit and uses them to improve the tool. That&rsquo;s the trade for using it free, so it only works for non-sensitive material. Don&rsquo;t paste passwords, personal data, or anything confidential or owned by someone else.</p>
      <Check checked={checked} onChange={() => setChecked(!checked)}>
        I agree to the <a href={BRAND.legal.terms} target="_blank" rel="noopener noreferrer">Terms</a> and <a href={BRAND.legal.privacy} target="_blank" rel="noopener noreferrer">Privacy Policy</a>, I won&rsquo;t submit sensitive, confidential, or third-party data, and I consent to my non-sensitive submissions being used to improve PromptPotter.
      </Check>
      <FailureLine failure={cmd.failure} />
    </Dialog>
  );
}
