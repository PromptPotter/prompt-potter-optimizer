import { useId, useState } from "react";
import { commands, read } from "@/lib/api";
import type { Act, BrowserKind } from "@/lib/api/types";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { Button, CommitInput, Dialog, FailureLine, Menu, MenuItem, ReadState, Said, Switch } from "@/components/ui";

type Body = Act["sends"];

// `body` with `value` at the dotted `path` its act asks for.
function filled(body: Body, path: string, value: string | boolean): Body {
  const laid = structuredClone(body);
  const steps = path.split(".");
  const leaf = steps.pop()!;
  steps.reduce((at, step) => at[step] as Body, laid)[leaf] = value;
  return laid;
}

/** A subject's served acts as one menu, each with its dialog, its wait and its failure. */
export function ActMenu({ subject, acts, title, onRemoved, onStarted }: {
  subject: string;
  acts: readonly Act[];
  title: string;
  onRemoved: () => void;
  onStarted: (cycle: string) => void;
}) {
  const launch = useLaunch<Act["kind"]>("act", subject, onStarted);
  const [open, setOpen] = useState<Act | null>(null);
  const send = (act: Act, body: Body) => {
    setOpen(null);
    const post = commands[act.kind as BrowserKind] as (sent: never) => Promise<{ command_id: string }>;
    void launch.send(act.kind, () => post(body as never),() => act.removes && onRemoved());
  };
  if (acts.length === 0) return null;
  return (
    <>
      <Menu
        renderTrigger={({ open: shown, toggle }) => (
          <button
            type="button"
            className="quiet-btn act-menu-trigger"
            onClick={toggle}
            aria-haspopup="menu"
            aria-expanded={shown}
            aria-label={title}
            title={title}
            disabled={launch.sending !== null || launch.waiting}
            // The ROW is the tab stop: focus here would nest one tab stop in another.
            tabIndex={-1}
          >
            ⋯
          </button>
        )}
      >
        {({ close }) =>
          acts.map((act) => (
            <MenuItem
              key={act.label}
              onClick={() => {
                close();
                if (act.title === null) send(act, act.sends);
                else setOpen(act);
              }}
            >
              <span className={act.removes ? "act-removes" : undefined}>{act.label}</span>
            </MenuItem>
          ))
        }
      </Menu>
      <FailureLine failure={launch.failure} className="act-failure" />
      {open && <ActDialog act={open} onClose={() => setOpen(null)} onSend={(body) => send(open, body)} />}
    </>
  );
}

function ActDialog({ act, onClose, onSend }: { act: Act; onClose: () => void; onSend: (body: Body) => void }) {
  const { asks, priced_by: pricedBy } = act;
  const form = useId();
  const [value, setValue] = useState(asks?.value ?? "");
  const body = asks ? filled(act.sends, asks.field, typeof value === "string" ? value.trim() : value) : act.sends;
  const price = useRead(pricedBy && read(pricedBy, {}, body as never));
  const box = { type: "text", maxLength: 200, required: asks?.required, placeholder: asks?.placeholder };
  return (
    <Dialog
      open
      title={act.title ?? act.label}
      onClose={onClose}
      footer={
        <>
          <Button onClick={onClose}>Cancel</Button>
          <Button
            variant={act.removes ? "danger" : "primary"}
            type="submit"
            form={form}
            disabled={pricedBy !== null && !readyData(price)?.press}
          >
            {act.button}
          </Button>
        </>
      }
    >
      {act.says && <p>{act.says}</p>}
      {asks && typeof value === "boolean" && (
        <p>
          <Switch label={asks.label} checked={value} onChange={() => setValue(!value)} />
          {asks.label}: {asks.note}
        </p>
      )}
      <form
        id={form}
        onSubmit={(e) => {
          e.preventDefault();
          onSend(body);
        }}
      >
        {asks && typeof value === "string" && (
          <label className="stack-4">
            <span>{asks.label}</span>
            {pricedBy ? (
              // A price is asked of a name whole, never per keystroke.
              <CommitInput {...box} value={value} onCommit={setValue} />
            ) : (
              <input {...box} value={value} onChange={(e) => setValue(e.target.value)} />
            )}
          </label>
        )}
      </form>
      {typeof value === "string" && asks?.note && <p className="act-note">{asks.note}</p>}
      {pricedBy && (
        <ReadState read={price} subject="what it may cost" className="mech-empty">
          {(start) => (start.refusal ? <Said tone="warn" label={start.refusal.message} /> : <p>{start.costs}</p>)}
        </ReadState>
      )}
    </Dialog>
  );
}
