# Portle

Guess a Splitgate arena from **manually authored screenshot clues**. You capture
six views in Portal Atlas, choose their map answer and reveal order, then Portle
shows the images in a daily or practice Discord guessing game.

## Start

```bash
./setup.sh
.venv/bin/python -m portle editor --port 8742
```

Open **http://127.0.0.1:8742/manage** to choose a map, upload six screenshots and
publish the set. The root URL opens the same editor. Play through Discord;
there is no browser gameplay. The library starts empty; only complete published
sets are eligible. No game installation is required for
this manual workflow. Python 3.12+ is recommended; dependencies stay in `.venv`.

See [manual clue guide](docs/MANUAL_CLUES.md) for the full capture/edit/publish
workflow, image limits and backup instructions.

An optional [automated daily clue pipeline](docs/AUTOMATED_CLUES.md) renders
screenshots in AWS, keeps fourteen future days ready, and imports them into the
bot automatically. Renderer updates deploy independently of the Discord bot.
Without pipeline configuration, the manual workflow remains the default.

## Windows local setup

From PowerShell in this repository:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m portle doctor
.\start_editor.ps1
```

Open http://127.0.0.1:8742/manage. The editor needs no Discord token or player
database. The clone starts with an empty clue library. Windows uses a byte-range
file lock for library writes and the bundled `tzdata` dependency for timezones.
See [local reproduction and code review](docs/LOCAL_REVIEW.md) for this checkout's
validation and remaining findings.

## Capture clues in Portal Atlas

Use the Atlas portal-list checkboxes, **Hide all**, **Show all** or **Only selected**
to choose a visible subset. The **Portals** toggle hides all portal overlays;
**Choose portals for clues** also works on mobile. Uncheck **Labels** and **Lines**
for clean captures. Adjust the camera/cutaway/colors and use **Screenshot** for
each clue. Portle simply displays the images you supply, with no generated portal
selection, image rotation or enforced portal-count progression.

## Game rules

- One daily map shared by players, with private independent progress.
- Six guesses and six screenshots. Each wrong answer or skip unlocks the next clue.
- Review previously revealed images freely. Invalid/repeated map names are free.
- A correct guess or six misses ends the round and unlocks all screenshots.
- Unlimited admin practice in Discord, daily stats/streaks and guild participant leaderboards.
- Daily results post automatically with a Play Portle button; guesses and clue boards stay private.
- Optional server announcements: yesterday's map/results daily, plus weekly and
  all-time standings together each Monday, with shared ranks for ties.

The bundled answer roster contains 58 maps: 30 SG2 official maps, six Community
maps from [SpinGate](https://github.com/djcowchaser/SpinGate), and 22 Splitgate 1 maps.
SG1 answers include `(SG1)` in their names to distinguish shared names; `SG1 Stadium`
and `Splitgate 1 Stadium` are accepted aliases. Drought is the displayed name; Dought and Erosion remain accepted
aliases. Without the automated pipeline, only published maps enter the puzzle rotation, but the full roster
remains available for guessing. One ready set is
sufficient to start. Daily resets at midnight `PORTLE_TIMEZONE` (default `UTC`).

## Discord

Follow [Discord setup](docs/DISCORD_SETUP.md) to create/install your application
and configure a token in a local `.env`, then run:

```bash
./run.sh
```

The bot implementation is tested offline. A live Discord connection still requires
your configured application and bot token; never paste the token into chat.

For a hosted installation, follow the [BisectHosting setup and data migration
guide](docs/BISECT_HOSTING.md). Its Python startup filename is the root `bot.py`.

Portle supports installation in multiple Discord servers with one running bot,
token and clue library. Leave `DISCORD_GUILD_ID` blank for global command
registration; a populated value is only for single-server development. The
offline doctor reports which mode is configured. Each server administrator adds
the same application using Guild Install with `bot` + `applications.commands`.
The application must have Public Bot enabled for other administrators to install
it. See [multi-server setup](docs/DISCORD_SETUP.md#multiple-servers).

The daily puzzle and each player's daily progress/stats are shared across servers.
Leaderboards list only players who have used Portle in that server. Server admins
control their server's command permissions, while practice/reset keep their
runtime Administrator checks. The screenshot editor remains local to the owner;
server administrators do not need the bot token or access to the editor.

| Command | Behavior |
| --- | --- |
| `/portle play` | Open or resume the private daily |
| `/portle practice` | Administrators only: start new private practice |
| `/portle reset player:@member` | Administrators in operator-allowlisted servers: reset that member's shared daily |
| `/portle guess map_name` | Guess the daily, with autocomplete |
| `/portle maps` | List accepted answers |
| `/portle stats` | Daily results and guess distribution |
| `/portle share` | Share your completed daily in this server's configured results channel |
| `/portle autopost enabled:false` | Opt out of automatic results everywhere; add `server_only:true` for this server |
| `/portle serverautopost enabled:false` | Administrators only: disable automatic results in this server |
| `/portle results channel:#games` | Administrators only: configure the channel for result posts |
| `/portle leaderboard` | Overall daily records of this guild's participants |
| `/portle announcements channel:#games` | Administrators only: enable scheduled recaps in this server |
| `/portle help` | Explain the rules |

