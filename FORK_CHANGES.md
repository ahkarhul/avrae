# Fork customizations

This fork diverges from upstream `avrae/avrae` in three areas. Keep this file
up to date whenever a customization is added, changed, or removed — it is the
authoritative reference for conflict resolution when cherry-picking upstream
commits.

## 1. Trusted bots can act as players

Set `TRUSTED_BOT_IDS` to a comma-separated list of Discord user IDs. Those
users pass every `member.bot` / `author.bot` gate used to reject automated
players, so a Claude- or AI-driven bot can join combat, roll inline, and be
assigned as a combatant controller.

Touched files:

- `utils/config.py` — `TRUSTED_BOT_IDS` env parsing
- `dbot.py` `on_message` — let trusted bots through the global bot filter
- `cogs5e/dice/cog.py` — inline roll listener + reaction listener
- `cogs5e/initiative/combatant_builders.py` — generic `basic_combatant` controller
- `cogs5e/initiative/cog.py` — `MonsterCombatant` controller + `!init edit -controller` guard

## 2. D&D Beyond entitlements removed

Upstream reads DDB entitlements/subscriptions from DynamoDB, authenticates via
a JWT Auth Service, syncs live HP/slots/etc. back to dndbeyond.com, and
streams game-log events. All of that is gone in this fork. The compendium is
served purely from SRD data (and homebrew you load yourself), so entitlement
gates never apply.

What stayed:

- `cogs5e/sheets/beyond.py` still imports **public** DDB character sheets
  (private sheets now return a friendly error — use gsheets for those).
- LaunchDarkly (`utils/feature_flags.py`) is untouched. Without a SDK key it
  silently returns defaults, so flag-gated upstream features stay reachable
  if you ever set `LAUNCHDARKLY_SDK_KEY`.

What went away:

- Deleted directories: `cogs5e/gamelog/`, `ddb/gamelog/`, `ddb/dice/`,
  `ddb/character/`. Deleted file: `cogs5e/utils/gamelogutils.py`.
- `ddb/client.py` — removed `BeyondClient`; `BeyondClientBase` is now the only
  client and returns `None` from every query.
- `ddb/__init__.py` — exports only `BeyondClientBase`.
- `cogs5e/models/ddbsync.py` — `_preflight()` and `commit()` are no-ops, so
  every sheet-sync call silently succeeds without contacting DDB.
- `dbot.py` — dropped `BeyondClient`/`GameLogClient` imports, dropped the
  `cogs5e.gamelog` cog, dropped the `glclient` setup/teardown, and always
  instantiates `BeyondClientBase`.
- `cogs5e/sheetManager.py` — removed `ddb.gamelog` imports, the
  `send_ddb_ctas` helper + its two callers, and the DDB subscriber token
  lookup in `!playertoken`.
- `confluent_client/producer.py` — dropped `BeyondUser` import and
  `get_ddb_user` fetches; `DDB_USER_ID` is always `None` on Kafka events.
- `requirements.txt` — removed `aiobotocore`, `boto3`, `pyjwt`.

Dormant leftovers kept to minimize merge diffs (not imported anywhere):
`ddb/auth.py`, `ddb/baseclient.py`, `ddb/campaign.py`, `ddb/entitlements.py`,
`ddb/errors.py`, `ddb/utils.py`, `ddb/waterdeep.py`.

All `bot.ddb.get_accessible_entities(...)` / `bot.ddb.get_ddb_user(...)`
callers across `cogs5e/lookup.py`, `gamedata/lookuputils.py`,
`aliasing/helpers.py`, `cogsmisc/core.py`, `ui/charsettings.py`, etc. are
**unchanged** — they already handled `None` returns, which is now the only
possible return.

## 3. Upstream merge workflow

### One-time setup (run locally, not in a sandboxed agent environment)

```bash
git remote add upstream https://github.com/avrae/avrae
git fetch upstream
```

### Periodic sync

```bash
# 1. See what's new upstream
git fetch upstream
git log main..upstream/nightly --oneline

# 2. Review each commit
git show <sha>

# 3. Cherry-pick wanted changes onto our main
git switch main
git cherry-pick <sha>                   # single commit
git cherry-pick <oldest>^..<newest>     # range

# 4. Resolve conflicts using this file as the map of what we changed,
#    then continue
git add <file>
git cherry-pick --continue

# 5. If an upstream commit only touches deleted files, skip it
git cherry-pick --skip

# 6. Verify
python -m pytest tests/
```

### Expected conflict hotspots

| File | Our change | Upstream churn |
|---|---|---|
| `dbot.py` | Removed DDB/gamelog setup | High |
| `cogs5e/dice/cog.py` | Trusted bot checks | Medium |
| `cogs5e/initiative/cog.py` | Trusted bot checks | Medium |
| `cogs5e/initiative/combatant_builders.py` | Trusted bot check | Low |
| `cogs5e/sheetManager.py` | Removed gamelog/DDB CTAs | Medium |
| `cogs5e/sheets/beyond.py` | Public-only importer | Low |
| `cogs5e/models/ddbsync.py` | No-op sync methods | Low |
| `requirements.txt` | Trimmed AWS/JWT deps | Low |

### Files upstream may modify that we've deleted

If `git cherry-pick` fails with "patch does not apply" on any of these, the
right resolution is usually `git cherry-pick --skip`:

- `cogs5e/gamelog/`
- `cogs5e/utils/gamelogutils.py`
- `ddb/gamelog/`, `ddb/dice/`, `ddb/character/`
- `BeyondClient` class in `ddb/client.py`

### Branch layout

- `nightly` — pure mirror of upstream `avrae/avrae@nightly`. Never commit here.
- `main` — customized fork, always ahead of `nightly` by the changes in this
  file.
