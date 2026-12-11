import { ReadState, Term } from "@/components/ui";
import { couponRead } from "@/lib/api";
import type { CouponStatus } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { cssPct, fmtUnit } from "@/lib/format";
import { useRead } from "@/lib/hooks/useRead";

// An anon reads no spend: its read stays idle, and idle draws nothing (I4).
export function AccountSpend() {
  return (
    <ReadState read={useRead(couponRead())} subject="your spend" className="account-spend-muted">
      {(data) => <Spend data={data} />}
    </ReadState>
  );
}

function Spend({ data }: { data: CouponStatus }) {
  const host = data.host_key_spend;
  const own = data.own_key_spend;
  const fill = data.used_share;
  const said = data.headline;

  const explain = (
    <div className="account-spend-explain">
      <p>
        <strong>{host.bill}</strong> (
        {fmtUnit("tokens", host.billed_tokens)}) billed on the host&rsquo;s keys and{" "}
        <strong>{own.bill}</strong> (
        {fmtUnit("tokens", own.billed_tokens)}) on your own, across every campaign this account
        has run, deleted ones included.
      </p>
      {said.detail ? <p>{said.detail}</p> : null}
      {said.sub ? <p>{said.sub}</p> : null}
      {host.caveats.map((line) => (
        <p key={line}>{line}</p>
      ))}
    </div>
  );

  return (
    <div className={cx("account-spend", said.tone === "warn" && "account-spend-exhausted")}>
      <span className="account-spend-label">{said.label}</span>
      <Term className="account-spend-reading" content={explain}>
        <span className="account-spend-value">{said.value}</span>
      </Term>
      {fill !== null ? (
        <span className="account-spend-bar" aria-hidden="true">
          <span style={{ inlineSize: cssPct(fill) }} />
        </span>
      ) : null}
    </div>
  );
}
