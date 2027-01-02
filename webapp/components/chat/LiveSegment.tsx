import { useState } from "react";
import { useViewed } from "@/lib/state/workspace";
import { cx } from "@/lib/cx";
import { ActButton } from "@/components/act/ActMenu";
import { ChangeList } from "@/components/setting/Changed";
import { textChange } from "@/lib/derivations";
import { Button, CommitInput, Said } from "@/components/ui";
import type { ActivityDecision, Said as SaidRow } from "@/lib/api/types";
import { promptFieldLabel } from "@/lib/derivations";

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

      {decision ? <Decision key={`${address} ${decision.title}`} decision={decision} address={address} /> : null}
    </div>
  );
}

function Decision({ decision, address }: { decision: ActivityDecision; address: string | null }) {
  // What is typed over each draft opened to be changed, by its index: the fields that differ alone.
  const [typed, setTyped] = useState<Record<number, Texts | undefined>>({});
  const arms = decision.drafts.flatMap((_, draft) => {
    const moved = Object.entries(typed[draft] ?? {}).filter(([, fields]) => Object.keys(fields).length > 0);
    return moved.length > 0 ? [{ draft, prompt_fields: Object.fromEntries(moved) }] : [];
  });
  const act = decision.acts[0];
  const keep = [...decision.drafts.keys()].filter((i) => arms.every((arm) => arm.draft !== i));
  return (
    <div className="chat-msg ai chat-decision" role="group" aria-label={decision.title}>
      <div className="chat-decision-title">{decision.title}</div>
      <p className="chat-decision-lead">{decision.lead}</p>
      <div className="chat-decision-actions">
        <ActButton
          act={act && arms.length > 0 ? { ...act, sends: { ...act.sends, keep, arms } } : act}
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
          {decision.drafts.map(({ said, changed_from, prompt_fields }, i) => {
            const mine = typed[i];
            const put = (texts: Texts | undefined) => setTyped((all) => ({ ...all, [i]: texts }));
            return (
              <li key={said.key} className="stack-4">
                <Said tone={said.tone} label={said.label} value={said.value} detail={said.detail} />
                <ChangeList changes={changed_from[0]?.changes ?? []} written={changed_from[0]?.written} />
                {mine && <DraftText was={prompt_fields} now={mine} onType={put} />}
                {act && Object.values(prompt_fields).some((fields) => Object.keys(fields).length > 0) && (
                  <div><Button onClick={() => put(mine ? undefined : {})}>{mine ? "Leave it as proposed" : "Change it"}</Button></div>
                )}
              </li>
            );
          })}
        </ul>
      ) : null}
    </div>
  );
}

type Texts = ActivityDecision["drafts"][number]["prompt_fields"];

function DraftText({ was, now, onType }: { was: Texts; now: Texts; onType: (texts: Texts) => void }) {
  return Object.entries(was).flatMap(([node, fields]) =>
    Object.entries(fields).map(([field, text]) => {
      const { [field]: mine = text, ...others } = now[node] ?? {};
      const put = (next: string) => onType({ ...now, [node]: next === text ? others : { ...others, [field]: next } });
      return (
        <div key={`${node}.${field}`} className="stack-4">
          <CommitInput rows={5} asTyped className="chat-input" aria-label={promptFieldLabel(field)} value={mine} onCommit={put} />
          <ChangeList changes={mine === text ? [] : [textChange(`${node}.${field}`, text, mine)]} />
        </div>
      );
    }),
  );
}
