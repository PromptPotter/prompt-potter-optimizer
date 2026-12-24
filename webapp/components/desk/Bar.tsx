import { useState, type FormEvent } from "react";
import { PotterMark } from "@/components/brand/PotterMark";
import { Bulletins } from "@/components/shell/Bulletins";
import { RunControlButton } from "@/components/shell/remote/RunControlButton";
import { Button, Icon, Menu, MenuItem, MenuSep } from "@/components/ui";
import { BRAND } from "@/lib/brand";
import { cx } from "@/lib/cx";
import { figureOf, hasTag, tagValue } from "@/lib/derivations";
import { LAYOUTS, WINDOW_KINDS, readDesk, spellDesk, windowsOf, winId } from "@/lib/desk";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { useAuth } from "@/lib/state/auth";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewedCycle } from "@/lib/state/lineage";
import { setDevice, useDevice } from "@/lib/state/view-state";
import { navigate, openWindow, setDesk, toFront, useCheckin, useDesk, useFront, useViewed, useViewedListing } from "@/lib/state/workspace";
import { applyTheme, readStoredTheme } from "@/lib/theme";
import { WINDOWS, useWindowTitle } from "./windows";

const flipTheme = () => applyTheme(readStoredTheme() === "light" ? "dark" : "light");

// The app's one bar: which run, how it stands with the one press that changes that, what it cost, what to open.
export function Bar({ phone }: { phone: boolean }) {
  const { status, openAuthPrompt } = useAuth();
  const viewed = useViewed();
  const checkin = useCheckin();
  const listing = useViewedListing();
  const cycle = useViewedCycle();
  const { dash } = useViewedDashboard();
  const { running } = useRegistry();
  const state = figureOf(cycle, "state");
  const name = checkin ? "New run" : (listing?.label ?? tagValue(listing, "dataset") ?? BRAND.shortName);
  const inner = viewed !== null && viewed.root !== null && viewed.root !== viewed.address;
  return (
    <header className="bar">
      <button type="button" className="bar-name" onClick={() => openWindow("runs")} aria-label={`${name}. See every run${running.length > 0 ? `, ${running.length} at work` : ""}`}>
        <PotterMark size={12} />
        <span className="bar-title">{name}</span>
        {running.length > 0 && <span className="bar-count" aria-hidden="true">{running.length}</span>}
      </button>
      {inner && <Button variant="ghost" className="bar-act" onClick={() => navigate({ cycle: viewed.root! })}>Back to the outer run</Button>}
      {viewed && state && !phone && <span className={cx("bar-state", `tone-${state.tone}`)} aria-live="polite">{state.value}</span>}
      {viewed && status === "authed" && <RunControlButton />}
      <span className="bar-room" />
      {viewed && dash && (
        <Button variant="ghost" className="bar-act" onClick={() => openWindow("money")} aria-label={`${dash.spend_metered.billed_usd_text} spent. See the bill`}>
          {dash.spend_metered.billed_usd_text}
        </Button>
      )}
      {!phone && <OpenMenu phone={false} />}
      {status === "authed" && !phone && <Button className="bar-act" onClick={() => navigate({ draftId: null })}>New run</Button>}
      {status === "authed" && <Bulletins />}
      {!phone && <Button variant="ghost" className="bar-act bar-icon" aria-label="Light or dark" onClick={flipTheme}>
        <Icon size={17} viewBox="0 0 16 16" strokeWidth={1.4}><circle cx="8" cy="8" r="5.5" /><path d="M8 2.5a5.5 5.5 0 0 1 0 11z" fill="currentColor" /></Icon>
      </Button>}
      {status === "authed" ? !phone && (
        <Button variant="ghost" className="bar-act bar-icon" aria-label="Account" onClick={() => openWindow("account")}>
          <Icon size={17} viewBox="0 0 16 16" strokeWidth={1.4}><circle cx="8" cy="5.5" r="2.5" /><path d="M2.5 14c.8-2.5 3-4 5.5-4s4.7 1.5 5.5 4" /></Icon>
        </Button>
      ) : (
        status === "unauthed" && <Button variant="primary" className="bar-act" onClick={() => openAuthPrompt()}>Sign in</Button>
      )}
    </header>
  );
}

