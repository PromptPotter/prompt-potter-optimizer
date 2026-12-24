// A read in flight is a state the page reports: `useRead` marks the document `aria-busy` while its read flies,
// whatever is drawn meanwhile.
let flying = 0;

export function markBusy(): () => void {
  const bump = (by: number) => {
    flying += by;
    if (flying > 0) document.documentElement.setAttribute("aria-busy", "true");
    else document.documentElement.removeAttribute("aria-busy");
  };
  bump(1);
  return () => bump(-1);
}
