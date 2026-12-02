# Continuity and recovery release

## Saved choices, Sovereign rivals and scenes — 2026-12-02

Runtime **1.5.0** requires complete saved opening boards for new Sovereign drafts and preserves issued offers during revisions and reconnection. Unchosen classes join the world cast with their offered bodies, motives and rarity. Developments record a concrete new move. The latest saved scene, next decision, changes and milestone can appear in the dashboard. Minor obstacle counts persist across turns. D&D pause blocks ordinary gameplay edits and supported corrections use the existing review flow.

Release `e54cf29` passed 817 tests in candidate CI and the main branch CI passed. The local in-chat browser passed 11 Sovereign and 14 D&D dashboard checks. A scripted bound-Domain playtest covered an independent rival, a failed route that closed after two attempts, and a Domain upgrade that opened a route beyond the starting territory. The hosted dashboard matched the tested bundle byte for byte. The connected plugin returned the current Sovereign creation and world rules. The playtest used a disposable save.

## Persistent dashboard updates — 2026-12-02

Published **1.4.2**, implementation `683d816e1456a890ae755e348b1d50b8bee80396`. The mounted panel now reads its selected save independently through an app-only conditional update, without another GM response or dashboard card. Isolated candidate and main CI each passed **814 tests**, hosted imports, synchronized references and packaging. All **20 in-chat browser checks** passed, including separate chat saves without notification, standard/compatibility hosts, narrow layout, connection recovery and campaign-selection races. The public dashboard bytes match the tested source, and connected MCP reports 1.4.2. No production campaign was read or changed. The actual ChatGPT panel and native Android remain visually unverified. Reopen older mounted HTML once to load the new client; later turns refresh in place. Verification and Chat/Work research: `docs/DASHBOARD_LIVE_SYNC_2026_12_02.md`. Use only the in-chat browser for future UI verification, per the user's preference.

## Dashboard initialization repair — 2026-11-06

Repair the live five-second dashboard initialization timeout: negotiate MCP Apps even when ChatGPT also exposes compatibility globals, send readiness before state processing, preserve prompt legacy/late-bridge startup and normalize partial persisted preferences. Test real save notification/refresh updates without remounting. Root cause and verification: `docs/DASHBOARD_HOST_STARTUP_2026_11_06.md`.

Published **1.4.1**, implementation `75b47a12917ae156105be6f97e4c456eeaeaace9`. Isolated release and main CI each passed **807 tests** and packaging; 11 focused Windows tests and 14 in-app browser checks passed. Public application bytes and the native connected MCP match the release. A fresh launch through the installed plugin rendered build 1.4.1 in actual ChatGPT Chrome and loaded the real Sovereign saved-game list. The older failed inline cards still timed out on retry; use a fresh launch. No live campaign was selected or changed, no ZIP uploaded, and OAuth/CSP settings stayed intact. Native Android and a fresh inline model invocation remain unverified.

## Sovereign creation and numbered levels — 2026-11-05

Approved follow-up restores the Age of Convergence world introduction before Class selection, verifies both starting upgrade bundles, removes compulsory weaknesses, protects established advantages during maneuver outcomes, and restores numbered milestone levels with two Core/two Sovereign upgrades plus two extra major refinements each fourth level. Internal rarity growth is hidden, starts at 9 and rises automatically; no allocation or dashboard statistic. The GM chooses scene scale without a fixed ratio. Sovereignty again has Domain, General and Army / Minions tabs; Appearance, actual named abilities and owned upgrades replace empty capability headings and dominant Where/Orders rows. Full implementation and verification status: `docs/SOVEREIGN_CREATION_AND_LEVELS_2026_11_05.md`.

