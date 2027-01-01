import { AccountSection } from "./AccountSection";
import { FailureLine, ReadState, Switch } from "@/components/ui";
import { ACCOUNT, commands, read } from "@/lib/api";
import { useCommand } from "@/lib/hooks/useCommand";
import { useAccountFiles } from "@/lib/hooks/useAccountFiles";
import { useRead } from "@/lib/hooks/useRead";
import { setDevice, useDevice } from "@/lib/state/view-state";
import { flipTheme, useTheme } from "@/lib/theme";

export function AccountPreferencesTab() {
  const served = useRead(read("user-settings"));
  const cmd = useCommand<"user-settings">("preferences", ACCOUNT);
  const sets = useAccountFiles()("set-user-settings");

  const toggle = (next: boolean) =>
    void cmd.run("user-settings", () => commands["set-user-settings"]({ demo_mode_enabled: next }));

  const busy = cmd.pending !== null;

  return (
    <>
      <AccountSection
        title="Try & learn"
        lede="While you have nothing running, follow the host's exhibit: a run to read, never to act on. Turn it off once you are set up."
        aside={
          <ReadState read={served} subject="this setting">
            {(settings) =>
              sets ? (
                <Switch
                  label="Follow the host's exhibit"
                  checked={settings.demo_mode_enabled}
                  locked={busy}
                  lockedNote="saving"
                  onChange={() => toggle(!settings.demo_mode_enabled)}
                />
              ) : (
                <span>{settings.demo_mode_enabled ? "on" : "off"}</span>
              )
            }
          </ReadState>
        }
      >
        <FailureLine failure={cmd.failure} />
      </AccountSection>
      <StageViewSection />
      <InnermostRunsSection />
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

function InnermostRunsSection() {
  const expands = useDevice("innermostExpands");
  return (
    <AccountSection
      title="Expandable innermost runs"
      lede="Off, the innermost runs are plain rows in the sidebar: press one and the main view shows its candidates. On, they also expand in the sidebar, into those same candidates. In a self-optimization campaign the innermost runs are the ones inside it, so the campaign itself always expands. Kept on this device only."
      aside={
        <Switch
          label="Expandable innermost runs"
          checked={expands}
          onChange={() => setDevice({ innermostExpands: !expands })}
        />
      }
    />
  );
}

// Here as well as the navbar because phones hide the navbar toggle.
function ThemeSection() {
  const theme = useTheme();
  return (
    <AccountSection
      title="Operator mode"
      lede="Light is the default. Dark is the dense operator view for long optimization sessions. Kept on this device only."
      aside={
        <Switch
          label="Dark operator mode"
          checked={theme === "dark"}
          onChange={flipTheme}
        />
      }
    />
  );
}
