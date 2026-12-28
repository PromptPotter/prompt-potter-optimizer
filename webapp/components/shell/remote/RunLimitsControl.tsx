import { useState } from "react";
import { commands } from "@/lib/api";
import {
  type Budget,
  type CapReading,
  type ServedOvershoot,
  CAP_AXIS_INFO,
  type CapAxis,
} from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { armedText, type CapDrafts } from "@/lib/hooks/useCapDrafts";
import { numberInput } from "@/lib/run-limits";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewed } from "@/lib/state/workspace";
import { Button, Dialog, FailureLine, Switch } from "@/components/ui";

// A lift names its one axis by key: a computed literal would widen to any string's.
function lifted(axis: CapAxis): Budget {
  const budget: Budget = {};
  budget[axis] = "unbounded";
  return budget;
}

interface Props {
  caps: CapReading[];
  boxes: CapDrafts;
  overshoot: boolean;
  overshot: ServedOvershoot | null;
}

export function RunLimitsControl({ caps, boxes, overshoot, overshot }: Props) {
  const address = useViewed()?.address ?? null;
  const cycle = useViewedCycle();
  // A reader who may not file `set-limits` reads the caps as text; an inner run draws them held, and says why.
  const filer = useFiles(address);
  const files = filer("set-limits");
  const inside = filer.inside("set-limits");
  const drawn = files || inside !== null;
  const { budget: next, refused } = boxes;
  // The caps it was asked on: moved since, it is asked no more.
  const [confirmed, setConfirmed] = useState<string | null>(null);
  const confirmingHalt = confirmed === boxes.key;
  const cmd = useCommand<"set-limits">("run-limits", address);
  // An answer is the cycle's it was sent on: it outlives a re-read of the caps, not a moved view.
  const [note, setNote] = useState<{ at: string | null; text: string } | null>(null);
  const said = note?.at === address ? note.text : null;
  const pending = cmd.pending !== null;
  const disabled = !address || !files;

  // A refused axis holds every press: sending the rest would read as the whole edit taking.
  const hasChange = refused.length === 0 && Object.keys(next).length > 0;
  // A refused 0 never reaches `next`, so a 0 there is a legal cap admitting nothing more.
  const halting = caps.filter((cap) => next[cap.axis] === 0).map((cap) => cap.axis);
  const isHalt = halting.length > 0;
  // The caps come in the order they are asked, so the first halts it.
  const haltsAt = halting.map((axis) => `before ${CAP_AXIS_INFO[axis].takes}`)[0];

  const send = async (change: { budget?: Budget; overshoot?: boolean }, applied: string) => {
    if (!address) return;
    setConfirmed(null);
    setNote(null);
    const r = await cmd.run("set-limits", () =>
      commands["set-limits"]({ address, ...change }),
    );
    if (r.ok) setNote({ at: address, text: applied });
  };

  // Quotes NO number: the rows re-read what armed, a clamp by the allowance on its own row.
  const apply = () =>
    void send(
      { budget: next },
      isHalt
        ? `Applied — halting ${haltsAt}.`
        : `Applied — it takes at ${[...new Set(caps.filter((cap) => cap.axis in next).map((cap) => CAP_AXIS_INFO[cap.axis].takes))].join(" and ")}.`,
    );

  const onSet = () => {
    if (isHalt) setConfirmed(boxes.key);
    else apply();
  };

  return (
    <div className="run-limits-control">
      {caps.map((cap) => {
        const info = CAP_AXIS_INFO[cap.axis];
        const row = (key: string) => cap.lines.find((l) => l.key === key)?.label;
        const clamp = row("clamp");
        const label = info.short;
        const standing = armedText(cap) || "no cap";
        return (
          <div key={cap.axis} className="run-limits-row">
            <span className="lbl">{label}</span>
            <span className="run-limits-input">
              {drawn ? (
                <input
                  {...numberInput(info)}
                  value={boxes.text(cap)}
                  aria-invalid={refused.includes(cap.axis) || undefined}
                  disabled={disabled || pending}
                  // A cleared field sends nothing, so it shows the cap that still stands; Uncap lifts it.
                  placeholder={standing}
                  onChange={(e) => {
                    const value = e.target.value;
                    boxes.setTyped((d) => ({ ...d, [cap.axis]: value }));
                    setNote(null);
                    cmd.clear();
                  }}
                  aria-label={`${info.title} in ${info.unit}`}
                />
              ) : (
                <span className="val">{standing}</span>
              )}
              <span className="text-dim-xs">{info.unit}</span>
            </span>
            <span className="run-limits-used">
              {row("used")}
              {cap.fill != null ? (
                <>
                  <meter min={0} max={1} value={Math.min(cap.fill, 1)} aria-label={`${label} used`} />
                  {`${Math.round(cap.fill * 100)}%`}
                </>
              ) : null}
            </span>
            <small className="run-limits-book">{row("book")}</small>
            {cap.armed != null && files ? (
              <Button
                className="run-limits-lift"
                disabled={disabled || pending}
                onClick={() =>
                  void send(
                    { budget: lifted(cap.axis) },
                    `Applied — no ${info.title.toLowerCase()} from ${info.takes}; the other caps govern.`,
                  )
                }
                aria-label={`Lift the ${info.title.toLowerCase()}`}
              >
                Uncap
              </Button>
            ) : null}
            {clamp != null ? <small className="run-limits-clamp">{clamp}</small> : null}
          </div>
        );
      })}
      <div className="row">
        <span className="lbl">Hold calls at mean bill</span>
        <span className="val">
          {drawn ? (
            <Switch
              checked={overshoot}
              label="Hold each call at its node's mean bill"
              locked={disabled || pending}
              lockedNote={inside ?? "saving"}
              onChange={() =>
                void send(
                  { overshoot: !overshoot },
                  overshoot
                    ? "Applied — every call holds its worst case again."
                    : "Applied — a call holds its node's mean bill once one has billed.",
                )
              }
            />
          ) : (
            overshoot ? "on" : "off"
          )}
          {overshot?.said ? <span className="run-limits-used">{` · ${overshot.said.label}`}</span> : null}
        </span>
      </div>
      {files ? (
        <div className="run-limits-actions">
          {isHalt ? <small className="run-limits-book">{`Halts the run ${haltsAt}.`}</small> : null}
          <button
            type="button"
            className="run-limits-set"
            disabled={disabled || pending || !hasChange}
            onClick={onSet}
          >
            {pending ? "Setting…" : "Set caps"}
          </button>
        </div>
      ) : null}
      {said ? <small className="run-limits-note">{said}</small> : null}
      <FailureLine failure={cmd.failure} />
      <Dialog
        open={confirmingHalt}
        title="Halt this run?"
        onClose={() => setConfirmed(null)}
        footer={
          <>
            <Button onClick={() => setConfirmed(null)}>Cancel</Button>
            <Button variant="danger" onClick={apply}>
              Set 0 &amp; halt
            </Button>
          </>
        }
      >
        <p>{`Setting a cap to 0 stops ${cycle?.label ?? "this unit"} ${haltsAt}. Measurements so far are preserved; you can resume later by raising the cap and re-running.`}</p>
      </Dialog>
    </div>
  );
}
