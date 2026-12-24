// Update profile, remove account and connect account are INTENTIONAL placeholders: never hide them.

import type { ComponentType } from "react";
import { AccountAboutTab } from "./AccountAboutTab";
import { AccountProfileTab } from "./AccountProfileTab";
import { AccountUsageTab } from "./AccountUsageTab";
import { AccountKeysTab } from "./AccountKeysTab";
import { AccountActivityTab } from "./AccountActivityTab";
import { AccountPreferencesTab } from "./AccountPreferencesTab";
import { AccountStorageTab } from "./AccountStorageTab";
import { Pane, ToolbarFold, ToolbarSpacer, Unasked } from "@/components/ui";
import { cx } from "@/lib/cx";
import { meRead } from "@/lib/api";
import { ACCOUNT_TAB_INFO, type AccountTab } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { openWindow } from "@/lib/state/workspace";

// Each served tab's body; its label and group are `ACCOUNT_TAB_INFO`'s, which refusals name too.
const BODIES: Record<AccountTab, ComponentType> = {
  profile: AccountProfileTab,
  usage: AccountUsageTab,
  keys: AccountKeysTab,
  activity: AccountActivityTab,
  preferences: AccountPreferencesTab,
  storage: AccountStorageTab,
  about: AccountAboutTab,
};

const TABS = wordRows(ACCOUNT_TAB_INFO).map(([key, info]) => ({
  key,
  ...info,
  Body: BODIES[key],
}));

const GROUPS = [...new Set(TABS.map((t) => t.group))];

// A null tab is the first; a key naming none leaves the nav with nothing picked.
export function AccountView({ tab }: { tab: string | null }) {
  const me = readyData(useRead(meRead()));
  const shown = TABS.find((t) => t.key === (tab ?? TABS[0]!.key)) ?? null;
  const who = me ? (me.name ?? me.email ?? (me.provider ? me.user_id : "Local workspace")) : null;

  // The tabs are the toolbar row; a narrow column shows the open one and folds the rest behind ⋯.
  const toolbar = (
    <>
      <nav className="account-nav" aria-label="Account tabs">
        {shown && <span className="account-nav-item active account-nav-shown">{shown.label}</span>}
        <ToolbarFold
          label="Account tabs"
          actions={GROUPS.map((group) => (
            <div key={group} className="account-nav-group">
              <span className="account-nav-group-label">{group}</span>
              <ul className="account-nav-list">
                {TABS.filter((t) => t.group === group).map((t) => (
                  <li key={t.key}>
                    <button
                      type="button"
                      className={cx("account-nav-item", t === shown && "active")}
                      aria-current={t === shown ? "page" : undefined}
                      onClick={() => openWindow("account", t.key)}
                    >
                      {t.label}
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        />
      </nav>
      <ToolbarSpacer />
      <span className="account-who" title={who ?? undefined}>
        {who}
      </span>
    </>
  );
  return (
    <Pane toolbar={toolbar}>
      <div className="account-body">
        <Unasked>{shown && <shown.Body />}</Unasked>
      </div>
    </Pane>
  );
}
