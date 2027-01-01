import type { ListedCampaign } from "@/lib/api/types";
import { useIngest } from "@/lib/state/ingest-flow";
import { navigate, useViewed } from "@/lib/state/workspace";
import { ActMenu } from "@/components/act/ActMenu";

export function CampaignMenu({ campaign: { address, acts } }: { campaign: ListedCampaign }) {
  const { discarded } = useIngest();
  // The top-level campaign: a drilled-in inner leaf still belongs to the campaign being deleted.
  const viewed = useViewed()?.rootCampaign ?? null;
  return (
    <ActMenu
      subject={address}
      acts={acts}
      title="Campaign actions"
      // Lets go of the view BEFORE its reads are asked again, rather than discovering it by 404.
      onRemoved={() => {
        discarded(address);
        if (viewed === address) navigate(null);
      }}
      onStarted={(cycle) => navigate({ cycle }, { resume: true })}
    />
  );
}
