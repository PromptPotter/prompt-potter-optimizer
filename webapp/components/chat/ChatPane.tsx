import { NEW_CHECKIN } from "@/lib/hooks/useIngestFlow";
import { useCheckinSubject } from "@/lib/state/ingest-flow";
import { IngestComposer, useIngestItems } from "@/components/ingest/IngestConversation";
import { checkinThreadKey, useThreads } from "@/lib/state/chat-thread";
import { Thread } from "@/components/chat/Thread";

// The set-up of a run, as one conversation: bring the examples, say what they are for, see what it may cost.
export function ChatPane() {
  const subject = useCheckinSubject();
  const stored = useThreads().of(checkinThreadKey(subject === null || subject === NEW_CHECKIN ? null : subject));
  const { head, tail } = useIngestItems(stored.length === 0);
  return (
    <div className="setup">
      <Thread items={[...head, ...stored, ...tail]} />
      <IngestComposer />
    </div>
  );
}
