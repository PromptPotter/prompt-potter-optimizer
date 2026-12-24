// The one rendering of a read's state and of a failure: a surface never hand-rolls a branch on `status`.
// A call-site `className` places the line, never re-skins it.

import type { ReactNode } from "react";
import { cx } from "@/lib/cx";
import { shownData } from "@/lib/hooks/useRead";
import type { ReadResult } from "@/lib/read-cache";
import { useAuth } from "@/lib/state/auth";

export function Empty({
  title,
  children,
  className,
}: {
  title?: string;
  children?: ReactNode;
  className?: string | undefined;
}) {
  return (
    <p className={cx("note-empty", className)} role="status">
      {title ? <strong className="note-empty-title">{title}</strong> : null}
      {children}
    </p>
  );
}

export function Loading({
  children = "Loading…",
  className,
}: {
  children?: ReactNode;
  className?: string | undefined;
}) {
  return (
    // A drawn wait is busy; a read in flight marks its pane besides, whatever it draws (`state/busy.tsx`).
    <p className={cx("note-empty", className)} role="status" aria-busy="true">
      {children}
    </p>
  );
}

// `message` is `operatorMessage`'s sentence, carried by `ReadFailure` and `CommandFailure` alike.
export function FailureLine({
  failure,
  lead,
  className,
}: {
  failure: { message: string } | null;
  lead?: string;
  className?: string | undefined;
}) {
  if (failure === null) return null;
  return (
    <span className={cx("note-failure", className)} role="alert">
      {lead ? `${lead} ` : null}
      {failure.message}
    </span>
  );
}

// Data kept from an earlier read renders through a reload or a failure, and a failure that does not pass says
// itself above it; `empty` returns null for data that is not. A read that landed null (a 404 its descriptor
// `expects`) is gone, never a wait.
export function ReadState<T>({
  read,
  subject,
  idle = null,
  gone,
  empty,
  className,
  children,
}: {
  read: ReadResult<T>;
  subject: string;
  idle?: ReactNode;
  gone?: ReactNode;
  empty?: (data: NonNullable<T>) => ReactNode;
  className?: string;
  children: (data: NonNullable<T>) => ReactNode;
}) {
  if (read.status === "idle") return idle;
  if (read.status === "ready" && read.data === null) {
    return gone ?? <Empty className={className}>Nothing answers for {subject}.</Empty>;
  }
  const data = shownData(read);
  if (data != null) {
    const body = empty?.(data) ?? children(data);
    // Offline (`transient`, as `dashboard.tsx::connectionSaid` reads it) is stale under the connection banner; any other
    // failure, a throttle included, is said over the body it no longer is (I2).
    if (read.status !== "failed" || read.failure.kind === "transient") return body;
    return (
      <>
        <FailureLine
          failure={read.failure}
          lead={`Could not re-read ${subject}; this is its last read.`}
          className={className}
        />
        {body}
      </>
    );
  }
  if (read.status === "failed") {
    return (
      <FailureLine failure={read.failure} lead={`Could not load ${subject}.`} className={className} />
    );
  }
  return <Loading className={className}>Reading {subject}…</Loading>;
}

// Why nothing was asked: signed out, no read is, and *children* would blame the subject.
export function Unasked({ children }: { children?: ReactNode }) {
  const { status } = useAuth();
  if (status === "loading") return <Loading />;
  return status === "unauthed" ? <SignInPrompt message="This opens to a signed-in account." /> : children;
}

// `/login/`, with its slash:the page is `app/login/index.html`, and `StaticFiles` redirects the bare path.
export function SignInPrompt({ message, className }: { message: ReactNode; className?: string }) {
  return (
    <p className={cx("note-empty", className)}>
      {message}{" "}
      <a
        href="/login/"
        className="note-empty-link"
        onClick={(e) => e.currentTarget.setAttribute("href", `/login/${window.location.hash}`)}
      >
        Sign in
      </a>
    </p>
  );
}

// No run stands at the address: said only once it is known who reads, a wait until then.
export function NoRun() {
  return useAuth().status === "loading" ? <Loading /> : <Empty>No run is open.</Empty>;
}
