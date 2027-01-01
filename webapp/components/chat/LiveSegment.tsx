import { useViewed } from "@/lib/state/workspace";
import { cx } from "@/lib/cx";
import { ActButton } from "@/components/act/ActMenu";
import { ChangeList } from "@/components/setting/Changed";
import { Said } from "@/components/ui";
import type { ActivityDecision, Said as SaidRow } from "@/lib/api/types";

export function LiveSegment({
  notices,
  status,
  listening,
  decision,
}: {
  notices: SaidRow[];
  status: SaidRow | null;
  // Socket open AND the run in flight: the socket stays open against a finished cycle.
  listening: boolean;
  decision: ActivityDecision | null;
}) {
  const address = useViewed()?.address ?? null;

  const now = listening ? (status ?? { tone: "quiet" as const, label: "Listening for activity…", detail: null }) : null;
  if (notices.length === 0 && !now && !decision) return null;

  return (
    <div className="stack-6">
      {notices.map((a) => (
        <div key={a.key} className={cx("chat-activity", `tone-${a.tone}`)}>
          <span className="chat-activity-icon tone-mark" aria-hidden="true" />
          <span className="chat-activity-label">{a.label}</span>
          {a.detail ? <span className="chat-activity-detail">{a.detail}</span> : null}
        </div>
      ))}

      {now ? (
        <div className={cx("chat-activity", `tone-${now.tone}`)} role="status" aria-live="polite">
          <span className="chat-activity-icon tone-mark" aria-hidden="true" />
          <span className="chat-activity-label">{now.label}</span>
          {now.detail ? <span className="chat-activity-detail">{now.detail}</span> : null}
        </div>
      ) : null}

      {decision ? (
        <div className="chat-msg ai chat-decision" role="group" aria-label={decision.title}>
          <div className="chat-decision-title">{decision.title}</div>
          <p className="chat-decision-lead">{decision.lead}</p>
          <div className="chat-decision-actions">
            <ActButton
              act={decision.acts[0]}
              subject={address}
              look={(press, text) => (
                <button type="button" className="chat-decision-btn" {...press}>
                  {text}
                </button>
              )}
            />
          </div>
          {decision.drafts.length > 0 ? (
            <ul className="chat-decision-verdict">
              {decision.drafts.map(({ said, changed_from }) => (
                <li key={said.key} className="stack-4">
                  <Said tone={said.tone} label={said.label} value={said.value} detail={said.detail} />
                  <ChangeList changes={changed_from[0]?.changes ?? []} written={changed_from[0]?.written} />
                </li>
              ))}
            </ul>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
