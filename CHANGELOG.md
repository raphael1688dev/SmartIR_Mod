# Changelog

All notable changes to **SmartIR(Mod)** since fork from [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR).

Versions use `YYYYMMDDrN` format set in `manifest.json`.

---

## Unreleased

### Fixed
- **strings.json, translations** — The options form said the sync topic ends in `<unique_id>`; it ends in `<intent_id>` (derived from the platform, device code and controller data). The text now also says that the topic base must be the same on every Home Assistant instance.

### Docs
- **README.md** — Corrected how to install a pre-release: through the repository page menu in the Marketplace (**Install another version** or **Include pre-releases**). The **Pre-release** switch entity it mentioned is disabled by default, and turning it on does not fetch the versions again.

---

## 20261231r0 — Home Assistant 2027.1 deprecations (2026-12-31)

### Fixed
- **climate.py, light.py** — Stopped importing constants that Home Assistant 2027.1 deprecates (removal in 2028.2): climate `ATTR_HVAC_MODE` and light `ATTR_BRIGHTNESS` / `ATTR_COLOR_TEMP_KELVIN`. On 2027.1 each import logs a warning asking to report it to this integration's author. They are replaced by `ClimateServiceArgument.HVAC_MODE`, `LightServiceArgument` (service call arguments) and `LightEntityStateAttribute` (restored state attributes), which exist since 2026.11 with the same values, so nothing changes on older versions.

