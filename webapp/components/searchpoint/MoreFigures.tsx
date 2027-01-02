import { METERED_FIGURE_WORDS, PREFIX_STATE_TITLES, ROUND_ADVANCE_INFO, type ArmReading, type RunStanding, type ServedRound } from "@/lib/api/types";
import { Details, Term, type DetailsFact } from "@/components/ui";
import { fmtCompact, fmtDuration, PLACEHOLDER } from "@/lib/format";

// What few read of a candidate, folded: what measuring it sent, how the run stands on it where it is the best, and what
// the optimizer says of its round, in the words it filed.
export function MoreFigures({ reading, round, standing }: { reading: ArmReading; round: ServedRound | null; standing: RunStanding | null }) {
  const { tokens, prefix, samples } = reading;
  const facts: DetailsFact[] = [];
  const say = (key: string, label: DetailsFact["label"], value: DetailsFact["value"]) => facts.push({ key, label, value });
  // "measured with", never "cost": BACKEND spend alone, as judge and optimizer carry no candidate.
  if (tokens) {
    const replayed = samples.cached ? ` · ${samples.cached} replayed` : "";
    say("tokens", <Term content={PREFIX_STATE_TITLES.replayed}>measured with</Term>, `${tokens.input_text} in · ${tokens.output_text} out${replayed}`);
  }
  if (prefix) say("prefix", <Term content={PREFIX_STATE_TITLES[prefix.state]}>kept by the provider</Term>, prefix.badge);
  if (standing && standing.rounds_closed > 0) {
    say(
      "promoted",
      <Term content={`A round promotes a candidate on its bare estimate: it moves the search on and is not a result. ${ROUND_ADVANCE_INFO.advanced.sentence}`}>rounds of the run</Term>,
      `${standing.improved} promoted, ${standing.advanced} separated`,
    );
    say("rounds_without_advance", "rounds since one separated", fmtCompact(standing.rounds_without_advance));
    say("search_usd", METERED_FIGURE_WORDS.searched, standing.search_usd_text ?? PLACEHOLDER);
    say("worked_s", "worked", fmtDuration(standing.worked_s));
  }
  for (const fact of round?.optimizer_facts ?? []) {
    say(fact.key, fact.label, fact.kind === "stat" ? fact.text : <Term content={<p className="subject-fact-note">{fact.text}</p>}>read it</Term>);
  }
  return facts.length === 0 ? null : <Details summary="More figures" facts={facts} folded />;
}
