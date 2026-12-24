// What each box is asked by: its question, its press on the line, and what else its reader may type for it.

import type { BoxKind } from "@/lib/thread";

export const ASKS: Record<BoxKind, { ask: string; chip: string; also: string }> = {
  setup: { ask: "What did I give?", chip: "What I gave", also: "task data settings models start" },
  run: { ask: "How is it going?", chip: "How is it going", also: "rounds live chart progress candidates state" },
  answer: { ask: "What came out?", chip: "What came out", also: "result best leader winner prompt score bench" },
  candidate: { ask: "Why this one?", chip: "Why this one", also: "" },
  family: { ask: "What came from what?", chip: "What came from what", also: "lineage tree parents forks samples what if rule lens overlap" },
  nodes: { ask: "Which steps does it go through?", chip: "The steps", also: "pipeline nodes optimizer loop backend model prompt settings" },
  node: { ask: "What does this step do?", chip: "The step", also: "" },
  rows: { ask: "Which examples does it get right?", chip: "The examples", also: "samples answers heatmap hard rows wrong errors measurements" },
  row: { ask: "How did this example go?", chip: "The example", also: "" },
  cell: { ask: "What happened to this answer?", chip: "The answer", also: "" },
  steer: { ask: "Change it and go on from here", chip: "Change it", also: "" },
  check: { ask: "Does it hold on more examples?", chip: "Check it", also: "" },
  money: { ask: "What did it cost?", chip: "What it costs", also: "spend budget limit cap dollars tokens time stop" },
  speed: { ask: "Can it go faster?", chip: "Faster", also: "speed parallel lookahead at once provider calls skip" },
  compare: { ask: "How does it compare?", chip: "Compare", also: "evidence head to head optimizers pairs noise power edits held" },
  history: { ask: "What happened, step by step?", chip: "Step by step", also: "timeline steps earlier moment log" },
  take: { ask: "How do I take it with me?", chip: "Take it with you", also: "export notebook deploy copy report download share" },
  files: { ask: "Which files did it write?", chip: "The files", also: "raw json log" },
  about: { ask: "Name it, put it away, delete it", chip: "This conversation", also: "rename archive delete duplicate move group campaign size disk id" },
  inner: { ask: "How did this inner run go?", chip: "The inner run", also: "" },
  profile: { ask: "Who am I here?", chip: "Who I am", also: "profile sign out delete account email" },
  usage: { ask: "What is left to spend?", chip: "What is left", also: "usage limits allowance coupon quota waiting queue runs at once" },
  keys: { ask: "Whose keys pay?", chip: "Keys", also: "api keys provider tokens program" },
  activity: { ask: "Where did the money go?", chip: "Where the money went", also: "activity spend requests tokens models days" },
  preferences: { ask: "How should it look?", chip: "How it looks", also: "preferences theme dark light example run demo" },
  storage: { ask: "What takes up space?", chip: "What takes up space", also: "storage disk archive compact pack restore" },
  app: { ask: "What is this, and who makes it?", chip: "About", also: "version licence support terms privacy diagnostics news bulletins" },
};