After updating/restarting the hosted bot, an administrator can enable recaps with
`/portle announcements channel:#games`. Daily posts run at **00:05** and Monday's
weekly/all-time post at **00:10**, using `PORTLE_TIMEZONE`. Omit options to check
status; use `enabled:false` to disable. Settings and delivery records are saved in
the existing SQLite database. New configurations begin with the next scheduled
post. See [scheduled announcements](docs/ANNOUNCEMENTS.md) for scoring, ties,
closed-period map reveals, catch-up and delivery recovery behavior.

The SG 2 board has four alphabetical map dropdowns: **SG 2 — Arena** (18 maps),
**SG 2 — Simulation** (6 maps), **SG 2 — Royale** (6 maps), and **SG 2 — Community** (6 maps), in daily and practice. Selecting a
map immediately submits that guess. Already-guessed maps are removed from the
dropdown. This follows the current round's saved history and resets for new practice rounds. All other
accepted names remain available, including maps without published clues.
All four SG 2 categories are visible together. **SG 1 maps** opens two dropdowns:
**SG 1 — Arena** (14 maps) and **SG 1 — Simulation** (8 maps).
**SG 2 maps** returns to the original menus.
Switching groups is free and keeps the current clue, guesses and round. This fits
Discord's five-row limit without hiding SG1 behind a generic Next button. Royale contains
Drought, Fracture, Glacier, Inferno, Outskirts and Sanctum. Empty categories remain
visible but disabled; completed rounds disable every map menu.

SG1 includes the installed game's 14 default arena maps and eight default
Simulation maps. Its map table determines the playable roster; test/blockout maps,
tutorials and Forge templates are excluded. SG1 portal clues come from the
installed maps, meshes and transforms. SG1 clues use tightly framed whole-map
views, with one camera and crop across all six reveals. SG1 travel lines are withheld until
environment collision is validated. Update/restart the bot to expose the SG1 menu;
new automatic answers enter newly allocated dates after existing frozen plans.

Royale uses close local perspectives, cropped with the same small border around
all walls selected for that viewpoint, including unrevealed walls. Arena, Simulation, Community and SG1 use
the full map with a small border around every portal wall, including hidden
walls, so zoom and framing stay consistent as clues reveal more. The corner
compass and fine grey floor grid are hidden; the bold red/green axes remain.
Captures render at 2x resolution (2560x1600 before cropping), preserving the same
camera, framing and reveal order. Route and axis strokes scale with resolution.
Whole-map captures compare57 camera candidates to reduce overlapping and edge-on
walls, then keep the selected camera and crop fixed across all six clues. All
walls remain in place, including hidden ones used to choose the viewpoint.

Connection lines show inferred placement opportunities, with one checked
representative per wall pair. The underlying directions remain in the source
data. A missing line does not rule out travel; the model is incomplete and has
not been verified against live gameplay.

Community contains Forest of Fades, Halls of Torment, Arena of the Dammed,
Planetary Fortress, Temple of Abaddon, and !Jump Party Sick. "Template of Abaddon"
from SpinGate remains an accepted alias for Temple of Abaddon. Five saved
ICESmoke maps have automated portal clues. !Jump Party Sick needs its saved map
or six manually published screenshots before it can be a puzzle; it remains
available for guessing. Community travel lines are explicitly withheld until
their runtime construction/collision data is verified. Existing scheduled daily
answers stay frozen; new maps enter new dates as the rolling buffer advances.
The optional `/portle guess map_name` command
still supports autocomplete. Earlier/Later clue buttons revisit unlocked
screenshots. Private board controls expire after
15 minutes or a bot restart; `/portle play` restores the daily, while practice
requires starting a new round. No ordinary chat-message reading is needed.

Discord practice requires the player's **Administrator** server permission; a
role name alone does not grant access. Both the command and practice board
controls check current permissions. Members can still play the daily puzzle, and
denied practice requests respond privately. The loopback web server is only a
clue authoring tool; it has no player accounts or gameplay.

Admins in operator-allowlisted servers can use `/portle reset player:@member` to give a server member another
attempt at today's same puzzle. It removes today's result from their stats and
leaderboard, clears their guesses and starts them again at clue1. Earlier daily
history and practice rounds are preserved. The date follows `PORTLE_TIMEZONE`.
Daily progress is shared across servers, so this reset applies to that player's
current daily everywhere this bot runs. Confirmation is private, and old public
result posts remain visible. The player must reopen with Play Portle or
`/portle play`; their previous board stops working. A private SQLite audit retains
the previous state and admin identity. Repeated delivery of the same reset does
not erase a later attempt. Resetting someone with no current progress is a no-op.

