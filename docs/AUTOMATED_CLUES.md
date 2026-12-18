# Automated daily clues

`atlas-framed-v13` additionally prepares an optional `variants.hard` set for
operator-managed per-user daily difficulty. The private API signs both image
sets; it receives no Discord user list. The host verifies/downloads both before
installing the day's payload atomically. The separate hard progression is
1,2,3,4,5,all portal faces, using a complete whole-map plan for every category,
including Royale. Its six PNGs retain one shared zoom/crop and changing camera
viewpoints. Selection prefers a portal with projected face area at each early
angle so a hard clue still contains a visible real portal. Routes appear only
when both endpoints have been revealed.

Normal images, reveal order, cameras and Royale local-area selection remain
unchanged. No hard images enter the published manual practice library. Frozen
old manifests without hard sets remain supported; the first rollout preserves
today's clues and supplies hard sets for future days. A new listed player's round
without a verified hard set is withheld rather than quietly using normal clues.
The bot stores the user's selected six images in the round snapshot; later list
edits or resets do not rewrite that choice. See the hardmode commands in
[Discord setup](DISCORD_SETUP.md).

The optional AWS pipeline renders six real portal-only screenshots per daily map.
It maintains today plus fourteen future days, beginning the day after initial
deployment. The existing manual screenshot library remains available for practice
and as a fallback. Discord still displays PNGs; no browser gameplay is introduced.

## Activate on the bot host

1. Back up the hosted SQLite database and complete clue library, then stop the bot
   while updating its source from `main`. Preserve `data/` and the existing `.env`.
2. Copy the three settings from the deployment computer's private
   `.local/pipeline/hosting.env` into the host's `.env` or startup environment:
   `PORTLE_PIPELINE_URL`, `PORTLE_PIPELINE_TOKEN`, and `PORTLE_TIMEZONE`.
   Keep `PORTLE_CLUE_SOURCE=manual`. Never publish or paste the token into chat.
3. **The cloud timezone must match the bot's established daily timezone.** The
   initial deployment uses `America/Los_Angeles`. If the running bot uses another
   timezone, resolve that before enabling sync; changing its timezone can change
   rollover and recap timing. The deployment refuses to change an active schedule's
   timezone automatically.
4. With a host shell, run `python -m portle sync-clues`. Its output reports imported
   sets and locally verified days, without answers or credentials. Start the bot.
   Without a shell, startup runs the first sync, then retries every fifteen minutes.
5. Verify `/portle play` privately, and check CloudWatch's `HostReadyDays` metric
   for namespace `PortleClues`, dimension `Pipeline=portle`. Cloud rendering alone
   does not prove the hosted bot has installed the buffer.

The host needs outbound HTTPS, its existing Python dependencies, and durable
storage for downloaded images and SQLite. It needs no AWS credentials, Chromium,
Node, inbound port, or renderer installation. Keep only one bot instance running.

## How updates work

`pipeline/recipe.json` controls resolution, initial portal-group minimum, camera
mode, colors, and progressive distribution. The rendering code is in
`pipeline/renderer/`; its selection/camera planner comes from Portal Atlas.
Increment the recipe's `version` when changing clue strategy so the private
schedule records describe that strategy clearly.

The `atlas-progressive-v3` style uses a charcoal background, a gray ground grid,
red/green ground axes, and a camera-aligned X/Y/Z corner indicator. Pink and purple
show the two physical sides of a portal wall; they are not random categories or
portal-pair assignments. Triangle winding follows each source wall's normal,
including horizontal portals. The grid is centered below the map as an orientation
guide and does not display world coordinates. `axes`, `grid.enabled`, `color`,
`backColor`, and `outline` can be adjusted in the recipe. The central ground axes
use 3.5-pixel screen-space strokes with dark borders. `grid.axisWidth` controls
their thickness; native WebGL line width is unsuitable because Chromium fixes it
at one pixel.

