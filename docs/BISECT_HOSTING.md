# Host Portle on BisectHosting

Use a Python Discord bot server. The hosted service runs the Discord bot only;
keep Portal Atlas and the clue editor on your own computer. No public website,
reverse proxy or inbound web port is required.

For automatic daily clues, see [automated clue setup](AUTOMATED_CLUES.md#activate-on-the-bot-host).
The host downloads PNGs over HTTPS; rendering runs separately in AWS. Enabling it
requires the pipeline URL/token and a matching timezone, plus one source update
and restart. Preserve the existing hosted database and full clue library.

## 1. Install the application code

Stop the hosting server before changing its files. In the Starbase panel's Files
tab, upload and extract the Portle source ZIP, or install the Git repository:

```text
Repository: https://github.com/SGLifers/Portle.git
Branch: main
```

The server root must contain `bot.py`, `requirements.txt`, `portle/` and `data/`.
Avoid an extra enclosing `Portle-main/` directory. Do not upload `.venv`, `.git`,
`.local`, generated geometry catalogs or Portal Atlas exports. The source ZIP
does not contain credentials, screenshots or player progress.

If the repository is private, Git installation needs read access. File upload is
an alternative that does not require a GitHub token on the host. Bisect's Git
installer requires a reinstall before its first clone: do this only on the empty
hosting server, before adding private files. Later reinstalls that delete files
can erase the live database and clue library. Keep Auto Update off during initial
setup and migration.

## 2. Configure Startup

In Settings → Startup, select a **Python 3.12** runtime if available. This is the
version used to test Portle; ask Bisect support if the available image is older.

Set **BotStartFile** to `bot.py`. This new root-level launcher runs the same bot
as `python -m portle bot`; do not choose `portle/bot.py` directly.

Install dependencies from `requirements.txt` using the panel's requirements-file
support. If the panel only offers **Additional Python Packages**, enter:

```text
discord.py==2.7.1 Pillow==13.0.0 python-dotenv==1.2.4
```

The root launcher also accepts `doctor` for an offline check if the panel supports
startup arguments. With a shell, use `python bot.py doctor`. The normal launch
command is `python bot.py`, with no arguments.

## 3. Upload clues and start fresh

To start without previous scores, upload and extract the private
`portle-clues-only.zip` at the hosting server root after the Git installation.
This supplies `data/clues/index.json` and all saved images under
`data/clues/images/`. Do not upload the older database-containing migration ZIP
for a fresh installation.

On first startup, Portle creates `data/portle.sqlite3` with empty scores and a new
installation seed. This can select a different daily map than the local bot.
After launch, preserve this hosted file across updates to retain new scores.
The current bot uses SQLite directly; it does not connect to Bisect's optional
MySQL/PostgreSQL service. Those would require a separate storage implementation.

Stop the local bot before starting the hosted copy, even with a fresh database.
Keep the local editor for authoring clues. Do not delete the local database as
part of this setup. If a database already exists on the host, uploading clues
does not clear it; the fresh-start instructions assume an empty installation.

### Optional migration of old scores

The following path is only for an installation that wants to preserve old scores.

Before the final snapshot, stop the local Discord bot with Ctrl+C and leave it
stopped after moving to Bisect. Running the same bot locally and remotely can
process interactions twice or split scores between two databases. You may keep
the local editor running, but pause uploads/publishing during the snapshot.

Transfer these private paths, preserving their layout:

```text
data/portle.sqlite3
data/clues/index.json
data/clues/images/<all saved PNGs>
```

Use a SQLite backup snapshot for `portle.sqlite3`, including any committed WAL
changes. Do not copy just a live `.sqlite3` file while ignoring its WAL. Transfer
the entire clue library, including older images retained by existing rounds;
copying only the currently published six-image sets is insufficient.

If supplied a separate private data ZIP, upload and extract it at the server root
after installing the source ZIP. It contains player data and clue answers: upload
it only to this private hosting server. Do not commit it or share a download link.
Remove uploaded archive files from the host after successful extraction.

## 4. Configure the existing Discord application

Create a private `.env` file in the hosting server root (or use matching panel
environment variables). Use the existing application token, entered directly in
the panel. No new Discord application or token reset is necessary.

```dotenv
DISCORD_BOT_TOKEN=replace_with_your_existing_bot_token
DISCORD_GUILD_ID=
PORTLE_CLUE_SOURCE=manual
PORTLE_TIMEZONE=America/Los_Angeles
```

Keep the timezone equal to the local installation's configured value so the
daily rollover does not change. Leave the guild restriction blank for all
installed servers. Default relative data locations already match the layout
above; omit local-machine PORTLE_DATABASE/PORTLE_CLUES/PORTLE_CATALOG overrides.
Panel environment variables take precedence over `.env`.

Shared-score resets are disabled by default. To let administrators in trusted
servers use `/portle reset`, set `PORTLE_RESET_GUILD_IDS` to their comma-separated
server IDs in the hosted `.env` or panel environment, then restart. Use **Copy
Server ID** on each trusted server with Discord Developer Mode enabled. Keep
real IDs private. Empty/unset disables resets everywhere; invalid values stop
startup. This does not limit gameplay or announcements in other servers and does
not require setting `DISCORD_GUILD_ID`. The invoking user must still be an
Administrator. Existing scores and screenshots are preserved.

Keep Public Bot enabled for multi-server installation. Portle does not need
privileged intents or Administrator permission for the bot. Keep the existing
server/channel permissions and Discord Interactions Endpoint URL unchanged;
Bisect's generic example bot configuration is not Portle's configuration.

## 5. Start and verify

1. Start the hosted server and watch its console for dependency/startup errors.
2. Confirm it logs successful command registration and bot readiness. The panel
   must not be repeatedly restarting it or reporting out-of-memory exits.
   Portle prints `successfully finished startup` to stdout, with immediate
   flushing, only when Discord dispatches its ready event. This is the exact
   phrase Bisect's panel requires to recognize a completed startup.
3. In Discord, open `/portle stats` (initially empty on a fresh installation), then
   `/portle play` to start the daily. Confirm the clue image loads. If you chose
   the optional database migration, verify old records and daily progress instead.
4. An administrator can use `/portle practice` for a disposable image/control
   check. Practice results remain private. A future daily completion should post
   its score and persistent Play Portle button in the permitted channel.
5. Restart the hosted bot once and verify scores and an existing public Play
   button still work. Keep the local bot stopped.

Monitor memory during simultaneous games before deciding whether to upgrade the
256 MB plan. Storage usage and RAM usage are separate. Keep an independent copy
of the SQLite snapshot and complete clue library, alongside provider backups.

## Routine code updates

Once the host has an existing Git checkout, use Git Auto Update instead of
reinstalling the server. Bisect documents that Auto Update pulls repository
changes on each server start. Its reinstall/delete-files instructions are for
the initial Git clone; do not repeat that initial-install workflow for routine
updates of an established checkout.

In **Settings → Startup**, configure these once:

| Setting | Value |
| --- | --- |
| Git Repo Address | `https://github.com/SGLifers/Portle.git` |
| Git Branch | `main` |
| Auto Update | Enabled |
| BotStartFile | `bot.py` |

Keep the existing working repository authentication and requirements-file/package
configuration. Do not paste credentials into chat or put them in the Git URL.
Before the first update with this setup, keep a stopped-bot backup and confirm the
host has a Git checkout (`.git/`, which may be hidden in the Files panel).
If it does not, changing Auto Update alone does not establish the initial clone;
use an in-place source ZIP update below while planning that one-time migration.

For each later code update:

1. Stop the bot.
2. Start it normally. Auto Update pulls the pushed `main` changes.
3. Check the console for a successful Git update and bot startup, then verify
   an existing player's scores still appear. The privacy-verification release
   prints `Portle private board verification enabled` when ready.

Leave `.env` and the entire `data/` directory on the host. They are excluded
from Git (`data/.gitkeep` is the only tracked item under `data/`), so a normal
Git pull does not replace the database, clue images/index or custom map list.
There is no routine download/re-upload or clean reinstall. Keep independent
regular backups as a separate operation; updating code does not require restoring
those backups. Dependency changes still require installing the updated
requirements through the existing panel package/requirements setup.

If Auto Update is enabled but the console does not show the new code being
pulled, inspect the Git/authentication error, branch and presence of `.git/`.
If you have always reinstalled, first try one ordinary stop/start and inspect
its Git output; enabling Auto Update does not require repeating the reinstall.
Do not solve a pull failure by deleting live files. Avoid editing tracked code
in the panel; settings belong in `.env` or Startup variables.

Without a working Git updater, stop the bot, upload/extract a **source-only ZIP
over the existing application files**, then start it. Preserve existing `.env`
and `data/`; no clean reinstall or database restore is needed. This updates the
files supplied in that ZIP. If a future release requires removing obsolete code,
follow its explicit removal instructions rather than deleting persistent data.

Clue-image changes are independent: transfer a new clue package only when
updating screenshots. The bundled answer roster updates with code. If you want
that default roster, remove an old `PORTLE_CATALOG=data/map_names.json` override
once; a retained custom override remains independent of code updates.

## Later clue updates

For cross-server result sharing, update/restart and have an Administrator in each
participating server run `/portle results channel:#games`. Finished private daily
boards offer **Share results**; `/portle share` is the shortcut. Existing scores
are reused. This selects the destination for automatic completions too; no
configuration keeps legacy automatic posting in the finishing channel, with
manual sharing off. `/portle results enabled:false` disables individual result
posts in that server. Scheduled recaps are configured separately below. Both bot
and player need View Channel and Send Messages in the results channel. Existing
SQLite data is preserved with additive result-config/delivery tables; keep .env
and all data/ during updates. See the Discord setup guide's sharing section for
duplicate/retry behavior and the pre-upgrade result-post limitation.

For scheduled leaderboards, update the code and restart, then configure each
server with `/portle announcements channel:#games`. Daily posts run at00:05;
Monday weekly/all-time boards at00:10, using the existing `PORTLE_TIMEZONE`.
The schedule runs inside the bot process; no Bisect cron service is required.
Configuration and delivery records are added to the existing SQLite file, so
preserve it during deployments. See [announcement setup](ANNOUNCEMENTS.md).

Continue using the local editor to capture/publish clues. Transfer new PNGs first,
then replace the remote `data/clues/index.json` only after all referenced files
have arrived. Preserve all older remote PNGs. Do not replace the hosted player
database with the old local database when updating clues: live scores now belong
to the hosted copy. Code updates must also preserve `.env` and the entire `data/`
directory. Start with manual file updates until a dedicated sync workflow exists.

### Replacement library with additional map names

The bundled default now includes 58 answers: 30 SG2 official maps, six Community
maps from SpinGate, and 22 SG1 maps. No catalog
override is needed for these maps. After updating the code, remove
`PORTLE_CATALOG` from both `.env` and the panel environment to use this default,
then restart. Existing clue IDs and player progress remain valid. Outskirts needs
six published screenshots or automated scheduled clues before it can appear as a puzzle.

Update the hosted source and restart to enable the latest labelled map menus.
Four SG 2 selectors (Arena, Simulation, Royale, Community) occupy the first four
rows, with clue controls and Share results on the final row. **SG 1 maps** switches
to separate **SG 1 — Arena** and **SG 1 — Simulation** dropdowns for free;
**SG 2 maps** returns. Every dropdown explicitly names its game.
Finished manual boards still fit five controls in
the last row. Keep the existing database and clue library. The default roster
includes all six Community names; !Jump Party Sick has no local source save yet,
so it needs a source import or manual screenshots before becoming an answer.

A prepared replacement package may include `data/map_names.json` alongside
`data/clues/`. To enable answers beyond the bundled roster, set this in `.env`
or the panel environment, then restart:

```dotenv
PORTLE_CATALOG=data/map_names.json
```

The names list and clue index must use matching map IDs. This works with existing
manual-mode bot code; answer dropdowns automatically paginate beyond 25 maps.
When `PORTLE_CATALOG` selects this custom file, bundled roster updates do not
change it. Update the custom file too when renaming or adding answers, preserving
existing map IDs and additional entries. Drought keeps `MAP_Erosion`, with Dought
and Erosion as compatibility aliases. Outskirts uses `MAP_Outskirts`; publish six
screenshots under that ID before it can enter the puzzle rotation.

For an explicitly requested new-clues-only replacement, back up and replace the
clue folder rather than merging old images. Removing old PNGs can break frozen
daily/practice snapshots that still reference them; replacing the index does not
reset those snapshots or scores. Keep the hosted SQLite file and credentials.

## References

- [Bisect Python/pip startup guide](https://help.bisecthosting.com/hc/en-us/articles/40086898596379-How-to-Install-a-Custom-Discord-Bot-with-the-Pip-Installer)
- [Bisect Git installation guide](https://help.bisecthosting.com/hc/en-us/articles/40086761039387-How-to-Install-a-Custom-Discord-Bot-Using-Github)
