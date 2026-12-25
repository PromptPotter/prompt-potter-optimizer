import { AccountSection } from "./AccountSection";
import { FailureLine, ReadState, Switch } from "@/components/ui";
import { ACCOUNT, patchUserSettings, userSettingsRead } from "@/lib/api";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useRead } from "@/lib/hooks/useRead";
import { applyTheme, readStoredTheme, useThemeVersion } from "@/lib/theme";
import { setDevice, useDevice } from "@/lib/state/view-state";

export function AccountPreferencesTab() {
  const read = useRead(userSettingsRead());
  const cmd = useCommand<"user-settings">("preferences", ACCOUNT);
  const files = useFiles("account");
  const sets = files("set-user-settings");

  const toggle = (next: boolean) =>
    void cmd.run("user-settings", () =>
      patchUserSettings({ demo_mode_enabled: next }),
    );

  const busy = cmd.pending !== null;

  return (
    <>
      <AccountSection
        title="Try & learn"
        lede="While you have nothing running, follow the host's exhibit: a run to read, never to act on. Turn it off once you are set up."
        aside={
          <ReadState read={read} subject="this setting">
            {(settings) => (
              <Switch
                label="Follow the host's exhibit"
                checked={settings.demo_mode_enabled}
                locked={busy || !sets}
                lockedNote={sets ? "saving" : files.refusal("set-user-settings")?.label}
                onChange={() => toggle(!settings.demo_mode_enabled)}
              />
            )}
          </ReadState>
        }
      >
        <FailureLine failure={cmd.failure} />
      </AccountSection>
      <CampaignTreeSection />
      <StageViewSection />
      <ThemeSection />
    </>
  );
}

// `/stage/`, with its slash: the page is `app/stage/index.html`, and `StaticFiles` redirects the bare path.
function StageViewSection() {
  return (
    <AccountSection
      title="Stage view"
      lede="For showing a run across a room, on a phone or a TV: a full screen that follows the run your account follows, and leads with the lift over the origin where the run measured it, then what that lift cost per search dollar, per candidate tested and in worked time per unit of lift, then the live round."
      aside={
        <a
          className="note-empty-link"
          href="/stage/"
          target="_blank"
          rel="noopener"
        >
          Open the stage view
        </a>
      }
    />
  );
}

function CampaignTreeSection() {
  const show = useDevice("treeShowCandidates");
  return (
    <AccountSection
      title="Campaign tree"
      lede="Off by default, so a campaign is the last row of its branch — no ▶, and its candidates are read on the dashboard, where the chart plots them against each other. A self-optimization run still opens into its candidates, since each contains inner runs, and stops at those runs. Turn this on to open every campaign, inner runs included, into C0, C1.1, C1.2 … in the sidebar. Kept on this device only."
      aside={
        <Switch
          label="Open campaigns into their candidates"
          checked={show}
          onChange={() => setDevice({ treeShowCandidates: !show })}
        />
      }
    />
  );
}

// Here as well as the navbar because phones hide the navbar toggle.
function ThemeSection() {
  useThemeVersion();
  const dark = readStoredTheme() === "dark";
  return (
    <AccountSection
      title="Operator mode"
      lede="Light is the default. Dark is the dense operator view for long optimization sessions. Kept on this device only."
      aside={
        <Switch
          label="Dark operator mode"
          checked={dark}
          onChange={() => applyTheme(dark ? "light" : "dark")}
        />
      }
    />
  );
}
