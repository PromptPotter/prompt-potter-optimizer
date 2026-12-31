import { Icon, Said } from "@/components/ui";
import { read } from "@/lib/api";
import { SIGN_IN_REFUSAL_INFO } from "@/lib/api/types";
import { failureOf, useRead } from "@/lib/hooks/useRead";
import type { SignInRefusal } from "@/lib/state/auth";

function GoogleMark() {
  return (
    <Icon className="google-mark" size={18} viewBox="0 0 18 18">
      <path
        fill="#4285F4"
        d="M17.64 9.2c0-.64-.06-1.25-.16-1.84H9v3.48h4.84a4.14 4.14 0 0 1-1.8 2.71v2.26h2.92a8.78 8.78 0 0 0 2.68-6.61z"
      />
      <path
        fill="#34A853"
        d="M9 18c2.43 0 4.47-.8 5.96-2.18l-2.92-2.26c-.81.54-1.84.86-3.04.86-2.34 0-4.32-1.58-5.03-3.71H.96v2.33A9 9 0 0 0 9 18z"
      />
      <path
        fill="#FBBC05"
        d="M3.97 10.71a5.41 5.41 0 0 1 0-3.42V4.96H.96a9 9 0 0 0 0 8.09l3.01-2.34z"
      />
      <path
        fill="#EA4335"
        d="M9 3.58c1.32 0 2.5.45 3.44 1.35l2.58-2.59A9 9 0 0 0 9 0 9 9 0 0 0 .96 4.96l3.01 2.34C4.68 5.16 6.66 3.58 9 3.58z"
      />
    </Icon>
  );
}

const GOOGLE = "/api/v1/auth/login/google";
// The address rides the hash, which no request carries: the sign-in is told it, so it comes back here.
const backHere = () => `${GOOGLE}?${new URLSearchParams({ back: `/${window.location.hash}` }).toString()}`;

export function AuthCore({ refusal = null }: { refusal?: SignInRefusal | null }) {
  // A server with no sign-in set up says so in its own sentence.
  const unset = failureOf(useRead(read("me")));
  if (unset?.code === "sign_in_unset") return <p className="auth-note">{unset.message}</p>;
  return (
    <div className="auth-core">
      {refusal ? <Said {...SIGN_IN_REFUSAL_INFO[refusal]} /> : null}

      <p className="auth-note">
        Create your account with Google. Each Google account has one allowance on this server&rsquo;s keys, for
        life; your account&rsquo;s Usage &amp; limits tab shows what it holds and what is left.
      </p>

      <div className="login-buttons">
        <a className="login-button" href={GOOGLE} onClick={(e) => e.currentTarget.setAttribute("href", backHere())}>
          <GoogleMark />
          Continue with Google
        </a>
      </div>

      <p className="auth-fineprint">
        Google is the only sign-in. We federate identity and never store passwords, so there&rsquo;s no
        email-and-password option.
      </p>
    </div>
  );
}
