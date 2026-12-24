// Every kind of box a conversation can hold.

import type { BoxKind } from "@/lib/thread";
import type { BoxDef } from "../box";
import { answer } from "./answer";
import { candidate } from "./candidate";
import { check, money, speed, steer } from "./control";
import { about, files, take } from "./keep";
import { node, nodes } from "./nodes";
import { cell, row, rows } from "./rows";
import { run } from "./run";
import { setup } from "./setup";
import { compare, family, history, inner } from "./study";
import { activity, app, keys, preferences, profile, storage, usage } from "./you";

export const KINDS: Record<BoxKind, BoxDef> = {
  setup, run, answer, candidate, family, nodes, node, rows, row, cell, steer, check, money, speed, compare, history, take, files, about, inner,
  profile, usage, keys, activity, preferences, storage, app,
};
