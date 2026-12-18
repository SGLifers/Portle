# Portle handoff — 2026-11-03

## Per-user hard daily clues — 2026-12-17, AWS deployed; host restart required

User requested an operator-managed list of Discord user IDs receiving1,2,3,4,5
portal faces and then the entire map. Management is restricted to Administrators
in PORTLE_RESET_GUILD_IDS servers. New commands: /portle hardmode user_id enabled
and /portle hardmode-list page. The former enables/disables a numeric user ID;
the latter lists25 enabled IDs per page. Both recheck Administrator and the
existing server allowlist, defer privately and verify the actual original
response's ephemeral/recipient metadata before mutation/list disclosure. Responses
suppress mentions. No new environment variables or member/message intents.

Additive hard_clue_users and hard_clue_audit SQLite tables persist a global
cross-server list and actor/guild/event audit, including replay protection.
Existing rounds retain their chosen images after list edits, restart and reset.
Only a newly created daily round selects the hard variant; administrative practice
remains unchanged. Normal and hard players share the same answer/daily puzzle,
scores and spoiler-free sharing format. No alternate image list or difficulty
metadata enters public_view. Nothing is enabled for any real user by this work.
If manual-mode AWS imports are unconfigured, enabling a user is rejected (removal
is always available). If a listed user's new puzzle lacks a verified hard set,
withhold it with an availability message, never substitute normal images. Old
manual packs and today's frozen old AWS set have no hard variant; first rollout
supplies variants from the next daily puzzle. Explicit legacy generated mode
supports the same counts, without changing the default/manual fallback.

atlas-framed-v13 adds hardClues:true. Browser rendering prepares normal images
first, then a separate whole-map hard plan with exactly1,2,3,4,5,all nodes. Royale
hard sets also include every map portal at clue6; normal Royale local-area sets
remain unchanged. The hard planner keeps six viewpoints at one zoom/crop and
prefers an actually projected visible face for each new early wall. Only shown
endpoints produce checked routes/tethers. All57 normal sets are byte-identical
to prior v12 previews.57 maps/684 normal+hard images rendered nonblank, with
exact hard counts, unchanged normal counts/quality/routes, full final coverage
and validated nested manifests. Non-Royale normal/hard final PNGs are identical.
Private artifacts: .local/pipeline/hard-clue-review/review.json, hard-clue-render
logs, check-hard-clue-render.mjs. No source scene or geometry extraction change.

Worker manifests carry variants.hard (policy one-more-portal-v1, images, counts,
whole-map metadata). API signs both sets using the existing private bearer
endpoint; no Discord user data goes to AWS. Manifest validation rejects missing
v13 variants, wrong counts/identity and partial final coverage, while supporting
frozen old releases. ClueSync verifies/downloads both sets atomically, validates
coverage, reuses identical downloaded images and repairs missing hard images.
It records the selected six normalized hashes per user round and never publishes
hard images into the manual practice library. A failed hard download cannot
replace a working scheduled set with a partial normal-only import.

35 Node tests and216 Python tests pass (3 Python tests skipped). Final deployment
status is recorded below after completion. Tests cover trusted-server/admin/DM/privacy
guards, IDs and pagination, persistent list/audit replay, global per-user routing,
frozen rounds/reset, absent-pipeline rejection, strict variant coverage, atomic
download failure and missing-image repair. Actual offline import/playback of all
684 images passed using temporary storage, including restart, list removal,
outage retention, metadata privacy and untouched manual drafts.633 unique image
downloads because51 final images are reused. No production health ACK, Discord
connection, real user assignment, hosted data edit or game/Atlas operation.
Baseline current cloud sets: .local/pipeline/hardmode-release-baseline.json.

Feature commit707d9c7 pushed to main and codex/per-user-hard-clues. GitHub Actions
https://github.com/SGLifers/Portle/actions/runs/50221502669 passed all35 renderer
tests and completed the --reuse-scenes AWS deployment using the existing57 scenes.
Final release4c3c88bc2fb305f3fac00016 has15 ready dates: today's unchanged frozen
v12 set plus14 v13 future days, each with normal and hard variants. All15 normal
daily sets (90 PNGs) are byte-identical to the pre-release API baseline; map plans,
source revisions, reveal/route counts, camera quality and camera motion match.
All14 hard sets report1,2,3,4,5,sceneWallCount with whole-map final coverage.

.local/pipeline/verify-hardmode-live.py passed actual authenticated API/S3
downloads, atomic import and playback for90 normal/84 hard images in temporary
storage (161 unique downloads, shared final images reused). It validates source
face counts, no silent normal fallback for today's absent hard set, private
per-user selection, image pixels/dimensions, six-turn completion, restart,
removal preserving an existing hard round, outage retention and an untouched
manual practice pool. Unauthorized API access rejected; production health ACKs
suppressed. Results: hardmode-live-verification.json and verify-hardmode-live.log;
private API snapshot: hardmode-live-api.json. Local deployment.json generation is
updated to the verified release; existing URL/token/timezone are unchanged.

The hosted Discord bot has NOT been updated/restarted or connected from here.
Operator must perform the usual Auto Update/main stop/start, preserving .env and
all data/, to load the bot code and register /portle hardmode and hardmode-list.
Use the existing PORTLE_RESET_GUILD_IDS control server; no new environment
variables. No real users are assigned by this implementation. New hard daily
rounds are available from the next puzzle after rollout; existing round images
and today's older frozen set remain unchanged. Do not reset/delete production
data to activate this feature. Public result posts do not announce difficulty.

## V12 AWS release resumed — 2026-12-07

User refreshed AWS credentials and explicitly resumed deployment, superseding
the deferral below. Verified sgl-admin-sso account976677006131/us-east-1, clean
feature branch a339500 and no upstream divergence.33 renderer tests pass again.
Saved private rollback/comparison inputs in .local/pipeline/rotation-release-
baseline-{config,api,plans}.json. The15 actual immutable plans must be read from
S3, not recalculated with the expanded current roster: older buffered dates can
retain maps selected under an earlier roster. Their saved seeds drive camera
verification, without exposing answers or source coordinates publicly.

Ran .venv/Scripts/python.exe pipeline/deploy.py --profile sgl-admin-sso WITHOUT
--reuse-scenes. Uploaded the prepared57 sources, including all22 checked SG1
graphs; each cloud SG1 object checksum/provenance/connection count matches its
local scene. Retained the existing schedule seed, firstDate, timezone and roster.
Manual release d55e321c65a00d7969dfed5d reached15/15 days (today's frozen v11 set
plus14 newly rendered v12 days). CloudFormation UPDATE_COMPLETE; work and dead
letter queues empty after completion. No source re-extraction, game/Steam, Atlas
change, live Discord connection or hosted database operation.

.local/pipeline/expected-rotation-release.mjs reproduces the14 future plans from
the saved actual day seeds: camera quality, shared crop/dimensions, reveal counts
and raw/displayed connection counts. Whole-map reveals remain identical; Royale
can select a different small area as documented. verify-live-rotation.py downloads
the actual API/S3 clues, validates those expectations, imports to disposable
storage and plays every day. First release passed15 days/90 images, authentication,
metadata privacy, six-turn limits, restart, outage retention and manual library
preservation.14 future sets use v12; the buffered SG1 set has checked routes;
future totals1403 displayed pairs/2255 directed rays. Today's complete metadata
and six image hashes match the baseline; all15 frozen map plans are byte-for-byte
unchanged. Images retain2x output, stable per-set dimensions, no grey floor grid
or compass. Inspected live-rotation-final.png from the actual Linux renderer.
Validation suppresses production health ACKs; hosted bot sync is not claimed.

Pushed tested feature commit a339500 to main after the manual source release, so
future automatic deployments can reuse the checked scenes. GitHub Actions run
https://github.com/SGLifers/Portle/actions/runs/47996329331 completed the normal
--reuse-scenes deployment successfully; final CI release is
a8cdfa92ecd800f5a11410f5, with15/15 ready days. Re-ran actual download/import/
playback against that final build: all90 images and the same14 v12 future sets,
camera/crop/reveal/route comparisons, authentication, restart, outage retention,
metadata privacy and unchanged frozen current puzzle passed again. Source models
are retained for all22 SG1 maps. The final stack is UPDATE_COMPLETE, with empty
work/dead-letter queues. Logs: rotation-ci-ready.log,
verify-live-rotation.log, rotation-live-verification.json; final private config is
rotation-release-final-config.json. Local deployment.json is refreshed to the CI
generation; hosting.env URL/token remain the existing values. Documentation-only
follow-up does not trigger another pipeline deployment. No hosted bot import or
Discord interaction was performed; production health ACKs remain suppressed.

## Six viewpoints and checked SG1 aim routes — 2026-12-05, NOT DEPLOYED

User approved both restoring rotation between clues and preparing SG1 collision
routes. AWS SSO for sgl-admin-sso expired; user explicitly said they cannot refresh
it and to finish everything possible without deployment. Respect that deferral.
No AWS mutation, live bot action, game/Steam launch or Atlas source change was
performed. Live remains the previously deployed v11 release below. Do not push
these pipeline changes to main yet: its push workflow automatically deploys.
Work is saved on codex/sg1-routes-rotating-clues for later release.

Recipe atlas-framed-v12 uses cameraSelection=readability-sequence-v1 and
fixedCamera=false. Whole-map plans evaluate91 candidates across six yaw sectors,
then select six directions at one shared target, radial distance and FOV. One
union crop includes every hidden/revealed wall in all six views. Quality is
optimized per sector at that common distance; baseline is that sector's initial
selection at the same scale, not v11's single best view. Whole-map source geometry,
wall sets and seeded reveal order remain unchanged. Royale selects six readable
near-level directions from48 candidates inside source map bounds, with one common
zoom/crop and at least9 selected walls. Its local area can change when the former
area cannot support six views. All selected walls must pass framing/size checks
in all six poses. These are portal-only camera positions, not verified player
positions. Existing2x output, bold axes, colors, no floor grid/compass, deduplication
and dashed wall tethers remain. Private cameraMotion/cameraQuality metadata is
validated and propagated into manifests, with old v11 sets still supported.

SG1Export now supports collision and collision-config for the same pinned UE4.27
installation. Reads always-loaded placed static components, instance transforms,
native brush/BSP collision, heightfields, spline-deformed convexes and skeletal
reference-pose physics bodies. Links existing read-only Atlas reader helpers.
Config extraction preserves the complete native collision profile sections and
file hashes. The compiler prepare_sg1_routes.py verifies the original portal
geometry/export checksums and active level coverage; native PortalLauncher is
ECC_GameTraceChannel12. It honors profile edits/redirects, query enablement,
actor settings, mesh defaults and component channel overrides. Unknown profiles
block conservatively; hidden-in-game alone never removes collision. Native
engine preview/effect components and spawn markers are excluded explicitly.
Unsupported collidable primitives and unusable geometry fail preparation.
Convexes without indices, primitive shapes and spline convexes use conservative
bounds; stripped collision LODs/non-finite cooked convexes use readable render
bounds and are recorded. Runtime scripts/animation and optional mode levels are
outside this static/reference-pose model. Do not claim verified movement, authored
portal pairings, exact game physics or that missing edges prove inaccessibility.

infer_edges tests one front-side eye per source and each eligible target center,
uses the native portal query BVH, and excludes only the two exact portal root
components. Stored paths preserve the tested eye-to-center ray. SG1 graph model
sg1-static-aim-v1 requires matching collisionExportSha256 in graph and source;
renderer and deployer reject missing/mismatched provenance. Community still
withholds unverified routes. Old explicitly withheld SG1 sources remain readable
for frozen releases, but v12 deployment refuses to reuse the old withheld set.

