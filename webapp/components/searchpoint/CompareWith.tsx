import { Button, Menu, MenuCheck, MenuGroup } from "@/components/ui";
import { samePin } from "@/lib/address";
import { useComparables } from "@/lib/hooks/useComparables";
import { pin, usePins, useViewed } from "@/lib/state/workspace";

// What is read beside the start and the best wherever candidates are compared: a pin, put there and let go in this one list.
export function CompareWith() {
  const comparables = useComparables(useViewed()?.address ?? null);
  const pins = usePins();
  return (
    <Menu
      renderTrigger={({ open, toggle }) => (
        <Button variant="ghost" aria-haspopup="menu" aria-expanded={open} onClick={toggle}>
          + Compare with…
        </Button>
      )}
    >
      {comparables.map(({ group, of }) => (
        <MenuGroup key={group} label={group}>
          {of.map(({ address, label }) => {
            const held = { address, samples: null };
            return (
              <MenuCheck key={address} on={pins.some((p) => samePin(p, held))} onClick={() => pin(held)}>
                {label}
              </MenuCheck>
            );
          })}
        </MenuGroup>
      ))}
    </Menu>
  );
}
