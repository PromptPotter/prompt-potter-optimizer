// The three things that stand before the thread: signing in, agreeing to the terms, an account switched off.

import { useState } from "react";
import { ACCOUNT, acceptTerms, postLogout } from "@/lib/api";
import { SIGN_IN_REFUSAL_INFO } from "@/lib/api/types";
import { BRAND } from "@/lib/brand";
import { useCommand } from "@/lib/hooks/useCommand";
import { useAuth } from "@/lib/state/auth";
import { PotterMark } from "./brand/PotterMark";
import { Act, Failure, Gate, Quiet, Say } from "./ui";

export function useSignOut(surface: string) {
  const cmd = useCommand<"logout">(surface, ACCOUNT);
  // Navigates either way: a failed sign-out must not strand its reader here.
  return { busy: cmd.pending !== null, out: () => void cmd.run("logout", postLogout).then(() => window.location.assign("/login")) };
}

// Takes precedence over the terms: an account switched off cannot submit, so has nothing to agree to.
export function AccessGate() {
  const { status, me } = useAuth();
  const { busy, out } = useSignOut("access-gate");
  if (status !== "authed" || me?.access_state !== "blocked") return null;
  return (
    <Gate title="This account is switched off">
      <p>
        {me.email ? <strong>{me.email}</strong> : "This account"} is signed in, but access to PromptPotter has been withdrawn for it. Nothing here will change that &mdash; whoever runs this instance has to switch it back on.
      </p>
      <Act label="Sign out" main busy={busy && "Signing out…"} onPress={out} />
    </Gate>
  );
}

// Consent attaches only to someone about to submit data: a visitor or an account switched off is never asked.
export function ConsentGate() {
  const { status, me, refresh } = useAuth();
  const [checked, setChecked] = useState(false);
  const cmd = useCommand<"accept-terms">("consent-gate", ACCOUNT);
  const open = status === "authed" && !!me && me.access_state === "active" && me.terms_accepted_version !== me.terms_version;
  if (!open) return null;
  // A 409 means the displayed terms went stale mid-session; the re-probe pulls the current ones.
  const onAccept = () =>
    void cmd.run("accept-terms", () => acceptTerms(me.terms_version), refresh).then((r) => {
      if (!r.ok) refresh();
    });
  return (
    <Gate title="One thing before you start">
      <p>
        PromptPotter keeps the prompts you submit and uses them to improve the tool. That&rsquo;s the trade for using it free &mdash; so it only works for non-sensitive material. Don&rsquo;t paste passwords, personal data, or anything confidential or owned by
        someone else.
      </p>
      <label className="consent">
        <input type="checkbox" checked={checked} onChange={(e) => setChecked(e.target.checked)} />
        <span>
          I agree to the{" "}
          <a href={BRAND.legal.terms} target="_blank" rel="noopener noreferrer">
            Terms
          </a>{" "}
          and{" "}
          <a href={BRAND.legal.privacy} target="_blank" rel="noopener noreferrer">
            Privacy Policy
          </a>
          , I won&rsquo;t submit sensitive, confidential, or third-party data, and I consent to my non-sensitive submissions being used to improve PromptPotter.
        </span>
      </label>
      <button type="button" className="act is-main" disabled={!checked || cmd.pending !== null} onClick={onAccept}>
        {cmd.pending !== null ? "Recording…" : "Agree & continue"}
      </button>
      <Failure failure={cmd.failure} />
    </Gate>
  );
}

const GOOGLE = "/api/v1/auth/login/google";
// The address rides the hash, which no request carries: the sign-in is told it, so it comes back here.
const backHere = () => `${GOOGLE}?${new URLSearchParams({ back: `/${window.location.hash}` }).toString()}`;

const GoogleMark = () => (
  <svg viewBox="0 0 18 18" width="18" height="18" aria-hidden="true">
    <path fill="#4285F4" d="M17.64 9.2c0-.64-.06-1.25-.16-1.84H9v3.48h4.84a4.14 4.14 0 0 1-1.8 2.71v2.26h2.92a8.78 8.78 0 0 0 2.68-6.61z" />
    <path fill="#34A853" d="M9 18c2.43 0 4.47-.8 5.96-2.18l-2.92-2.26c-.81.54-1.84.86-3.04.86-2.34 0-4.32-1.58-5.03-3.71H.96v2.33A9 9 0 0 0 9 18z" />
    <path fill="#FBBC05" d="M3.97 10.71a5.41 5.41 0 0 1 0-3.42V4.96H.96a9 9 0 0 0 0 8.09l3.01-2.34z" />
    <path fill="#EA4335" d="M9 3.58c1.32 0 2.5.45 3.44 1.35l2.58-2.59A9 9 0 0 0 9 0 9 9 0 0 0 .96 4.96l3.01 2.34C4.68 5.16 6.66 3.58 9 3.58z" />
  </svg>
);

export const Legal = () => (
  <nav className="legal" aria-label="Legal">
    <a href={BRAND.legal.terms}>Terms</a>
    <a href={BRAND.legal.privacy}>Privacy</a>
    <a href={BRAND.legal.imprint}>Imprint</a>
  </nav>
);

// A sign-in that failed for someone who is still signed in.
export function SignInAgain() {
  const { status, authPrompt, closeAuthPrompt } = useAuth();
  return status === "authed" && authPrompt.open ? (
    <Gate title="Sign in" onClose={closeAuthPrompt}>
      <SignIn />
    </Gate>
  ) : null;
}

export function SignIn() {
  const { refusal } = useAuth().authPrompt;
  return (
    <div className="door">
      <PotterMark size={56} />
      <h1>Bring examples, get a better prompt</h1>
      <p>Give {BRAND.shortName} some examples with their right answers. It rewrites your prompt round after round, measures every version on your examples, and shows you what got better and how sure that is.</p>
      {refusal ? <Say said={SIGN_IN_REFUSAL_INFO[refusal]} loud /> : null}
      <a className="act is-main" href={GOOGLE} onClick={(e) => e.currentTarget.setAttribute("href", backHere())}>
        <GoogleMark />
        Continue with Google
      </a>
      <Quiet>
        Signing up opens an allowance on this server&rsquo;s keys; your account shows what it holds and what is left. Google is the only sign-in: no password is stored here. By continuing, you agree to our <a href={BRAND.legal.privacy}>Privacy Policy</a>.
      </Quiet>
      <Legal />
    </div>
  );
}