Published **1.4.0** from tested implementation `4e2f6a11ec2e39060f730b528ebee1a1809ce9e9`. Isolated release and main CI each passed **806 tests**, hosted imports, synchronized rules and packaging. The focused Windows run passed 38 cases; 10 in-app browser checks cover four layouts at 390/1100px, description compatibility, owner subtab/search behavior, complete skill detail tabs and readable growth. At 13:42–13:43 UTC the public application bytes and connected native hardener/index hashes matched the tested source. No production player save was read, modified or converted, and no ZIP uploaded. This verifies mechanics and the rendered fixture; generated-story quality and native Android behavior still need actual playtesting.

## Sovereign selection and progression clarity — 2026-11-05

Following player feedback, correct new Laws boards to twelve classes/one pick and six other offers/two picks. Preserve four core powers, distinguish core-power upgrades from permanent Domain/General/forces upgrades, require possibility-based distinctive offers, and support two Origin traits/Title records with their own growth history. A collapsible dashboard guide explains the current structure. Numbered levels, fourth-level bonuses, Luck growth and a definite class-ascension route were not restored without a settled progression design. Before/after audit and remaining decisions: `docs/SOVEREIGN_PROGRESSION_REVIEW_2026_11_05.md`.

Published **1.3.2**, tested implementation `fe39a3a9c0034a0174579e60c218defb01b66304`. Isolated release and main CI each passed **795 tests**, synchronized references, hosted-runtime imports and packaging. Seven in-app browser checks passed across all four layouts at 390/1100px. At 11:28 UTC the public dashboard matched the tested source and the connected MCP returned matching complete hardener/index hashes. No player campaign was read, changed or converted; no ZIP was uploaded. This verifies records and presentation, not actual generated campaign quality. Full evidence and the unresolved progression decisions are in the review.

## Sovereign Laws — 2026-11-05

Approved redesign implemented as a new native Sovereign profile: broad Laws, meaningful possibility-based developments, playable Origin and Title from creation, one d6 maneuver exchange, creature-shaped Domain and allies, and one upgrade list per owner. Native saves and dashboard no longer require the archived stat, equipment-slot and formation templates. Existing campaigns select their recorded book. Release checks and playtest limits: `docs/SOVEREIGN_LAWS_DESIGN.md`.

Published **1.3.1**, tested implementation `6ab02af3c1d1a2c25b680f64082c87216b2c4d4b`. Isolated and main CI passed all **791 tests**, rule synchronization, hosted import and packaging. The in-app browser passed seven layout/search/identity checks across four layouts. Public health and dashboard source match are verified; the actual connected MCP returns the matching new hardener and complete index through the cached-schema compatibility route. No player campaign was opened or changed and no ZIP was uploaded. Existing saves retain their recorded mechanics.

## Sovereign embodied redesign — 2026-11-04

Approved audit implementation: consistent effective Sovereign rules; mobile/bound/distributed bodies, normal creation rarity/Luck with explicit-only overrides, body equipment and finite tactical defense scenes. New saves default to two personal/two permanent Sovereign developments; selected developments batch together. Explicit future growth-rate changes work through chat without dashboard approval or editing earned balances. Preserve existing campaigns and other games. Work and verification: docs/SOVEREIGN_EMBODIED_2026_11_04.md.

Published **1.2.0**, checked implementation `da5f0f2546d398c5ce081279e6d2d9e02708c592`. Isolated release and main CI passed all **772 tests**, rule synchronization, hosted import and packaging; the focused Windows follow-up passed 39 cases. The in-app browser passed 13 responsive/local-host checks across all four layouts. Public health, application dashboard source, OAuth denial and site copy are verified; connected MCP serves matching native rule hashes. No player campaign was opened or changed and no ZIP uploaded. Full evidence and its limits are recorded in the design document.

Runtime 1.1.6 refreshes shared scenery: 21 native-resolution Andreas Rocha landscapes replace the older mixed-quality collection; all 15 D&D wallpapers are available in every mode. Glowwood and the website tree stay byte-identical. There are 39 choices, with per-game preferences and source credits. See docs/SCENERY_REFRESH_2026_11_03.md.