Resets are disabled everywhere by default. The bot operator must set
`PORTLE_RESET_GUILD_IDS` to a comma-separated list of trusted server IDs in the
hosted `.env` or panel environment, then restart. Administrators in other servers
cannot reset shared scores. Empty/unset disables resets; malformed values stop
bot startup. This setting is separate from `DISCORD_GUILD_ID` and does not restrict
normal play, practice or announcements. `/portle reset` may remain visible in
other servers, but requests are rejected privately before any score changes.
Offline `doctor` reports only the allowlisted server count, not their IDs.

Finishing a daily puzzle (win or loss) automatically posts your score and colored
squares in every eligible server where both you and this same Portle bot are
members. Each additional server needs an enabled admin-configured results channel
(`/portle results channel:#games`). Portle verifies current membership and both
your and the bot's posting permissions in each destination. In the server where
you finish, the finishing channel remains the fallback if no results channel is
configured. The post identifies the player without
pinging them and contains no answer, guesses or clue images. **Play Portle** on
the post opens or resumes the clicking player's own private daily puzzle, without
a slash command. This public button survives bot restarts and always opens
today's puzzle, even on older posts. The bot must be running for buttons to work.
Practice results stay private.

Automatic posting defaults **on** for users and servers. Use
`/portle autopost enabled:false` to opt out everywhere, or add `server_only:true`
to opt out in the current server only. `enabled:true` turns that scope back on;
global opt-out takes precedence over a per-server preference. Omit `enabled` to
check status. Administrators/owners can use `/portle serverautopost enabled:false`
without first configuring a channel. This stops automatic posts in their server
while leaving explicit Share results available. Existing `/portle results enabled:false`
blocks both automatic and manual posts. Preferences persist in SQLite. Changes
apply to future completions; they do not remove existing posts, backfill old
results, or replay unconfirmed sends.

Automatic posts are reserved in SQLite to prevent duplicates from replayed or
concurrent interactions and restarts. Reopening completed boards does not post
again or backfill older results. If a send fails or its outcome is uncertain, the
bot preserves the game and gives private guidance to check the channel and the
bot's access. Interrupted sends are not automatically retried, to avoid duplicate
public messages.

To explicitly share a daily that was not automatically posted, open `/portle play` in another server and
choose **Share results**, or run `/portle share`. A server administrator first
opts in with `/portle results channel:#games`. Bot and player must both have
View Channel and Send Messages there. Sharing creates a fresh spoiler-free post
with a working Play Portle button; it does not forward a Discord message or
replay the puzzle. It also includes the player in that server's leaderboard.
Only the invoking player's completed current daily is eligible; practice, old
days and unfinished games cannot be shared.

Automatic completions and manual shares use one durable reservation per
player/puzzle/server, so resets, channel changes and restarts cannot duplicate a
confirmed post. Definite Discord403/404/429 rejections can be retried explicitly
with Share results after access is fixed; uncertain/in-progress sends are held.
`/portle results` reports settings, `enabled:false` disables automatic and manual
result posts, and `enabled:true` resumes the saved channel. Scheduled recaps use
their separate `/portle announcements` configuration.
See [result sharing and upgrade limits](docs/DISCORD_SETUP.md#sharing-results-between-servers).

## Data and configuration

`PORTLE_CLUE_SOURCE=manual` is the default. `PORTLE_CLUES` overrides the default
`data/clues/` directory, and `PORTLE_DATABASE` overrides `data/portle.sqlite3`.
The editor does not open a player database. `PORTLE_CATALOG` optionally
provides a custom names-list JSON instead of `portle/map_names.json`.

Drafts and published sets are separate. A started daily snapshots its six immutable
image hashes, so later edits, republishing, unpublishing and restarts cannot change
that puzzle. Back up the entire clue library and SQLite database together. Images,
progress, Discord identifiers, credentials and local settings are ignored by Git.
The editor is an owner tool for this loopback-only installation; it must not be
exposed as an unauthenticated public authoring service.

The original asset-coordinate generator remains an explicit development/legacy
option: set `PORTLE_CLUE_SOURCE=generated`, then run
`.venv/bin/python -m portle import-assets`. `./setup.sh --source /path/to/scenes`
can still import that legacy catalog. Manual mode never silently uses it.
Legacy generated results are retained and kept separate from manual daily stats.

## Verify

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m portle doctor
```

Doctor reports mode, answer count, published-set count and offline Discord command
schema without connecting or printing the token. Tests cover staged publishing,
image validation/privacy, immutable snapshots, future-clue/owner guards, concurrent
writes/actions, restart/rollover, stats, HTTP and mocked Discord interactions.
Legacy real-asset checks run only when those private inputs are present.

See [handoff notes](docs/HANDOFF.md) for validation evidence and process ownership.
