subject | v0.9.2 (path:line) | here (path:line) | commit | line
FALSE LINE, delete CHANGELOG.md:96 (run-wide temperature above 2) | promptpotter/domain/campaign.py:69 le=2.0 | promptpotter/domain/campaign.py:82 le=2.0 | de7af480e | none: nothing changed since v0.9.2
own cost formula: what a miss keeps | promptpotter/application/scoring/formula/compiler.py:284,331-342 (MISS_COST_SHARE = 0.2) | absent; promptpotter/assets/datasets/justlogic/family.yaml:88-90 writes it out; CHANGELOG.md:20 omits it | c06dc15fa | v0.9.2 left a miss 0.2 of what the same cell would have scored solved; nothing adds that now, so to keep your numbers write it: `clamp((0.2 + 0.8 * fitness) * (0.92 + 0.08 * 500 / max(500, tokens)))`.
start: prompt too long | absent | promptpotter/application/scoring/sample_measurement.py:291 | 2cf6f36e6 | A start whose prompt alone is longer than its backend takes is refused before anything is bought, with both sizes.
start: task not stated | absent | promptpotter/application/initialization/mint.py:271 | 8504f3076 | A start is refused where the optimizer tells its model the task and neither the dataset nor you state one.
campaign list faults | promptpotter/application/hierarchy_listing.py:424 | promptpotter/application/hierarchy_listing.py:681-686 | 873f1d4e5 0deaebc9c ba31f117f 921a813ea | One campaign that cannot be read no longer fails the campaign list: its row names the fault. Deleting a campaign while keeping its results could cause this.
comparison answer | webapp/components/searchpoint/HeadToHeadVerdict.tsx (refused arms, no act) | same file; promptpotter/application/evidence/ | 095367229 85ef5984e a64b6eddb 1a002b787 e96cffc4e | A comparison's answer names each root that was refused, withdrawn, is starting or is paused, with the reason and its own start or resume button, and gives its verdict beside roots that never started.
Duplicate and sidebar groups | webapp/components/shell/sidebar/CampaignMenu.tsx:109-120 | webapp/components/shell/sidebar/CampaignMenu.tsx:89,134,198 | f5aa73625 | The campaign menu has Duplicate (same setup and origin on the next draw, priced before Start), and the sidebar groups the roots of a named campaign.
GEPA with authored arms | no check | promptpotter/application/pipeline_resolve.py:560 | 8fba6a827 | minor: an optimizer whose gate reads `parent` is refused at start under `arm_gate: author` (effect in v0.9.2 not verified).
queue expiry | promptpotter/application/jobs/registry.py:321 | promptpotter/application/jobs/registry.py:549 | f7fe1e625 | A launch that waited in the queue too long says so (`queue_expired`), not that it was withdrawn.
deleted campaign's page | promptpotter/application/read_params.py:624 | promptpotter/application/read_params.py | 86223cbee | The page of a deleted campaign says it is gone instead of waiting.
deploy: backend health | deploy-linux/update.sh:261 | deploy-linux/update.sh:96-125; deploy-linux/health.sh:24 | 60157bdea c63ae65cc | `update.sh` checks the backend with the app's own token: a deploy ends unhealthy where the backend refuses it.
deploy: extras from .env | absent | deploy-linux/update.sh | dc8ab4560 2de8c3c47 | The build installs the extras your `.env` needs; after setting `TRACE_VIEWERS`, run `update.sh` once.
deploy: refusals and exit codes | deploy-linux/update.sh:203-227 | deploy-linux/update.sh:176-184,280-286 | 7484558e7 | `update.sh` exits 3 where it leaves the app stopped, and prints the command that brings the previous release back.
deploy: releases kept | deploy-linux/update.sh | deploy-linux/update.sh | 308ece881 | `update.sh` keeps the current release and those that wrote a kept copy of the data, not the newest replaced one.
deploy: no-change upgrade | deploy-linux/update.sh | deploy-linux/update.sh | f1b50f51d | An upgrade that changes no data takes no copy.
deploy: refusal links changelog | absent | deploy-linux/update.sh | 354650f3f | minor
deploy: OIDC_CALLBACK_PATH | deploy-linux/deploy.config.example:79; deploy-linux/README.md:148 | absent | eb7f09e3a | minor (nothing read it)
run readout, recall line | promptpotter/application/views/render/phase.py:191 | absent | not pinned | minor: the readout no longer prints `Recall: top-k`.
eight research definitions | absent | research/datasets/{banking77-8b,bigbench-multistep-arithmetic-d22x4,medmcqa-8b,sharc-8b,spartqa-8b,sql-complexity-8b,trec-fine-8b,wanli-8b} | 7a095da72 d0cb971be | A checkout carries eight more research datasets for an 8B model.
sign-in: provider not offered | promptpotter/presentation/api/routers/auth.py:38-43 | same file | f16a9044d | A sign-in link for a provider the server does not offer returns to the sign-in page, not raw JSON.
datasets list | promptpotter/application/datasets/startability.py:115 | same file | b8e389f99 | One dataset whose scoring formula does not parse no longer hides every dataset.
CLI new, named faults | promptpotter/presentation/cli/commands/launch.py:302 | same file | c632948ea | `new` names a missing file, and a field given both by `--set` and by its own flag.
CLI --set plain word | promptpotter/application/path_patch.py:34-47 | same file | 5066565ff | `--set` takes a plain word such as `off` for an optimizer's knob.
reset fork refused | - | - | 8bfe45e2a | minor
web: start form, refused field | webapp/components/ingest/IngestConversation.tsx:268 | same file | c93c31b9d 932ee5995 | A field the form refuses holds Start and is named; before, the last good value was sent.
web: start form, cleared field | webapp/components/ingest/IngestConversation.tsx:275 | same file | aa3aa70ab | Clearing a field clears the draft's value.
web: start form, bounds and roots kept | webapp/components/ingest/IngestConversation.tsx:231,239 | same file | 6f0959f5c | minor
web: start form, task told late | webapp/components/ingest/IngestConversation.tsx | same file | a91172101 | minor
web: start form, moved knobs named, Reset | webapp/components/ingest | same | 63f2f9998 | minor
web: Steer & fork, refused limit | webapp/components/searchpoint/SteerForkPanel.tsx:179 | same file | a28ef6b56 | A refused limit holds the fork; before, it forked without the limit.
web: Steer & fork, pipeline of the point forked | webapp/components/searchpoint/SteerForkPanel.tsx | same file | 362467571 | minor
web: run limits, cleared cap | webapp/components/shell/remote/RunLimitsControl.tsx:123 | same file | 3e09809bd | A cleared cap field shows the cap that stands, not "no cap".
web: run ending as it opens | webapp/components/shell/remote | same | 93bf4cbc9 | minor
web: menus keep the typed value | Popover.tsx | same | 7a583d922 | minor
web: view stays on the run you watch | webapp | webapp | 80241757e 73164d11b | A run started beside the one you watch no longer takes the screen; Steer & fork moves to its fork.
web: candidates, tie under a lens | promptpotter/application/mask/tree_lens.py | same file | 6d0d9b272 | minor
web: candidates, refused criterion; abort lens; empty mask | FitnessRankSummary.tsx:25 | same | 047127fb6 dbddf12fe af4e20a5f | minor
web: pins and custom metric | PinMask.tsx:29 | same | 4c6bc6c28 362467571 e2c88f683 6092555eb d0d495e81 | minor
web: samples, counts and scope | promptpotter/application/views/measurement_log.py:180-191,405-496 | same file | 0fbf7b9dc 2786ee1f5 403fe7089 | The sample counts read every candidate's cells, and the scope is "this cycle", the one in view.
web: sidebar | webapp/components/shell/sidebar/SidebarContent.tsx:74-75 | same file | 06aec0620 19bc9d16e 37557dbdd | minor
web: signed out, sign-in off | Pane.tsx:35; webapp/components/shell/Sidebar.tsx:138 | same | 3ce5d4fc2 525830dde | minor
web: phone | webapp | webapp | 778208e54 17fecfa60 2210e8d53 9381e7d3f | minor