Runtime 1.1.5 fixes repeated dashboard mounting: only render_dashboard opens a component, once on first use or when reopening is requested/needed. Rules, campaign reads, creation and saves update data without opening another view. The mode chooser stays. See docs/DASHBOARD_OPEN_ONCE_2026_11_03.md.

## Sovereign core powers — 2026-11-03

Published **1.1.4** from `20f1ec9224ac144ae4e159642734d157d5958e0f`. Release and main CI passed all 733 tests, rule synchronization, isolated hosted runtime and packaging. The in-app browser passed 6 launch, 8 Sovereign and 14 D&D checks. Public health and the full dashboard byte match verified the hosted build at 2026-11-03 04:51 UTC; the site is updated. Verification used disposable local saves and public endpoints, with no live campaign changes or ZIP upload.

The release adds a neutral entry: open the dashboard first, introduce all three modes and ask when none was named. An explicit mode or targeted save opens directly. Early rules/list/create calls also provide the chooser; a missing mode creates nothing. Stale widget preferences no longer choose a game. See docs/MODE_SELECTION_2026_11_03.md.

Runtime **1.1.4** replaces Sovereign personal skill acquisition with a compact four-power kit and integrated growth. Creation chooses two refinements instead of new standalone Signatures; levels grant two personal upgrades plus the separate guaranteed permanent Sovereign upgrade. The named power list keeps Overview, Full rules and Upgrades without activation categories. Legacy powers/history remain, and actual banked points carry once on the next ordinary save. Age of Convergence and D&D retain their mechanics. Verification: `docs/SOVEREIGN_CORE_POWERS_2026_11_03.md`.


## Adventure-first setup — 2026-11-03

Runtime **1.1.3** puts adventure selection before campaign character creation. The player sees each premise, setting, tone and starting level first, then builds for that adventure in two character turns: class + species, followed by the remaining choices together. Quickplay follows adventure selection; an existing choice or delegated choice avoids a redundant selection step. Standalone Character Library drafts remain available without an adventure. Rules, MCP guidance, dashboard prompts and public setup copy agree on this order. The checklist and creation section each remain a single tool page.

## Adventure choice and explained creation — 2026-11-03

Published runtime **1.1.2** replaces the automatic Frozen Sick selection with seven published choices and an original-adventure option. Army of the Damned, Dues for the Dead, A Wild Sheep Chase, Frozen Sick, The Haunted Cornfield, No Tears Over Spilled Coffee and The Great Jigow Scavenger Hunt have fixed author/publisher sources. No uploads or pack preparation are needed. Existing selected adventures keep their IDs. PDFs can supply real visual pages for maps and image-only statistics.

Guided creation groups class + species into one reply and the remaining choices into the next. Quickplay stays one complete draft. The rules, tool descriptions and local option data require visible explanations of skills and other choices, with legal recommendations and ordinary chat edits/start.