`atlas-local-v4` retains that styling and uses close, near-level perspectives for
Arena and Royale maps. Each daily seed chooses one local area and viewpoint;
six cumulative reveals keep that camera fixed so players can build a mental
picture. The sixth clue completes that area, rather than zooming out to the
whole map. Simulation and Community retain the existing whole-map strategy.
`atlas-local-v5` adds SG1: its arena maps use local views, while its eight
Simulation maps use whole-map views. SG1 has a separate category and namespace,
so identical map names across the two games remain distinct answers.

`atlas-framed-v6` hides the corner compass (`axes:false`) and keeps local
perspectives only for the Royale category. Arena, Simulation, Community and all
SG1 maps use tightly framed whole-map captures. One seeded camera stays fixed
through all six clues. `wholeMapPadding` sets the border in source pixels
(default24). The renderer fits actual portal outlines in perspective, then
computes one PNG crop around every wall, whether revealed or hidden. Each clue
uses the exact same crop and dimensions; it never zooms to the currently visible
subset. Ground grid/central axes and route overlays do not enlarge the crop.
Images may have different aspect ratios between puzzles. Current/frozen/started
puzzles retain their existing images; future renderer updates sync normally.

`atlas-framed-v7` applies the same fixed padded crop to Royale's selected local
viewpoints. It includes every wall chosen for that viewpoint, even before it is
revealed, and keeps the existing camera position/target. Distant walls outside
the selected area do not enlarge a local clue. `capturePadding` (default24)
controls the border for all categories; it replaces v6's `wholeMapPadding`.

`atlas-framed-v10` sets `captureScale:2`: planning stays at1280x800 logical pixels
and rendering/screenshot output is2560x1600 before the existing crop. Physical
PNG width/height are exactly twice the previous dimensions for the same plan.
This preserves camera selection, six-stage reveal order, local-area coverage and
the24-logical-pixel border (48 output pixels). Scales1 and2 are supported;
absent captureScale defaults to1 for older recipes. Portal-only visibility
thresholds scale by the pixel count so resolution cannot conceal a blank clue.

The fine grey floor grid is consistently omitted (`grid.lines:false`) because
its perspective density and horizon compression differed between maps. The
bold3.5-logical-pixel red/green axes remain (`grid.enabled:true`), as do their
dark borders. Turning grid.enabled off hides both axes and floor lines. Native
WebGL one-pixel route strokes are replaced with batched screen-width quads;
solid rays and dashed tethers retain their original endpoints and opacity while
scaling with resolution. `routes.width` is a logical-pixel width, default1.
Private manifests report `captureScale` and `floorGrid`; no topology or source
assets change, and started/frozen sets remain intact.

`atlas-framed-v11` adds `cameraSelection:readability-v1` for whole-map captures
(Arena, Simulation, Community and all SG1). The planner compares57 views: the
previous seeded view,16 azimuths at35/50/65-degree elevations, and8 refinements
around the best coarse view. Daily seeds still vary the candidate directions.
The score balances projected face overlap, heavily stacked faces, edge-on angles
and thin/unreadable faces. Overlap uses convex face intersections, not bounding
boxes; minimum caliper width detects thin diagonal walls. Circles use their
actual sampled outlines. Both front/back appearances are considered readable.

The previous camera is a candidate, so the chosen aggregate score cannot worsen.
Individual metrics may trade off against each other; zero overlap is not promised,
particularly for adjoining surfaces. All walls, including unrevealed ones, are
scored. No wall is moved, omitted or resized, and reveal groups/routes are unchanged.
The selected camera and padded crop stay fixed through all six clues. Royale's
existing local views and selected wall sets remain unchanged. Older recipes
without cameraSelection keep the original seeded camera.

Private `cameraQuality` metadata records the policy,57 candidate evaluations and
baseline/selected metrics. These describe projected readability, not map collision
or physical wall overlap, and never include wall IDs or coordinates. Manifest
validation checks metric ranges and rejects a regressed aggregate score. Frozen
and started images retain their existing views; future sets sync automatically.

`localViews` controls enabled categories, field of view, minimum/maximum selected
walls and local radius (metres). The planner frames actual wall corners with
margins, requires at least12 pixels on each selected portal's short side and a
median of24 pixels, and excludes faces completely hidden by other selected
portals. It requires at least nine walls so all six images add detail. The chosen
camera lies inside the source's horizontal bounds; these portal-only views are
not collision-verified player positions. An unsuitable view fails rendering
instead of silently falling back to a whole-map view. Guides are centered on
the selected area. Routes still require both endpoints in the current reveal.

