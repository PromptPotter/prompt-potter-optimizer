# Prompt search on a frozen model vs weight training: the paragraph the preprint owes

The operator asked for this on 2026-12-15: two or three sentences placing frozen-model optimization against weight
training. The sentences claim parity and complementarity, not a leaderboard. Every number below was read in the
paper's HTML on 2026-12-15 unless it is marked otherwise.

## The claim, and what backs it

**Alone, prompt search and weight training are about even. Together, they beat either.**

- **mmGRPO**, Ziems et al., [2508.04660](https://arxiv.org/abs/2508.04660), ACM CAIS '26, in DSPy.
  - Setup: llama3.1-8b and qwen3-8b on Banking77, PAPILLON and HoVer 4-HOP; 3 seeds.
  - Table 1 averages:

    | Arm | Average |
    |---|---|
    | Vanilla CoT | 66.3 |
    | MIPROv2 (prompts only) | 70.0 |
    | mmGRPO (weights) | 71.2 |
    | BetterTogether (prompts, then mmGRPO) | 73.4 |

  - Their words: "neither consistently dominates the other".
  - Cost: MIPROv2 took 1.4 h on 1 H100; mmGRPO took 18.7 h on 2 H100.
  - The headline "11% / 5% / 3%" figures are relative gains, not points.
- **BetterTogether**, Soylu, Potts & Khattab, [2407.10930](https://arxiv.org/abs/2407.10930), v2, October 2024.
  - Setup: mistral-7b, llama-2-7b and llama-3-8b on HotPotQA, GSM8K and Iris.
  - Prompts alone usually beat weights alone. Example: HotPotQA on llama-3-8b, 46.9 vs 34.8.
  - Both together win in 7 of 9 pairs.
  - Its rows were read through a summarizing fetch; check them at the PDF before quoting.
  - No rollout or dollar matching.

**Frozen model against GRPO, at its rollout count.**

- **GEPA**, [2507.19457](https://arxiv.org/abs/2507.19457), v2, February 2026. Already in the paper as a peer, and in
  `docs/research/external-constraints.md` § Direction.
  - Table 1, Qwen3 8B, six tasks:

    | Arm | Aggregate | Rollouts |
    |---|---|---|
    | Baseline | 45.23 | — |
    | GRPO | 48.91 | 24,000 |
    | GEPA | 54.85 | 1,839–7,051 |

  - GRPO wins AIME-2025: 38.00 against 32.00.
  - The abstract's "6% on average … up to 35x fewer rollouts" counts rollouts to the best prompt. 24,000 / 678 is
    the IFBench case.

**The counterweight.**

- **NPO**, Chang & Chen (Purdue), [2608.27266](https://arxiv.org/abs/2608.27266), v2, November 2026. A workshop
  paper, no code; the operator reads it before writing.
  - Setup: Qwen3-8B student on 22 TextArena games, 408 rollouts per arm.
  - "no universal winner"; "GEPA does not consistently outperform GRPO"; GRPO keeps tasks "less amenable to
    prompt-only optimization" (§3.3).
  - Its numbers are in figures only.

## A draft of the sentences

> Prompt search on a frozen model and RL on its weights reach comparable gains at the 8B scale where both are
> affordable [mmGRPO; BetterTogether]. Prompt search reaches its gain at a fraction of the rollouts and GPU-hours
> [GEPA; mmGRPO], while RL keeps tasks a prompt cannot reach [GEPA on AIME; NPO]. Staged together, the two
> outperform either alone, so prompt optimization is the cheaper first step rather than a substitute.
