import { Fragment, useId, useState, type ReactNode } from "react";
import { commands, mintCommandId, read } from "@/lib/api";
import type { Act, BrowserKind } from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, useRead } from "@/lib/hooks/useRead";
import {
  Button,
  Chip,
  CommitInput,
  Dialog,
  FailureLine,
  HoverCard,
  IconMore,
  Menu,
  MenuItem,
  MenuRadioGroup,
  MenuSep,
  ReadState,
  Said,
  Switch,
  Term,
} from "@/components/ui";

type Body = Act["sends"];
type Asked = Act["asks"][number];
type Answers = Record<string, Asked["value"]>;

const answered = (ask: Asked, answers: Answers) => {
  const value = answers[ask.field] ?? ask.value;
  return typeof value === "string" ? value.trim() : value;
};
const noCount = (ask: Asked, answers: Answers) => ask.counts && !/^([1-9]\d*)?$/.test(String(answered(ask, answers)));

// What `act` posts under `answers`, each at the dotted path it is asked for.
function bodyOf(act: Act, answers: Answers): Body {
  const laid = structuredClone(act.sends);
  for (const ask of act.asks) {
    const value = answered(ask, answers);
    if (ask.counts && value === "") continue;
    const steps = ask.field.split(".");
    const leaf = steps.pop()!;
    steps.reduce((at, step) => at[step] as Body, laid)[leaf] = ask.counts ? Number(value) : value;
  }
  return laid;
}

interface Host {
  subject: string | null;
  onRemoved?: () => void;
  onStarted?: (cycle: string) => void;
}

/** THE sender of a served act, with its dialog. A press is the act's it was made on: another act paints no Stop and
 * no answer of it. */
function useActs({ subject, onRemoved, onStarted }: Host) {
  const launch = useLaunch<Act["kind"]>("act", subject, onStarted);
  const stopping = useCommand<"cancel">("cancel", subject);
  // The dialog is the subject's it was pressed on: another subject reads it closed.
  const [open, setOpen] = useState<{ act: Act; on: string | null } | null>(null);
  const [pressed, setPressed] = useState<{ on: string; id: string; going: boolean; said?: string | undefined } | null>(null);
  const send = (act: Act, body: Body) => {
    setOpen(null);
    const id = mintCommandId();
    const post = commands[act.kind as BrowserKind] as (
      sent: never,
      id: string,
    ) => Promise<{ command_id: string; said?: string }>;
    const mine = (now: Partial<NonNullable<typeof pressed>>) => setPressed((p) => (p?.id === id ? { ...p, ...now } : p));
    setPressed({ on: JSON.stringify([act.kind, act.sends]), id, going: true });
    void launch
      .send(act.kind, () => post(body as never, id), ({ said }) => {
        mine({ said });
        if (act.removes) onRemoved?.();
      })
      .finally(() => mine({ going: false }));
  };
  return {
    busy: launch.sending !== null || launch.waiting,
    failure: launch.failure,
    stopping,
    press: (act: Act, answers: Answers = {}) => (act.title === null ? send(act, bodyOf(act, answers)) : setOpen({ act, on: subject })),
    pressOn: (act: Act) => (pressed?.on === JSON.stringify([act.kind, act.sends]) ? pressed : null),
    dialog: open?.on === subject && (
      <ActDialog act={open.act} onClose={() => setOpen(null)} onSend={(body) => send(open.act, body)} />
    ),
  };
}

/** A subject's served acts as one menu. */
export function ActMenu({ acts, title, ...host }: Host & { acts: readonly Act[]; title: string }) {
  const { busy, failure, press, dialog } = useActs(host);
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
            disabled={busy}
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
                press(act);
              }}
            >
              <span className={act.removes ? "act-removes" : undefined}>{act.label}</span>
            </MenuItem>
          ))
        }
      </Menu>
      <FailureLine failure={failure} className="act-failure" />
      {dialog}
    </>
  );
}

type Look = (press: { onClick: () => void; disabled: boolean; title: string | undefined }, text: string) => ReactNode;

/** One served act as a button; without one it still says why the last press failed. `of` ends its label, `look` draws
 * it, `noted` says its refusal, its answer or its price under it, else a refusal reads on its hover. */