All22 SG1 exports completed with zero extraction errors. Prepared22 checked
scenes:1514 unchanged portal faces,37979 tested directed candidates,36189 blocked,
1790 retained rays /1038 unordered displayed pairs, every map has connections.
Repeating the final compiler for all22 reproduced identical content hashes for
every scene; SG2/Community sources remain unchanged. Ignored private outputs:
.local/pipeline/sg1/collision/{MAP_*.json,config.json,meshes/*}, routes.log,
routes-repeat.log, route-repeat-baseline.json; updated scenes-routes/index.json.
Never commit source assets, keys or these native reports.

Validation:33 Node tests pass;206 Python tests run successfully (3 skipped).
Native C# reader builds with zero errors (existing dependency/native-build
warnings remain).171 deterministic planner checks cover three seeds on every57
map: six unique poses, one radius/crop, all hidden selected walls padded, no
per-stage aggregate score regression. Whole-map reveals remain unchanged;
Royale area selection is intentionally allowed to change. All57 maps rendered
342 distinct nonblank2x PNGs; all stage route/raw-pair counts and manifests
validated, fixed dimensions within each set; largest PNG452350 bytes.
.local/pipeline/rotation-review/review.json indexes them. Visually inspected
SG1-Stadium-six-clues.png and SG2-Fracture-six-clues.png in that directory.
.local/pipeline/check-rotation-{seeds,render,render-sg2,render-sg1}.mjs and logs
retain private validation helpers. rotation-offline-playback.json records actual
import and six-turn playback of all342 images through ClueSync/GameStore in
temporary storage. Decoded pixels/dimensions match the rendered originals (PNG
normalization changes encoded hashes). Restart, outage retention, metadata privacy
and unchanged manual drafts pass. No network request or production health ACK.

Later release, after the user resumes deployment and refreshes SSO: first run
python pipeline/deploy.py --profile sgl-admin-sso WITHOUT --reuse-scenes using the
prepared private57-map scene set, then verify the ready buffer and disposable
actual live import/playback. This must upload the new22 SG1 scenes and set each
config map's routeModel; CI --reuse-scenes refuses the old set. Do not run
prepare_sg1.py alone immediately before deployment: it restores explicit withheld
graphs; follow it with prepare_sg1_routes.py if rebuilding native portal scenes.
Frozen current/played puzzles must remain unchanged. Only after the source upload
may subsequent CI recipe deployments reuse scenes. No live v12 validation has
been performed. See docs/AUTOMATED_CLUES.md for the extraction/release commands.

## Whole-map camera readability search — 2026-12-04

User approved improving the overlapping Stadium preview. Read-only source/projection
audit found54 distinct portal nodes, no exact duplicate poses. The two prominent
pairs (P18/P23 and P13/P39) have centres13.48m/8.72m apart and overlap61.57%/52.40%
of the smaller projected face in the prior view. Different heights line up under
the seeded camera; geometry was not changed. Private audit before/after:
.local/pipeline/stadium-overlap-before-camera.json and stadium-overlap-audit.json.

atlas-framed-v11 sets cameraSelection=readability-v1. Whole-map framing evaluates
57 fitted, padded candidates: prior view,16 azimuths at35/50/65deg elevations,
8 refinements around the best coarse pose. camera-quality.mjs clips actual convex
projected faces (including circle outlines) and measures caliper widths, facing
angles and unreadably thin faces. Score balances worst/aggregate overlap, severe
stacking and legibility; individual metrics can trade off. Including the previous
view guarantees no aggregate score regression. All unrevealed walls participate.
No walls are shifted, removed, resized or rearranged. Reveal groups and source
routes stay identical. Best camera and its24-logical-pixel padded crop are fixed
for all six clues. Existing2x output, no grey grid/compass, bold axes and separate
route tethers remain. Royale local-view planning is untouched.

Private cameraQuality metadata reports policy, candidateCount, baseline/selected
metrics only, no wall IDs/coordinates. Manifest validation bounds the metrics and
rejects regressed scores; metadata is optional for old sets and local views.
All assets/source scenes, map plans, bot code, player data, game installation,
Atlas source and host workers are unchanged. No game/Steam or Discord connection.

Validation: npm test --prefix pipeline passed30 tests, including convex polygon
intersection/winding, true face vs AABB overlap, thin diagonal detection, degenerate
faces, seeded deterministic search, unchanged groups/geometry, hidden-wall framing,
fixed six-clue camera, scale independence and invalid/regressed manifest rejection.
.local/pipeline/check-camera-render.mjs rendered all57 maps/342 distinct nonblank
PNGs; audit-camera-render.py verified unchanged reveal/raw/pair counts, fixed
dimensions within sets,2x output/no grid/no compass,51 improved whole-map scores
and6 byte-identical Royale sets. Largest PNG534092 bytes. Three seeds on each51
whole map:153 plans,152 strictly improved,1 tied,0 regressed; all walls padded and
all source geometry/reveal order unchanged (check-camera-seeds.mjs/.log).
Stadium worst pair overlap61.57% ->26.64%, aggregate overlap burden.03814 ->.01600;
both user-visible problem pairs have zero projected overlap in the chosen view.
Inspected the new Stadium final image in camera-review/review.json. Some overlap
elsewhere remains; do not claim zero overlap or game-physics validation.

Prepared private14-day pre-release baseline and reproduced all14 existing daily
plans from the private schedule seed (camera-live-baseline.json). New expected
plans/crops/quality for10 whole-map and4 local sets: camera-live-expected.json;
scripts baseline-camera.py and expected-camera-plans.mjs. Prepared disposable
actual import/playback verifier verify-live-camera.py; health ACKs suppressed.
Source98c0cd2 pushed main; automatic deployment succeeded:
https://github.com/SGLifers/Portle/actions/runs/47482923778
Releasec9b9beebf5e56a71bedb35f9 reused all57 unchanged scene sources, ready14/14.
.venv/Scripts/python.exe .local/pipeline/verify-live-camera.py passed14 days/
84 playable images, auth, saved-round restart and outage retention. All10 live
whole-map sets report the expected camera metrics and physical crop dimensions,
independently reproduced from their frozen daily seeds. The4 local Royale sets
remain byte-identical. Map plans, source revisions, reveal/raw/pair counts match
the pre-release baseline (1072 displayed pairs/1701 directed rays). All84 lack
grey floor grid and compass and retain fixed six-clue dimensions. Actual Linux
preview inspected at .local/pipeline/live-camera-final.png; log verify-live-camera.log.
Production health ACK suppressed. Friendly Stadium preview:
.local/pipeline/stadium-camera-preview.png. No hosted-bot code update is needed
for this renderer-only change; future sets sync independently, started sets stay frozen.

## Game-labelled dropdowns and 2x captures without floor grid — 2026-12-04

User authorized separate SG1 Arena/Simulation menus, explicit SG1/SG2 labels,
higher-resolution captures and a consistent floor grid or its removal. Kept the
existing free game switch to fit Discord's five rows. Default view has SG 2 —
Arena/Simulation/Royale/Community (18/6/6/6 maps); SG 1 maps opens SG 1 — Arena
and SG 1 — Simulation (14/8 maps), SG 2 maps returns. map_category now classifies
SG1 menu categories by namespace; catalog category=SG1, map IDs, names/aliases
and saved puzzles/progress stay unchanged. Both menus remove prior guesses and
disable on completion. Private recipient checks, current clue, ownership and
free switching survive callbacks. No live Discord connection or host operation.

atlas-framed-v10 adds captureScale:2 with unchanged1280x800 logical planning:
2560x1600 physical canvas before crop, exactly twice each prior PNG dimension.
Renderer pixel ratio and Puppeteer screenshot device scale match; all camera,
crop, selection and quality calculations remain logical. Blank-clue thresholds
scale with pixel count. Supported captureScale1/2 is bounded and old recipes
default1. Physical output remains below existing image dimension/byte limits.

Removed the fine grey floor grid using grid.lines:false; perspective compression
and map-dependent spacing made it inconsistent. grid.enabled:true retains bold
red/green axes and borders. Routes/tethers now use batched shader quads, one
logical-pixel width scaled to the output resolution; native one-pixel WebGL
lines would become too faint when the 2x PNG is displayed at its prior size.
Endpoints/topology, original checked representatives, opacity and separate
dashed tethers remain unchanged. New optional private captureScale/floorGrid
manifest fields are validated. Source scenes/assets are unchanged.

Validation: .venv/Scripts/python.exe -m unittest discover -s tests -q passed198
tests (3 skipped);49 Discord tests include both SG1 menus, all58 names exactly
once, game-labelled placeholders, empty/completed menus, private/free switches,
guess/skip/review persistence and five-row compatibility. npm test --prefix
pipeline passed26 tests. .local/pipeline/check-hires.mjs rendered all57 maps/
342 distinct nonblank PNGs; .local/pipeline/audit-hires.py independently compared
every image against v9: dimensions exactly2x, reveal/raw/pair counts unchanged,
fine grey grid and compass absent on all342. Largest PNG524802 bytes. Stadium
and Outskirts previews inspected; outputs .local/pipeline/hires-review/review.json.
Logs check-hires.log, audit-hires.log, test-dropdown-hires-errors.log. At most4 CPUs.

Private pre-release live baseline: .local/pipeline/hires-live-baseline.json
(14 days, v9). Do not publish its answer/date associations. Prepared actual
download/playback verifier .local/pipeline/verify-live-hires.py, with disposable
storage and production health acknowledgements suppressed.

Source9586687 pushed main. GitHub Actions deployment passed:
https://github.com/SGLifers/Portle/actions/runs/47480564233
Release5c80fb00737b6defc7662031 reused57 unchanged source scenes, ready14/14.
.venv/Scripts/python.exe .local/pipeline/verify-live-hires.py passed14 days/
84 playable images, auth, saved-round restart and outage retention. All84
downloaded AND installed/playback images have exactly2x the previous dimensions;
all lack the floor grid/compass. Every frozen plan, source revision, reveal count
and directed/display count matches the pre-release baseline. Actual Linux preview
inspected at .local/pipeline/live-hires-final.png; log verify-live-hires.log.
Current buffer still has1072 displayed pairs/1701 directed rays. No production
health ACK, real Discord delivery or host restart was performed.

Prepared .local/portle-source-update.zip with git archive from the release commit:
105 tracked source entries, no .env, local files, credentials, database or clue
assets. Source-only archive validated against the current bot code; data contains
only .gitkeep. Regenerate from final docs commit if needed. Convenient preview:
.local/pipeline/hires-stadium-preview.png. Hosted bot still needs normal source
update/restart to show dropdown changes; AWS future image updates sync independently.

## Marked route gaps and wall tethers — 2026-12-04

User said Proceed and attached two marked locations: missing connection near
74.8%,25.1% and trace ending short of a wall near71.6%,60.4%. Matched attachment
to .local/pipeline/live-route-display-final.png exactly (517x653 native crop).
Private callout-manifest.json and callout-render-input.json reconstruct its
actual saved daily seed/camera; keep those and all future answer/date associations
private. Projection data: callout-projection.json. Markers fall between walls,
so asked whether first means isolated pink wall or connected purple wall. No
answer yet; do not claim a uniquely identified wall from those coordinates.

For the neighbouring upper pair, both targets are approached from their unsupported
back face in the current placement model (facing cosines about-.95 and-.96;
threshold+.035). Absence of that pair is consistent with the model. Separately,
the isolated pink wall's29 eligible incoming centre samples all hit proxies:
18 ordinary meshes,11 race-objective OverlapMesh spheres. Across this map's7
isolated walls, a9-point aperture-safe target grid found19 mesh/brush-clear
samples on3 other walls, representing7 pairs. None on the marked pink wall.
These are diagnostic candidates only; no routes/source scenes were changed.
Private probe: .local/pipeline/probe-charlie.py, probe-charlie.log,
charlie-gaps.json. Rebuilt mesh BVH from cached native assets, at most2 CPUs.

Added RouteExport --inspect-packages=<private-json-path-list> for read-only
default/Blueprint inspection. Built with pinned .NET/CUE4Parse; exported the
race-objective Blueprint to .local/pipeline/collision-audit. Its OverlapMesh
has no serialized BodyInstance/collision profile; parent is native game code.
Absence is unknown, not proof of NoCollision. Do not remove these obstacles or
claim the isolated wall is unreachable without resolving channel/runtime state.
No Steam/game launch, installed edits, host workers or Atlas source edits.

atlas-framed-v9 fixes floating source ends with separate dashed wall tethers.
Solid rays and representative pair selection remain unchanged. connectionTethers
joins existing ray endpoints to corresponding wall centres, deduplicates exact
segments and skips near-zero segments. It is invoked only on already filtered
representatives: no hidden endpoints or reciprocal overdraw. Tethers are diagram
aids, not checked shots or movement. routes.tethers controls them; manifests
declare connectionAnchors=dashed-wall-tethers without changing connection counts.
Blank-clue checks hide both ray and tether overlays. Cameras, crops and source
topology remain unchanged; SG1/Community still withhold all connections.

Validation:24 Node tests passed; RouteExport build succeeded (3 existing
nullable warnings,0 errors). Exact screenshot reproduced at517x653, same six
reveal/raw/pair counts; inspected callout-tethers-final.png. Full57-map render
check passed342 distinct nonblank PNGs with expected raw/pair counts per reveal:
.local/pipeline/check-wall-tethers.mjs, check-wall-tethers.log; captures in
wall-tether-review/review.json. Independently compared all57 sets to v8: same
dimensions/reveal/raw/pair counts; all27 zero-route sets remain byte-identical.

Source0ab132c pushed main. GitHub Actions deployment succeeded:
https://github.com/SGLifers/Portle/actions/runs/47469305130
Release e7f65b85b319a8073baf5e5f reused all57 unchanged sources, ready14/14.
Live .venv/Scripts/python.exe .local/pipeline/verify-live-wall-tethers.py passed:
14 days/84 playable PNGs, auth, saved-round restart, outage retention; all14
manifests declare dashed-wall-tethers, all sets keep fixed crop dimensions and
all84 images lack the compass. Counts unchanged:1072 displayed pairs versus1701
directed rays in current buffer. Actual Linux preview inspected at
.local/pipeline/live-wall-tethers-final.png. Log verify-live-wall-tethers.log;
production health acknowledgement suppressed. System Python lacks tzdata;
use Portle's .venv for this verifier. Started/frozen clues remain unchanged.
Missing-link correctness remains qualified above, not repaired or game-verified.

## One displayed connection per wall pair — 2026-12-04

After the route audit user asked "Whats next?" Proceeded with the recommended
display cleanup as the first concrete step; no gameplay topology or inferred
links added. atlas-framed-v8 adds displayConnections: filter to revealed endpoints,
group unordered wall IDs using unambiguous tuple keys, choose one original
checked ray deterministically, and sort output consistently. Reciprocal directions
and face variants remain intact in source scenes; cached full Atlas graphs also
retain side details. No invented wall-centre connectors, reversed one-way rays,
camera changes, portal changes or new routes. Representative stays stable across
reveals. All57 source scenes are unchanged and can be reused in deployment.

Raw connectionCounts still count inferred directed rays. New private
displayConnectionCounts and connectionDisplay=one-per-wall-pair describe actual
drawn lines. Manifest checks enforce six cumulative nonnegative displayed counts
bounded by the directed counts; old manifests remain compatible. Live verifier
now reports displayed and underlying totals separately instead of calling all
directed rays rendered lines. README/operator docs explain the inference limits.

Validation:23 Node tests passed (representative is an original ray, graph/one-way
direction unchanged, order independent, hidden endpoints excluded, no invented
links, stable reveals, invalid count policies rejected). Full input audit:
15832 directed rays collapse to9912 displayed pairs across30 official maps;
connected-wall sets and320 isolated walls unchanged. Stadium155 becomes101.
All57 real maps rendered342 distinct nonblank PNGs, with per-stage raw and pair
counts independently compared against source edges and reveal sets. Crops stay
constant. Stadium preview inspected. Private log/captures:
.local/pipeline/check-route-display.log and route-display-review/review.json.

Prepared a private correctness backlog, .local/pipeline/route-gap-backlog.json:
320 walls across30 maps with no incident portal-aim rays. None fall below the
current target-size threshold;12 are launch walls,16 horizontal,3 have inferred
movement edges despite no aim edges. Begin with Stadium's7 (none have movement
edges). Next checks: resolve actual portal-shot collision responses/inherited
defaults, sample more source/target placements with aperture clearance, account
for launch behavior, and compare player-observed examples before adding links.
These remain unverified, not proven unreachable. SG1/Community routes remain
withheld. No game launch, other workers or production player data touched.
Source0953d12 published to main. Automatic deployment passed:
https://github.com/SGLifers/Portle/actions/runs/47466627366
Release2955afc861ab431ab25b1106 reused57 unchanged sources and rendered14/14 days.
Live verification passed14 days/84 playable images, authentication, restart and
outage retention. Actual displayed total1072 versus1701 inferred directed rays;
every manifest declares one-per-wall-pair. All14 sets keep fixed crop dimensions,
and all84 captures lack the compass. Actual Linux preview inspected:
.local/pipeline/live-route-display-final.png; log verify-live-route-display.log.
Production health acknowledgement suppressed. Started/frozen puzzles retain
their prior images. This ships display cleanup only; the correctness backlog
above remains unverified and needs targeted source/gameplay evidence.

## Route correctness audit — 2026-12-04

User questioned missing lines and multiple traces between the same walls.
Audited existing graphs/renderer read-only; no runtime, scene, release, player
data, game installation or other repository files changed. Full report/log in
ignored .local/pipeline/route-audit.json and route-audit.log.

The overlay copies Atlas's sampled aim/placement rays (eye near source face to
target wall centre), not authored portal links or complete gameplay travel.
Renderer draws every directed edge as a translucent line with depthTest:false,
without arrows, while importer strips sourceSide/targetSide. Thus reciprocal
directions look like duplicate links.30 official graphs contain15832 traces,
9912 unique unordered pairs;5920 pairs have two traces.5917 are opposite-direction
pairs and3 are same-direction face variants on Bypass. No exact duplicate
segments found.320 walls across those30 graphs have no incident edges even with
all walls revealed. SG1/Community's27 graphs intentionally withhold all routes;
individual clue stages also suppress edges until both endpoints are revealed.

Stadium:54 walls,155 directed traces,101 unordered pairs,54 double-trace pairs,
7 walls without inferred connections. Rebuilt the existing mesh BVH from private
cached inputs and rechecked all155 at original precision plus blocking brushes:
all155 pass. Two rounded stored paths appeared blocked by a race-overlap sphere
bounding proxy; recomputing original eye/target positions resolves both, with
only1-5 micrometre coordinate differences at the proxy boundary. This is a
precision sensitivity, not evidence those gameplay routes are invalid. Mesh
collision kinds/triangle counts matched the cached graph. Six alternative target
samples per isolated Stadium wall did not find extra rays under the same proxy
model; this does not establish in-game unreachability. Private probe script/log:
.local/pipeline/probe-route-gaps.py and route-gap-probe.log. At most2 local CPUs.

Corrected operator docs to call them inferred placement rays and explicitly
separate static consistency from completeness/game verification. Functional
changes were not requested in this question. Recommended next work: choose one
existing checked representative per unordered wall pair for the clue display,
retain direction/side details internally, and separately improve/verify missing
routes. Do not invent links merely to give every wall a line. Asked which map
and clue the user saw for a targeted follow-up; no answer at this milestone.
No live game launch or gameplay validation performed; do not claim the graph
is game-verified based on render/import tests.

## Fixed crops and no compass — 2026-12-04

User requested removing the top-right compass and a smaller crop with a buffer
around every portal wall (shown or hidden) so zoom stays constant. User confirmed
whole-map framing for all categories except Royale and clarified that Royale
also needs the same cropping applied within its local viewpoints. Current
atlas-framed-v7 keeps local perspectives for six Royale maps and whole-map
framing for the other51 sources (Arena, Simulation, Community and all SG1).
No source scenes changed.

New framing.mjs fits actual portal outline points in perspective, retaining the
seeded camera orientation and fitting its distance to full source geometry rather
than the conservative bounding sphere. Every wall participates, regardless of
reveal state. Computes one integer PNG crop with24px padding and uses the same
camera/crop for all six clues. The crop is based on wall geometry, not grid,
travel lines, compass or current visible pixels. Image aspect ratios can differ
between puzzles; dimensions/zoom never change within a set. Recipe axes:false
hides the corner XYZ gizmo; grid and3.5px central red/green axes remain enabled.
No legacy screenshot files, frozen plans or played puzzle snapshots were edited.

Royale uses the same captureCrop helper around all walls chosen for its local
viewpoint, including unrevealed walls. The local camera position/target are
unchanged; distant walls outside that selected area do not expand a local clue.
capturePadding (24px default) controls every category; wholeMapPadding is retained
as a v6 whole-map compatibility fallback only. Outskirts sample1044x564, Sanctum
918x172; thin views intentionally retain only the wall envelope plus padding.

Validation:21 Node tests pass, including independent Three.js projection checks
for frame margins, hidden-wall coverage, stable camera and invalid inputs. All57
real scenes rendered342 distinct nonblank images. Twelve seeds per source
scene (684 plans) passed hidden/shown wall bounds checks. All six PNG dimensions
match within each map; counts/final wall and connection coverage complete.
Pixel checks on all342 images found zero compass-blue pixels and no cropped
portal faces (minimum solid-portal margin24px; geometry buffer24px with integer
rounding). Stadium, Forest of Fades and cropped Outskirts previews inspected.
Logs/captures stay private: .local/pipeline/check-framing-v7.log,
check-framing-v7-pixels.log and framing-review/review.json.

Initial v6 source02a3a99 was published and deployed before the user clarified the
Royale crop: https://github.com/SGLifers/Portle/actions/runs/47461037822
Release548c8130e2c475caa8b68cd2 rendered14/14 days and passed live authentication,
84-image playability, restart/outage retention, fixed dimensions/no-compass checks;
health acknowledgement suppressed. Logs: verify-live-framing.log. v7 source
e3b1c82 published and deployment passed:
https://github.com/SGLifers/Portle/actions/runs/47461901805
Release6aa1b6ef2d6210de3f2cfb24 reused57 sources and regenerated14/14 future days.
Live verification passed authentication,14 days/84 playable images,1701 rendered
connections, restart/outage retention, identical dimensions across all six clues
for every day, all14 sets cropped, and zero compass pixels in all84 images.
Actual Linux output inspected: .local/pipeline/live-framed-v7-final.png.
Dead letters empty. Production health acknowledgement suppressed; this does not
prove hosted bot activation. Log: verify-live-framing-v7.log.
Existing sync can import future
captures without a bot restart; old/started puzzles intentionally retain images.

## Splitgate 1 category and sources — 2026-12-04

User requested a new SG1 category using installed local maps/game files. Found
Steam's Splitgate/PortalWars installation (app677620, build19721435). No game or
Steam launch, process attachment, installation changes or other workers touched.
Offline archive read succeeded with a locally verified key kept only in ignored
.local/pipeline/sg1/key.txt. Do not print or commit it. Exploratory key candidate
and dump tools/files stay private; no key-finding code is part of the feature.

New SG1Export project references the existing pinned CUE4Parse/.NET checkout;
GAME_UE4_27 reads this build's meshes correctly. GAME_Splitgate's old LOD override
fails on this build. Exporter and prepare_sg1.py pin executable SHA256
2f41c2a30ba4dec8b287949852782dfb1595fb72c0a7b165162d6ff18b03cd60.
Globals/Maps supplies22 default-selectable maps:14 arena and8 Simulation
(Alpha-Hotel). India/Juliet exist as packages but are absent from the playable
table. Excluded QA blockouts, utility/tutorial levels and Forge templates.
Never invent a roster from arbitrary packages. Public names only are added to
map_names.json with SG1 category and MAP_SG1_ IDs. Canonical names end (SG1),
with SG1 NAME / Splitgate 1 NAME aliases; existing bare Stadium resolves to SG2.
Full answer list58; automated-enabled57 (!Jump Party Sick still lacks source).

Extractor follows178 always-loaded packages, native PortalWall/Circular/Cube
ancestry, inherited Mesh components and actual transforms/mesh data. It writes
vertices/indices and authored tangent-Z normals; do not infer physical facing
from Unreal triangle winding. prepare_sg1 finds the largest principal authored
front plane for rectangles/circles, all six native cube faces, applies streamed
and actor quaternion/scale/centimetre transforms once, and atomically merges22
scenes/1514 portal surfaces into the existing index. Original35 source checksums
were compared and preserved exactly. Sources, keys, game metadata and captures
remain ignored/private. SG1Export builds successfully; existing shared-reader
NuGet audit warning remains outside this repo; the new project directly pins
Microsoft.Bcl.Memory9.0.14 like the existing wrappers.

SG1 collision/travel connection validation is incomplete. Routes are explicitly
withheld-incomplete-collision with no edges. Renderer/deploy exception requires
SG1 namespace, exact /Game/Maps/<ID-suffix> root and executable/export hashes;
cannot suppress original SG2 checks or smuggle guessed connections. atlas-local-v5
uses local perspectives for14 SG1 arenas, whole-map views for8 SG1 Simulation
maps, and preserves all existing category strategies. Current daily plans and
played puzzle images remain frozen; SG1 enters newly allocated dates later.

Discord's current embed/View layout has five rows, so five simultaneous map
selectors would leave no clue controls. Asked an optional UI choice; continued
with the stated default: keep four current menus and add explicit SG1 maps button
opening a22-option SG1 dropdown. SG2 / Community maps returns. Switching is free,
keeps clue/history/projection, and is not inferred from the hidden answer. All
callbacks preserve map_group; restarting/reopening defaults to the current group.
Add the switch after mode-specific buttons are removed: finished manual boards
then have exactly five buttons on row4. Existing ownership/actual ephemeral
recipient checks guard switching and all clue/turn actions. No live Discord test.

Validation:198 Python tests OK (195 passed,3 private-asset skips),16 Node tests
passed. Tests cover qualified names, native normals/six cube faces, streamed
transforms, wrong build/ancestry/missing level rejection, source provenance,
free/private group switching and guesses/skips/review, all finished row limits,
SG1 scheduled import/restart/privacy and frozen images. All22 real maps produced
132 distinct nonblank images; sixteen day seeds per arena passed planning.
Stadium preview visually inspected. Logs: .local/pipeline/sg1/tests-final.log,
check-render.log, review/review.json, build-final.log. Manual AWS deployment
succeeded with all57 verified sources and14/14 ready days, release
c501937b11b8f2600dbdfc4a; log deploy.log in the same directory. Sourceb901d72
published to main. Automatic deployment succeeded:
https://github.com/SGLifers/Portle/actions/runs/47459587067
Release40f12cf33ad1424072c834f1 reused57 sources and rendered14/14 future days.
Read back and checksum-verified all22 SG1 scenes/1514 surfaces against the tested
local inputs and active configuration. Original plans still contain existing
maps; no SG1 day was fabricated or rescheduled for testing. Full live import
verification passed authentication,14 days/84 playable images,1019 existing
rendered connections, restart and outage retention. Dead letters empty.
Logs: verify-sources.log and verify-live.log in .local/pipeline/sg1. Production
health acknowledgement was suppressed. Hosted bot still needs source/default
catalogue update and restart for the SG1 menu; no live Discord connection was
made. Existing host activation/timezone/alert recipient status remains below.

## Local Arena/Royale perspectives — 2026-12-04

User requested smaller areas viewed from within maps because whole-map portals
were too small. Applied to Arena and Royale (24 maps); optional scope question
had no answer while implementation proceeded with this stated assumption.
Simulation and Community keep the existing strategy. atlas-local-v4 adds
local-views.mjs: seeded portal-facing, near-level cameras inside horizontal
source bounds, a35m local radius,9-36 selected walls, and six cumulative reveals
from a fixed camera. The final clue completes only that area. Future day seeds
vary the local area/viewpoint. This is a portal-only perspective, not verified
player navigation or a camera tested against full environment collision.

Planner projects complete wall outlines with frame margins, requires12px minimum
short-side and24px median, and filters walls entirely occluded by selected portal
faces. It searches all eligible anchors, not a random subset that could miss
viable Sanctum viewpoints. Unsuitable maps fail instead of reverting to tiny
whole-map views. Grid/axes center on the local area. Actual checked travel edges
still require both endpoints revealed; Community route withholding unchanged.

Private manifest wallCount is selected-area coverage; sceneWallCount retains the
true source total. framing/medianPortalPixels record quality without putting
source identities/coordinates on player boards. Old manifests remain compatible.
Versioned release activation preserves current/frozen/started puzzles and plans.

Validation:189 Python tests OK (186 passed,3 private-asset skips),15 Node tests
passed. Real render check passed all35 source maps/210 distinct nonblank images,
including24 local maps plus11 unchanged Simulation/Community maps. Twelve day
seeds per local map passed planning (288 plans). Local sample counts9-20, median
portal short sides36-96px. Stadium, Outskirts and Sanctum previews visually
inspected. Logs/tests/captures under .local/pipeline/check-local-views.log,
tests-local-views.log and local-views-review/review.json; proprietary data private.
Sourcec070ce4 published to main. Automatic AWS deployment passed:
https://github.com/SGLifers/Portle/actions/runs/47456100817
Release023c4f8aa525ad0875387f68 reused35 source scenes and rendered14/14 future
days. Live check confirmed9 local views in that buffer with the other maps using
whole-map framing. Actual Linux Lambda preview downloaded/checksum verified and
visually inspected: live-local-first.png/live-local-final.png under .local/pipeline.
The Royale sample shows19 of591 source portals at47px median short-side size.
Full import verification passed authentication,14 days/84 playable images,
1019 rendered connections, restart and outage retention. Dead letters empty.
Logs: verify-live-local.log and verify-live-local-views.log. Disposable validation
suppressed production health acknowledgement; no hosted Discord session was used.
Bot's existing optional sync receives future updates without restarting; actual
host activation/timezone/alert recipient remain separate unresolved items below.

## SpinGate Community maps — 2026-12-04

User requested ICESmoke maps/new Community dropdown, then clarified all nonofficial
maps in SpinGate. Authoritative list read from djcowchaser/SpinGate app.js
(blob6a7509fc02f04b2d5f14ecd6bb77b05ebdf080cc): five ICESmoke maps plus
!Jump Party Sick. Added all six answers (36 total) and a fourth alphabetical
Community select. Four selectors use rows0-3; all clue controls/Share use row4.
Completed manual boards have four buttons in that row and remain within five rows.
Map ownership/privacy and callbacks are unchanged and tested across all categories.

Names: Forest of Fades, Halls of Torment, Arena of the Dammed, Planetary Fortress,
Temple of Abaddon, !Jump Party Sick. SpinGate's Template of Abaddon spelling and
Arena of the Damned remain accepted aliases; share codes also resolve for the
five known saves. Category/creator/shareCode metadata is preserved by Catalog.names.

Read-only inspection found ICEsmoke saves in the installed game's Saved/Cloud/
CloudSave/MapCreator folder. Five match SpinGate; Fractrued Falls Arena is cached
but not in SpinGate and is excluded. ZIP info.json confirms creator/name; actual
World.cf1047 JSON gives actor descriptor IDs and saved transforms. No embedded
screenshots used as geometry. Native portal actors are identified by resolved
GF1047PortalWall ancestry and real mesh bounds, not decorative mesh names.
New CommunityExporter.cs extracts descriptor/class/mesh prototypes using pinned
CUE4Parse. prepare_community.py validates creator/name/code, applies quaternion/
scale/centimetre transforms and the mesh's true front-face pivot, then atomically
merges five sources into .local/pipeline/scenes-routes/index.json (35 sources).
Portal counts: Forest70, Halls65, Arena57, Planetary56, Temple53;301 total.

Custom Lab runtime construction/collision is not fully verified. Their route
status is explicitly withheld-incomplete-collision with empty edges; no invented
connections or false collision validation. Renderer exception requires Community
ID namespace, matching source root, save/world/prototype checksums and no edges.
Original official route validation remains strict. Manifests expose private
connectionValidation metadata. Source and operator docs clearly state this limit.

!Jump Party Sick has no matching local save, including a full cached ZIP-header
scan. Asked for a share code; user reiterated including all maps but supplied no
source/code. Its answer entry is present and explicitly automatedClues:false.
It cannot enter automatic rotation without actual source data; six manually
published screenshots can make it eligible for the manual-library workflow.
Do not fabricate geometry or pick another map as a substitute. Current source
coverage35 is intentional; deploy preflight requires all automated-enabled IDs.

Validation:188 Python tests OK with3 private-asset skips (185 passed), ten Node
tests pass. Tests cover Community aliases, real pivot math/rotation/mirroring,
creator/descriptor rejection, withholding provenance, all four menus, callbacks,
row limits, sharing, ownership and Community scheduled import/restart persistence.
All five real maps rendered30 distinct nonblank images; previews inspected.
Logs: .local/pipeline/tests-community-final.log, check-community.log;
captures/review.json under .local/pipeline/community-review. Original game files,
CloudSaveManifest, cached saves and other repositories were never changed.

Initial manual AWS deployment succeeded with35 sources/14 ready days, release
60e9a6f835a29b9039405369, through existing sgl-admin-sso CLI temporary credentials;
log .local/pipeline/deploy-community.log. Source3216c85 published to main;
Actions deployment succeeded: https://github.com/SGLifers/Portle/actions/runs/47454283284
Release29e1ae9049f6d7f92b73c5fd reused35 sources, including all five Community
scenes, and rendered14/14 ready days. Live import verification passed for14 days,
84 playable images and8827 rendered connections, including authentication,
restart and outage retention. It suppressed production health acknowledgement;
this is not evidence of hosted-bot readiness. Log: verify-live-community.log.
Existing daily plans
must remain frozen; Community answers enter newly allocated dates beyond the
fourteen-day buffer. Hosted bot needs source/default catalogue update and restart
for the new menu; no hosted UI access or live Discord session was available.
All proprietary saves/prototypes/render images remain ignored/private, not Git.

## Restored travel connections and bold center axes — 2026-12-04

User clarified routes means the earlier travel connections and requested bolder
central axes. Restored Atlas's portal-edge overlay (approach/aim position to the
destination wall), using its existing FeatureExporter/compile_scene/finalize
pipeline against the read-only installed game. No Atlas tracked code, game files
or workers changed. Installed executable hash independently matches the pinned
reader; new preparation also checks the build. Use Python -X utf8 on Windows.

New RouteExport wrapper and prepare_routes.py stay in Portle. Temporary meshes
and full graphs stay ignored under .local/pipeline/routes. Source imports check
root, complete enabled portal set, transforms/sizes, geometry/streaming/brush
coverage, then copy only portal connection segments/provenance. All30 maps:
4241 authored walls,15832 directed portal connections. Asset collision checks
are not live-game measurements. Both endpoints must be revealed before an edge
is drawn. Walking/jump estimates, map labels and instructions are omitted.

Native WebGL lines were fixed at one pixel. Clip-space stroke quads now draw
3.5pixel central red/green axes with dark borders. Grid no longer writes depth,
avoiding dotted axes. Quality checks exclude all guides and route lines.
Real Stadium renders inspected:54 walls, final155 portal connections; successive
clues show0/4/20/57/103/155 connections. Preview: stadium-routes-final/review.json
under .local/pipeline. Invisible portals still fail rendering with guides and
actual routes enabled.

Validation: Python183 tests OK with3 skips (180 passed), nine Node tests passed.
All30 real scenes rendered180 distinct nonblank PNGs with exact final portal/
connection coverage. Logs: tests-routes-full.log, check-route-maps.log and
routes-review/review.json under .local/pipeline. No live Discord or production
DB access. Long-running preparations/render checks have finished successfully.
Large graphs used bounded CPU affinity; Outskirts/Sanctum prefetch used isolated
caches and atomically published completed graphs. Total at most4CPUs.

Source milestone56a1a9b committed locally. Prepared route-enriched inputs in
.local/pipeline/scenes-routes. Manual deployment using sgl-admin-sso cached
process-local temporary credentials succeeded: release8b27cf028d00bfa133f04619,
30 source maps and14/14 ready days. This initial upload preceded GitHub push;
CI can now reuse the new inputs. Deploy preflight rejects incomplete rosters or
route-enabled recipes paired with old surface-only scenes.

Source published to main throughf626ffd. Automatic Actions deployment passed:
https://github.com/SGLifers/Portle/actions/runs/47448569433
Release9fddf717443819c008620660 reused all30 enriched inputs and regenerated14/14
days. pipeline/verify.py --strategy atlas-progressive-v3 --expect-connections
passed for14 days/84 playable images and8827 rendered connections in that buffer,
including authentication, six turns, restart and outage retention. Dead letters
empty. Logs: verify-live-routes.log and deploy-routes.log under .local/pipeline.

Actual Linux Lambda output retrieved, checksum verified and visually inspected:
.local/pipeline/live-route-preview.png. It shows Stadium's155 connections and
solid bold axes; pixel checks found3323 red-axis pixels and3173 green-axis pixels.
Private validation script/log: live-route-preview.py/log in that directory.
Published source audit passed: no deployment secrets, raw assets or runtime files.

Old releases, today's frozen puzzle, host settings/timezone and player data are
preserved. Production host activation/timezone and SNS subscriber remain unresolved
as before; disposable validation deliberately suppresses host-health ACKs.

## Reference styling and route request — 2026-12-04

User requested axes/colors like a supplied Blender screenshot, plus "portal
routes." Implemented atlas-progressive-v2 with charcoal background, gray major/
minor grid, red/green ground axes and camera-aligned XYZ corner indicator. Pink
front/purple back faces follow source normals. Corrected triangle winding after
the Unreal-to-Three Y/Z swap for consistent colors on walls and floor portals.
The guide plane is recentered below map bounds and prints no coordinates.
Guides are hidden during portal visibility checks, preventing decorative grid
pixels from hiding a failed clue. Camera selection and six-clue reveal groups
remain the same. No Discord board or data changes.

Seven Node tests pass, including vertical/horizontal/reversed normal winding
and guide coverage. All30 real scenes rendered180 distinct nonblank PNGs with
complete final coverage: .local/pipeline/check-all-style.log. Real Stadium
captures visually checked: .local/pipeline/stadium-style-final/review.json.
Deliberately invisible portals with grid/axes enabled still fail rendering;
private check script .local/pipeline/style-quality.mjs passed.

At this milestone "routes" was awaiting clarification; the later request above
confirms travel connections. Existing private minimal scenes contained nodes only, no
edges, and this Atlas checkout has no compiled scenes/route graphs. Inspected
Atlas's collision-checked edge generation: cannot infer valid travel from node
positions alone. Do not fabricate connections or claim routes are rendered.
Portle surface outlines remain enabled. Route changes await clarification/data.

Style source55cdc73 published to main. Automatic AWS deployment passed:
https://github.com/SGLifers/Portle/actions/runs/47439598406
Release3672742c378c14d1b5769b0c regenerated14/14 days. Existing/frozen puzzles
retain their prior images. Host activation/timezone and alert subscriber from
the earlier rollout remain unverified. Live import verification passed for14
days/84 images, including authentication, six-turn gameplay, restart persistence
and outage retention: .local/pipeline/verify-live-style.log. Production host
health was intentionally not acknowledged by this disposable validation run.

## Automated clue pipeline — 2026-12-04

User authorized implementation, testing and AWS deployment. Their corrected
account name was `sgl`; the configured matching profile is `sgl-admin-sso`,
account 976677006131, us-east-1. Added an independently deployed Node/Chromium
renderer using real portal-only scene data and the Atlas camera/group planner.
All thirty source scenes match the prior raw counts; screenshots contain only
portal shapes, without labels, geometry, IDs or filenames revealing the map.
Source scenes and generated images stay private under ignored `.local` and S3.
No game launch, game/worker modification, live Discord connection or sends.

`PortleCluesStorage` and `PortleCluesPipeline` deployed successfully. SQS workers
have rendered the fourteen-day buffer starting 2026-12-05. S3 missing-key handling
initially failed because ListBucket was absent; corrected and verified live.
Daily06:00 and hourly schedules use America/Los_Angeles. Private bearer-auth sync,
immutable manifests/images/plans, versioned source scenes, retries/dead letters,
producer/host buffer metrics, seven/three-day alarms and SNS topic are deployed.
Today is frozen before release activation; future versions regenerate future days.
No SNS notification recipient has been supplied, so alarm delivery needs a
confirmed subscription. See docs/AUTOMATED_CLUES.md for operator instructions.

Bot imports into an additive scheduled_clues table and existing immutable image
storage, without touching manual drafts/published packs. It checks six distinct
PNGs, hashes, size/identity/timezone, and commits only complete validated sets.
Startup and fifteen-minute imports retain old working sets on failure; existing
daily snapshots survive new releases, restarts, and fallback. Practice stays on
published manual sets. Optional URL/token settings enable this; manual is still
the default. No production player DB/library was used in these tests.

Validation: Python179 tests, OK with3 private-asset skips (176 passed), plus5 Node
planning/authentication tests. All30 real maps rendered locally:180 distinct,
nonblank PNGs with complete final wall coverage (.local/pipeline/check-all.log).
Live AWS endpoint tested for absent/wrong-token401;
all14 days/84 images downloaded into disposable storage and played through six
turns, with restart and simulated-outage retention verified. The live verifier
deliberately suppresses host health ACKs: production bot activation is not proven
by these local tests. Private host settings: .local/pipeline/hosting.env. Preserve
the established bot timezone; resolve any mismatch before enabling the pipeline.

Source published to main (implementation51fad95, deployment fixd0a24e9). GitHub
OIDC subjects here include immutable owner/repository IDs; corrected the role's
trust to the exact observed CloudTrail subject and main branch, without widening
trust. Bounded future auth retries to120seconds. Actual Actions deployment passed:
https://github.com/SGLifers/Portle/actions/runs/47437991898
It installed releasee2ce84bd60985534570803e7 and regenerated14/14 days. Repeated
live import/play/restart/outage checks against that release passed; dead-letter
queue empty. Local logs: .local/pipeline/verify-live-final.log, tests-full.log.

The hosted bot still needs new source/private env settings and one restart. No
browser surfaces were available to inspect Bisect. Asked the operator to confirm
the existing host timezone; this remains unresolved. Do not silently shift the
live bot's rollover. HostReadyDays is intentionally unacknowledged until the
real host syncs; producer metric is14. CloudWatch's initial missing-data alarm
state may lag the completed buffer for its two hourly evaluation periods.
No alert subscriber configured. Future renderer-only updates deploy independently
and auto-import after host activation. The local public deployment.json describes
the operator's initial deployment; the GitHub run/API represent the newer release.

AWS CLI cached role credentials remained valid while the underlying SSO token
had expired; used process-local exported temporary credentials for SDK operations,
without printing or persisting them. Future operator SDK deployments should
refresh SSO normally. No production credentials or generated assets were committed.

## Automatic results across shared servers — 2026-12-04

User requested default-on result posting to all shared servers with individual
and server opt-outs. Added completion fan-out across the bot's installed guilds,
with REST fetch_member verification and permissions for the destination member
and bot. Additional servers require an enabled configured results channel; no
arbitrary/system channel is selected. The finishing server keeps its existing
local channel fallback. The channel-selection preference was asked; no response
was received during implementation, so the documented configured-channel default
was used. No privileged Members intent or reading ordinary messages required.

New private commands: /portle autopost enabled:false (global), with
server_only:true for the current server; /portle serverautopost enabled:false
for server administrators/owners. Defaults are on, global opt-out takes priority,
and both preferences persist in additive SQLite tables. Server automatic disable
needs no configured channel and leaves explicit /portle share available. Existing
/portle results enabled:false blocks all individual posts in its configured
server. Preferences and config are rechecked transactionally at reservation.

Reuses durable per-user/puzzle/server reservations for all sends: no duplicates
across manual/automatic attempts, resets, replays or restarts. Never retries
pending/uncertain delivery automatically; definite rejection still requires an
explicit manual retry. Legacy global tombstones remain respected. Destination
failures are isolated, with up to four concurrent remote checks/deliveries per
completion and sanitized diagnostics. A crash partway through can leave unattempted
destinations; there is no automatic backfill or startup sweep. Changed thread
preflight to Send Messages in Threads where applicable. Practice stays private;
only the current day's completed daily (wins or losses) is eligible.

Validation: full offline suite170 tests, OK with3 private-asset skips (167 passed),
.local/tests-autopost-full.log. Added13 tests for default delivery to multiple
servers, current membership and permission guards, user/server opt-outs, persistence,
manual retry, fail isolation, concurrent/restart deduplication, late config changes,
losses, old/foreign/practice/legacy rejection and private/admin command controls.
Updated command schema to13 subcommands. No live Discord sends, production data,
credentials or host operations. Publication follows the existing Portle GitHub
push authorization; hosted stop/start and live checks remain separate.

## Reverted guessing emphasis — 2026-11-23

User preferred the previous implementation and requested a revert. Reverted
09c37df: restored category-first menu labels, original board instructions and
Reveal more / skip on the clue-navigation row. Arena/Simulation/Royale menus
and the existing flushed startup marker remain. All 46 offline Discord tests
pass. Publish as a new commit without rewriting Git history; hosted restart and
reopening the board are required to pick up the restored UI.

## Source publication — 2026-11-23

User explicitly authorized pushing the local changes to GitHub. Fetched origin
and verified main still matches the reviewed base 6763f1a. Publication targets
origin/main and includes the three category dropdowns, Windows compatibility,
tests and documentation. Author identity uses the authenticated GitHub account's
no-reply address for this commit only; no global Git settings are changed.
The latest full suite passed 157 tests with three private-asset skips, and staged
whitespace checks passed. No credentials, player databases, clue libraries,
private screenshots or runtime logs are included. This source update does not
itself restart or verify the hosted Discord bot. Earlier uncommitted/local-only
notes below describe the state before this publication request.

## Three map category dropdowns — 2026-11-22

User authorized replacing map pagination with Arena, Simulation and Royale
dropdowns. Board now shows all three, alphabetically sorted, with 18/6/6 names
in the bundled roster. Royale: Drought (MAP_Erosion), Fracture, Glacier, Inferno,
Outskirts and Sanctum. Classification lives in the Discord UI, leaving catalog
revisions, daily selection and frozen snapshots unchanged. Removed map page
controls; selecting an option still immediately submits a guess. Empty categories
stay visible/disabled; all menus disable after completion. Three select rows plus
clue controls and Share results fit Discord's five-row message layout.

Updated board/help copy and operator instructions. Offline Discord tests cover
full roster coverage, each category's guess callback, restart filtering, empty and
finished menus, component limits and fail-closed privacy checks for every menu.
Full suite: 157 tests, OK with three private-asset checks skipped; log
.local/tests-three-dropdowns.log. No live Discord send, hosted deployment or push.
Changes remain local/uncommitted; Git author email is not configured here.

## Windows local reproduction and review — 2026-11-22

This checkout was cloned from SGLifers/Portle at
6763f1ac686671ce4a662efd553fb685730a917c into the Windows Splitgate workspace,
on branch codex/local-repro-review. See LOCAL_REVIEW.md for findings, setup,
validation and runtime paths. Local compatibility changes add Windows library
locking, Windows timezone data and a PowerShell editor launcher. No upstream
push, live Discord connection, credentials, existing clue data or hosted edits.
The empty editor is running on loopback port 8742; .local/editor.pid and logs
record this checkout's process. Historical Linux process notes below do not
describe this Windows clone. Thread-specific result permissions remain an open
review finding.

## Outcome and user intent

The user requested a separate Wordle-style Discord game: identify a Splitgate arena
from portal placements, with more portals revealed after each wrong guess. The
implementation is complete locally, with a playable browser preview and an offline
validated Discord bot. **Discord is not connected**: no bot token was supplied,
requested in chat or searched for. Activation requires the user's application,
server installation and a token entered locally. See DISCORD_SETUP.md.

An optional preference question offered daily per-player, shared channel, or both.
No answer arrived during development. The implemented default is a shared daily
map with private per-player progress, plus unlimited practice. Do not silently
change this to a shared competitive channel round.

## Repository and boundaries

- Repo: `/home/lambchopper67/Documents/ChatGPT/Splitgate/Portle`
- Branch: `codex/portle`; independent Git repository, no remote configured.
- Initial milestones: `14734a6` core rules, `bfb98d6` Discord and local playtest.
  Use `git log` for the final verification/documentation commit.
- Atlas: `/home/lambchopper67/Documents/ChatGPT/Splitgate/PortalAtlas`, read-only.
  Its configurable cutaway work is already separate and committed (`3ba60e6`).
- Do not modify/start/stop SplitgateHost, extraction workers, the game installation
  or the Atlas server. Do not launch the game. At most four CPUs for this work.
- Keep extracted assets, coordinates, SQLite progress, IDs, credentials, generated
  images and `.venv` out of Git. No publication or hosting registration was done.

## Running local services

Portle browser preview is left running at **http://127.0.0.1:8742**, loopback only.
At handoff its PID is **1195964**. `.local/preview.pid` records the current PID;
`.local/preview.log` is its log. It runs this checkout's `.venv/bin/python -m portle
preview --port 8742` as a detached subprocess. Verify `/proc/<pid>/cwd` and command
line before stopping a process, as PIDs can be reused. Restart only Portle if code
changes; it does not have hot reload. Preview progress persists separately in
`.local/preview.sqlite3`.

The existing Atlas continues at http://127.0.0.1:8741; it was not restarted. Its Git
checkout was clean at verification. The preview browser tab is a deliverable and
is left on practice clue 5, showing 16 portals. Opening/reloading the page starts
or resumes the daily. The preview cookie's daily is still playing at clue 2 after
one QA skip. A completed practice loss is also saved but does not affect stats.

Screenshot: `.local/portle-preview.png` (full desktop page, practice, no answer).
Screenshot and all preview state are intentionally untracked.

## Setup and operation

```bash
cd /home/lambchopper67/Documents/ChatGPT/Splitgate/Portle
./setup.sh
.venv/bin/python -m portle doctor
.venv/bin/python -m portle preview --port 8742
```

The existing isolated `.venv` uses Python 3.12.14 and contains the pinned direct
dependencies `discord.py==2.7.1`, `Pillow==13.0.0`, `python-dotenv==1.2.4`.
`setup.sh` accepts `--source` for an alternate Atlas scene directory. First setup
can use `PORTLE_PYTHON=/path/to/python3`. It never changes the source exports.

For Discord, edit a private local `.env` based on `.env.example`, then `./run.sh`.
Use one bot process per database. Guild-only slash commands need `bot` and
`applications.commands` scopes. Channel permissions: View Channels, Send Messages,
Embed Links, Attach Files. No privileged intents, Administrator permission,
message-content reading or public HTTP endpoint are needed. Keep the Discord
Interactions Endpoint URL empty; this bot uses Gateway interactions.

Default daily timezone: `UTC`; configure `PORTLE_TIMEZONE` before production play.
Optional `DISCORD_GUILD_ID` syncs commands to one development server; otherwise
commands sync globally. `PORTLE_CATALOG` and `PORTLE_DATABASE` override production
paths. Shell environment variables take precedence over `.env`.

Production files default to `data/catalog.json` and `data/portle.sqlite3`. SQLite
stores the installation seed, daily snapshots, player IDs, guesses, event IDs and
guild participation. Retain it to preserve schedules/stats. Use SQLite backup or
stop/checkpoint before copying; never casually copy a live WAL database.

## Data and rules

Real source: `../PortalAtlas/data/scenes/MAP_*.json`. Imported **23 maps with 3,366
enabled portal placements**. Of the 25 arena/training exports, Training (50 walls)
and HangmanR3 (16 shared zone walls) are excluded. Shared Ozone/Graffiti libraries
and creative/biome/simulation assets are also excluded. Coordinates, normals,
right/up vectors, shapes and aperture dimensions come directly from the exports.
Catalog data is private and ignored; rebuilding needs those exports. Test-only
synthetic fixtures are isolated from the actual playable catalog.

Rules: six guesses, clues reveal 1/2/4/8/16/all portals. A miss or skip advances one
turn; invalid/repeated map names do not. Correct guesses finish immediately;
six misses/skips lose. Finished rounds reveal the answer and full layout. Top and
isometric views are free, using the same portal subset. A consistent frame covers
the full portal layout. First clues are intentionally sparse. No textures,
meshes, map labels or screenshots are used as clue inputs.

Each installation shuffles its map pool using a private stored seed and cycles
through all maps before repeating; daily portal order also uses a seed. Selection
spreads later clues across real placements using farthest-point distance. Daily
snapshots freeze map/order/catalog revision, surviving restarts and imports.
Different installations have independent schedules. Midnight rollover closes
unfinished previous daily rounds. Practice is separate and does not affect stats.

Stats count completed daily games. Daily progress is global per Discord player
across servers; leaderboards show overall daily stats for people who started a
game in that guild. Only explicit Share actions post public, spoiler-free scores.

## Implementation map

- `portle/catalog.py`: import/filter/validate real scene data; normalized map names
  and aliases (including Foregone/FD and Ozone). Catalog format version 1.
- `portle/game.py`: pure rules, nested reveal counts, safe public DTOs, share text.
  No hidden answer, map ID, raw coordinates or source names in active client DTOs.
- `portle/store.py`: transactional SQLite, ownership, frozen snapshots, persistent
  daily/practice rounds, stats, leaderboard. Version checks and interaction event
  IDs protect against concurrent/stale/replayed submissions. Database mode 0600.
- `portle/render.py`: Pillow 1100×760 PNGs of real apertures in top/iso view. Generic
  attachment name, no answer in active image text or PNG metadata. Newly revealed
  portals are amber; earlier portals mint. All layouts use actual coordinates.
- `portle/bot.py`: `/portle` group with play/practice/guess/stats/leaderboard/share/
  maps/help. Private ephemeral board with Guess modal, Skip, Projection and Share
  buttons. Acknowledge interactions before rendering PNGs on a worker thread.
  Importing this module never connects. Allowed mentions disabled.
- `portle/preview.py`: loopback-only HTTP server, allowlisted static files, Host/
  Origin validation, random HttpOnly/SameSite cookie, private ownership and
  no-store responses. Private catalog/database files cannot be served.
- `web/`: responsive dark mint UI, real clue PNGs, map datalist, progress/history,
  result copy and local daily stats. No active solution in page/API payloads.
- `portle/__main__.py`: import-assets, doctor (offline), bot, preview, render-sample.

## Validation completed

`./setup.sh` reran successfully: 23 maps / 3,366 portals. `doctor` generated the
eight-command schema with SDK 2.7.1, UTC, `tokenConfigured: false`, and
`networkConnectionAttempted: false`. Running `./run.sh` without a token exited 2
with the intended local configuration message and made no Discord connection.

**37 tests passed** with `.venv/bin/python -m unittest discover -s tests -v`
(6.35 seconds in the final full run):

- 19 game/store tests: turn limits, correct/final wins, aliases, invalid/duplicate
  guesses, shared puzzle/private progress, four-worker concurrency, replay/stale
  protection, restart, rollover/timezone, frozen catalog changes, practice, streaks
  and map cycle coverage. An early win's public turn label is verified as 1/6.
- 9 preview HTTP tests: anonymous DTOs/images, cookie ownership, invalid guesses,
  progressive/stale image handling, loss/answer/share behavior, Host/Origin guards,
  malformed actions and private-file denial.
- 6 mocked Discord interaction tests: command schema/minimal intents, private
  deferred board, anonymous attachment, owner check, skip edits, free projection,
  finished controls and explicit public sharing.
- 3 real-asset tests: all imported portal values match source exports, actual
  aperture corners are finite, and all **46** full-layout PNGs (23×2 projections)
  render with no metadata spoilers and below 2 MB.

`node --check web/app.js` passed using the bundled Node executable at
`/home/lambchopper67/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node`.

Browser QA through the in-app browser: loaded real PNGs; invalid answer used no
guess; skip increased clue; projection was free; typed answer survived projection
switch; six skips showed answer/full layout and disabled play; result copied
without answer; practice left daily stats unchanged; daily resumed after reload
and preview restart. Checked 390×844 mobile layout: no horizontal overflow.
Desktop full-page screenshot saved; no browser console errors/warnings observed.

## Remaining activation checks and limits

The code is ready for a user-configured bot. Live Discord connection, actual
ephemeral image delivery, permissions, slash-command propagation and modal board
updates have **not** been tested against a real application. Follow
DISCORD_SETUP.md's server checklist after configuring the token locally. Do not
claim a live bot is running based on offline mocks or the browser preview.

Buttons expire after 15 minutes and after bot restarts. `/portle play` reopens the
persistent daily. Practice state is stored, but old practice boards have no resume
command; start another `/portle practice`. No automated daily channel posts,
notifications, production hosting/service installation or shared-channel game
mode were requested or enabled. Changing catalog/timezone can alter future daily
puzzles; retain the private production DB and seed.

## Latest request — manual screenshot clues (complete, 2026-11-03)

The user explicitly changed the clue source: they will capture screenshots in
Portal Atlas and Portle should expose those images. They also authorized Atlas
portal hiding controls. This supersedes the older generated-clue-only and
Atlas-read-only assumptions above. AGENTS.md has been updated accordingly.

Manual mode is now the CLI default (`PORTLE_CLUE_SOURCE=manual`). It uses the
tracked names-only roster `portle/map_names.json`, requiring no Atlas geometry or
game installation. The legacy generated renderer remains available only through
explicit `PORTLE_CLUE_SOURCE=generated`; there is no silent fallback. Legacy
rounds remain in SQLite and manual rounds/stats use a separate puzzle namespace.

`ClueLibrary` stores private drafts and immutable published sets under ignored
`data/clues/`. Six screenshot slots per map. Uploads are validated, preserve pixel
dimensions/orientation, normalize to PNG and strip metadata. No cropping, resizing,
annotation, inference or generated clues. Draft changes do not alter published
images, and publishing freezes six content hashes into future puzzle snapshots.
Earlier snapshots keep old files even after republish/unpublish. One published
map is enough to play; the full names roster remains valid for guesses.

Added loopback-only `/manage` authoring UI and allowlisted editor API with same-
origin/Host guards plus a per-process editor mutation token. This editor is for
the local installation owner; it is not a publicly authenticated admin service.
Player image URLs still enforce round ownership/version and unlocked clue index;
public round DTOs omit answer, image hashes, source paths and original filenames.
Discord and browser both display the same normalized screenshot bytes and support
reviewing already revealed clues without spending a guess. Manual boards have no
top/isometric projection controls; images are shown as authored.

Current real preview restarted as PID1418589 at localhost8742, same private preview
DB but new manual puzzle namespace. The real manual library is empty: no user
clues were invented or published. It should show the empty/setup screen linking
to the editor. Bot remains disconnected; no credentials requested/searched for.
Atlas remains at localhost8741, with visibility controls committed separately.

Final validation: **54 tests passed in7.935s**, including legacy37 checks, manual
library/store/HTTP and Discord screenshot cases, parallel upload preservation and
manual/legacy stat separation. Log `.local/tests-manual-final.log`. JS syntax
checks passed for web/app.js and web/manage.js. Doctor reports23 answer names,
0 geometry portals, manual mode,0 real published sets and no network connection.

Browser end-to-end QA used a separate server at localhost8743 with its own library
and database under `.local/manual-qa-3749bce4/`. Uploaded six actual Atlas captures
through file choosers, published the temporary Academy set, started a daily,
confirmed native1635×2499 image delivery, skipped to clue2, reviewed clue1 without
advancing, then guessed Academy and won2/6. The end screen unlocked screenshot6
and produced a spoiler-free share. No projection button appeared in manual mode.
These images were testing fixtures in a separate owner-only library, never added
to the user's real drafts or rotation. Temporary server PID1418983 was verified
and stopped, and its agent-created tab5 closed. QA files remain ignored locally.

Real editor remains http://127.0.0.1:8742/manage, showing an empty Academy draft
(0/6), ready for user captures. Screenshot `.local/manual-clue-editor-preview.png`.
The map-specific Open Portal Atlas link correctly targets the chosen answer map.
Editor mobile check at390×844: no horizontal overflow, both empty/populated slots
fit. No console warnings/errors. Viewport override reset. Existing Portle tab4
marked deliverable; Atlas tab3 remains available. Real library still has0 published
sets. Preview PID1418589 remains running. No live Discord token/connection exists.

Portle's README, MANUAL_CLUES.md and DISCORD_SETUP.md now document the manual
workflow. setup.sh defaults to installing dependencies and offline doctor, without
reading Atlas assets. Explicit legacy setup/import options are retained. Default
manual mode reads only the bundled names roster, uploaded screenshots and SQLite.
Backend milestone b599fb2; use git log for the final editor/documentation commit.
No required implementation remains. The next user action is to capture/upload
their first six-image set and publish it. Library/root files must be backed up
with the database because historical rounds retain immutable image hashes.

## Activation follow-up — Discord Missing Access, 2026-11-03

Current state supersedes the earlier empty-library/unconfigured-token notes:
the user published2 manual clue sets and configured a local bot token, guild ID
and America/Los_Angeles timezone. Offline doctor passed. Their ./run.sh then
authenticated but failed guild command sync with HTTP403 / Discord50001.

Read-only diagnosis used the explicitly configured local credential in memory:
GET /oauth2/applications/@me returned200, application name Portle; GET of the
configured guild returned404 /10004 Unknown Guild. This establishes accepted
credentials and inaccessible configured guild, but does not distinguish wrong
server ID from absent bot membership. No token was printed or stored elsewhere;
no credentials were searched for, no settings changed and no commands registered.
An installation URL for the authenticated application was given to the user,
with bot + applications.commands and permissions52224 (View Channels, Send
Messages, Embed Links, Attach Files). Final link permits selecting the correct
server rather than locking to a potentially wrong configured ID. Real Discord
identifiers remain outside Git.

PortleClient.setup_hook now converts Forbidden/NotFound command-sync failures to
DiscordSetupError with HTTP/Discord codes, server-ID vs channel/application-ID
guidance, environment precedence, Guild Install / Add to server vs user-only
installation, and an install link for the authenticated application. It does not
silently fall back to global sync or swallow unrelated HTTP failures. CLI catches
this error and exits2 with a concise message instead of a traceback; raw HTTP
error content is omitted. DISCORD_SETUP.md covers the same recovery steps and
clarifies that offline doctor does not check live authorization.

Verification: .venv/bin/python -m unittest discover -s tests -v passed57 tests in
7.968s. Three added startup tests cover403/50001 and404/10004, scopes/minimal
permissions in the generated URL, no global fallback, no raw-error leakage,
successful guild sync, unrelated HTTP failure propagation and clean CLI exit2.
The initial new test used the wrong SDK application-ID field; corrected fixture
to client._connection.application_id before the successful full run.
git diff --check passed. No preview/server restarts, live game-host interaction,
credential edits or asset changes. The user must install this application into
the intended server and verify DISCORD_GUILD_ID, then rerun ./run.sh and test
/portle practice. Live Discord gameplay is still unverified.

Sources checked: Discord application-command authorization documentation and
opcodes/status-code reference. Code50001 denotes Missing Access, distinct from
50013 Missing Permissions; granting channel Administrator does not establish
membership in a different server.

## Content correction — remove incorrect Abyss clues, 2026-11-03

User confirmed Discord startup now works and requested removal of the incorrect
Abyss entry. Removed MAP_Abyss's published set and six-slot draft from the active
manual clue index under the library's cross-process lock and atomic replacement.
Backed up that single entry first under ignored .local/backups/removed-abyss-*.json
with mode0600. Immutable image files remain for existing saved-round references.
Verified Abyss is absent from both packs and published(), and all other entries
are exactly unchanged. One published set remains, sufficient for play. This is a
local content edit, so no code tests or bot restart are necessary; new puzzles
read the library afresh. The answer-name roster and Atlas maps are unchanged.

Read-only aggregate check before removal: production Discord DB contained0 Abyss
puzzle snapshots; the browser preview DB contained2 historical snapshots. No
progress/snapshots/stats were altered. Existing browser rounds retain their frozen
images. Real token, server IDs and clue content remain outside Git. User's live
bot is managed by the user; no bot process or preview process was stopped.

## Map dropdowns — 2026-11-04

User requested dropdown submission instead of a text field. Replaced Discord's
Guess map button/text modal with a native single-choice map select on daily and
practice boards. Selecting immediately submits; the placeholder, active embed
and help say so. Uses the existing store action/version/interaction-ID checks
and edits the same private board. Finished boards disable the dropdown. Optional
`/portle guess map_name` with autocomplete remains compatible; slash schemas and
required permissions are unchanged.

Options are the entire alphabetical names roster, currently23, without filtering
to published packs or marking the answer. Abyss remains a valid guess despite
its incorrect clue set having been unpublished. Custom rosters over25 names use
Previous/Next maps buttons; browsing pages is free and preserves projection and
the selected clue. Pages reject stale/finished boards and enforce ownership.

The browser preview now uses a required native select rather than input/datalist.
Its placeholder has an empty value; Make a guess stays disabled until a map is
selected. Selection does not submit until the player presses Make a guess. All
submission controls disable during requests; a successful turn resets selection.
Repeated-guess errors retain selection, and reviewing screenshots retains it.
Dark styling, keyboard focus and responsive width apply to the new select.

Validation: `.venv/bin/python -m unittest discover -s tests -v` passed62 tests in
8.155s. Five new Discord tests cover neutral alphabetical options, daily/practice
wins, wrong guesses, duplicate interaction delivery, foreign ownership, stale and
repeated guesses, and51-name pagination with free navigation and reachable later
page options. Existing manual-clue test confirms all roster names remain options
even with just one published set. SDK serialization contains no TextInput.
Node `--check web/app.js` and `git diff --check` passed. Consulted discord.py's
official interaction API for the select implementation.

Browser QA on the real local manual library: dropdown shows23 names, placeholder
disables submit, wrong guess unlocks clue2, repeated guess costs no turn, free
clue review preserves selection, correct guess completes practice and hides the
form; practice did not affect daily stats. No browser errors/warnings. Left a
fresh practice board in the new preview tab; screenshot is ignored
`.local/dropdown-preview.png`. No clue edits or production Discord DB changes.

Started preview on127.0.0.1:8742, PID213145, exec session70417, using the normal
separate `.local/preview.sqlite3`; verify PID identity before any future signal.
Portal Atlas server and user-managed Discord bot were untouched. To activate
Discord dropdowns, the user must stop their existing bot with Ctrl+C, run
`./run.sh` again, then open a fresh `/portle play` or `/portle practice` board.
Daily progress persists; old message components expire after restart. Live
Discord dropdown delivery remains to be confirmed by the user after restart.

## Make guessed maps unavailable — 2026-11-04

User has not yet tested/restarted the dropdown version and requested preventing
selection of already-guessed maps. Discord now removes guessed maps from the
board dropdown using saved attempt map IDs, so guesses entered through aliases
or the optional slash command are covered. Skips remove no choices. Filtering
is specific to the round/player, survives daily resume/restart and resets for
fresh practice. Pagination counts only remaining maps and clamps the page if
filtering removes the last page. An exhausted roster renders a disabled valid
No maps remaining select with one inert option (Discord requires options).

Browser render now disables each guessed option and appends (already guessed),
with muted styling. Options rebuild from their canonical values on each render
so labels do not accumulate and new rounds reenable choices. This uses only the
already-public attempt history; no answer/map ID fields were added to payloads.
The backend's duplicate, stale and owner validation still protects direct calls.
Optional typed `/portle guess` retains its existing autocomplete and rejects
duplicates without costing a turn, as before. No schema/permission changes.

Verification: full Python suite passed65 tests in8.257s; Node syntax and Git
whitespace checks passed. Three new tests cover persisted daily/practice history,
aliases, skips, another player, fresh practice, a fully exhausted roster and a
26-to25-option pagination transition. Existing replay/miss test now checks that
the wrong choice disappears. Browser QA confirmed disabled (already guessed)
options after a miss, unchanged availability during free screenshot review,
selection preservation and all choices reenabled for fresh practice. No browser
warnings/errors. Screenshot: ignored `.local/guessed-maps-preview.png`; native
popup overlays are not captured, so disabled-state proof is the live AX/DOM check.

QA used only `.local/preview.sqlite3`. The old preview daily had a frozen Abyss
snapshot from before clue removal and was completed during testing; this is
expected snapshot persistence, not a newly published Abyss set. New practice
used the current library and retained Abyss solely as an incorrect guess option.
No production Discord progress or clue content changed. Existing preview server
PID213145/session70417 remains running; user-managed bot and Atlas untouched.
User activation: one Ctrl+C / `./run.sh` restart loads both dropdown commits,
then `/portle play` opens a fresh board with persisted daily guesses filtered.

## Administrator-only Discord practice — 2026-11-04

User requested restricting practice to admins. `/portle practice` now has an
application-command runtime check requiring a server context and the invoking
player's current Discord Administrator permission. A role named Admin without
that permission or moderator permissions such as Manage Server are insufficient.
Denied commands respond ephemerally with an explanation and `/portle play`
guidance before creating any round. Command description and help identify the
restriction. The bot itself still needs only its existing minimal permissions.

RoundView records the round mode and applies the same permission check to every
practice component interaction after checking ownership. This covers guesses,
skips, clue review, map pagination and sharing, including boards opened before a
player loses Administrator. Daily controls and ordinary commands remain open to
members. The local loopback browser preview/editor has no Discord identity and
retains practice as the owner's playtest tool; no web authentication was added.

Use an enforced runtime check, not default_permissions on the practice subcommand:
the installed SDK source and official discord.py interaction API confirm that
Discord ignores default permission hints on subcommands. The root `/portle` group
has no Administrator default restriction, so daily access remains available.
Members may still see the practice command in Discord's picker but cannot run it.

Validation: full Python suite passed68 tests in8.265s; git diff --check passed.
Three new tests cover member/moderator rejection, ephemeral errors before/after
defer, no round creation for denial, administrator success/private practice,
ordinary-member daily success, DM rejection, permissions revoked on existing
practice controls, foreign admin ownership rejection and unchanged round state.
README and Discord setup guide updated. No live Discord messages, permission
edits, bot restart, database changes or browser/Atlas changes were performed.
User activation: Ctrl+C the existing bot, run `./run.sh` again, then test
`/portle practice` with admin and ordinary member accounts. This restart also
loads earlier dropdown changes if they have not yet been activated.

## Automatic daily results and public Play button — 2026-11-04

User authorized automatically posting finished results in Discord, with a button
for others to play without slash commands. Daily wins/losses now post in the
channel of the finishing interaction, after a dropdown guess, skip or slash guess.
Result contains player attribution, date, score and colored squares only; no map
names/IDs, guess names, images or coordinates. AllowedMentions.none prevents pings.
Guesses, clue boards and all other ordinary feedback stay ephemeral. Admin-only
practice does not auto-post; its existing explicitly requested sharing remains.

PlayPortleView has timeout=None and stable custom ID portle:play-daily:v1.
Successful PortleClient.setup_hook registers it for persistent dispatch, so all
public Play buttons work after restart. Clicking defers a new ephemeral thinking
response and starts/resumes the clicking user's current daily, without editing
the public message or the finisher's round. It works for ordinary members, uses
today's daily even on old posts, records guild participation, and does not create
new practice or bypass admin checks. Missing-library/DM/errors are handled
privately. Existing Share result and /portle share also include this button and
player attribution; explicit re-sharing remains available.

SQLite gains result_posts(round_id PRIMARY KEY,status,message_id) via automatic
CREATE TABLE IF NOT EXISTS on startup. claim_result_post checks ownership and
finished-daily status inside BEGIN IMMEDIATE, then reserves a pending row before
sending. This prevents duplicate automatic sends from replays, concurrency,
multiple store instances and restarts. Successful posts record sent/message ID;
failed/uncertain sends remain reserved as failed (or pending after interruption).
The bot gives private saved-score/manual retry guidance on HTTP/network errors.
This deliberately favors avoiding duplicates over automatic retry of uncertain
sends: check the channel before explicitly sharing again. A crash between saving
the final turn and claiming/sending can require /portle share after restart.
There is no announcement backlog or automatic post when reopening old finished
boards. Private clue/render failure still permits posting the final score.

Validation: `.venv/bin/python -m unittest discover -s tests -q` passed80 tests in
8.468s. Eight new Discord tests plus four store tests cover persistent registration,
member ownership/private opening, resume/day rollover, DM/missing-clue/error
handling, win/loss auto-posts, replay suppression, explicit share buttons,
spoiler-free/no-ping messages, HTTP/network failure privacy, private render failure,
atomic claims under4 workers, restart persistence and schema upgrade preserving
old progress. Existing dropdown tests now assert daily auto-post vs practice
silence. Git whitespace checks passed. Official discord.py persistent-view example
and interaction API consulted. README, setup guide, preview help and AGENTS updated.

No live Discord messages, credential reads, bot restart, public deployment or
production DB mutations were performed. All behavior tested using temporary
databases and offline Discord mocks; live posting/button delivery remains to be
confirmed after user activation. Existing user-managed bot and Atlas untouched.
Activation: Ctrl+C the current bot, run `./run.sh`, then finish a daily or use
`/portle share` on an already completed daily to create a public Play button.
Another member should click it and see Only you can see this. Verify the button
again after restarting the bot. It requires the bot online and normal channel
send access; threads additionally need Send Messages in Threads. This does not
require privileged intents or giving the bot Administrator.

## Diagnose automatic post Forbidden — 2026-11-04

User reported generic saved-result/post-not-confirmed message, then identified
bot-test and terminal warning Automatic result post failed: Forbidden. Running
bot is user-managed PID326743; stdout/stderr point to a separate /dev/pts/0,
not a captured log or this chat's app terminal. No reads of terminal input or
process credentials, signals, bot restarts or live messages were performed.

Read-only Discord diagnosis used the explicitly configured local .env credential
in memory, never printed. No inherited token/guild environment overrides exist
in this tool environment. GET /users/@me returned200. GET configured guild's
channels returned403 /50001 Missing Access. GET /users/@me/guilds returned200
with0 servers, establishing that the configured bot account has no guild
memberships. This explains rejection of bot-authenticated channel sends even
though interactions work. No channel permission overrides were accessible, so do
not claim to have inspected bot-test's overrides. GET /oauth2/applications/@me
returned200 and application name Portle. Generated a user-facing installation
URL for that exact app with bot + applications.commands and permissions52224;
Discord identifiers and URL remain outside Git.

User action: Guild Install / Add to server for the same Portle application,
select the server containing bot-test, then run /portle share there for the saved
result. Existing failed reservation is deliberately retained. No score/progress
reset is needed. The running bot can receive guild membership updates; restart
only to load the improved diagnostics below or if Discord does not update access.

Code now includes safe result_post_error diagnostics with HTTP status/Discord
code and targeted guidance for50001 missing access,50013 missing permissions,
50083 archived thread,10003 unavailable channel and network/missing-context
failures. Terminal warnings include numeric codes, never raw response/error
contents. Added regression coverage for safe actionable feedback. The prior
generic warning concealed these details; this diagnostics patch does not change
the public send route, membership, server permissions or retry policy. Official
Discord status-code and thread-permission sources consulted. Updated setup guide.
Verification: full Python suite passed81 tests in8.380s; git diff --check passed.
User must complete the server installation; the agent has not changed external
permissions or verified a successful public post after installation.

## Admin daily reset command — 2026-11-04

User requested an admin command to reset someone's daily score. Added
`/portle reset player:@member`, with a required discord.Member picker (user option)
and a runtime Administrator/server-context check. The shared check/message was
renamed from practice-specific to server_admin_check/ADMIN_ONLY_MESSAGE; practice
restrictions remain unchanged. Reset confirmation is deferred/ephemeral, omits
answers/clues, uses AllowedMentions.none and does not DM or ping the target.
Help, command description, README and setup guide describe the scope. Nine slash
subcommands now exist; no new privileged intents or bot permissions are needed.

GameStore.reset_daily resets only the current configured-local date and current
manual/generated clue mode. It replaces the active round ID/state with a fresh
clue1 round using the same frozen puzzle snapshot, without regenerating clues.
Stats, distribution and leaderboard derive from active rounds, so today's old
result is immediately excluded; earlier days, other players, practice, legacy
mode scores, puzzle snapshots and guild participants remain intact. No progress
is a no-op rather than creating/resetting a new round. Daily state is per user
across this bot's servers; reset applies everywhere, stated in command/help/docs.

New private daily_resets table records interaction ID, actor, target, guild,
local day, previous state, fresh round ID and timestamp. Archive and replacement
commit together in BEGIN IMMEDIATE. Interaction IDs make both actual resets and
no-ops idempotent across retries/restart, including retries after new guesses.
Different-target reuse of a reset event is rejected. Old boards cannot get/act on
their removed round ID; old action-event IDs and result-post reservations are
retained as tombstones to prevent replay against fresh progress. Finishing the
new attempt can auto-post a new result. Existing public posts are deliberately
left visible; no channel messages are deleted. The player reopens with Play
Portle or /portle play. There is no new public reset API on the browser preview.

Verification: full Python suite passed92 tests in8.638s; git diff --check passed.
Eleven added tests cover member/moderator/DM denial, admin target selection and
ephemeral/no-ping feedback, old-board rejection, fresh/unplayed no-ops, wins and
losses, prior-history/player/practice preservation, saved audit, stale event
replay, concurrent reset delivery under4 workers, restart idempotency, timezone
boundaries, post eligibility for a new attempt, manual frozen clues after
republish/unpublish and legacy-score isolation. Schema checks confirm the required
user picker and unchanged nonprivileged intents. Consulted official discord.py
member-option documentation and inspected the installed SDK-generated schema.

No real player score was reset, no production database/schema was touched and no
Discord messages, permission edits, bot restart or credential reads were performed.
User-managed bot and Atlas remain untouched. Activate by Ctrl+C / `./run.sh` so
startup resyncs the command group and creates the audit table in the chosen DB.
Then use `/portle reset player:@member`; the member reopens their daily board.

## Remove manual Discord sharing and clue footer — 2026-11-04

User requested removing the Share result button, /portle share command and
"Manually supplied screenshot · /portle maps for valid answers" footer. Removed
the board button/callback, slash subcommand and embed footer (manual/generated).
Eight subcommands remain, including admin reset. Automatic daily result posts
with persistent Play Portle stay unchanged; practice results now stay private
with no manual public-sharing path. The browser's Copy spoiler-free result
utility and score serialization remain, since they are used for local copying,
private finished-board score text and automatic result messages.

Removed references to the old sharing controls from help, active documentation,
error feedback and the store comment. Error messages now direct players to check
the channel and ask an admin to review access. Earlier manual retry instructions
in historical handoff sections are obsolete. Failed/uncertain posts retain the
existing no-automatic-retry policy; reopening a completed round does not repost.
No replacement manual repost command or button was added.

Validation: full Python suite passed92 tests in8.445s; git diff --check passed.
Updated existing checks assert no share command/button on active/finished boards,
no footer on manual/generated embeds, no dead share instructions in error text,
and continued automatic daily result posts/persistent Play buttons. README,
Discord setup guide and AGENTS reflect the new behavior. No live Discord
messages, command-sync calls, credentials, DB changes or bot/Atlas restarts.
Activate with Ctrl+C / `./run.sh` to resync commands, then open a fresh board
using Play Portle or /portle play. Old ephemeral boards are not retroactively
edited and their controls expire after restart.

## Open capture workspace and editor — 2026-11-04

User requested relaunching Atlas and the editor to prepare more screenshots.
The existing Portle preview process PID213145/session70417 was still listening
on127.0.0.1:8742; /manage returned200, so reused it. Opened a fresh valid editor
browser2/tab8 at http://127.0.0.1:8742/manage and selected Terra13 to match the
user's Atlas map. The six empty upload slots are ready; nothing was uploaded,
cleared, published or unpublished. Screenshot: ignored .local/relaunch-editor.png.

Atlas was stopped; launched PortalAtlas/./run.sh, owned PID372689/session49751,
127.0.0.1:8741. Its .local/server.pid now reflects that identity. Reloaded valid
Atlas tab5 at /#map=MAP_Terra13; renderer and Screenshot control are ready.
Both browser tabs marked deliverable and both servers left running. Old error
tabs and Discord authorization page left alone; user-managed bot untouched.
No application code changed or tests required; HTTP/UI checks verified readiness.

## Multi-server installation — 2026-11-04

User requested making Portle installable on multiple servers. Existing transport
already supports global registration when DISCORD_GUILD_ID is blank; current
local configuration still selected one development server. Set that one local
.env key to blank with dotenv.set_key, preserving other settings/credentials.
No exported guild/token override exists in the tool environment. Optional scope
question received no reply during work; retained and stated current shared
per-player progress across servers, rather than changing the database model.

Code now explicitly declares Guild Install only and guild interaction context
only on the root group. Added reusable server_install_url(application_id) with
bot + applications.commands, permissions52224 and integration_type=0, without
pinning a guild. Startup diagnostics use it, and logs identify global vs single
development scope. Offline doctor now uses the actual configured guild choice
and reports commandScope/serverInstallOnly without exposing IDs or networking.
No new slash commands; eight remain. README/setup/env example describe multi-
server operation, shared progress, server participant leaderboards, admin reset
scope, owner-only local editor and existing component channel-allowlist limitation.

Live application checks/authorized configuration used the known local credential
only in memory. Public Bot was already true, code-grant requirement false, Guild
and User Install configured, but default install_params requested only commands.
Updated /applications/@me install_params and Guild Install oauth2_install_params
to bot + applications.commands /52224. Preserved User Install configuration and
all other app settings. Read-back GET returned200 and verified these fields.
Backup of only installation settings is ignored
.local/install-settings-before-multiserver.json, mode0600; no credentials copied.

Registered the current /portle root globally using POST to the specific named
application command (not bulk overwrite), preserving other global commands.
Read-back verified eight subcommands, integration_types[0], contexts[0]. Previous
global Portle definition is backed up in ignored
.local/global-portle-before-multiserver.json, mode0600. No clue assets or screenshot
content were included in registration. This running bot already has a global
in-memory root definition/fallback, so new guild interactions can dispatch;
restart remains recommended to load current source and persist global startup.

Bot now reports1 server membership. Checked its legacy guild root: permission
lookup was unavailable using bot auth, so no command was deleted or permission
changed. A follow-up metadata-only check verified the legacy guild's eight
subcommands already exactly match the global definition; no update was needed.
Thus existing command-level overrides remain intact. An old guild copy remains
and can shadow future global definition changes in that development server;
future migration must preserve its overrides rather than blindly deleting it.
Other guild/global commands were untouched. Numeric IDs/installation URLs remain
outside Git. No server roles, channel permissions, scores, bot process, Atlas,
clue content or channel messages were changed/sent by this task.

Validation: full Python suite passed96 tests in8.619s; git diff --check passed.
Four new tests cover one global sync (no per-guild copy), canonical unrestricted
server-install URLs/minimal permissions, offline doctor scopes/ID privacy, and
independent players across two guilds with shared puzzle and participant-filtered
leaderboards. Schema tests verify server-only installs/contexts. Official Discord
application/command and installed SDK documentation checked. Actual installation
into a second server remains for an administrator with Manage Server to authorize.
Use the existing application install link; keep one bot process/token/library.
Restart via Ctrl+C / ./run.sh to load current source/config; doctor should report
global: all installed servers. Every joining server gets the global /portle group.

## GitHub publication and secret audit — 2026-11-06

User explicitly authorized pushing this repository to
https://github.com/SGLifers/Portle.git after checking for sensitive information.
The destination had no branch refs before publication. The initial history had
16 commits, 124 unique file blobs and 33 paths: source, tests, documentation,
configuration examples and an empty data placeholder. No screenshots, extracted
geometry, SQLite files, local credentials or other binary assets were committed.

Gitleaks v8.30.1 scanned all commits with full redaction and found no leaks.
An independent scan read every historical blob and commit metadata, compared the
configured local bot credential in memory without printing it, and checked for
Discord tokens/IDs, webhook credentials, private keys, GitHub tokens and URLs
containing credentials. No sensitive values were found. Nine broad assignment
matches were reviewed: example placeholders or environment-variable lookups.
All commit author/committer identities use Codex's local placeholder identity.
Verified Git ignores .env variants, .local, .venv, databases and clue assets.
Detailed audit outputs/tools stay under ignored .local/security-audit/.

Publish only the committed branch history; never add ignored local files.
The intended remote branch is main, keeping local codex/portle as the working
branch. Git HTTPS authentication is unavailable in this shell; existing SSH
authentication successfully accessed the same destination, so origin uses the
requested HTTPS fetch URL and an SSH push URL. No history rewrite is needed.
This documentation-only milestone does not change runtime behavior. No bot
restart, Discord messages, score changes or local clue-library edits were made.
After pushing, verify the remote main SHA matches local HEAD before reporting
publication complete. The earlier no-remote notes describe historical state.

## Remove browser gameplay; retain local clue editor — 2026-11-06

User requested removing browser gameplay after confirming the Discord game does
not need it. Removed web/index.html, web/app.js, the gameplay stylesheet and
portle/preview.py. New portle/editor.py serves only the authoring page at both /
and /manage, editor JS/CSS, and /api/manage endpoints. Old gameplay info, stats,
round image, start/action endpoints and assets return404. Removed browser player
cookies and gameplay HTTP handlers; Discord gameplay/store behavior is unchanged.

Start the tool with `.venv/bin/python -m portle editor --port 8742`; the preview
command is removed. The editor takes only the names catalog and ClueLibrary,
without opening GameStore, creating player progress, connecting to Discord or
requiring valid bot-only timezone/guild settings. It requires manual clue mode.
Preserved Host/Origin checks, mutation capability, upload validation/limits,
static route allowlist and response privacy/security headers. The editor keeps
its existing layout using a standalone manage.css; removed Back to game and Play
Portle links. README, setup/manual-clue docs and AGENTS describe Discord-only play.

Replaced browser gameplay HTTP tests with editor coverage for complete upload,
image review, publish, clear and unpublish, old-route removal, malformed payloads,
foreign hosts/origins and private-file guards. CLI tests confirm the old command
is rejected, generated mode cannot launch the editor and no player database is
opened. Tests mock local dotenv loading. Full suite:94 tests passed in6.012s;
manage.js syntax and git diff whitespace checks passed. Browser verification
loaded the actual editor at the root URL, showing six slots/map choices and no
play links, with no console errors/warnings. Screenshot is ignored
.local/editor-only.png. No user clue uploads, publications or progress changes
were made during browser QA; mutation tests use synthetic temporary libraries.

No preview process was running. Started the new editor at127.0.0.1:8742,
owned PID237621 / exec session9513, and left it running. Fresh browser2/tab10
shows the editor and is marked deliverable. Old error tabs were left untouched.
The bot and Atlas processes were not changed. Historical .local/preview.sqlite3
and all user libraries/databases remain intact; they are not part of this commit.
Earlier preview startup/process instructions above are obsolete.

## BisectHosting preparation and startup readiness — 2026-11-06

User purchased Bisect Discord bot hosting and requested setup. Added root bot.py
for the panel's BotStartFile field: with no arguments it invokes the existing bot
CLI; explicit arguments such as doctor still work. Docs/BISECT_HOSTING.md covers
Python3.12, requirements/pip packages, root layout, Git/file installation, private
.env configuration, global commands, timezone preservation, database/library
migration, initial verification and later clue-only updates. README links it.
User supplied Bisect's exact readiness requirement. PortleClient.on_ready now
prints `successfully finished startup` to stdout with flush=True, after Discord
readiness rather than merely importing or registering commands. Reconnect-ready
events can emit the same safe marker again. No credentials or identifiers in it.

Known local config was read only for migration paths/mode/timezone, without
printing the token. It uses manual mode, default data/clues and production SQLite,
America/Los_Angeles and the bundled names list. User replied stopped after being
asked to Ctrl+C the bot. Verified local process PID18040 is actually suspended
(stateT), not exited. No signals were sent. It cannot write while suspended, so
prepared the snapshot, but tell the user to fg then Ctrl+C in its original terminal
to fully close it before activating the hosted copy. Do not resume it as a normal
local bot after migration, because the hosted database will become authoritative.

Ignored .local/bisect-migration-current.txt points to the current private export
folder. portle-private-data.zip contains only data/portle.sqlite3 and the entire
clue library's index/images (24 PNGs,4 published sets), with no .env/token. Used
SQLite backup and a shared clue-library file lock; source database and clue files
were not edited. Converted the copied database to DELETE journal mode before
archiving, so it is standalone and needs no copied WAL/SHM. An initial archive
validation caught temporary SQLite sidecar entries; repacked and revalidated the
final archive against the strict data-file allowlist. Zip integrity/SQLite quick
check passed; every historical clue reference is present. Restoring the ZIP to a
temporary directory passed offline doctor with credentials explicitly empty.
Files/archives are private mode0600 under a mode0700 export directory. Do not
publish these data archives or put real IDs/images in Git. Source ZIP is generated
with git archive from the final committed HEAD, separately from private data.

Validation:95 tests passed in6.020s, including a new offline lifecycle check that
setup_hook alone emits no readiness marker and on_ready prints/flushed the exact
required phrase. Launcher doctor and absent-token startup checks passed using
isolated temporary databases/libraries, without connecting to Discord. Final
whitespace/secret scan checks required before push. No Bisect login, account
settings, remote upload, hosted process, Discord commands/messages or production
score changes were performed. Hosting remains for the user to configure using
the prepared ZIPs and guide. Existing local editor and Atlas were untouched.

## Fresh hosted scores and clues-only transfer — 2026-11-06

User will install source directly from GitHub and does not require old scores to
transfer. The application still uses SQLite; no MySQL/PostgreSQL integration was
requested or implemented. Updated Bisect guide to make clues-only/fresh database
the primary route and retain full migration as an optional path. A new hosted
database creates a new seed and can change daily selection. Preserve hosted
scores after launch, and do not overwrite them with the old local snapshot.

Created ignored portle-clues-only.zip in the existing private export folder
referenced by .local/bisect-migration-current.txt. It contains24 PNGs and the
clue index only, with no database or token. Verified zip integrity, strict clue
path allowlist and all draft/published image references. Existing full snapshot
and local databases were preserved. No hosting files were uploaded or deleted.

Git status revealed an untracked editor swap filename for .env. Did not inspect
its content. Added standard Vim swap/backup ignore patterns to keep such local
files out of future commits. Confirm ignore checks and whitespace/secret scan
before push; no application behavior changed or additional runtime tests needed.

## Rename Erosion to Dought — 2026-11-09

User requested Dought as the display/answer name for Erosion while discussing
Atlas screenshot automation. Updated bundled map_names.json, preserving
MAP_Erosion and adding Erosion as an accepted alias. Existing clue library keys,
images and stored rounds remain intact. Future legacy asset imports also use
Dought plus the old alias. Historical frozen puzzle names remain as saved; both
old Erosion and new Dought can solve those old snapshots because the IDs match.
New roster/editor/dropdown labels and new puzzle snapshots use Dought. Existing
private generated catalogs/custom answer lists are not rewritten automatically.
Catalog metadata revision changes, so future puzzle ordering may change; already
created daily snapshots are preserved. No production database changes were made.

Added a regression covering a frozen Erosion manual daily resumed under the new
roster: Dought and Erosion both solve it, all clue bytes remain usable and the
snapshot is unchanged. Full suite passed96 tests in6.022s; whitespace checks
passed. Atlas name/PNG filename changes are committed in its independent repo.
Source-only Portle update is pushed to main after redacted secret scanning; the
host receives it on restart with Bisect Auto Update enabled. No bot starts,
Discord messages, command syncs, tokens, score resets or hosting actions here.
Screenshot batch capture was assessed as feasible, not implemented or published.

## Portal-only host data package — 2026-11-09

User explicitly requested regenerating Atlas captures with geometry off, portals
on, labels/lines/all angles/cutaway off and preparing an uploadable bot data
folder. Atlas now supports geometry/cutaway batch options, default off, and
completed a fresh25-map/150-PNG batch with those exact flags,1280x800, progressive
groups and random camera per clue. Seed portle-portals-only-2026-11-09.

Prepared isolated private output, without editing the live local authoring
library, hosted bot, credentials or score databases:
/home/lambchopper67/Downloads/Portle-host-data-2026-11-09/data/clues/index.json
/home/lambchopper67/Downloads/Portle-host-data-2026-11-09/data/clues/images/*.png
Upload ZIP: /home/lambchopper67/Downloads/Portle-host-data-2026-11-09.zip
34.42MiB; SHA256 f5277aa3c3c3b3effb735d90321bd56c5bd68b70a536cefa4b48d0d8272bc54a.
UPLOAD.txt and VALIDATION.json are beside the data folder, outside the upload ZIP.
All generated files are private/local and outside Git. No application code
update is required on the host. This is a clue-library update only.

Packaging used the existing ClueLibrary.upload/publish methods in the isolated
output folder:23 supported map sets/138 new PNGs, including newly captured Abyss
and Dought. The earlier incorrect Abyss images are not reused. Training and
HangmanR3 remain outside Portle's23-answer roster and were excluded. Copied all24
existing local PNGs first under shared library lock; retained them in the export
for frozen rounds. Total162 image files and one index in ZIP. Original library
file hashes are unchanged. Published pack IDs are new in the exported index;
existing daily snapshots remain frozen when the host receives the update.

Reproducible one-off packaging script is ignored .local/package-portal-batch.py;
run from Portle with PYTHONPATH=. .venv/bin/python .local/package-portal-batch.py.
It refuses to overwrite the output destination. Raw input is the normal browser
download at /home/lambchopper67/Downloads/
portal-atlas-clues-portle-portals-only-2026-11-09.zip (not the earlier geometry ZIP).
Validation: ZIP CRC passes; decoded all150 raw PNGs at1280x800/no metadata/unique
hashes; all25 group sets balanced, exclusive, exact coverage and progressive.
All raw map layer flags match and cutoffHeight null. All138 new images normalized
through ClueLibrary with opaque hash filenames. Every published/draft reference
loads and matches. Actual GameStore.start/image/act exercised all six clue stages
for each of23 maps using temporary practice DBs only. Export ZIP allowlist admits
only data/clues/index.json and data/clues/images/<64hex>.png; no SQLite, .env,
coordinates, capture manifests or lock files. All25 Atlas scene hashes unchanged.

Upload procedure: stop hosted bot, back up its data/clues, merge supplied image
files FIRST (keep ALL older remote images, including ones not available locally),
then replace data/clues/index.json and restart. Do not delete/replace the whole
remote data folder or overwrite data/portle.sqlite3. Existing selected daily keeps
old clues; new practices/future dailies use the new pool. No remote access/upload,
Discord interactions or GitHub push performed. Local original editor library stays
at its prior4 published sets; this output is a separate upload snapshot.

## Progressive four-portal-first host package — 2026-11-17

User requested progressively larger portal additions instead of even six groups,
minimum4 portals first, and screenshot files for the host. Updated Atlas batch
planning in its independent repo; default growing sizes reproduce the user's
50-wall example4/5/7/9/11/14, cumulative4/9/16/25/36/50. Seed
portle-progressive-2026-11-17,1280x800, random angle per clue; only portals on,
geometry/labels/lines/all angles/cutaway off. First all25-map run completed but
browser download failed to reach disk. Added normal Atlas Save ZIP locally,
repeated deterministic run, saved150 images successfully and copied raw ZIP to
/home/lambchopper67/Downloads/portal-atlas-clues-portle-progressive-2026-11-17.zip.

Final private outputs (all outside Git):
/home/lambchopper67/Downloads/Portle-host-data-2026-11-17/data/clues/
/home/lambchopper67/Downloads/Portle-host-data-2026-11-17.zip (58.17MiB)
/home/lambchopper67/Downloads/Portle-host-data-2026-11-17/screenshots/<Map>/clue-01.png..06.png
/home/lambchopper67/Downloads/Portle-progressive-screenshots-2026-11-17.zip
UPLOAD.txt and VALIDATION.json beside data include instructions/per-map counts.
Host ZIP SHA256 a3ac1852aaeefb69ebab2ea673bc690afa2b043ee209fd1e14718fca45e6ad5d.
Raw ZIP SHA256 dcf150998985d50b05566e39a6e7bbf7735785cb8acfcbb215307c9689000d72.

One-off ignored script .local/package-progressive-batch-2026-11-17.py was run from
Portle with PYTHONPATH=. .venv/bin/python .local/package-progressive-batch-2026-11-17.py.
Refuses overwrite; all captured images processed through existing ClueLibrary.
Published all23 roster maps with138 new clues into isolated output. Excluded
Training/HangmanR3. Retained all162 immutable images from previous delivered Nov9
library (includes24 local older originals), giving300 PNGs plus index.json only
in host ZIP. Named review ZIP contains only138 new PNGs in23 display-name folders.
Neither local authoring library (still4 published sets) nor prior export changed.

Validation passed: raw CRC/150 decoded PNGs/no metadata/unique hashes/exact layers;
first4, nondecreasing additions for all23 supported maps; exact exclusive portal
coverage and cumulative prefix sets; last clue all portals. Every draft/published
image reference verified. Actual GameStore.start/image/act traversed six clues for
each23 maps against temporary practice DBs only. Host ZIP CRC/path allowlist passed;
no credentials, SQLite, IDs of players/servers, raw coordinates, manifests or lock
files in upload. Source library hashes are in ignored
.local/progressive-source-library-hashes-2026-11-17.json and match after packaging.
All25 Atlas source scene hashes unchanged. Atlas18 Node and57 Python tests passed.

Upload host-ready ZIP at server root while bot stopped after backing up clues;
merge data/clues/images FIRST, keep ALL older remote PNGs (some may be unknown
locally), replace data/clues/index.json last, then restart. Preserve hosted
data/portle.sqlite3 and .env; no bot code update required. Existing selected daily
keeps its frozen screenshots; future dailies/new practices use progressive sets.
No live local/remote bot, Discord, GitHub push, game or SplitgateHost operations.
Handoff/docs changes committed locally; Atlas code has its own independent commits.

## Current-clues-only package including takedown — 2026-11-17

User explicitly clarified to discard historical images and keep only new clues
in data/clues/index.json. Previous index already referenced only138 current clues;
the prior58.17MiB ZIP had162 extra historical PNGs. Created a23-map new-only ZIP at
/home/lambchopper67/Downloads/Portle-host-data-new-only-2026-11-17.zip (23.75MiB),
then superseded it with a combined29-map package after capturing Simulation maps.
Do not repeat the previous keep-all-old-images instructions for this user's
intentional replacement package. Original libraries/backups were not deleted.

Atlas extracted MAP_Simulation and compiled6 roots separately, then captured36
new progressive PNGs: Simulation Anomaly39 walls, Charlie36, Divide30, Faceoff50,
Hectic72, Moshpit57. Each first clue4; cumulative nested additions/final full map;
same portal-only settings/1280x800/random camera per clue. Raw capture is ignored
../PortalAtlas/.local/captures/capture-514d991796d94ee78fc6670df0baa842.zip. All6 maps
have validated geometry extraction and independent source roots. No installed game
or existing arena scene writes. Atlas60 Python tests pass; no browser errors.

Final user-facing artifacts, all private/outside Git:
/home/lambchopper67/Downloads/Portle-host-data-29-maps-new-only-2026-11-17.zip
(29.88MiB, SHA256 0018ff3f85ecc68ade932cc7c1f8ca44b4b99157973f3685b0f63c58b168e1d3)
/home/lambchopper67/Downloads/Portle-host-data-29-maps-new-only-2026-11-17/data/
/home/lambchopper67/Downloads/Portle-screenshots-29-maps-2026-11-17.zip (29.85MiB)
Named screenshots/UPLOAD.txt/VALIDATION.json are beside data in the export folder.
Upload ZIP contains176 files:174 hashed PNGs + index.json + data/map_names.json.
Index drafts/published sets cover only current29 maps/174 current images;0 orphan
or historical images. No overlap with old Nov9 image hashes. No database, token,
raw coordinates, source geometry, archive manifest or lock file in upload ZIP.

The bundled default Portle roster in Git remains23 maps. The package supplies a
29-map names-only catalog containing all existing IDs/aliases plus six stable
MAP_Simulation_<Name> IDs. Set PORTLE_CATALOG=data/map_names.json on the host
(.env or panel environment; panel takes precedence), and upload this file with
data/clues. Existing code supports it; no bot code update/GitHub push required.
Same override can be used for local clue editor authoring later. No .env changed.

Packaging command, from Portle:
PYTHONPATH=. .venv/bin/python .local/package-takedown-new-only-2026-11-17.py
Ignored one-off script refuses overwrite. Starts isolated library from previous
current23-map index but copies only its138 referenced PNGs, then uploads/publishes
36 real Simulation captures through ClueLibrary. All source libraries preserved.
Validation:6-map raw ZIP CRC/decoded PNG/layers/count/exclusive coverage/prefix
checks;29 published/draft sets reference exactly174 valid immutable PNGs;both ZIP
CRC/path allowlists pass. Actual GameStore.start/image/act traverses six stages
for each29 maps using temporary practice scores only. RoundView against complete
custom catalog verifies2 pages25+4 options, all29 names available. No Discord login.

Upload: stop hosted bot and back up clues; replace data/clues with supplied
new-only folder, add data/map_names.json, set catalog override, restart. Preserve
hosted data/portle.sqlite3 and .env credentials. User intentionally discards old
images: existing frozen daily/practice rounds may fail to show their old clues;
new index does not reset stored puzzles or scores. New practice/future daily use
new29-map pool. No remote file deletion/upload or live bot operations performed.

## Scheduled daily / weekly / all-time recaps — 2026-11-17

User approved message formats and explicitly requested implementation. Daily
recap reveals only previous closed day's frozen map name, ranked solves, solve
rate and persistent Play Portle button. Removed promotional lines stay absent.
Monday post combines previous Mon–Sun standings with all-time through that Sunday.
Both are server-participant scoped; practice/other clue-source namespaces excluded.
Times are00:05 daily / Monday00:10 in existing PORTLE_TIMEZONE, checked each minute.
No external scheduler, new dependency or privileged intent. User messages are
suppressed with AllowedMentions.none. Public individual completion posts remain
spoiler-free; AGENTS.md now records the explicit closed-day recap exception.

New portle/announcements.py implements dates, scores, competition ranks1/1/3,
cutoff ties, escaped previous-day answer and bounded continuation embeds/messages.
Daily: fewest clues on successful solves. Weekly/all-time: most wins, then fewest
total clues on wins; exact equal totals share rank, not rounded averages. If two
different exact totals round to identical displayed averages, show totals too.
Zero-attempt opens are not participation; attempted unfinished closed rounds are
unsolved in denominator. No-participant daily skipped. Quiet weeks still show
all-time when history exists. Live /portle leaderboard uses same rank rules,
including current-day solves; personal stats/streaks unchanged.

GameStore adds AnnouncementStore with additive SQLite tables: announcement_config
(server/channel/enabled/enable-time/last error), announcement_batches (namespaced
closed-period frozen message payloads), announcement_pages (atomic per-page send
reservations/status/nonce identity/IDs). Existing player/puzzle data untouched.
First enable/re-enable/channel change begins at next due time. Restart catches
latest eligible daily/weekly only, no old backlog. Snapshots remain fixed. Page
claim rechecks enabled channel and most recent closed period, even after clock
rollover during channel lookup. Two-worker SQLite claims prevent concurrent posts.

New admin-only /portle announcements channel:#games configures one normal server
text channel. Optional enabled:false disables, enabled:true resumes; no options
reports private status, schedule, safe last error, unconfirmed pages. Checks
same-server channel and bot View/Send/Embed permissions. Settings persist per guild;
default is off, no arbitrary channel guessed. Runtime Administrator check, global
Guild Install registration and existing command permission overrides preserved.

PortleClient starts one guarded tasks.loop on ready, waits for ready, skips gateway
disconnects, cancels/awaits task on close. All SQLite/aggregation is off event loop.
Persistent PlayPortleView reuses existing restart-safe button handler. Stable nonce
per page uses SDK2.7.1's enforce_nonce behavior (verified installed http.py and
official Discord Create Message docs). Definite403/404/429 rejection retries after
5min while current; pre-send channel failure remains safe to retry. Ambiguous
network/HTTP errors or crash between HTTP send and DB confirmation retain an
unconfirmed reservation and hold later pages rather than automatically resending.
Status exposes these for manual channel review. Another server's posts continue.
Never claim exactly-once network delivery; Discord nonce uniqueness is recent-only.

Validation: final full121 tests passed in6.267s after the finish-idempotency
guard/test; targeted25 announcement tests also passed. New cases: exact ties/top10 boundary ties/1000 tied
players under UTF16 embed limits, frozen names after roster rename, reset audits,
namespace/server filtering, Sunday/current-day cutoffs, DST, skipped periods,
restart/catch-up/disabled/reconfigured schedules, concurrent prepare/claim/two bot
workers, partial continuation delivery, permission recovery with same nonce,
uncertain/crashed sends, task lifecycle, admin checks/status and paginated private
standings. Stale finish callbacks do not change confirmed delivery records or
diagnostics. Docs: docs/ANNOUNCEMENTS.md, README, Discord/Bisect guides.

No production SQLite/library/.env read or migration during development; only temp
test DBs. No local/hosted bot login, command sync or live messages. Atlas/installed
game/host workers untouched. Existing origin verified github.com/SGLifers/Portle.git,
branch codex/portle. Next: final test/diff checks, redacted credential scan of
tracked/new files, commit milestone, inspect origin divergence and push the source
update under existing user GitHub authorization. Host must update/restart and an
admin select channel; no hosting configuration or channel was set automatically.

### Announcement rollout — final verification, 2026-11-17

Feature committed as afe0c05, Add scheduled daily and weekly leaderboards with
shared ranks. Full121 tests passed in6.267s; whitespace and compile checks passed.
Credential audit of36 tracked files found no Discord/GitHub/cloud credential,
private-key or literal server-setting patterns; only .env.example/data/.gitkeep
are tracked among private-config/data paths. Audited all4 outgoing commits and47
unique blobs too: no credential patterns or private runtime files. Existing
origin/main had0 ahead/3 local doc commits before this feature; no upstream changes
or merge conflicts. git push origin HEAD:main succeeded, advancing main from
1ef6bb4 to afe0c05; local origin/main matched. Only source/docs/tests published.

User activation: update/restart hosted bot (Bisect Git Auto Update if enabled),
wait for readiness/command sync, then a server Administrator runs
/portle announcements channel:#games in each target server. Omit options to see
timezone/delivery status, enabled:false to disable. New config posts starting at
the next due00:05 daily / Monday00:10 weekly, using current PORTLE_TIMEZONE; no
automatic channel choice or immediate historical post. SQLite migrations happen
on hosted startup and retain player data. Keep the existing database/clues/.env.
No remote host restart, live command execution, token access or messages occurred
here. All tests use isolated temporary stores and mocked Discord sends. Atlas and
the user-authored new-only29-map clue package are unchanged by this feature.
No required implementation work remains; handoff is ready for host verification.

## Reset server allowlist — 2026-11-18

User requested that only operator-allowlisted servers can use /portle reset.
Added PORTLE_RESET_GUILD_IDS: private comma-separated positive Discord server
IDs. Empty/unset denies resets in every server; malformed/empty list entries,
wildcards, non-ASCII IDs and out-of-range IDs stop bot/doctor startup before the
player database is opened. Editor ignores bot-only configuration as before.
The CLI passes an immutable allowlist into the command group. Reset checks both
the actual interaction guild and the invoking user's Administrator permission
before deferring or calling reset_daily; callback rechecks Administrator even if
command-level Discord permissions/checks are bypassed. Denial is private without
disclosing the allowlist. Guild registration scope is independent; all other
commands remain usable. Offline doctor reports only the allowlisted server count.

Updated .env.example, README, Discord/Bisect guides, command help and AGENTS.
No configured real IDs, tokens, private data or host settings were read/changed.
No live login, command sync, Discord posts or production score changes occurred.
No schema changes required; shared-score reset audit/replay semantics preserved.

Validation: full126 offline tests passed in6.613s before the final added assertion
that normal daily play remains allowed in denied servers. Added allowlist parser,
startup validation, private denial/no mutation/audit, callback admin/DM checks,
allowlisted reset, doctor ID redaction and unrestricted practice/play coverage.
Final targeted40 Discord tests passed in0.886s with that additional assertion;
git diff --check passed. Fetch confirmed origin/main matches the previous local
HEAD, with no upstream changes to integrate. Deployment uses the new source
commit/code-only ZIP; no local or hosted bot is started during this work.
Hosted activation: update code, set PORTLE_RESET_GUILD_IDS privately (Copy Server
ID, not channel/user ID), restart. Keep DISCORD_GUILD_ID blank for multi-server
commands. Panel environment overrides .env. Empty removes all reset access;
removing one ID and restarting revokes that server. Preserve .env and all data/.

## Cross-server result sharing — 2026-11-18

User approved a completed-board button named exactly **Share results** and a
shortcut, then explicitly renamed the proposed /portle post-result to /portle
share. Implemented /portle share (no arbitrary user/server/channel arguments),
Share results on finished daily boards only, and admin-only /portle results
channel:#games with enabled/status options. Reopening a completed daily in another
server does not post until clicked. Practice, unsolved/previous-day/other-owner
rounds cannot share. The same bot must be installed; both player and bot need
View Channel and Send Messages in the configured destination of the invoking
guild. Bot fetches only its configured destination and verifies actual guild.

New portle/results.py creates additive result_config and server_result_posts
tables. Manual sharing defaults off until server admin selects a text channel.
Configured results channel also receives automatic completions; enabled:false
disables both individual result types, independent of scheduled recaps. Before
any config exists, existing automatic completion behavior stays in the finishing
channel. Per player/puzzle/server atomic claims unify auto/manual sends, survive
restarts, resets and channel changes. Claims recheck ownership/completion/day and
config inside transaction, register server participation, and use stable nonce.
Rows retain destination/message/status/unique attempt token; stale callbacks
cannot alter later attempts. Explicit manual retry only after definite403/404/429
rejection; pending/uncertain sends are held permanently for operator review.
No automatic resends or blind clearing. Posting cannot guarantee exactly-once
delivery across the network. Stable nonce supplements durable reservation.

Legacy result_posts are preserved/read-only for new transport: suppress legacy
automatic replay, but lack destination identity. First explicit share of an
already-posted pre-upgrade daily may duplicate that older post; check channel.
Documented limitation rather than guessing server mappings. New posts track each
server and do not duplicate confirmed results. Reset does not grant another post
in a server that already has a new-format record for that player/day.

Public messages reuse spoiler-free result_message + persistent PlayPortleView;
no screenshot, answer, guesses, raw coordinates or pings. Shared results count
the player in the destination server leaderboard without replaying the puzzle or
adding another win. Private Share results confirmation does not replace the
board. Private buttons still expire15min; /portle play rebuilds them and /portle
share works after restart. Help now uses an embed to fit Discord content limits.
README, Discord/Bisect setup and AGENTS updated with opt-in, disable, permissions,
retry/migration behavior. No live token, settings, library or scores touched.

Validation: full148 tests passed in6.724s, including22 new result tests: actual
manual screenshot daily loss, spoiler/ownership/mode/day guards, no unplayed
round creation, admin config, both permissions, guild isolation, rollover/config
change during lookup, concurrent DB claims/sends, restarts, reset/channel changes,
safe retry/stale completion, pending/uncertain/crash holds, legacy migration and
shared leaderboard participation. git diff --check passed. All Discord sends
mocked and DBs temporary; no local/hosted bot startup, real command sync or posts.

Deployment: publish the new source commit and code-only ZIP, preserving hosted
.env and all data/. Restart, then each participating server admin runs
/portle results channel:#games (separate from /portle announcements). Scores,
clues, expanded roster and reset allowlist stay intact. No new dependencies.

## Drought correction and expanded default roster — 2026-11-19

User corrected Dought to Drought, requested Outskirts, and explicitly requested
the expanded roster as the default. Bundled portle/map_names.json now has30 maps:
the original23, six Simulation entries from the previous29-map host package, and
Outskirts. The six Simulation IDs/names/aliases match that package exactly.
Drought retains MAP_Erosion, accepts Dought/Erosion as compatibility aliases, and
is also the name used by future legacy geometry imports. Outskirts uses
MAP_Outskirts and is available for guesses/editor authoring. No Outskirts scene
export or clue screenshots exist in the current Atlas library; six manually
supplied screenshots must be published before it enters the puzzle rotation.
No substitute images or generated clue fallback were introduced.

Existing puzzle snapshots retain their frozen names/images. Regression checks
cover Dought/Erosion snapshots solved with Drought and both aliases, unchanged
clues, new practice displaying Drought, all six Simulation names in the default,
and Outskirts requiring a published set. Full149 offline tests passed in6.674s;
git diff --check passed. Initial sandboxed suite stalled in async checks and was
interrupted; the approved unsandboxed rerun passed, including local HTTP tests.
No live Discord connection, token/config edit, production database/library write,
Atlas modification, hosted bot operation or asset publication occurred.

The existing PORTLE_CATALOG override still deliberately takes precedence. Hosts
using the prior package's data/map_names.json should remove PORTLE_CATALOG from
both .env and panel environment after updating source, then restart to use the
new bundled default. Preserve all existing data/ and credentials. An optional
updated30-map custom file was prepared under ignored
.local/deploy/portle-maps-2026-11-19/data/map_names.json before the user's default
clarification; it is unnecessary when using the new default. Source-only update
ZIP is .local/deploy/Portle-source-2026-11-19.zip. Changes committed locally;
no GitHub push or host deployment was requested/performed in this turn.

### Dynamic capture counts — 2026-11-19

User superseded the four-wall first-clue rule. The independent Atlas batch
planner now scales every group to map size: reserve one portal per group, then
apportion remaining portals with increasing weights1–6 and largest-remainder
rounding. A30-wall map starts2,50 starts3,447 starts22. Six cumulative screenshots
still end with the whole map. See Atlas handoff for implementation/18 passing
Node tests and29 real map count checks. Updated docs/MANUAL_CLUES.md here only;
Portle still displays the six uploaded images without computing portal counts.
Existing PNG packs retain their old four-first captures until recaptured and
republished. No clue library, player database, settings or hosted bot was changed.

### First-clue minimum clarification — 2026-11-19

User clarified dynamic scaling needs a minimum of four portals first. Atlas now
reserves four per group and allocates the remaining N-24 with increasing1–6
weights.30 walls starts4,50 starts5,447 starts24. This supersedes the prior
one-per-group policy above. Updated MANUAL_CLUES.md; Atlas18 Node tests and all29
available real map count checks pass. Six clues, final full coverage and existing
PNG packs remain as before; using new counts requires recapture/republish. No
library, scores, credentials, bot/host operations or public uploads were made.

## Screenshot regeneration requested — pending browser, 2026-11-19

Latest user request is to regenerate screenshots with the final minimum-four,
dynamic scaling policy.29 maps have Atlas source scenes, so expect174 new PNGs;
Outskirts remains unavailable pending a real source scene. Atlas server was down
and has been started onhttp://127.0.0.1:8741 (exec session93982), API readiness
verified. Current computer-use session has no browsers; creating an iab tab fails
"Browser is not available: iab". User has been asked to connect a browser.
See Atlas handoff for exact tooling diagnosis/settings and pending batch steps.
No new screenshots or data package was created. Keep existing libraries, scores,
.env and previous delivered ZIPs intact. The future new-only export must use
Drought display labels, preserve current29 map IDs and include default30 names;
Outskirts gets no substitute clues. No hosted upload/restart/Discord operation.

## Reported cross-player board visibility — investigated, unconfirmed, 2026-11-19

User supplied two mobile screenshots of a report claiming another player's full
results were temporarily visible. They show the claim and one ordinary public
score summary with Play Portle, but no exposed private board, map answer,
screenshot clue or guess list. Reporter says they dismissed the view themselves;
there is no observed author-dismissal event affecting another player's view.
Treat as an unconfirmed privacy report, not proof of a leak or proof of safety.
Hosted version/live two-account behavior has not been verified.

Reviewed result_message/post_daily_result, show_round, public PlayPortleView and
GameStore.start/_owned. Public result text includes score/squares only. The
persistent public button stores no author's round state; it starts/resumes the
clicking member's own round and defers a separate private response. Board actions
retain per-user ownership. No confirmed application defect or behavior change.

Added test_another_players_score_opens_clickers_board_with_real_sdk_private_response
to tests/test_discord.py. Author finishes with two guesses; fresh and partially
played other members click that author's public score. Actual discord.py2.7.1
InteractionResponse.defer serializer emits callback type5 and flags64, creating
a private reply instead of editing the public source message. Tests check each
member's own guess history, no author's private history or answer in active
embed, unchanged author's saved state and unchanged public message/no channel send.
Only fake HTTP callback return parsing is skipped; network transport is mocked.

.venv/bin/python -m unittest discover -s tests -p 'test_discord.py' -v passed41
tests in1.048s; git diff --check passed. No token lookup, live Discord message,
production data access, host update or behavior change. Next verification needs
two distinct Discord accounts/screens: complete player A, click A's public Play
button as B, and capture whether B actually sees A's unique guesses/score on the
private board. Shared daily clues alone do not distinguish player ownership.
Screenshot regeneration remains pending: rechecked current CUA inventory after
environment change; still no apps/browsers connected. No new captures generated.

## Regenerated dynamic screenshots and upload packages — complete, 2026-11-19

User explicitly authorized local headless capture. Atlas completed29 maps/174
fresh PNGs using its existing UI/Three.js renderer and final minimum-four dynamic
planner. Seed portle-dynamic-min4-2026-11-19,1280x800, random angle per clue,
cumulative growing groups, portals only; geometry/labels/lines/allAngles/cutaway
off.30-wall Simulation Divide starts4,50-wall Faceoff starts5,447-wall Drought
starts24. No Outskirts source scene exists; its30-name roster entry remains
available for guessing/authoring but has no published set and cannot be selected.

Private deliverables (outside Git):
/home/lambchopper67/Downloads/Portle-host-data-dynamic-min4-2026-11-19.zip
(25.17MiB, SHA2566a35e918abbaa95eaad8297db49a14dc6abbfbcb8c38632edb7f4af42fbefc0f)
/home/lambchopper67/Downloads/Portle-screenshots-dynamic-min4-2026-11-19.zip
(25.14MiB;174 named PNGs in29 canonical map folders, including Drought)
/home/lambchopper67/Downloads/Portle-host-data-dynamic-min4-2026-11-19/
contains data/clues, data/map_names.json, screenshots, UPLOAD.txt, VALIDATION.json.
The host ZIP has176 files: index.json,174 hashed PNGs and30-name map_names.json.
Only current/new images are included:0 historical/orphan images and no overlap
with Nov17's prior29-map package hashes. Existing local libraries/exports preserved.

Reproducible ignored package command, from Portle:
PYTHONPATH=. taskset -c 0-3 .venv/bin/python .local/package-dynamic-batch-2026-11-19.py ../PortalAtlas/.local/captures/capture-6463f6f68f0c4de3811de7ed7c87400e.zip
Log .local/package-dynamic-2026-11-19.log. Script refuses existing destinations.
Raw ZIP SHA25632227fca84a350cf8130fff48e85e0907add0ea8f6937b162abeb0a06cf7f532;
capture provenance/command/completion proof are in Atlas handoff.

Validation passed: raw/output ZIP CRC,174 unique decoded1280x800 PNGs/no embedded
metadata/visible portal pixels, exact memberships and cumulative prefix coverage,
groups/camera plans reproduced by current JS planner, first minimum4/scaled
counts, six distinct camera poses per map, all29 source scene hashes unchanged.
Every image normalized/published through ClueLibrary in the isolated output;
draft/published references verified and0orphans. Actual GameStore practice
start/image/act exercised all six stages for each29 maps using temporary DBs.
Default30-name dropdown verified25+5 pages. Largest clue198200bytes, under2MB.
Original authoring-library hashes unchanged. Visual QA inspected unmodified
Divide clue1, Drought clues1/6 and Academy clue6: portal-only captures as intended.
No database, token, source geometry, raw coordinates, capture manifest or lock
file in either upload ZIP. No credentials or production scores were read/changed.

Deployment is manual: stop/back up hosted clues, replace data/clues with supplied
new-only library, preserve hosted data/portle.sqlite3 and .env, restart. Updated
source has30 answers by default; remove PORTLE_CATALOG from .env and panel to use
the bundled default. If retaining a custom override, update it with the matching
included data/map_names.json. Older images are intentionally absent: removing
them can break existing frozen daily/practice images; index replacement does not
reset those saved rounds/scores. New practices/future daily puzzles use new sets.
No hosted upload/restart, live Discord calls, GitHub push or game-host operations.
Screenshot regeneration and packaging are complete; original bot/library intact.

## Source pushed to GitHub — 2026-11-19

User explicitly requested pushing both repositories. Fetched origin/main and
confirmed0 remote-only /6 local-only commits. Audited all16 outgoing source blobs
across those commits: no private runtime paths, asset/image archives, database,
credential-token patterns or private keys. git diff --check passed. Fresh
taskset -c 0-1 .venv/bin/python -m unittest discover -s tests -v passed150 tests
in6.450s; log .local/tests-prepush-2026-11-19.log. Atlas18 Node tests passed too.

git push origin HEAD:main succeeded, advancing SGLifers/Portle main from a6a10e3
to9ea4d78 (Drought/default30 maps, privacy regression and documentation). A final
documentation-only commit records this verified rollout and is pushed as well.
No force push, remote divergence or conflicts. Screenshot/data ZIPs remain local
and need separate upload as documented above. No hosted bot restart, live Discord
connection, production data mutation or game-host operation was performed.

## Confirmed personal-board report and privacy containment — 2026-11-19

User supplied follow-up screenshots showing they explicitly distinguished the
expected public score summary from an unexpected personal board. Reporter
confirmed the latter and that it belonged to the user. Treat this as a credible,
confirmed report of personal-board exposure; the earlier unconfirmed assessment
is superseded. The actual originating interaction/hosted version and transport
mechanism have not been reproduced or established. No original runtime payload
or observer screenshot at the time of exposure is available. Do not claim that
passing tests disproves the report or that a root-cause fix is proven.

Reviewed all board/score paths, GameStore ownership and historical public Play
handler. Existing code consistently requests ephemeral responses, but had no
runtime check of the actual original message's privacy/recipient before edits.
Added verify_private_board: compare actor and round owner, fetch actual original
response, require ephemeral=True and matching user from interaction_metadata (or
legacy interaction metadata). Missing recipient/privacy data, fetch errors or
mismatches withhold the board. Verify before entrypoint starts, guess/skip
mutations, page/clue/projection edits and all board image/embed delivery. SDK
original_response caches its result within each interaction, so repeated guards
reuse one verified response. Existing replay, private ownership, scoring and
public spoiler-free score behavior remain intact. No database migration.

Private board descriptions now identify the player with a mention; mentions are
suppressed as before. on_ready logs and prints `Portle private board verification
enabled` while preserving the hosting startup marker. Safe warning reasons: owner_mismatch,
non_private_response, recipient_unverified, recipient_mismatch and
verification_unavailable; no tokens, IDs, answers, guesses or raw HTTP errors.
AGENTS and Discord troubleshooting document the invariant and two-account retest.

Validation: final full155 tests passed in6.752s via taskset -c 0-3 .venv/bin/python -m
unittest discover -s tests -v; .local/tests-privacy-full-2026-11-19.log. Added
negative cases for public/missing flags, missing/wrong recipient, wrong state
owner, unavailable HTTP/client responses and raw-error redaction. Verify no
render/edit/upload on failure and no turn consumption/view changes across board
controls; test legacy recipient metadata, owner label and overlapping public
Play clicks with distinct completed results. Existing real-SDK defer flag test,
all manual/daily/restart/concurrency/share/announcement tests pass. Whitespace
checks pass. All network sends mocked and player stores temporary.

This is containment and diagnostic hardening; live cause/resolution remains
unverified. Update/restart the hosted bot, confirm its new startup log, reopen
boards with /portle play, then retest A/B with distinct histories and record the
entry control/client/time if any wrong-player board appears. User was asked what
the reporter clicked and whether hosting had restarted since the prior push;
answers were not available during implementation. No credentials, production
scores/library, live Discord messages, hosting configuration or bot process was
accessed/changed. Existing local/GitHub source workflow is used for the patch;
hosting update and live retest remain the operator's action.

Before release, fetched origin/main and confirmed no upstream divergence; audited
all5 changed source/docs/test files for credential patterns/private runtime paths,
and git diff --check passed. Publication uses the user's existing explicit push
authorization via git push origin HEAD:main. Source-only recovery ZIP is ignored
.local/deploy/Portle-privacy-verification-2026-11-19.zip; it contains no data or
credentials, and must preserve hosted .env/data. Do not call this a verified
root-cause resolution until the hosted two-account test confirms isolation.

## Streamlined hosted code updates — 2026-11-19

User described downloading database/clues/.env, doing a clean reinstall, restoring
those files and starting the bot on every code update. Verified current Bisect
Git installation documentation: Auto Update pulls Git changes on server start;
initial repository cloning uses a reinstall. Existing Portle .gitignore excludes
.env and all data files except data/.gitkeep, confirmed with git ls-files.
Routine in-place Git pulls therefore preserve the runtime files. No updater code
or new dependency is needed for an established Git checkout.

Added a Routine code updates section to docs/BISECT_HOSTING.md: one-time repo/main/
Auto Update/BotStartFile settings, verify .git exists, then normal stop/start and
console/readiness/score checks. Retain regular independent backups without moving
data or restoring backups for every code release. Git/authentication failures
need diagnosis; source-only ZIP overwrite is the in-place fallback. Documented
that clue updates remain separate and a custom PORTLE_CATALOG override prevents
bundled roster updates from taking effect. Do not delete data to fix Git pulls.

User confirmed host Auto Update is already enabled. Next is an ordinary stop/start
without reinstall, inspecting the Git output and whether the new startup privacy
marker appears. No failed ordinary update has yet been reported. If it fails,
request only the Git-related console lines to distinguish missing checkout,
wrong branch, authentication or local tracked-file conflicts. Other host settings,
checkout/authentication and actual startup script remain unverified, so no claim
they were configured/tested remotely. No hosted actions,
database/config/asset edits or live Discord messages. Documentation-only change;
git diff --check is the appropriate validation, no application tests repeated.

## Missing saved clue recovery — current daily only, 2026-11-19

User replaced screenshots and reported a missing saved clue image. Read supplied
backup SQLite strictly with mode=ro/query_only; integrity check passed. Frozen
snapshots reference108 unique old images absent from the new174-image package;
all are available in the supplied backup's clue image folder. Initially prepared
an images-only108-file recovery ZIP, then user explicitly narrowed the repair to
today's shared puzzle. Deliver the six-file package below for the immediate fix.

/home/lambchopper67/Downloads/Portle-todays-clue-images-2026-11-19.zip
contains exactly six hashed PNGs under data/clues/images,1.02MiB,
SHA2564180c281990e506035ca782d80f46e4adf018227e1af6da2bcf26bd6c3588513.
RESTORE.txt/VALIDATION.json and unpacked PNGs are in the same-named Downloads
folder. ZIP has no database, index, .env or code. Stop bot, extract at server root
and MERGE into existing images; keep all new files/index/database/config, restart
and /portle play. No reset/reinstall or database upload. Current daily remains
frozen; new practice/future newly selected puzzles use the new published sets.

Verified ZIP CRC/path allowlist/hash identity and simulated merge over the new
174-image library, yielding180 images while preserving29 published maps and
index bytes. On a temporary backup copy only, actual GameStore.start/get/image
resumed every supplied current-day state and loaded its unlocked images with
unchanged progress. Supplied database SHA256 and source indexes unchanged; no
private IDs, answers or saved player progress published. Detailed validation
stays private in the output folder. No hosted actions performed. Added recovery
guidance to MANUAL_CLUES; no application changes/tests needed beyond real-image
recovery checks. Larger108-image recovery stays local if older rounds need it.
