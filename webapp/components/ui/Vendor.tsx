import { VENDOR_MARKS } from "./vendor-marks.generated";

/** Whose model it is: the maker's mark, or its initial. */
export function Vendor({ vendor }: { vendor: string }) {
  const mark = VENDOR_MARKS[vendor];
  const label = mark?.label ?? vendor;
  return (
    <span className="vendor" role="img" aria-label={label}>
      {mark?.paths ? (
        <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          {mark.paths.map((d) => (
            <path key={d} d={d} />
          ))}
        </svg>
      ) : (
        label.charAt(0).toUpperCase()
      )}
    </span>
  );
}