Verification: **708 full CI tests + 14 in-app browser checks passed**, checked implementation `6a12c0ca94fbf1beff8f218668e56e7f8d40bd6f`; [passing main pipeline](https://github.com/DeonHolo/DnDGPT/actions/runs/41564216669). Production health reports 1.1.2. The connected native MCP reads all seven real sources, serves matching one-page creation/checklist hashes, returns twelve class/nine species/eighteen skill explanations, and delivers the Sheep Chase PDF images. The public site has the new flow; anonymous campaign/MCP access remains 401. Source reading is cached and batched. No production player campaign was edited and no ZIP uploaded. Details: `docs/DND_2024_IMPLEMENTATION.md`.

## D&D 2024 and ready-to-play starter — 2026-11-02

Runtime **1.1.1** adds the free official **Frozen Sick** starter as the default for new D&D campaigns, with automatic source retrieval and no player upload or adventure-pack preparation. Original Forgotten Realms adventures remain available. The source is cached in server memory, kept out of the dashboard and player exports, and identified as a 2024 rules adaptation. The fifteen D&D wallpaper choices now use text-free scenic originals, with native widths of 1,920–4,000 pixels. Their group stays first and D&D-only.

The D&D release also adds reusable character snapshots, independent campaign/party sheets, Solo/Party play, full companion sheets, SRD 5.2.1 references and an official-sheet-inspired dashboard. Age of Convergence and Sovereign System keep separate saves and rules. The redundant action composer is removed. README instructions now match the ordinary chat start and D&D equipment rules.

Verification: **697 full CI tests + 13 in-app browser checks passed**, including all four layouts at 375/768/1200px, original artwork dimensions/bytes, private sources, reusable sheets, ordinary starts and game separation. Checked implementation: `d53b070fc8c7cc20f06c65a360c78d594b62b125`, [passing main pipeline](https://github.com/DeonHolo/DnDGPT/actions/runs/41458180141). Public health reports **1.1.1**; all fifteen hosted image hashes match their original files, anonymous campaign/MCP access returns 401, the published site has the new flow, and native MCP serves the matching 2024 hardener hash. A real source check retrieved all ten chapters in 0.902 seconds; a cached section lookup took 0.000042 seconds. These are source-reader timings, not model-turn timings. No production player campaign was edited and no ZIP uploaded. Implementation: `docs/DND_2024_IMPLEMENTATION.md`.

## Latest published follow-up — proactive story — 2026-10-26

Runtime **1.0.50**, checked commit `6065f4d45925ca0b9f0dd0f18969768b1bb5ea62`: both games require GM-initiated world developments and genuinely different pursuits. Minor obstacles conclude or close in the reply resolving the second approach; renamed menus do not reset the count. Random no-event results preserve ordinary story development without rerolls or substitute incidents. Rules stay cached and changes use the normal save.

Verification: **49 focused + 659 CI checks passed**. Public health reports 1.0.50; native rules match released hashes. Continuity is one 7,797-character page; both hardeners remain one page. No player campaign read/edited or ZIP uploaded. These are rule delivery/engine checks, not measured model narration. Details: `docs/PROACTIVE_STORY_RULES_2026_10_26.md`.

## Previous published follow-up — rosters and Sovereignty — 2026-10-25

Runtime **1.0.49**, checked commit `12838a739e5d4f456a76045b22a7549338eb55ef`: one Sovereignty record per owner, distinct earned upgrades/core capabilities, original foundation snapshots where genuinely available, readable status/stat copy, and compact active combat rosters with a shared inspector. Both games have a cached roster-cleanup rule; cleanup uses the normal save and preserves protected Sovereign casualty history.

Verification: **659 CI + 83 browser checks passed**; **22 hosted/public-connection + 15 recovery checks passed**. Public health reports 1.0.49; native rules match released hashes. No player campaign edited or ZIP uploaded. Reopen existing dashboards for the new UI. Details: `docs/ROSTER_SOVEREIGNTY_RELEASE_2026_10_25.md`.

## Previous published follow-up — search and Gallery — 2026-10-25

Runtime **1.0.48**, checked commit `4c5fd73d5222637fab4642792544b62465bf0fc0`: current-campaign dashboard search opens matching panels, items, rules/upgrades and archived entries. Typing stays local. Public storage access was repaired after `401 api_key_invalid` failures affected the public connection while internal checks passed.

Verification: **650 CI + 65 browser checks passed**; live public health reports 1.0.48; native MCP reads succeed; **22 hosted/public-connection + 15 recovery checks passed** on disposable records. Original player artworks have not been resaved from their ChatGPT conversation. No player campaign edited or ZIP uploaded. Details: `docs/SEARCH_GALLERY_RELEASE_2026_10_25.md`.

## Previously published follow-up — 2026-10-25

Application **1.0.45**, implementation `86032ca0e71b52a40e58cf6076056190cb8e777b`: both games have saved campaign focus/dialogue preferences and an Objectives view. Sovereign Mixed defaults to 70% personal adventure / 30% strategy; Conquest can center warfare. Preferences-only changes preserve pause/time/build. Finite hunts, conquest aftermath and delegated upkeep reuse existing quest/living-campaign records and the normal batched save. Character/start/level-up choices remain direct under the newer rules; the original approval boundaries below are historical.

Final CI: 641 passed. In-app simulated-host checks: 46 passed. Hosted disposable checks: 16 hosting + 15 recovery passed. Native rules returned matching source hashes. Existing player campaigns were not changed; no ZIP upload. Details: `docs/CAMPAIGN_FOCUS_RELEASE_2026_10_25.md`. Reusable Personalization prompt: `docs/INTELLIGENT_UI_PROMPT.txt` (4,575 characters).

Approved 2026-10-21. Baseline: `6dec766` on `main`.

## Scope and acceptance

- [x] Add concise causal transitions between resolved turns. Preserve player-authored thoughts, pending decisions, actual timing, and the existing two-decision obstacle ceiling.
- [x] Merge the approved campaign-themed Intelligent Story UI contract into the canonical presentation rules; keep the hardener short and synchronize bundled references.
- [x] Supply a bounded resume brief from committed state, including scene, player intent, unresolved threads and NPC commitments. Reading it cannot start/resume a game or mutate saved state.
- [x] Evaluate actual generated powers/classes separately from synthetic validation fixtures. Record evidence and remaining human judgments; test Utility across ordinary situations.
- [x] Add readable, owned save history and correction previews with existing explicit approval/version gates.
- [x] Add portable export and safe restore as a separate paused campaign. Reject malformed/oversized data, preserve source saves and ownership, and verify hosted Appwrite recovery separately from SQLite.
- [x] Add repeatable browser checks for Original, Reclaimed Codex, The Orrery and Ember Ledger at narrow/wide widths, including approvals, story spacing and all three ability tabs.
- [x] Document/measure normal-turn tool overhead. Reuse available current-version state and cached rules, batch legitimate rolls and one authorized save, and avoid routine history scans or redundant verification reads. Do not promise a model response time that has not been measured.
- [x] Run relevant regression checks, publish the tested revision, verify hosted state/resources, and report local, browser and live evidence separately.

## Boundaries

- Existing player campaigns are read-only during development and verification.
- Use disposable fixtures for writes, rolls, imports and recovery exercises.
- Keep character confirmation, adventure start, corrections and resume approvals distinct.
- Narrated, proposed and committed outcomes remain distinct. Presentation cannot change mechanics or reveal GM secrets.
- No plugin ZIP update is required for the active native MCP connection; hosted changes ship through the established Git/Appwrite deployment.

## Current work

Application 1.0.30 is published from `64ac23ed3153b03797815299afb28435cea8ffb2`. Production and private probe deployments match that commit. ChatGPT tool refresh completed, and the app details show the new history/import/export tools and compact-view instructions. No ZIP was uploaded. See docs/RELEASE_VERIFICATION_2026_10_21.md.

## Evidence

- Baseline working tree clean.
- Existing hardener already requires section/hash reuse and batched authorized updates.
- Existing SQLite backup tests are not evidence of hosted Appwrite restoration.
- Full local suite: 462 passed (collected before four later validation cases); final affected suites: 65 passed, including those cases.
- Browser matrix: 11/11 passed across four layouts at 390/1180px. Existing approval recovery: 6/6 passed across four layouts at 375/700/1100px. Simulated host, real local transport, disposable data; not ChatGPT.
- Actual read-only sample: 15 saved abilities, 12 Utility scenario judgments, one empty draft excluded. No live generation or gameplay mutation; findings in docs/GENERATION_REVIEW.md.
- Portable release builds with all JS/CSS assets; bundled rules match canonical sources. Nothing uploaded to the user's native app as a ZIP.
- In-app browser did not report a download event. Added copyable/selectable JSON fallback containing the exact export data; native host download behavior remains separate from file-content/restore validation.
- Final GitHub CI: 466 passed; both check/package and Pages deployment succeeded.
- Hosted Appwrite: 14 existing checks plus 9 new recovery/continuity checks passed in private execution `6ad7d8a860bc779f6bd4`; probe-owned fixtures only, zero model calls.
- Combined state/approval read: 0.4244 seconds and 6 storage API calls, compared with 0.8355 seconds and 11 calls for separate reads. Batched save: 1.1816 seconds. One hosted fixture run; no model latency claim.
- Model-visible campaign JSON: full 65,087 bytes, turn 5,488 bytes, resume 852 bytes. Full widget snapshot remains in hidden metadata; this is not a network-byte reduction claim.
- Live hardener hash `dba32db6dfe233e4c7481be03c21a36d041fafa6cdff022e85a47f53e6ff9817` and rulebook hash `77d7bd5b2a59f1f81c2a97384c691d77c1e2620c1f497b30397799d4582223a0` match canonical source. Hardener is one 7,923-character page. Rulebook verification fetched a partial page and verified the full-source hash, not a claim of reading all 405,051 characters.
- Copy campaign JSON was clicked in the in-app browser and returned the copied confirmation. File contents and restore were checked through the simulated host; no native download event was reported.

## Outstanding limits

ChatGPT model/render time and the host's tool selection are outside backend timing measurements. Actual generation quality must remain distinguished from schema/fixture tests.

## Enemy behavior follow-up — 2026-10-21

Chapter 14 now has an indexed `enemy-tactics` contract: a mechanical novelty gate for significant new enemy types/groups, varied answerable pressures, terrain use, knowledge-based controller targeting, morale and brief character dialogue. Existing stat blocks, player agency, actual summon rules and all approval gates remain binding. Profiles are prepared once and reused without extra per-round tools or audits. The compact hardener routes to this section and still fits one page.

Validation: 20 source-integrity, section-pagination and authenticated read-only MCP checks passed. These verify preservation and delivery, not whether a ChatGPT campaign consistently follows the new prose. Publication verification is recorded separately below.

Published application 1.0.31 from `3a261e52a8a00539d6624147d8799f745b3b6e76` through Appwrite deployment `6ad7e76e0985c4a09ce8` (ready, automatic activation enabled). GitHub CI passed 467 tests and packaging; Pages succeeded. The connected native app returned the full 3,909-character `enemy-tactics` section with source hash `15ac277c963e021a598e650f18803cc85679a8b884985e46c8283567dc9cdda4`; its 7,991-character hardener is one page with hash `2a60337b20d08bbddf4a4c5fcacf9a96b60062d55ac31d85d099b2f404c25456`. Verification read rules only; no player campaign was advanced or changed.

The earlier 91.6% figure measures model-visible JSON size in one mature-history fixture (65,087 to 5,488 bytes). It is not a tool or whole-turn latency percentage, nor proof of preserved story recall. Turn mode retains current mechanics/continuity but omits older logs and detailed world articles. Missing historical dependencies require a full read; facts never recorded cannot be recovered from a save. Long-campaign recall testing remains necessary.

## Campaign context tests and write safety — 2026-10-21

Added a repeatable synthetic fact-availability audit and nine continuity cases, covering 10/100/300 consecutive saves, reopening, historical snapshots, read-only views, retained commitments, current mechanics, partial world edits and the authenticated MCP boundary. Before the fix, the new suite reproduced world detail loss (7 passed, 1 failed). Ordinary world updates now merge object fields recursively; approved corrections can still replace the object. Lists/scalars retain explicit replacement semantics. No existing player campaign was changed.

Changed rule/tool guidance to use full state for story/history decisions unless relevant facts are already in context. Compact views remain optional for sufficient-context turns; full remains the default argument. The revision is reversible, the hardener remains one page and bundled references are synchronized. Normal batching and successful-save verification still apply.

Local verification: 89 relevant continuity/chat/rule checks passed, then 20 hosted-store contract checks passed. Final edits to the nested-world and MCP transport cases were checked separately. The independent 300-save audit retained all eight source facts in full, five in turn and two in resume views; those are availability counts, not model recall scores.

In-app ChatGPT smoke comparison: full input answered 8/8 recorded facts; compact input answered its five visible facts and requested full information for three omissions; manually supplying full recovered 3/3. Both avoided inventing the deliberately absent fact. One run per view with explicit instructions and no native MCP retrieval trial; no latency or long-game reliability claim. See docs/CONTINUITY_TESTS.md. Hosted publication evidence follows after deployment verification.

Published 1.0.32 from `e0da11d4f409d798d10f812d7b6e242fb5c89087`; CI passed 476 checks and packaging. Production health and connected rules match the implementation. Hosted private execution `6ad7f0c17c541bf5bbc5` passed 14 hosting plus 11 context/recovery checks in 19.63 seconds, with no player-campaign access or model calls. Earlier synchronous timeout and the response-less asynchronous retry are recorded in docs/CONTINUITY_TESTS.md. Final two transport/nested-world cases passed. Browser access was disabled during final tool-catalog refresh; current hosted rules carry the safer guidance and full remains the default.

Goal acceptance: long save retention, safe compact-world updates, controlled full/compact model comparison, published safeguards, hosted checks and documented evidence limits are complete. Repeated actual native-MCP retrieval/gameplay evaluation remains a distinct future study and has not been claimed as passed.

## Positive ability descriptions — 2026-10-21

Application 1.0.33 removes the conflicting requirement for visible skill caveats, limitations and counterplay blocks. The rulebook, compact hardener, presentation contract and bundled GM instructions now require positive effects and actual upgrade changes. The GM retains complete mechanics and adjudicates unintended uses when proposed, before spending a known illegal action's cost.

The shared ability inspector hides existing named disclaimer fields/sections, unchanged upgrade prose, default future-cast assurances and duplicate unchanged damage/duration facts. Overview, Full rules and Upgrades remain functional across all four layouts. This is display-only cleanup; no player campaign or owned mechanical source was edited.

Validation: 44 source-integrity, pagination, layout, standard-rule and packaging checks passed. The final simulated-host browser run passed 23/23 checks, including the supplied HP-upgrade pattern at narrow/wide widths in every layout, structured prose, retained costs/triggers and unchanged input/persisted state. One intermediate browser run used the test server's previously cached HTML; restarting the fixture server loaded the final renderer and passed the stricter unchanged-stat check. The reversible rule audit is `positive-ability-descriptions-2026-10-21.json`; the hardener is 7,979 characters and bundled references match. Hosted publication is verified after the Git/Appwrite build.

Published from `eb647288e4036a2c91ef03fefc7dc2f8781f7a7f` in active, ready production deployment `6ad7fa2eea05f927b983`. GitHub CI passed all 476 checks and packaging; Pages succeeded. The connected native MCP returned the new one-page hardener hash `32ec509cdcdf633b6db03f5ac5e9011e9a2baaf6d1283eaa2b12ae443e245867` and full rulebook source hash `761098a20d98f823f0021534a0057401cbf7df8baf2ec941327f6e057441c884`, matching local sources. Authenticated Appwrite health execution `6ad7fc0cd6ebda11af12` returned 200 and version 1.0.33 using the configured service Host; the earlier generic HTTP client returned 403 and an execution without that Host returned 421. No runtime security settings or campaign records were changed. No ZIP was uploaded to the native plugin. Existing prose inside an unlabelled freeform sentence is not semantically rewritten by the renderer; future GM descriptions follow the new writing rule.
