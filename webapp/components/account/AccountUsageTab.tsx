import { AccountSection } from "./AccountSection";
import {
  Button,
  DataTable,
  FailureLine,
  ReadState,
  type Column,
} from "@/components/ui";
import { cx } from "@/lib/cx";
import {
  ACCOUNT_TAB_INFO,
  SLOT_BOUND_WORDS,
  type CouponStatus,
  type MachineQueueEntry,
  type MachineJob,
  type MachineStatusResponse,
  type QuotaStatus,
} from "@/lib/api/types";
import { cssPct, filled, fmtAgo } from "@/lib/format";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { useMachineStatus } from "@/lib/hooks/useMachineStatus";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { openView } from "@/lib/state/workspace";
import { ACCOUNT, couponRead, quotaRead, commands } from "@/lib/api";

export function AccountUsageTab() {
  const read = useRead(quotaRead());
  const coupon = useRead(couponRead());
  const machine = readyData(useMachineStatus());
  return (
    <>
      <ReadState read={coupon} subject="your allowance">
        {(c) => <AllowanceSection coupon={c} />}
      </ReadState>
      <ReadState read={read} subject="your usage">
        {(quota) => (
          <>
            <RunsSection quota={quota} machine={machine} />
            <AccountSection
              title="Campaigns today"
              lede="An abuse limit, not an allowance. It resets at UTC midnight."
            >
              <p className="account-figure">
                {quota.campaigns_today}
                <span className="account-figure-of"> of {quota.max_campaigns_per_day}</span>
              </p>
            </AccountSection>
          </>
        )}
      </ReadState>
    </>
  );
}

function Meter({ share, warn = false }: { share: number; warn?: boolean }) {
  return (
    <div className={cx("account-meter", warn && "warn")} aria-hidden="true">
      <div className="account-meter-fill" style={{ width: cssPct(share) }} />
    </div>
  );
}

function AllowanceSection({ coupon }: { coupon: CouponStatus }) {
  const own = coupon.own_key_spend;
  const said = coupon.headline;
  const held = coupon.routes.filter((r) => r.key !== null).length;
  return (
    <AccountSection
      title="Host allowance"
      lede={said.detail}
      aside={<Button onClick={() => openView("account", "keys")}>{ACCOUNT_TAB_INFO.keys.label}</Button>}
    >
      <div className="account-wallet">
        <div className="account-wallet-cell">
          <span className="account-kicker">On the host&rsquo;s keys</span>
          <span className="account-figure">{said.value}</span>
          {coupon.used_share !== null ? (
            <Meter share={coupon.used_share} warn={said.tone === "warn"} />
          ) : null}
          {coupon.host_key_spend.caveats.map((line) => (
            <span key={line} className="account-warn">
              {line}
            </span>
          ))}
        </div>
        <div className="account-wallet-cell">
          <span className="account-kicker">On your own keys</span>
          <span className="account-figure">{own.bill}</span>
          <span className="account-note">
            {held === 0
              ? "No key held."
              : `${held} key${held === 1 ? "" : "s"} held. Billed to you, never drawn from the allowance.`}
          </span>
        </div>
      </div>
    </AccountSection>
  );
}

function Slots({
  total,
  running,
  queued,
  open,
  label,
}: {
  total: number;
  running: number;
  queued: number;
  open: number;
  label: string;
}) {
  return (
    <span className="account-slots" role="img" aria-label={label}>
      {Array.from({ length: total }, (_, i) => (
        <span
          key={i}
          className={cx(
            "account-slot",
            i < running && "running",
            i >= running && i < running + queued && "queued",
            i >= open && "held",
          )}
        />
      ))}
    </span>
  );
}