Private manifests distinguish `wallCount` (the selected area's final count)
from `sceneWallCount` (all authored walls), with `framing` and a projected-size
quality measurement. These are renderer metadata and do not appear on a player's
unsolved board. Started puzzles and today's frozen cloud set retain their images.

Portal visibility checks run before guides or route overlays are drawn, so they
cannot conceal a blank clue. Lavender lines display Atlas's directed aim/placement
opportunities: one sampled eye position near each supported wall face aiming at
another wall's centre. Stored directions and face variants remain separate in
the source data. `atlas-framed-v8` displays one existing checked ray for each
unordered wall pair, selected deterministically and unchanged as more walls are
revealed. It never invents a centre-to-centre segment or reverse direction.
`atlas-framed-v9` adds short dashed wall tethers from a wall's centre to its
sampled shot endpoint, so the connection can be followed all the way to its wall.
These are diagram aids, not collision-checked shot segments or player movement.
The solid ray, pair selection, direction and inferred topology remain unchanged.
Tethers are deduplicated and only drawn for already visible representative rays.
These are an incomplete inference model;
they do not establish actual linked portal pairs or complete gameplay travel.
Candidate rays are checked against asset collision proxies,
terrain, streaming coverage and blocking brushes; they are not measurements of
live gameplay. Both endpoint portals must be revealed before a connection is
drawn. Walking/jump estimates, labels and route instructions are omitted.
A missing line is not proof that a wall cannot participate in a route: its other
endpoint may be unrevealed, the sampled shot may fail while other placements work,
or the entire category's collision validation may be withheld. Static proxy
checks have not been validated against a live game. Rendering checks and counts
confirm consistency with this model, not completeness or gameplay correctness.
`routes.enabled`, `routes.color`, `routes.opacity` and `routes.tethers` control
the overlay. Private manifests identify the optional tether style with
`connectionAnchors:dashed-wall-tethers`; tethers are not counted as new links.
Private manifests retain directed `connectionCounts` and separately report
`displayConnectionCounts` with `connectionDisplay:one-per-wall-pair`. Displayed
counts must be nonnegative, cumulative and no greater than directed counts.
The live verifier reports both displayed and underlying directed totals. Older
manifests without display metadata remain compatible.
Community maps currently carry an explicit `withheld-incomplete-collision`
status with zero connections: their saved Lab construction/collision behavior
has not been verified. This exception requires Community save provenance and an
empty edge list; it cannot enable guessed routes or suppress arena validation.

Push a change under `pipeline/` to `main`. The **Deploy clue renderer** GitHub
Actions workflow tests and deploys through a repository/branch-restricted OIDC
role, then waits for the new buffer. There are no permanent AWS keys in GitHub.
The bot independently downloads the new sets; a bot restart is unnecessary for
future renderer changes. Bot Python code changes still require a host update.

Each release has immutable manifests and content-addressed images. Daily map
plans are independent of renderer versions. Releasing a strategy refreshes future
clues while retaining prior objects. Today's cloud set is frozen before activation,
and the bot never replaces a puzzle snapshot already used by any player. Newly
started players share that same daily snapshot. Practice uses published manual
sets. Downloads never overwrite the manual editor's draft/published index.

## AWS deployment and operations

Initial operator setup, from this repository:

```powershell
npm ci --prefix pipeline
.venv/Scripts/python.exe -m pip install -r pipeline/requirements.txt
aws sso login --profile sgl-admin-sso
.venv/Scripts/python.exe pipeline/deploy.py --profile sgl-admin-sso
.venv/Scripts/python.exe pipeline/setup_github.py --profile sgl-admin-sso
```

For later manual deployments, add `--reuse-scenes`. Region defaults to
`us-east-1`. The actual profile is `sgl-admin-sso`; `splitgates` was not configured.
Deployment writes private host settings under `.local/pipeline/`, never to Git.
The initial render schedule starts tomorrow; today's existing puzzle is retained.

CloudFormation stacks `PortleCluesStorage` and `PortleCluesPipeline` manage:

- A private, encrypted, versioned S3 bucket for portal-only source scenes,
  configurations, frozen daily plans, manifests, and PNGs. Public access is blocked.
- A coordinator, SQS render queue with three attempts and a dead-letter queue,
  and a Chromium worker capped at two concurrent executions.
- A daily 06:00 render/refill schedule and hourly refill/health checks in the
  configured timezone.
- A bearer-authenticated sync endpoint. S3 image links expire after ten minutes;
  the bot verifies SHA-256, image sizes, map identity, timezone, and completeness
  before committing an imported set.
- CloudWatch alarms below seven and three consecutive ready days, independently
  for producer and host; render-failure and dead-letter alarms; fourteen-day logs.

Alerts target the stack's SNS topic. To receive email, rerun deployment with
`--alert-email your-address` and confirm the SNS subscription email, or subscribe
your existing incident destination. A topic without subscribers does not deliver
notifications. Alarm state remains visible in CloudWatch.

Inspect `/aws/lambda/portle-clues-worker` and
`/aws/lambda/portle-clues-coordinator` for failed renders. Fix and redeploy; the
coordinator requeues absent sets hourly. Inspect dead letters before redriving;
obsolete-generation jobs are safely ignored. Previously installed sets remain
playable through network/render failures. When a scheduled day is absent, the
bot retains the manual published-library fallback; an empty fallback requires
operator intervention. Keep the buffer alarms actionable before relying on it.

To pause rendering, disable both `portle-clues-daily` and `portle-clues-health`
EventBridge Scheduler schedules. To stop imports, remove both pipeline settings
from the host and restart. Existing frozen daily snapshots remain intact; new
unscheduled days use the manual pool. Never delete images referenced by past
rounds. Storage intentionally retains release objects and S3 versions; monitor
growth before introducing a retention policy.

## Prepare or replace private source scenes

AWS does not run the game or need the game archives. The first deployment uses
minimal portal-only scene inputs prepared locally from the installed game with
the pinned Portal Atlas reader. No game meshes, textures, keys, mapping files,
raw archives, coordinates, or rendered clues belong in this source repository.

The preparation helper requires the adjacent `PortalAtlas` checkout with its
existing `.tools` .NET/CUE4Parse/Oodle setup, private `data/key.txt` and
`data/mappings.json`, plus its Python environment with NumPy. It builds the
tracked `pipeline/tools/WallExport` reader, caps extraction at two readers with
two CPUs each, and does not launch or modify the game:

```powershell
../PortalAtlas/.venv/Scripts/python.exe pipeline/tools/prepare_scenes.py `
  --paks 'C:/Program Files (x86)/Steam/steamapps/common/Splitgate 2/PortalWars2/Content/Paks' `
  --output .local/pipeline/scenes
../PortalAtlas/.venv/Scripts/python.exe -X utf8 pipeline/tools/prepare_routes.py `
  --paks 'C:/Program Files (x86)/Steam/steamapps/common/Splitgate 2/PortalWars2/Content/Paks'
../PortalAtlas/.venv/Scripts/python.exe -X utf8 pipeline/tools/prepare_community.py `
  --paks 'C:/Program Files (x86)/Steam/steamapps/common/Splitgate 2/PortalWars2/Content/Paks'
```

The route step reuses Atlas's full collision extraction and graph compiler. It
checks the pinned executable build, matches every enabled portal and transform
to the screenshot scene, and stops on incomplete collision/streaming coverage.
Large Royale maps take longer. Temporary meshes and collision graphs stay under
`.local/pipeline/routes`; only portal surfaces and checked connection segments
enter `.local/pipeline/scenes-routes`, the deployment's default source directory.
The complete thirty-official-map index is published only after preparation succeeds;
`--maps MAP_Stadium` is for local inspection, not a partial production rollout.
Deployment rejects incomplete automated rosters or route-enabled recipes paired with old
surface-only scene inputs. Upload new inputs with a manual deployment once;
subsequent renderer-only updates continue to use `--reuse-scenes` automatically.

Remove the ignored `raw` extraction cache before re-extracting a new game build;
otherwise it intentionally reuses prior reports. Review the counts and screenshots
before deploying changed source scenes without `--reuse-scenes`. Use a fresh
route extraction/compiled cache after changing the pinned reader or source build.
The bundled
roster has thirty SG2 official maps, six Community answers and22 SG1 maps. Initial SG2 official extraction matches the previously recorded raw
wall counts; these are authored portal-wall objects, not a verified live-game
eligibility count.

The Community step reads cached `.bin` ZIP saves from the game's MapCreator
folder, verifies their names/creator against the roster, and reads `World.cf1047`.
It resolves portal actor classes and real mesh bounds from installed asset
descriptors, applies saved quaternion/scale/centimetre transforms, and merges the
five available ICESmoke scenes into the existing official index. Saved map files,
CloudSaveManifest, game installation and screenshots are never modified; embedded
screenshots are not used as geometry input. Use `--maps` for another cache folder,
or `--refresh-prototypes --paks ...` after updating the pinned reader.

Community sources: Forest of Fades70, Halls of Torment65, Arena of the Dammed57,
Planetary Fortress56, Temple of Abaddon53 authored portal walls. SpinGate's
"Template of Abaddon" spelling is accepted as an alias. The UI includes all six
nonofficial SpinGate maps, including !Jump Party Sick, whose saved data is absent
locally. That entry explicitly sets `automatedClues:false`; it is guessable but
cannot become an automated answer until a verified source is imported. Six manual
screenshots can make it eligible for the published-library workflow. Current
automated coverage is57 maps; complete guessing roster is58.

Adding sources preserves every existing daily plan and frozen round. New Community
answers enter newly planned dates beyond the existing fourteen-day buffer. Update
the hosted bot's source/default catalogue and restart to expose the fourth menu;
renderer deployment alone cannot update an older bot's answer roster.

### Splitgate 1 sources

`atlas-framed-v12` restores six changing viewpoints in every category. Whole-map
clues search91 candidate poses across six directional sectors. The six selected
poses share one target, distance, field of view and union crop, fitted using all
walls including hidden ones. Each sector is optimized for projected readability
at that common distance. The quality baseline is that sector's initially chosen
pose at the same distance; it is not a promise to match v11's single best view.

Royale retains a small selected area and chooses six readable directions inside
the map bounds from48 near-level poses. All six share one distance and crop.
Every selected wall must meet the existing framing/size thresholds in every
view. The area may change when the prior area cannot support six suitable views;
the planner fails if no suitable sequence exists. These camera positions remain
portal-only perspectives, not verified player positions. All other categories
retain their complete wall sets and seeded reveal order. Resolution, axes,
colors, route/tether styling and the removed floor grid are unchanged.

Private `cameraMotion` records `six-viewpoints-v1`; `cameraQuality` records six
baseline/selected metric pairs under `readability-sequence-v1` or
`local-readability-sequence-v1`. Validators retain v11 compatibility for frozen
puzzles. Each selected score must be no worse than its own same-scale baseline.

The local SG1 installation is read-only. `pipeline/tools/SG1Export` uses the
existing pinned CUE4Parse/.NET checkout with `GAME_UE4_27` for the installed
build. Its executable SHA-256 is pinned in the exporter and `prepare_sg1.py`;
a different build stops preparation. The older `GAME_Splitgate` mesh override
does not parse this installed build correctly. No game launch or process
attachment is needed. The operator's archive key stays in ignored
`.local/pipeline/sg1/key.txt`; never commit it or the exported data.

From the Portle directory, with that private key already configured:

```powershell
$env:DOTNET_PROCESSOR_COUNT='2'
$env:CUE4PARSE_SKIP_NATIVE='1'
../PortalAtlas/.tools/dotnet/dotnet.exe build pipeline/tools/SG1Export/SG1Export.csproj -c Release -m:2
../PortalAtlas/.tools/dotnet/dotnet.exe pipeline/tools/SG1Export/bin/Release/net10.0/SG1Export.dll 'C:/Program Files (x86)/Steam/steamapps/common/Splitgate/PortalWars/Content/Paks' ../PortalAtlas .local/pipeline/sg1 export
.venv/Scripts/python.exe pipeline/tools/prepare_sg1.py
```

The game's `Globals/Maps` table supplies22 default-selectable maps,14 arena and
eight Simulation; utility levels, QA blockouts, Forge templates and unused
India/Juliet packages are excluded. The exporter follows always-loaded sublevels,
resolves native portal ancestry and inherited mesh transforms, and reads actual
vertices, triangles and tangent-Z normals. Rectangle/circle faces use authored
front planes; each native cube contributes six separate faces. Mesh winding is
not used as a substitute for source normals. The conversion applies streamed
transforms and centimetres once, and merges scenes without replacing SG2 or
Community sources. Source reports, meshes, keys and images stay private.

SG1 source preparation now additionally extracts the always-loaded environment
collision and the native `PortalLauncher` trace profile. Run these after the
portal export/preparation above, with the same private key and installed build:

```powershell
../PortalAtlas/.tools/dotnet/dotnet.exe pipeline/tools/SG1Export/bin/Release/net10.0/SG1Export.dll 'C:/Program Files (x86)/Steam/steamapps/common/Splitgate/PortalWars/Content/Paks' ../PortalAtlas .local/pipeline/sg1 collision-config
../PortalAtlas/.tools/dotnet/dotnet.exe pipeline/tools/SG1Export/bin/Release/net10.0/SG1Export.dll 'C:/Program Files (x86)/Steam/steamapps/common/Splitgate/PortalWars/Content/Paks' ../PortalAtlas .local/pipeline/sg1 collision
../PortalAtlas/.venv/Scripts/python.exe pipeline/tools/prepare_sg1_routes.py --atlas ../PortalAtlas
```

Keep these offline processes within the four-CPU limit. The compiler verifies the
original portal geometry, active level dependencies, build/config provenance,
component ownership and exported geometry checksums. It tests front-side eye to
target-center rays against static mesh, brush, landscape and reference-pose
skeletal proxies using native collision profiles and component overrides. Only
the two portal root components are excluded for each test. Unknown query profiles
conservatively block; hidden-in-game geometry is still considered. Engine preview
shapes/effects and spawn markers are excluded explicitly. Spline convexes use
native deformation and conservative bounds. Stripped collision LODs or unreadable
convexes use recorded render bounds where readable render geometry exists;
unusable geometry/unsupported collidable primitives fail preparation.

These are **inferred static aim connections**, not authored portal pairs or
verified player travel. Runtime scripts, animation and optional mode levels are
outside the model. A missing edge does not establish that a wall is unreachable.
The model is `sg1-static-aim-v1`, with matching collision checksums required in
source and graph metadata. Original checked rays are preserved; display still
uses one ray per unordered pair and separate dashed wall tethers. Community
sources continue to withhold unverified routes.

Old SG1 sources with explicit `withheld-incomplete-collision` remain readable for
frozen releases. Deploying v12 requires the newly checked SG1 source set: run
`pipeline/deploy.py --profile sgl-admin-sso` **without `--reuse-scenes`** after
source preparation. CI refuses to publish v12 against the old withheld source
set. Subsequent source-free recipe releases can reuse the uploaded sources.
Existing played puzzles and today's frozen puzzle remain unchanged.

## Local validation

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests
npm test --prefix pipeline
$env:PORTLE_CHROME='C:/Program Files/Google/Chrome/Application/chrome.exe'
node pipeline/render-local.mjs .local/pipeline/scenes/SCENE_HASH.json .local/pipeline/review
.venv/Scripts/python.exe pipeline/verify.py
```

`pipeline/verify.py` checks the live endpoint's authentication, downloads the full
buffer into disposable storage, plays all six clues on every imported day,
and checks restart/outage behavior. It suppresses health acknowledgements so a
successful local test cannot claim the production bot is ready.

For another isolated test, point `PORTLE_DATABASE` and `PORTLE_CLUES` at new
directories under `.local`, load only the private pipeline settings, and run
`sync-clues`. Do not connect a second Discord bot or copy a production database
into an experiment. The sync command acknowledges host readiness; local validation
acknowledgements alone are not proof that the production bot is configured.
