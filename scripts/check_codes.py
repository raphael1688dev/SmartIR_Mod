"""Report device code files that cannot send every command a user can select.

Run from the repository root with a Python environment that has Home Assistant
installed (the same one the tests use), because command values are checked with
this integration's own controller code:

    python scripts/check_codes.py                 # every file under codes/
    python scripts/check_codes.py -v codes/climate/1262.json
    python scripts/check_codes.py --json OTHER_TREE/codes > report.json

A path can be a repository root, a ``codes`` directory, a platform directory or
single files; the platform is taken from the parent directory name. Paths do
not have to be inside this repository, so an upstream copy can be checked with
this fork's controllers and compared with ``--json``.

A file is reported as incomplete when any of these hold for something a user
can select:

* ``missing``: no command for a climate mode / fan / (swing) / temperature
  combination, or for a fan direction / speed.
* ``empty``: the command is an empty string, ``None`` or an empty list.
* ``unsendable``: the controller cannot send the value (Broadlink Base64 that
  does not decode, Hex that does not unhexlify, Pronto that the Broadlink
  conversion rejects, ESPHome values that are not a JSON array of integers, or
  a list of commands for a controller other than Broadlink).

Climate combinations are only checked for HVAC modes Home Assistant knows,
because ``climate.py`` drops other ``operationModes`` entries; those entries are
reported separately as ``invalid_mode`` and do not make a file incomplete.
``load`` means the entity cannot be created from the file at all.

Exit status is 1 when any file has a ``load`` problem, otherwise 0.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import itertools
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLATFORMS = ("climate", "fan", "media_player", "light")
INCOMPLETE = ("missing", "empty", "unsendable")
HVAC_MODES = {"heat", "cool", "heat_cool", "auto", "dry", "fan_only"}

if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import homeassistant  # noqa: E402,F401  HA >= 2026.9 aliases voluptuous on import

from custom_components.smartir.controller import (  # noqa: E402
    BroadlinkController,
    ESPHomeController,
    LookinController,
    MQTTController,
    XiaomiController,
)

CONTROLLERS = {
    "Broadlink": BroadlinkController,
    "Xiaomi": XiaomiController,
    "MQTT": MQTTController,
    "LOOKin": LookinController,
    "ESPHome": ESPHomeController,
}


def command_problem(controller: str, encoding: str, value) -> str | None:
    """Return None if the controller can send ``value``, else the problem."""
    if value is None or value == "" or value == []:
        return "empty"
    if isinstance(value, list) and controller != "Broadlink":
        return "unsendable"
    for item in value if isinstance(value, list) else [value]:
        if not isinstance(item, str) or not item:
            return "empty"
        try:
            if controller == "Broadlink":
                if encoding == "Base64":
                    # Home Assistant pads and decodes non-strictly
                    # (broadlink/helpers.py data_packet).
                    base64.b64decode(item + "=" * (-len(item) % 4))
                elif encoding == "Hex":
                    binascii.unhexlify(item)
                elif encoding == "Pronto":
                    BroadlinkController._convert_pronto_to_base64(None, item)
            elif controller == "ESPHome":
                parsed = json.loads(item)
                if not isinstance(parsed, list) or not all(
                    isinstance(x, int) and not isinstance(x, bool) for x in parsed
                ):
                    return "unsendable"
        except (binascii.Error, ValueError, IndexError, TypeError):
            return "unsendable"
    return None


def temperature_keys(minimum: float, maximum: float, precision: float) -> list[str]:
    """Temperature keys climate.py looks up, from minimum to maximum."""
    keys, step = [], 0
    while minimum + step * precision <= maximum + 1e-9:
        value = minimum + step * precision
        value = round(value) if precision == 1 else round(value, 1)
        keys.append(f"{value:g}")
        step += 1
    return keys


def check_file(path: Path, platform: str) -> dict[str, list[str]]:
    """Return the problems of one device code file, by category."""
    issues: dict[str, list[str]] = defaultdict(list)
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        controller = data["supportedController"]
        encoding = data["commandsEncoding"]
        commands = data["commands"]
    except (OSError, ValueError, KeyError, TypeError) as err:
        issues["load"].append(f"{type(err).__name__}: {err}")
        return issues
    ctrl_class = CONTROLLERS.get(controller)
    if ctrl_class is None or encoding not in ctrl_class.SUPPORTED_ENCODINGS:
        issues["load"].append(f"unsupported controller/encoding {controller}/{encoding}")
        return issues

    def need(label: str, value) -> None:
        if problem := command_problem(controller, encoding, value):
            issues[problem].append(label)

    if platform == "climate":
        try:
            modes = data["operationModes"]
            fan_modes = data["fanModes"]
            temps = temperature_keys(
                data["minTemperature"], data["maxTemperature"], data["precision"]
            )
        except (KeyError, TypeError) as err:
            issues["load"].append(f"{type(err).__name__}: {err}")
            return issues
        issues["invalid_mode"].extend(m for m in modes if m not in HVAC_MODES)
        need("off", commands.get("off"))
        if "on" in commands:
            need("on", commands["on"])
        swing_modes = data.get("swingModes") or [None]
        valid_modes = [m for m in modes if m in HVAC_MODES]
        for mode, fan, swing in itertools.product(valid_modes, fan_modes, swing_modes):
            node = commands.get(mode)
            node = node.get(fan) if isinstance(node, dict) else None
            if swing is not None:
                node = node.get(swing) if isinstance(node, dict) else None
            for temp in temps:
                label = "/".join(str(p) for p in (mode, fan, swing, temp) if p is not None)
                if not isinstance(node, dict) or temp not in node:
                    issues["missing"].append(label)
                else:
                    need(label, node[temp])
    elif platform == "fan":
        try:
            speeds = data["speed"]
        except KeyError as err:
            issues["load"].append(f"KeyError: {err}")
            return issues
        need("off", commands.get("off"))
        if "oscillate" in commands:
            need("oscillate", commands["oscillate"])
        # fan.py uses forward/reverse only when both exist, otherwise default.
        directions = (
            ["forward", "reverse"]
            if "forward" in commands and "reverse" in commands
            else ["default"]
        )
        for direction, speed in itertools.product(directions, speeds):
            node = commands.get(direction)
            label = f"{direction}/{speed}"
            if not isinstance(node, dict) or speed not in node:
                issues["missing"].append(label)
            else:
                need(label, node[speed])
    else:
        # media_player / light: each command present is sent on its own.
        def walk(prefix: str, node) -> None:
            if isinstance(node, dict):
                for key, value in node.items():
                    walk(f"{prefix}/{key}" if prefix else key, value)
            else:
                need(prefix, node)

        walk("", commands)
    return {k: v for k, v in issues.items() if v}


def collect(paths: list[Path]) -> list[tuple[Path, str]]:
    """Expand the given paths into (file, platform) pairs."""
    found: list[tuple[Path, str]] = []
    for path in paths:
        if path.is_file():
            found.append((path, path.parent.name))
            continue
        if (path / "codes").is_dir():
            path = path / "codes"
        if path.name in PLATFORMS:
            found.extend((p, path.name) for p in sorted(path.iterdir()) if p.is_file())
            continue
        for platform in PLATFORMS:
            if (path / platform).is_dir():
                found.extend(
                    (p, platform) for p in sorted((path / platform).iterdir()) if p.is_file()
                )
    return found


def check_paths(paths: list[Path]) -> dict[str, dict[str, list[str]]]:
    """Check every file under ``paths``; keys are ``<platform>/<file name>``."""
    return {f"{platform}/{p.name}": check_file(p, platform) for p, platform in collect(paths)}


def is_incomplete(issues: dict[str, list[str]]) -> bool:
    return any(issues.get(k) for k in INCOMPLETE)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("paths", nargs="*", type=Path, default=[REPO / "codes"])
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="list every problem, not only counts")
    parser.add_argument("--json", action="store_true",
                        help="print problem counts per file as JSON")
    args = parser.parse_args(argv)

    results = check_paths(args.paths)
    if not results:
        parser.error("no device code files found")
    load_errors = {n: i for n, i in results.items() if i.get("load")}

    if args.json:
        print(json.dumps({n: {k: len(v) for k, v in i.items()} for n, i in results.items()},
                         indent=1, sort_keys=True))
        return 1 if load_errors else 0

    incomplete = {n: i for n, i in results.items() if is_incomplete(i)}
    per_platform = Counter(n.split("/")[0] for n in results)
    print(f"Files: {len(results)} ({', '.join(f'{k} {v}' for k, v in per_platform.items())})")
    print(f"Incomplete: {len(incomplete)}"
          f" ({', '.join(f'{k} {v}' for k, v in Counter(n.split('/')[0] for n in incomplete).items()) or 'none'})")
    by_category = Counter(k for i in incomplete.values() for k in INCOMPLETE if i.get(k))
    if by_category:
        print("Files per problem (a file can have several): "
              + ", ".join(f"{k} {by_category[k]}" for k in INCOMPLETE if by_category[k]))
    invalid = {n: i["invalid_mode"] for n, i in results.items() if i.get("invalid_mode")}
    print(f"Unknown HVAC modes, ignored by climate.py: {len(invalid)} files")
    print(f"Cannot load: {len(load_errors)} files")

    for name, issues in sorted(results.items()):
        if not issues:
            continue
        counts = ", ".join(f"{k} {len(v)}" for k, v in issues.items())
        print(f"\n{name}: {counts}")
        if args.verbose:
            for kind, labels in issues.items():
                shown = labels if len(labels) <= 20 else labels[:20] + [f"... {len(labels) - 20} more"]
                print(f"  {kind}: {', '.join(map(str, shown))}")
    return 1 if load_errors else 0


if __name__ == "__main__":
    sys.exit(main())