function RunsSection({
  quota,
  machine,
}: {
  quota: QuotaStatus;
  machine: MachineStatusResponse | null;
}) {
  const limit = quota.max_concurrent_cycles;
  const running = quota.concurrent_running;
  const queued = quota.concurrent_queued;
  const slots = Math.max(limit, running + queued);
  return (
    <AccountSection
      title="Runs at once"
      lede="How many campaigns this account runs at the same time. A launch past the limit waits in line and starts by itself when one of its runs ends."
    >
      <div className="account-runs">
        <div className="account-runs-row">
          <span className="account-kicker">This account</span>
          <Slots
            total={slots}
            running={running}
            queued={queued}
            open={slots}
            label={`${running} running, ${queued} queued, limit ${limit}`}
          />
          <span className="account-runs-text">
            <strong>{running}</strong> running · <strong>{queued}</strong> queued · limit{" "}
            <strong>{limit}</strong>
          </span>
        </div>
        <div className="account-runs-row">
          <span className="account-kicker">This machine</span>
          {machine === null ? (
            <span className="account-runs-text account-note">Reading machine occupancy…</span>
          ) : (
            <>
              <Slots
                total={machine.ceiling}
                running={machine.occupied}
                queued={0}
                open={machine.capacity}
                label={`${machine.occupied} of ${machine.ceiling} slots running`}
              />
              <span className="account-runs-text">
                <strong>{machine.occupied}</strong> running ·{" "}
                <strong>{machine.queued}</strong>{" "}
                waiting · <strong>{machine.ceiling}</strong> slots
                {machine.bound !== null ? (
                  <span className="account-warn"> — {filled(SLOT_BOUND_WORDS[machine.bound], machine)}</span>
                ) : null}
              </span>
            </>
          )}
        </div>
        {machine !== null && machine.running.length > 0 ? (
          <DataTable
            columns={SLOT_COLUMNS}
            rows={machine.running}
            getRowId={slotId}
            ariaLabel="Each job in flight on this machine, and whose slot it runs on"
          />
        ) : null}
        {machine !== null && machine.queue.length > 0 ? <QueueTable queue={machine.queue} /> : null}
        <div className="account-legend" aria-hidden="true">
          <span>
            <span className="account-slot running" /> running
          </span>
          <span>
            <span className="account-slot queued" /> queued
          </span>
          <span>
            <span className="account-slot" /> free
          </span>
          <span>
            <span className="account-slot held" /> held back
          </span>
        </div>
      </div>
      <LimitControl quota={quota} />
    </AccountSection>
  );
}

const SLOT_COLUMNS: readonly Column<MachineJob>[] = [
  { id: "what", label: "Running", width: "minmax(0,1fr)", cell: (s) => s.what },
  { id: "slot", label: "Slot", width: "6rem", cell: (s) => s.slot ?? "none" },
  { id: "user", label: "Account", width: "minmax(0,12rem)", cell: (s) => s.user },
  {
    id: "since",
    label: "Since",
    width: "8rem",
    align: "end",
    cell: (s) => (s.stage === "running" ? fmtAgo(s.started_at) : s.stage),
  },
];

function slotId(s: MachineJob): string {
  return s.job_id;
}

// The waiting launches the caller may see; its own each withdrawn by its job id: nothing ran, nothing was spent.
function QueueTable({ queue }: { queue: MachineQueueEntry[] }) {
  const cmd = useCommand<string>("account-queue", ACCOUNT);
  const cancels = useFiles("account")("cancel-queued");
  const columns: Column<MachineQueueEntry>[] = [
    { id: "position", label: "Place", width: "4rem", cell: (q) => q.position },
    { id: "what", label: "Waiting", width: "minmax(0,1fr)", cell: (q) => q.what },
    { id: "since", label: "Since", width: "8rem", align: "end", cell: (q) => fmtAgo(q.created_at) },
  ];
  if (cancels) {
    columns.push({
      id: "cancel",
      label: "",
      width: "6rem",
      align: "end",
      cell: (q) =>
        q.mine ? (
          <Button
            disabled={cmd.pending !== null}
            onClick={() =>
              void cmd.run(q.job_id, () => commands["cancel-queued"]({ job_id: q.job_id }))
            }
          >
            {cmd.pending === q.job_id ? "Cancelling…" : "Cancel"}
          </Button>
        ) : null,
    });
  }
  return (
    <>
      <DataTable
        columns={columns}
        rows={queue}
        getRowId={(q) => q.job_id}
        ariaLabel="Launches waiting for a slot"
      />
      <FailureLine failure={cmd.failure} />
    </>
  );
}

function LimitControl({ quota }: { quota: QuotaStatus }) {
  return (
    <div className="account-limit readonly">
      <p className="account-note">
        <strong>Set by whoever runs this server.</strong> It caps how many of this account&apos;s
        runs share the machine; the host account&apos;s is the machine&rsquo;s own slots
        (<code>MACHINE_RUN_CAPACITY</code>).
      </p>
      {quota.bound !== null ? (
        <p className="account-warn">{filled(SLOT_BOUND_WORDS[quota.bound], quota)}</p>
      ) : null}
    </div>
  );
}
