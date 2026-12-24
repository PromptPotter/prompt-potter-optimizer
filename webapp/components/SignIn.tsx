import { useState } from "react";
import { Button, Dialog, Failure, Said, Tick } from "@/components/ui";
import { ACCOUNT, acceptTerms, postLogout } from "@/lib/api";
import { SIGN_IN_REFUSAL_INFO } from "@/lib/api/types";
import { BRAND } from "@/lib/brand";
import { useCommand } from "@/lib/hooks/useCommand";
import { useAuth, type SignInRefusal } from "@/lib/state/auth";

const GOOGLE = "/api/v1/auth/login/google";
// The address rides the hash, which no request carries: the sign-in is told it, so it comes back here.
const backHere = () => `${GOOGLE}?${new URLSearchParams({ back: `/${window.location.hash}` }).toString()}`;

export function SignIn({ refusal = null }: { refusal?: SignInRefusal | null }) {
  return (
    <div className="stack">
      {refusal ? <Said {...SIGN_IN_REFUSAL_INFO[refusal]} /> : null}
      <p className="quiet">
        Create your account with Google. Signing up opens an allowance on this server&rsquo;s keys; your account page shows
        what it holds and what is left.
      </p>
      <p>
        <a className="btn main" href={GOOGLE} onClick={(e) => e.currentTarget.setAttribute("href", backHere())}>
          Continue with Google
        </a>
      </p>
      <p className="quiet">
        Google is the only sign-in. We federate identity and never store passwords, so there&rsquo;s no email-and-password
        option.
      </p>
    </div>
  );
}

export function Legal() {
  return (
    <nav className="acts quiet" aria-label="Legal">
      <a href={BRAND.legal.terms}>Terms</a>
      <a href={BRAND.legal.privacy}>Privacy</a>
      <a href={BRAND.legal.imprint}>Imprint</a>
    </nav>
  );
}

/** Mounted once: every trigger calls `openAuthPrompt()`. */
function SignInDialog() {
  const { authPrompt, closeAuthPrompt } = useAuth();
  if (!authPrompt.open) return null;
  return (
    <Dialog title="Log in or sign up" onClose={closeAuthPrompt} foot={<Button onClick={closeAuthPrompt}>Not now</Button>}>
      <p>Sign up to evolve your prompts with real data &mdash; not guesses.</p>
      <p className="quiet">
        By continuing, you agree to our <a href={BRAND.legal.privacy}>Privacy Policy</a>.
      </p>
      <SignIn refusal={authPrompt.refusal} />
      <Legal />
    </Dialog>
  );
}

// Takes precedence over the consent: a blocked account cannot submit, so has nothing to consent to.
function Blocked() {
  const { status, me } = useAuth();
  const cmd = useCommand<"logout">("access-gate", ACCOUNT);
  if (status !== "authed" || me?.access_state !== "blocked") return null;
  // Navigate either way — a failed logout must not strand them on a dead overlay.
  const signOut = () => void cmd.run("logout", postLogout).then(() => window.location.assign("/login"));
  return (
    <Dialog
      title="This account is switched off"
      foot={
        <Button main disabled={cmd.pending !== null} onClick={signOut}>
          {cmd.pending !== null ? "Signing out…" : "Sign out"}
        </Button>
      }
    >
      <p>
        {me.email ? <strong>{me.email}</strong> : "This account"} is signed in, but access to PromptPotter has been withdrawn
        for it. Nothing here will change that &mdash; whoever runs this instance has to switch it back on.
      </p>
    </Dialog>
  );
}

// Consent attaches only to someone about to submit data: anon visitors and non-active accounts are never gated.
function Consent() {
  const { status, me, refresh } = useAuth();
  const [checked, setChecked] = useState(false);
  const cmd = useCommand<"accept-terms">("consent-gate", ACCOUNT);
  if (status !== "authed" || me?.access_state !== "active" || me.terms_accepted_version === me.terms_version) return null;
  // A 409 means the displayed terms went stale mid-session; the re-probe pulls the current ones.
  const accept = () =>
    void cmd.run("accept-terms", () => acceptTerms(me.terms_version), refresh).then((r) => {
      if (!r.ok) refresh();
    });
  return (
    <Dialog
      title="One thing before you start"
      foot={
        <Button main disabled={!checked || cmd.pending !== null} onClick={accept}>
          {cmd.pending !== null ? "Recording…" : "Agree & continue"}
        </Button>
      }
    >
      <p>
        PromptPotter keeps the prompts you submit and uses them to improve the tool. That&rsquo;s the trade for using it free
        &mdash; so it only works for non-sensitive material. Don&rsquo;t paste passwords, personal data, or anything
        confidential or owned by someone else.
      </p>
      <Tick
        checked={checked}
        onTick={setChecked}
        label={
          <>
            I agree to the{" "}
            <a href={BRAND.legal.terms} target="_blank" rel="noopener noreferrer">
              Terms
            </a>{" "}
            and{" "}
            <a href={BRAND.legal.privacy} target="_blank" rel="noopener noreferrer">
              Privacy Policy
            </a>
            , I won&rsquo;t submit sensitive, confidential, or third-party data, and I consent to my non-sensitive submissions
            being used to improve PromptPotter.
          </>
        }
      />
      <Failure failure={cmd.failure} />
    </Dialog>
  );
}

export function Gates() {
  return (
    <>
      <Blocked />
      <Consent />
      <SignInDialog />
    </>
  );
}