### Added
- **scripts/check_codes.py** — Reports device code files that cannot send every command a user can select: missing climate mode / fan / temperature or fan direction / speed combinations, empty commands, and values the controller cannot send (checked with this integration's own controller code). Works on another copy of `codes/` too, for comparing an upstream sync. Currently 68 of 512 files are incomplete, all inherited from upstream. `tests/test_check_codes.py` covers it, including that every file in `codes/` loads and that climate 1080, 1089 and 1090 are complete. Ruff now also checks `scripts/`.

### Changed — upstream device code sync
Synced device codes and docs from upstream `smartHomeHub/SmartIR` master (`cab2eae`, 2026-12-25, just after upstream released 1.18.3). Device codes are downloaded from this repository's `main` branch, so this needs no release; codes that a Home Assistant installation has already downloaded are not replaced automatically.
- **24 existing climate codes** updated to upstream's latest version, only where this fork's copy was identical to upstream's previous version: 1261, 1262, 1264, 1385, 1391, 1394, 1601, 1602, 1604, 1781, 1941, 1945, 1961, 1962, 1963, 2060, 2160, 2220, 2420, 2520, 3320, 3360, 3380, 8800. Most replace the invalid operation mode `fan` with `fan_only`; 1262 renames the fan mode `med` to `mid`; 1945, 2160 and 3380 add missing commands; 1962 fixes Base64 padding. None of the 24 has more missing or unsendable mode / fan / temperature combinations than before. Upstream's fix for 1541 matches this fork's earlier fix. Fork-specific codes (climate 1080, 1089, 1090) are untouched. Not tested on real devices.
- **docs/** — Applied upstream's updates to `CLIMATE.md`, `FAN.md`, `LIGHT.md` and `MEDIA_PLAYER.md` (current ESPHome `actions:` syntax with `carrier_frequency`, codebook limitation notes, the 8800 table row, `colorTemperature` key name). Added upstream's new `CODE_FORMAT.md`, checked against this fork's controllers and platforms; its upstream contribution-policy paragraph is replaced by a note on this fork's MQTT codes. `docs/README.md` links it and now says Home Assistant 2026.11+.
- Upstream 1.18.3's Python changes (persistent notification API, `native_*` climate temperatures, `distutils` removal in the updater, a startup minimum-version check) are already covered in this fork or do not apply: the updater was removed, and the minimum version is enforced by `manifest.json` and `hacs.json`.

### Tests / CI
- **tests.yml** — Latest Home Assistant in the CI matrix: 2026.11.1 → 2026.11.2 → 2026.11.3 → 2026.12.0b2 → 2026.12.0b3 → 2026.12.0 → 2026.12.1 → 2026.12.2 → 2026.12.4 → 2027.1.0b0 (2026.11.0 stays as the minimum).
- **test_setup.py** — `test_no_deprecated_home_assistant_imports`: every name imported from `homeassistant` must be a real module member, not one Home Assistant only serves through its deprecation `__getattr__`. It failed on 2027.1.0b0 before the fix above.
- **tests/requirements.txt** — Added `aiohasupervisor`. From 2027.1 the MQTT integration imports `hassio` at module level (`mqtt/repairs.py`), which needs it; Home Assistant installs it as `hassio`'s requirement (MQTT lists `hassio` in `after_dependencies`), a bare `pip install homeassistant` does not.

### Verified
- 30 tests pass on Home Assistant 2026.11.2. The 2026.11.1 → 2026.11.2 changes in code this integration uses (MQTT unsubscribe across an MQTT entry reload, MQTT discovery unique-id handling, a config validation log message) need no changes here.
- 30 tests pass on Home Assistant 2026.11.3. Its changes near this integration (Marketplace restoring state after a failed install and keeping file permissions on compressed files, MQTT climate's initial HVAC mode) need no changes here.
- 30 tests pass on Home Assistant 2026.12.0b2, also with Python deprecation warnings turned into errors. A full review of 2026.12.0b0 against the Home Assistant modules this integration uses found no needed changes; it removed `MediaPlayerState.STANDBY`, moved the climate `temperature_unit` to capability attributes and dropped the light `min/max_color_temp_kelvin` fallback for `None`, none of which this integration relies on. From b0 to b2, MQTT publishing raises an error while the MQTT client is not set up, which the MQTT controller already passes on as a failed send.
- 30 tests pass on Home Assistant 2026.12.0b3. The b2 → b4 changes in code this integration uses (MQTT retained-message caching per encoding, MQTT YAML repair issues, deprecated constants warned once per caller, a `capabilities` filter for entity selectors) need no changes here. 2026.12.0b4 is not on PyPI yet, so the tests have not run on it.
- 30 tests pass on Home Assistant 2026.12.0. Its changes since 2026.12.0b4 near this integration (the Marketplace keeping the `hacs.json` name of repositories that are not installed, the media player volume intent also matching players that only step the volume) need no changes here.
- 30 tests pass on Home Assistant 2026.12.1. Its changes near this integration (MQTT skipping wildcard subscriptions that were removed while waiting for the broker, the light `brightness_step` minimum in the UI, the `infrared` library version) need no changes here.
- 30 tests pass on Home Assistant 2026.12.2. Its changes near this integration (MQTT discovery and device registry cleanup, the ESPHome voice satellite volume) need no changes here.
- 30 tests pass on Home Assistant 2026.12.4, which includes 2026.12.3. Their changes near this integration (Broadlink leaving learning mode after a failed RF learn, MQTT discovery registry hooks and the MQTT light setup form, Xiaomi Miio network errors while polling, the Marketplace ordering releases by date) need no changes here.
- 44 tests pass on Home Assistant 2026.11.0, 2026.12.4 and 2027.1.0b0. A full review of 2027.1.0b0 against the Home Assistant modules this integration uses found the deprecated constants fixed above and no other needed change: no `@final` member is overridden; `RestoreEntity`, `async_track_state_change_event`, service calls and the config entry setup / unload / options flow APIs this integration uses behave as before (new: config entries whose data can't be stored as JSON, or that share a unique id with another entry, are backed up and removed at startup; options flows abort for entries that are not migrated, which does not apply to this integration's version 1 entries). The MQTT integration now always connects with MQTT 5 (3.1 / 3.1.1 support and the automatic upgrade are gone), so MQTT controllers need a broker that supports MQTT 5.

---

## 20261113r0 — Minimum Home Assistant 2026.11 (2026-11-13)

**Breaking:** requires Home Assistant **2026.11.0** or newer. `20261110r0` is the last release for 2026.5–2026.10; the Marketplace / HACS will not offer this one on older versions (`hacs.json` and `manifest.json` declare the new minimum).

### Changed
- **manifest.json / hacs.json** — Minimum Home Assistant `2026.5.0` → `2026.11.0`.
- **climate.py** — Only the `native_temperature_unit` / `native_current_temperature` / `native_target_temperature` properties remain; the pre-2026.11 names (removed by Home Assistant in 2027.11) are gone.
- **__init__.py** — `async_setup_entry` / `async_unload_entry` follow the Home Assistant 2026.11 convention: they return `None`, setup raises `ConfigEntryError` for an unknown platform, and unload uses `async_unload_platforms_or_raise`. Home Assistant 2026.5–2026.10 required a boolean, which is why this waited for the new minimum.
- **climate / fan / light / media_player** — `async_entity_id_changed` comments no longer mention older versions.
- **README.md** — Installation through the Marketplace that replaced HACS in Home Assistant 2026.11 (same `hacs.json` and releases; existing HACS installs are taken over).

### Tests / CI
- **tests.yml** — Runs on Home Assistant 2026.11.0 (minimum) and 2026.11.1 (latest) instead of 2026.5.0 / 2026.10.0 / 2026.11.1.
- **tests/test_setup.py** — Setup returns `None` and forwards to the platform, unknown platforms raise `ConfigEntryError`, unload returns `None`, and the Home Assistant APIs this minimum relies on exist. Version skips removed from the other tests.

### Verified
- 30 tests pass on Home Assistant 2026.11.0 and 2026.11.1; run against the `20261110r0` code, the 4 tests for the new behaviour fail.

### Also in this release (test suite, previously unreleased)
- **tests/** — pytest suite run against a real `homeassistant` package: every device code file builds an entity with valid HA attributes; climate attributes and the HA 2026.11 `native_*` names; in-place `entity_id` renames; light color modes; config flow translations; and regression tests for the 20261110r0 fixes (sensor listeners released, climate keeps its state when a send fails, media player intents carry the new state, MQTT and LOOKin controllers raise on failure, options can clear a sensor). Against the code before those fixes, 11 of the tests fail.
- **README.md** — "Development" section: how to run the tests.

### CI
- **tests.yml** — New workflow that runs the suite on every push (versions: see Tests / CI above).
- **lint.yml** — Ruff also checks `tests/`.

---

## 20261110r0 — Self-review fixes (2026-11-10)

Found by reviewing the whole integration and reproducing each defect against real `homeassistant` packages.

### Fixed
- **climate / fan / light / media_player** — The state-change listeners for the temperature, humidity and power sensors were never released. Every entry reload (for example after saving the options form) left the old entity alive and still receiving sensor updates until Home Assistant restarted. They are now released with the entity.
- **config_flow.py** — A sensor that was set when the entry was created could not be removed in the options form: clearing the field and saving kept using the old sensor. Cleared fields are now stored as empty.
- **controller.py (MQTT)** — The MQTT controller now waits for `mqtt.publish` to finish, so a failed publish (for example a disconnected broker) is reported instead of being silently ignored.
- **climate.py** — When a command cannot be sent (failed publish, or a mode / fan / temperature combination missing from the device code file), the entity keeps its previous state instead of showing the state that was never sent, and no multi-HA intent is published. `hvac_mode` passed as a plain string is stored as `HVACMode`.
- **media_player.py** — Multi-HA intents for turn on / turn off carried the state from *before* the command (turning on published `off`, turning off published `on`). They now carry the new state.
- **controller.py (LOOKin)** — A failed HTTP request was only logged, so the entity still published a multi-HA intent. The error is now raised.
- **media_player.py** — A device code file without any known command made the entity raise `TypeError` (`supported_features` was a plain `0`).

### Changed
- **intent_sync.py** — Module docstring corrected: the topic uses `intent_id`, not the entity's unique_id; removed a reference to a private notes file.
- **README.md** — Multi-HA section states which controllers report a failed send.

### Not changed
- Broadlink, Xiaomi and ESPHome commands are still handed to their Home Assistant service without waiting for the result (unchanged from upstream; not verifiable here without the hardware).
- fan, light and media player still update their state before sending, as before.

### Verified
- Each defect above reproduced before the fix and gone after it, on `homeassistant` **2026.11.1**, **2026.10.0** and **2026.5.0**; all 4 platforms still load with no warnings.
- Climate codes 1080, 1089 and 1090: all 135 mode / fan / swing / temperature combinations still send a command.

---

## 20261106r0 — Upstream device code sync (2026-11-06)

Synced device codes from upstream `smartHomeHub/SmartIR` master (`3dca407`, 2026-11-05; upstream has not tagged a release for these yet). No integration code changes from upstream.

### Added
- **70 device codes**: 59 climate, 5 fan, 3 light, 2 media player (4 of the climate codes are ESPHome, the rest Broadlink). Listed in `docs/`.

### Changed
- **25 existing device codes** updated to upstream's latest version, only where this fork's copy was identical to upstream's previous version: climate 1027, 1101, 1108, 1117, 1121, 1122, 1124, 1129, 1137, 1263, 1285, 1287, 1320, 1395, 1522, 1627, 1685, 1686, 2321, 2380, 3000, 3120; fan 1160; media player 1360; light 1020. Most only add supported models; 1121, 1686, 1395, 1627, 2321, 3000 and 3120 also change commands (2321, 3000 and 3120 now cover every mode / fan / temperature combination). Fork-specific codes (climate 1080, 1089, 1090) are untouched.
- **docs/** — Applied upstream's updates to `CLIMATE.md`, `FAN.md`, `LIGHT.md` and `MEDIA_PLAYER.md`.
- **const.py / climate.py** — Comments no longer refer to a private notes file that is not part of the repo.

### Fixed
- **codes/climate/7523.json** (Hisense DGR11R2, ESPHome) — 23 commands were JSON arrays missing their closing `]`, so the ESPHome controller rejected them. Closed the arrays; the content is otherwise unchanged from upstream. Not tested on a real device.

### Verified
- Every synced file builds an entity on real `homeassistant` **2026.11.0**, **2026.10.0** and **2026.5.0**, with no warnings.
- New codes: every command decodes the way its controller sends it (Broadlink Base64 checked the way HA's Broadlink integration decodes it). `climate/2322.json` has a `$comment` note inside its command table, which is never sent.
- Updated codes: none got worse. `climate/1117`, `1685` and `2380` still have missing combinations or undecodable commands that were already there before this sync.

---

## 20261105r0 — HA 2026.11.0 GA, upstream 1.18.2 codes (2026-11-05)

### Fixed
- **codes/climate/1541.json** — The Whirlpool ABM859/G code set was stored as `codes/climate/1541` (no `.json` extension) and had a trailing comma, so device code 1541 could never be loaded. Renamed, removed the trailing comma, and applied upstream's `precision` change (`1.0` → `1`). Upstream's own `1541.json` still has the trailing comma.

### Changed
- **climate / fan / light / media_player** — Opt in to HA 2026.11's in-place `entity_id` changes by defining `async_entity_id_changed`. Without it, HA removes and re-adds entities of custom classes that define `async_added_to_hass` / `async_will_remove_from_hass` on every `entity_id` rename, and that fallback is removed in HA 2027.11. Nothing in SmartIR is keyed on its own `entity_id`, so the hook only calls `super()`. Older HA versions never call it.

### Added
- **codes/climate** — Upstream 1.18.2 device codes: 3420 FlinQ, 3440 Winia, 3460 Danby, 3480 Hommer, 3500 Rinnai, 3520 Elco (all Broadlink). Listed in `docs/CLIMATE.md`.

### CI
- **lint.yml** — Validates every file under `codes/`: it must have a `.json` extension and parse.

### Verified
- Smoke test against real `homeassistant` packages **2026.11.0** (GA), **2026.10.0** and **2026.5.0**: all 4 platforms load with no warnings; on 2026.11.0 all 4 entity classes now rename in place.
- HA 2026.11.0 removed `helpers.event.async_track_state_change` (SmartIR only uses `async_track_state_change_event`) and re-keyed restore state by entity registry ID (`RestoreEntity.async_get_last_state` is unaffected).
- Upstream `smartHomeHub/SmartIR` 1.18.2's Python changes (removing the `async_track_state_change` import, minimum HA 2026.11.0) do not apply to this fork.

---

## 20261030r0 — HA 2026.11 climate native_* properties (2026-10-30)

### Fixed
- **climate.py** — HA 2026.11 logs `SmartIRClimate provides the deprecated temperature_unit / current_temperature / target_temperature ... this will stop working in Home Assistant 2027.11`. Added `native_temperature_unit`, `native_current_temperature` and `native_target_temperature`, and kept the old names next to them. When a class provides both, 2026.11+ uses the `native_*` one and does not warn (core `helpers/deprecation.py` `migrate_deprecated_entity_members`). 2026.5–2026.10 keep reading the old names, so the minimum HA version stays `2026.5.0`.
- **translations/en.json** — Added (copy of `strings.json`). HA never reads `strings.json` for custom integrations, only `translations/<language>.json`, with English as the fallback (core `helpers/translation.py`). Until now only `zh-Hant.json` existed, so every other UI language showed no text in the setup and options forms.

### Changed
- **controller.py / intent_sync.py** — Code comments are now English only; removed references to a private notes file that is not part of the repo.
- **README.md** — Compatibility now lists the checked HA versions; the fork-differences table covers the 2026.10 / 2026.11 fixes; links to this changelog; notes the English / Traditional Chinese UI; examples no longer use non-English text or a wrong manufacturer name.

### CI
- **lint.yml** — Validates `translations/en.json` and fails if it drifts from `strings.json`.

### Verified
- Smoke test that loads all 4 platforms against real `homeassistant` packages: **2026.11.0b1** (the 3 warnings reproduce on `20261009r0` and are gone after the fix), **2026.10.0** and **2026.5.0**. No warnings on any version.
- Upstream `smartHomeHub/SmartIR` has no new commits since 2025-07-21 (latest release `1.18.1`); nothing to merge.

---

## 20261009r0 — HA 2026.10 compliance review (2026-10-09)

Reviewed against Home Assistant Core `2026.10.0` source. All changes remain compatible with the declared minimum HA `2026.5.0`.

### Fixed — HA 2026.10 entity contract
- **climate.py** — Removed override of `ClimateEntity.state`, which is `@final` in HA; the base implementation already returns `hvac_mode`. (R1)
- **fan.py** — Replaced override of `@final` `ToggleEntity.state` with an `is_on` override (same on/off semantics). (R2)
- **light.py** — `min_color_temp_kelvin` / `max_color_temp_kelvin` now always return an int (falls back to HA's `DEFAULT_MIN_KELVIN` / `DEFAULT_MAX_KELVIN`); HA 2026.10 declares `-> int` and reports `None` (`breaks_in_ha_version="2026.8"`). (R3)
- **light.py** — `supported_color_modes` now returns a `set`, and a device with no color-temp / brightness commands falls back to `ColorMode.ONOFF` instead of `UNKNOWN`, which HA's `valid_supported_color_modes()` rejects on every state write. `COLOR_TEMP` is only enabled when the device JSON provides a `colorTemperature` list. (R4)

### Fixed — found during review
- **config_flow.py** — YAML `async_step_import` no longer injects a fresh `intent_source_id` into `_abort_if_unique_id_configured(updates=...)`. Previously YAML users got a new source_id **and an entry reload on every restart**. (R5)
- **climate / fan / light** — Set `_attr_should_poll = False` (HA's default is `True`); these entities were polled every 30 s for no reason. (R6)
- **fan.py** — Expose `speed` in state attributes so the existing restore logic can actually recover the speed after restart. (R7)
- **climate.py** — Restored `hvac_mode` / `last_on_operation` and intent payloads are stored as `HVACMode`; `last_on_operation` is now validated before use (previously an invalid restored value could `KeyError` on the next turn-on). Device JSON `operationModes` are normalised to `HVACMode` at init.
- **codes/** — Removed trailing commas that made 3 device JSONs unparseable: `climate/2680.json`, `light/1020.json`, `media_player/1440.json`. All 435 device JSONs now parse. (R8)

### CI
- **lint.yml / ruff.toml** — Python 3.13 → **3.14** (HA 2026.10 requires 3.14.2); ruff `target-version` → `py314`. (R9)
- **lint.yml** — `actions/checkout` v4 → **v7**, `actions/setup-python` v5 → **v7** (both Node 24; removes the Node 20 deprecation warning).

### Verified, no change needed
- All HA symbols used by SmartIR exist in 2026.10.0.
- `import voluptuous as vol` keeps working: since HA 2026.9 the name is aliased to Probatio, and every API we use is in Probatio's compatibility matrix.
- Climate `native_*` temperature property names arrive in **2026.11**, not 2026.10 — intentionally not migrated yet.

---

## 20260531r0 — Tech debt sweep (2026-05-31)

### Fixed
- **fan.py** — `_async_power_sensor_changed` no longer sets `self._speed = None` when external power sensor turns on; restores last known on speed (or first speed in list) so downstream `percentage` / `state` / `send_command` paths remain valid. (D1)
- **controller.py** — Removed dead `command.replace("\\", "")` no-op in `MQTTController.send` and clarified payload behaviour. (D3)

### Changed
- **`__init__.py`** — Hub-level `smartir:` YAML now tolerates legacy `check_updates` / `update_branch` keys with a one-line deprecation warning, instead of failing config validation. (D2)
- **const.py** — Introduced `CODES_SOURCE_URL` template; 4 entity platform files now use it instead of inlined `f"…/main/codes/{platform}/{device_code}.json"`. (D4)
- **light.py** — Extracted brightness / colortemp step calculation into `_stepwise_command()` helper; removes duplication while preserving the historical edge-saturation behaviour. (D5)
- **config_flow.py** — `_make_unique_id` docstring now explicitly distinguishes the entity unique_id from the cross-HA `intent_id`. (D8)

### Docs
- **README.md** — Already updated previous day; no change.
- **docs/README.md** — Replaced upstream stub (with stale `check_updates` / `smartHomeHub` references) with a short index pointing to root README and per-platform docs. (D9)
- **docs/CLIMATE.md / MEDIA_PLAYER.md / FAN.md / LIGHT.md** — Added a "SmartIR(Mod) note" preamble pointing users to Config Flow UI as the primary setup path and to multi-HA sync; rest of upstream-derived schema reference kept intact. (D10)
- **CHANGELOG.md** — This file. (D11)

### CI
- **`.github/workflows/lint.yml`** — Added: ruff lint + Python compile check + JSON validity check (manifest / hacs / strings / translations) on every push and PR. (D14)

---

## 20260518r1 — MQTT race fix

### Fixed
- **intent_sync.py** — `_intent_subscribe` and `_intent_publish` now use `mqtt.async_wait_for_mqtt_client(hass)` instead of `mqtt_config_entry_enabled`, eliminating a startup race where SmartIR would try to subscribe before MQTT's `hass.data['mqtt']` was populated (`KeyError: 'mqtt'`).
- **manifest.json** — Added `"after_dependencies": ["mqtt"]` as a load-order hint.

---

## 20260518r0 — Cross-build intent_id consistency

### Added
- **`compute_intent_id(platform, device_code, controller_data)`** in `intent_sync.py` — derives a deterministic identifier from physical device identity (not entity name / unique_id).
- **`CONF_INTENT_ID`** persisted in `entry.data`. Backfilled on existing entries via `__init__.py async_setup_entry`.

### Fixed
- MQTT intent topic now identical across Config Flow and YAML-imported entries, so multi-HA fan-out works regardless of how each HA was set up. Previously: Config Flow used `{platform}_{device_code}_{name}` fallback (e.g., `climate_1090_BOOTS ROOM AC`), YAML used user-supplied `unique_id` (e.g., `boots_room_ac`) → different topics, no sync.

### Changed
- **intent_sync.py** — `_intent_setup` parameter renamed `unique_id` → `intent_id`; entity files updated.

---

## 20260517 — F6 Config Flow + multi-HA intent sync + audit sweep

### Added
- **Config Flow UI** (`config_flow.py`) — `SmartIRConfigFlow` (platform picker + per-platform forms) and `SmartIROptionsFlow` (`OptionsFlowWithReload`). YAML soft-imports via `SOURCE_IMPORT`; existing `unique_id` preserved so `entity_id` stays the same.
- **Multi-HA intent sync** — opt-in MQTT topic propagation of entity state across HA instances controlling the same physical device. New `intent_sync.py` with `SmartIRIntentMixin`; per-platform `_apply_intent` / `_build_intent_payload`. Backfills `CONF_INTENT_SOURCE_ID` (UUID per entry) on startup.
- **`const.py`** — central constants for `CONF_*`, `PLATFORMS`, `DEFAULT_DELAY`, etc.
- **`strings.json` + `translations/zh-Hant.json`** — UI labels for Config Flow / Options Flow.

### Fixed (7-item audit + 2 hotfixes)
- **F1** — `manifest.json` JSON syntax (missing comma) + required `integration_type: "hub"` and `iot_class: "local_push"` fields.
- **F2** — Migrated `hass.components.persistent_notification.async_create(...)` (removed in HA 2025.3) to `from homeassistant.components import persistent_notification; persistent_notification.async_create(hass, ...)` in `__init__.py` (5 sites). Subsequently the entire updater was removed (see below).
- **F3** — `Helper.downloader(session, source, dest)` 3-arg signature now matched at all 4 call sites; each platform fetches `session = async_get_clientsession(hass)` first.
- **F4** — Removed `@callback` decorator on `async def _async_*_changed` handlers (5 sites); `@callback` is for sync functions only.
- **F5** — `CONF_DELAY` schema unified to `cv.positive_float` across all 4 platforms (was `cv.string` in 3).
- **F7** — `hass.async_add_executor_job(os.makedirs, ..., exist_ok=True)` was passing `exist_ok` as a kwarg to `async_add_executor_job` (which only accepts positional args) — would `TypeError` at startup. Refactored to `functools.partial(os.makedirs, path, exist_ok=True)` across 5 sites.
- **bonus** — `aiohttp` timeout: bare int → `aiohttp.ClientTimeout(total=N)` (2 sites).
- **Hotfix: codes downloader URL** — Was pointing to upstream `smartHomeHub/SmartIR`, which has different `supportedController` values than this fork — using upstream codes broke MQTT-configured devices (wrong controller class). All 5 URLs now point to `raphael1688dev/SmartIR_Mod` on `main` branch.
- **Hotfix: swing_mode KeyError on state restore** — `async_added_to_hass` in climate.py trusted `last_state.attributes.get('swing_mode')` (returning `None`) and overwrote the valid `__init__` default. Now all 4 entity platforms validate restored values against legal sets / ranges and keep the `__init__` default on failure.
- **Hotfix: intent.py filename collision** — Initial multi-HA implementation lived in `intent.py`, which collided with HA's built-in `intent` (voice intent) platform discovery. Renamed to `intent_sync.py`; all 4 entity imports updated.

### Removed
- **Self-updater** — `manifest.json updater` block, `_update()` / `check_updates` / `update_component` services in `__init__.py`, and `services.yaml` (now empty so deleted). HACS handles updates.
- **`hass.components.*`** usage — fully replaced with direct imports per HA 2025.3+ requirement.

### Changed
- **manifest.json** — `name: "SmartIR(Mod)"`, `homeassistant: "2026.5.0"`, fork-pointing `documentation` / `issue_tracker` / `codeowners`. Versioning switched to `YYYYMMDDrN`.
- **Restore-state hardening** — All 4 entity platforms now validate `last_state.attributes` against legal value sets / type+range before restoring; invalid values keep `__init__` defaults.
- **hacs.json** — `homeassistant` minimum bumped to `2026.5.0` to match manifest.

---

## Pre-fork baseline

This fork was created from upstream `smartHomeHub/SmartIR` master at 2026-05-17. See upstream README for prior history.
