import { useState, type ReactNode } from "react";
import { SETUP_STEP_TITLES, type SetupStep as Step } from "@/lib/api/types";

// Closed it is one line naming its current answer, so a phone sees every step and Start.
// It opens on a served gap naming it, and on nothing else.
export function SetupStep({
  step,
  answer,
  gapped,
  children,
}: {
  step: Step;
  answer: ReactNode;
  gapped: ReadonlySet<Step | null>;
  children: ReactNode;
}) {
  // Read once: React rewrites `open` on every prop change, which would shut a step the operator opened.
  const [initiallyOpen] = useState(gapped.has(step));
  return (
    <details className="setup-step" open={initiallyOpen}>
      <summary>
        <span className="setup-name">{SETUP_STEP_TITLES[step]}</span>
        <span className="setup-answer">{answer}</span>
      </summary>
      <div className="setup-body">{children}</div>
    </details>
  );
}