export function ActButton({ act, of = "", noted = false, look, ...host }: Host & {
  act: Act | undefined;
  of?: string;
  noted?: boolean;
  look?: Look;
}) {
  const { busy, failure, stopping, press, pressOn, dialog } = useActs(host);
  const [answers, setAnswers] = useState<Answers>({});
  const failed = (
    <>
      <FailureLine failure={failure} />
      <FailureLine failure={stopping.failure} />
      {dialog}
    </>
  );
  if (!act) return noted ? <div className="act-noted">{failed}</div> : failed;
  const { refusal } = act;
  const pressed = pressOn(act);
  const doing = busy || act.running;
  const off = act.asks.find((ask) => noCount(ask, answers));
  const button = (look ?? ((props, text) => <Button {...props}>{text}</Button>))(
    {
      onClick: () => press(act, answers),
      disabled: doing || refusal !== null || off !== undefined,
      // An act that asks says it on its options, one with a dialog in it.
      title: (act.title === null && act.asks.length === 0 && act.says) || undefined,
    },
    doing && act.doing ? act.doing : `${act.label} ${of}`.trim(),
  );
  const stop = (
    <Button
      onClick={() => pressed && void stopping.run("cancel", () => commands.cancel({ command_id: pressed.id }))}
      disabled={stopping.pending !== null}
    >
      Stop
    </Button>
  );
  const row = (
    <>
      {refusal === null || noted ? button : <Term content={refusal}>{button}</Term>}
      {pressed?.going && act.stops !== null && (act.stops ? <HoverCard content={act.stops}>{stop}</HoverCard> : stop)}
      {act.title === null && act.asks.length > 0 && (
        <ActOptions act={act} answers={answers} onAnswer={(field, value) => setAnswers((a) => ({ ...a, [field]: value }))} />
      )}
    </>
  );
  if (!noted) return <>{row}{failed}</>;
  const note = pressed?.said ?? refusal ?? (off ? `“${String(answers[off.field])}” ${off.note}` : act.costs);
  return (
    <div className="act-noted">
      <div className="act-row">{row}</div>
      {note && <p className="act-says">{note}</p>}
      {failed}
    </div>
  );
}

function ActOptions({ act, answers, onAnswer }: {
  act: Act;
  answers: Answers;
  onAnswer: (field: string, value: string) => void;
}) {
  const set = act.asks.some((ask) => answered(ask, answers) !== ask.value);
  return (
    <Menu
      align="left"
      renderTrigger={({ open, toggle }) => (
        <Chip icon on={open || set} expanded={open} ariaLabel={`${act.label} options`} title={act.says} onClick={toggle}>
          <IconMore />
        </Chip>
      )}
    >
      {() =>
        act.asks.map((ask, i) => (
          <Fragment key={ask.field}>
            {i > 0 && <MenuSep />}
            {ask.counts ? (
              <label className="act-count">
                <span>{ask.label}</span>
                <CommitInput
                  type="text"
                  inputMode="numeric"
                  value={String(answers[ask.field] ?? ask.value)}
                  placeholder={ask.placeholder}
                  // Held as typed, so a count that is none keeps its mark past the menu, and nothing is sent under another.
                  aria-invalid={noCount(ask, answers)}
                  onCommit={(text) => onAnswer(ask.field, text)}
                />
              </label>
            ) : (
              <MenuRadioGroup
                label={ask.label}
                value={String(answered(ask, answers))}
                options={Object.entries(ask.options).map(([value, label]) => ({ value, label }))}
                onChange={(value) => onAnswer(ask.field, value)}
              />
            )}
          </Fragment>
        ))
      }
    </Menu>
  );
}

function ActDialog({ act, onClose, onSend }: { act: Act; onClose: () => void; onSend: (body: Body) => void }) {
  const { asks, priced_by: pricedBy } = act;
  const form = useId();
  const [answers, setAnswers] = useState<Answers>({});
  const body = bodyOf(act, answers);
  const price = useRead(pricedBy && read(pricedBy, {}, body as never));
  const asked = asks.map((ask) => ({
    ...ask,
    value: answers[ask.field] ?? ask.value,
    set: (value: Asked["value"]) => setAnswers((a) => ({ ...a, [ask.field]: value })),
  }));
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
      {asked.map(
        ({ field, label, note, value, set }) =>
          typeof value === "boolean" && (
            <p key={field}>
              <Switch label={label} checked={value} onChange={() => set(!value)} />
              {label}: {note}
            </p>
          ),
      )}
      <form
        id={form}
        onSubmit={(e) => {
          e.preventDefault();
          onSend((readyData(price)?.press as Body | undefined) ?? body);
        }}
      >
        {asked.map(({ field, label, value, set, required, placeholder }) => {
          if (typeof value === "boolean") return null;
          const box = { type: "text", maxLength: 200, required, placeholder, value };
          return (
            <label key={field} className="stack-4">
              <span>{label}</span>
              {pricedBy ? (
                // A price is asked of a name whole, never per keystroke.
                <CommitInput {...box} onCommit={set} />
              ) : (
                <input {...box} onChange={(e) => set(e.target.value)} />
              )}
            </label>
          );
        })}
      </form>
      {asked.map(({ field, value, note }) => typeof value === "string" && note && <p key={field} className="act-note">{note}</p>)}
      {pricedBy && (
        <ReadState read={price} subject="what it may cost" className="mech-empty">
          {(start) => (start.refusal ? <Said tone="warn" label={start.refusal.message} /> : <p>{start.costs}</p>)}
        </ReadState>
      )}
    </Dialog>
  );
}
