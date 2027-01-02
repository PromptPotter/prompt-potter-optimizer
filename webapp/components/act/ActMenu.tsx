import { useId, useState, type ReactNode } from "react";
import { commands } from "@/lib/api";
import type { Act, BrowserKind } from "@/lib/api/types";
import type { CommandFailure } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { navigate } from "@/lib/state/workspace";
import {
  Button,
  Dialog,
  FailureLine,
  HoverCard,
  Menu,
  MenuItem,
  Select,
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
}

/** THE sender of a served act, with its dialog, which stands until its press lands: a refusal is said in it, and a
 * second press meets the first. An answer is the act's it was made on: another act paints none of it. The view moves
 * onto a draft an act opened, where Start is. */
export function useActs({ subject, onRemoved }: Host) {
  const launch = useLaunch<Act["kind"]>("act", subject);
  // The dialog is the subject's it was pressed on: another subject reads it closed.
  const [open, setOpen] = useState<{ act: Act; on: string | null } | null>(null);
  const send = (act: Act, body: Body) => {
    const post = commands[act.kind as BrowserKind] as (sent: never) => Promise<{
      command_id: string;
      draft_id?: string;
    }>;
    void launch.send(act.kind, () => post(body as never), ({ draft_id: draftId }) => {
      if (draftId) navigate({ draftId });
      setOpen(null);
      if (act.removes) onRemoved?.();
    });
  };
  const asking = open?.on === subject ? open.act : null;
  const busy = launch.sending !== null || launch.waiting;
  return {
    busy,
    failure: asking ? null : launch.failure,
    clear: launch.clear,
    press: (act: Act) => (act.title === null ? send(act, act.sends) : setOpen({ act, on: subject })),
    dialog: asking && (
      <ActDialog
        act={asking}
        subject={subject}
        busy={busy}
        failure={launch.failure}
        onClose={() => {
          launch.clear();
          setOpen(null);
        }}
        onSend={(body) => send(asking, body)}
      />
    ),
  };
}

/** A subject's served acts as one menu. */
export function ActMenu({ acts, title, ...host }: Host & { acts: readonly Act[]; title: string }) {
  const { busy, failure, clear, press, dialog } = useActs(host);
  if (acts.length === 0) return null;
  return (
    <>
      <Menu
        renderTrigger={({ open: shown, toggle }) => (
          <button
            type="button"
            className="quiet-btn act-menu-trigger"
            onClick={() => {
              clear();
              toggle();
            }}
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
        {acts.map((act) => <ActItem key={act.label} act={act} press={press} />)}
      </Menu>
      <FailureLine failure={failure} className="act-failure" />
      {dialog}
    </>
  );
}

/** One of a subject's acts in a menu that holds more than them: why it cannot be pressed on its hover. */
export function ActItem({ act, press }: { act: Act; press: (act: Act) => void }) {
  const { refusal, running, label, doing } = act;
  const item = (
    <MenuItem disabled={refusal !== null || running} onClick={() => press(act)}>
      <span className={act.removes ? "act-removes" : undefined}>{running ? doing : label}</span>
    </MenuItem>
  );
  return refusal === null ? item : <HoverCard content={refusal}>{item}</HoverCard>;
}

type Look = (press: { onClick: () => void; disabled: boolean; title: string | undefined }, text: string) => ReactNode;

const stopLook: Look = ({ title, ...press }, text) => {
  const button = <Button {...press}>{text}</Button>;
  return title ? <HoverCard content={title}>{button}</HoverCard> : button;
};

/** One served act as a button; without one it still says why the last press failed. `of` ends its label, `look` draws
 * it; a refusal reads on its hover. */
export function ActButton({ act, of = "", look, ...host }: Host & { act: Act | undefined; of?: string; look?: Look }) {
  const { busy, failure, press, dialog } = useActs(host);
  const failed = (
    <>
      <FailureLine failure={failure} />
      {dialog}
    </>
  );
  if (!act) return failed;
  const { refusal } = act;
  const doing = busy || act.running;
  const button = (look ?? ((props, text) => <Button {...props}>{text}</Button>))(
    { onClick: () => press(act), disabled: doing || refusal !== null, title: (act.title === null && act.says) || undefined },
    doing && act.doing ? act.doing : `${act.label} ${of}`.trim(),
  );
  return (
    <>
      {refusal === null ? button : <Term content={refusal}>{button}</Term>}
      {act.stops && <ActButton act={act.stops} subject={host.subject} look={stopLook} />}
      {failed}
    </>
  );
}

function ActDialog({ act, subject, busy, failure, onClose, onSend }: {
  act: Act;
  subject: string | null;
  busy: boolean;
  failure: CommandFailure | null;
  onClose: () => void;
  onSend: (body: Body) => void;
}) {
  const form = useId();
  const [answers, setAnswers] = useState<Answers>({});
  const off = act.asks.find((ask) => noCount(ask, answers));
  const asked = act.asks.map((ask) => ({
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
          <Button variant={act.removes ? "danger" : "primary"} type="submit" form={form} disabled={busy || off !== undefined}>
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
          onSend(bodyOf(act, answers));
        }}
      >
        {asked.map(({ field, label, value, set, required, placeholder, options }) => {
          if (typeof value === "boolean") return null;
          const box = { type: "text", maxLength: 200, required, placeholder, value };
          const choices = Object.entries(options).map(([of, said]) => ({ value: of, label: said }));
          return (
            <label key={field} className="stack-4">
              <span>{label}</span>
              {choices.length > 0 ? <Select value={value} options={choices} onChange={set} /> : <input {...box} onChange={(e) => set(e.target.value)} />}
            </label>
          );
        })}
      </form>
      {off ? <p>{`“${String(answers[off.field])}” ${off.note}`}</p> : act.costs && <p>{act.costs}</p>}
      <p className="act-note">{subject}</p>
      <FailureLine failure={failure} />
    </Dialog>
  );
}