// What can be opened, each by the question it answers, then the arrangements: three that come along and the
// reader's own. What stands open is a link: the address holds the desk.
function OpenMenu({ phone }: { phone: boolean }) {
  const desk = useDesk();
  const { status } = useAuth();
  const own = useDevice("layouts");
  const viewed = useViewed();
  const selfOpt = hasTag(useViewedListing(), "self_optimization");
  const [naming, setNaming] = useState(false);
  const open = new Set(windowsOf(desk).map(winId));
  const show = (spelled: string) => {
    const next = readDesk(spelled);
    if (next) setDesk(next, winId(windowsOf(next)[0]!));
  };
  return (
    <Menu
      renderTrigger={({ open: up, toggle }) => (
        <Button className="bar-act" aria-haspopup="menu" aria-expanded={up} onClick={toggle}>Open</Button>
      )}
    >
      {({ close }) => (
        <div className="open-menu">
          {WINDOW_KINDS.filter((k) => k !== "answer" && k !== "node" && k !== "steer" && (viewed || !WINDOWS[k].pins) && (status === "authed" || k !== "account")).map((k) => (
            <MenuItem key={k} onClick={() => { close(); openWindow(k); }}>
              <span className={cx("open-name", open.has(k) && "is-open")}>{WINDOWS[k].title}</span>
              <span className="open-says">{k === "race" && selfOpt ? "Who wins, and the runs inside each" : WINDOWS[k].says}</span>
            </MenuItem>
          ))}
          <MenuSep />
          {[...LAYOUTS, ...own.map((l) => ({ ...l, says: "yours" }))].map((l) => (
            <MenuItem key={`${l.name}-${l.says}`} onClick={() => { close(); show(l.desk); }}>
              <span className="open-name">{l.name}</span>
              <span className="open-says">{l.says}</span>
            </MenuItem>
          ))}
          <MenuSep />
          {naming ? (
            <form
              className="open-keep"
              onSubmit={(e: FormEvent<HTMLFormElement>) => {
                e.preventDefault();
                const name = String(new FormData(e.currentTarget).get("name")).trim();
                if (name === "") return;
                setDevice({ layouts: [...own.filter((l) => l.name !== name), { name, desk: spellDesk(desk) }] });
                setNaming(false);
                close();
              }}
            >
              {/* eslint-disable-next-line jsx-a11y/no-autofocus -- the press asked for this one field */}
              <input name="name" aria-label="Name for this arrangement" placeholder="Name it" maxLength={40} autoFocus />
              <Button type="submit">Keep</Button>
            </form>
          ) : (
            <MenuItem onClick={() => setNaming(true)}><span className="open-name">Keep this arrangement</span><span className="open-says">Its link is the address above</span></MenuItem>
          )}
          {phone && <MenuItem onClick={() => { flipTheme(); close(); }}><span className="open-name">Light or dark</span></MenuItem>}
          {phone && status === "authed" && <MenuItem onClick={() => { close(); navigate({ draftId: null }); }}><span className="open-name">New run</span></MenuItem>}
          {own.length > 0 && <MenuItem onClick={() => { setDevice({ layouts: [] }); close(); }}><span className="open-name">Forget my arrangements</span></MenuItem>}
        </div>
      )}
    </Menu>
  );
}

// The phone's row at the thumb: every open window, the one in front inked, then what else there is.
export function Strip() {
  const titleOf = useWindowTitle();
  const wins = windowsOf(useDesk());
  const front = useFront().id;
  return (
    <nav className="thumb" aria-label="Open windows">
      <div className="thumb-row">
        {wins.map((w) => (
          <button key={winId(w)} type="button" className="thumb-win" aria-current={winId(w) === front || undefined} onClick={() => toFront(winId(w))}>
            {titleOf(w.kind)}
          </button>
        ))}
      </div>
      <OpenMenu phone />
    </nav>
  );
}
