# Fork Customisation Log

This file documents every deliberate change made to `ahkarhul/avrae` relative
to upstream `avrae/avrae`. Update it whenever you add or remove a customisation.
During upstream cherry-picks, expect conflicts on the files listed here.

---

## [FORK] Trusted-bot player support

**Why:** Allows a Claude bot (or any approved bot) to participate in initiative,
roll dice, and control combatants as if it were a human player.

**Config:** Set `TRUSTED_BOT_IDS=comma,separated,discord,user,ids` in the bot's
environment.

**Changed files:**
| File | Change |
|---|---|
| `utils/config.py` | Added `TRUSTED_BOT_IDS` set and `is_trusted_bot(user)` helper |
| `dbot.py` | `on_message`: skip only untrusted bots |
| `cogs5e/dice/cog.py` | `on_message` / `on_reaction_add`: skip only untrusted bots |
| `cogs5e/initiative/cog.py` | Controller assignment and guard: pass trusted bots |
| `cogs5e/initiative/combatant_builders.py` | Controller assignment: pass trusted bots |

---

## [FORK] DDB entitlements removed; all content treated as owned

**Why:** The D&D Beyond entitlement system requires AWS DynamoDB, JWT auth,
LaunchDarkly feature flags, and a live DDB connection. None of these are
available in a self-hosted fork. Content is treated as universally owned
via the `_AllAccess` sentinel so workshop aliases and gamedata lookups work
without any entitlement checks.

**Deleted directories:**
- `cogs5e/gamelog/` — DDB game log cog
- `ddb/gamelog/` — game log client
- `ddb/dice/` — DDB dice module
- `ddb/character/` — DDB character storage service (DynamoDB-backed)

**Stubbed files (kept for minimal merge-diff surface):**
| File | Status |
|---|---|
| `ddb/auth.py` | Minimal `BeyondUser` class; JWT logic removed |
| `ddb/client.py` | `BeyondClient` deleted; `BeyondClientBase` returns `_AllAccess` |
| `ddb/__init__.py` | Exports only `BeyondClientBase` |
| `cogs5e/models/ddbsync.py` | No-op `DDBSheetSync`; all sync methods empty |
| `utils/feature_flags.py` | `AsyncLaunchDarklyClient` returns `default` for every flag |

**Other changed files:**
| File | Change |
|---|---|
| `dbot.py` | Always `self.ddb = BeyondClientBase()`; gamelog cog removed from load list; GameLogClient setup/teardown removed |
| `cogs5e/sheetManager.py` | Removed gamelog imports and `send_ddb_ctas()` function and call sites |
| `gamedata/compendium.py` | Removed `ldclient` import; removed GridFS feature-flag branch for monsters; added empty-collection fallback to `load_all_json()` |
| `cogs5e/initiative/utils.py` | `nlp_feature_flag_enabled()` returns `False` directly |
| `requirements.txt` | Removed `aiobotocore`, `boto3`, `pyjwt`, `launchdarkly-server-sdk` |

---

## [FORK] SRD content seeded in `res/`

**Why:** MongoDB `static_data` is never auto-populated on a fresh fork.
Without data the compendium is empty and all lookups return nothing.

**What:** Copied SRD slice from `tests/static/compendium/` into `res/`.
When `load_all_mongodb()` finds an empty `static_data` collection it falls
back to `load_all_json()` which reads from `res/*.json`.

To populate MongoDB for a production deploy, upsert each file's contents
into the `static_data` collection keyed by the filename stem (e.g. `"spells"`).

**Changed files:**
| File | Change |
|---|---|
| `res/*.json` (13 files) | SRD fixture data; tracked via `.gitignore` exception |
| `.gitignore` | Added `!res/*.json` exception |
| `gamedata/compendium.py` | Empty-collection fallback in `load_all_mongodb()` |

---

## Upstream merge workflow

```bash
# One-time setup
git remote add upstream https://github.com/avrae/avrae
git fetch upstream

# Periodic sync
git fetch upstream
git log nightly..upstream/nightly --oneline  # what's new?
git show <hash>                               # review a commit
git switch claude/plan-avrae-modifications-vGFa2
git cherry-pick <hash>                        # apply it
# resolve conflicts, then:
git add <file> && git cherry-pick --continue
python -m pytest tests/
git push origin upstream/nightly:nightly      # advance the mirror
```

### Files that will almost always conflict

- `dbot.py`
- `cogs5e/dice/cog.py`
- `cogs5e/initiative/cog.py`
- `cogs5e/initiative/combatant_builders.py`
- `cogs5e/sheetManager.py`
- `gamedata/compendium.py`
- `utils/feature_flags.py`
- `ddb/client.py`
- `requirements.txt`

### Deleted-file conflicts

If upstream patches `cogs5e/gamelog/`, `ddb/gamelog/`, `ddb/dice/`, or
`ddb/character/`, the cherry-pick will fail with "patch does not apply".
Resolution: `git cherry-pick --skip` (we intentionally removed them).
