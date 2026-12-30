"""scripts/check_codes.py: the device code quality report."""
import importlib.util
import json

import pytest

from common import PRODUCTION_CLIMATE_CODES, REPO

_spec = importlib.util.spec_from_file_location("check_codes", REPO / "scripts" / "check_codes.py")
check_codes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_codes)

B64 = "JgAMAAABAAAAAAAADQUAAA=="


def _write(tmp_path, platform, data, name="1.json"):
    path = tmp_path / platform / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def _climate(**overrides):
    data = {
        "manufacturer": "Test",
        "supportedModels": ["T"],
        "supportedController": "Broadlink",
        "commandsEncoding": "Base64",
        "minTemperature": 16,
        "maxTemperature": 17,
        "precision": 1,
        "operationModes": ["cool"],
        "fanModes": ["low"],
        "commands": {"off": B64, "cool": {"low": {"16": B64, "17": B64}}},
    }
    data.update(overrides)
    return data


def test_complete_climate_file_has_no_problems(tmp_path):
    assert check_codes.check_file(_write(tmp_path, "climate", _climate()), "climate") == {}


@pytest.mark.parametrize(
    ("commands", "expected"),
    [
        ({"off": B64, "cool": {"low": {"16": B64}}}, {"missing": ["cool/low/17"]}),
        ({"off": "", "cool": {"low": {"16": B64, "17": None}}},
         {"empty": ["off", "cool/low/17"]}),
        ({"off": B64, "cool": {"low": {"16": B64, "17": "not*base64"}}},
         {"unsendable": ["cool/low/17"]}),
    ],
)
def test_climate_problems_are_reported(tmp_path, commands, expected):
    path = _write(tmp_path, "climate", _climate(commands=commands))
    assert check_codes.check_file(path, "climate") == expected


def test_climate_unknown_hvac_mode_is_ignored_not_incomplete(tmp_path):
    # climate.py drops operationModes entries Home Assistant does not know.
    path = _write(tmp_path, "climate", _climate(operationModes=["cool", "fan"]))
    issues = check_codes.check_file(path, "climate")
    assert issues == {"invalid_mode": ["fan"]}
    assert not check_codes.is_incomplete(issues)


def test_climate_swing_and_half_degree_keys(tmp_path):
    data = _climate(
        minTemperature=16, maxTemperature=17, precision=0.5, swingModes=["on"],
        commands={"off": B64, "cool": {"low": {"on": {"16": B64, "16.5": B64}}}},
    )
    assert check_codes.check_file(_write(tmp_path, "climate", data), "climate") == {
        "missing": ["cool/low/on/17"]
    }


def test_fan_uses_default_unless_both_directions_exist(tmp_path):
    base = {"manufacturer": "T", "supportedModels": [], "supportedController": "Broadlink",
            "commandsEncoding": "Base64", "speed": ["low", "high"]}
    only_forward = {**base, "commands": {"off": B64, "forward": {"low": B64, "high": B64}}}
    assert check_codes.check_file(_write(tmp_path, "fan", only_forward), "fan") == {
        "missing": ["default/low", "default/high"]
    }
    both = {**base, "commands": {"off": B64, "forward": {"low": B64, "high": B64},
                                 "reverse": {"low": B64}}}
    assert check_codes.check_file(_write(tmp_path, "fan", both, "2.json"), "fan") == {
        "missing": ["reverse/high"]
    }


def test_esphome_values_must_be_integer_arrays(tmp_path):
    base = {"manufacturer": "T", "supportedModels": [], "supportedController": "ESPHome",
            "commandsEncoding": "Raw"}
    data = {**base, "commands": {"on": "[9000, -4500]", "off": "[9000, -4500", "mute": '["a"]'}}
    assert check_codes.check_file(_write(tmp_path, "media_player", data), "media_player") == {
        "unsendable": ["off", "mute"]
    }


def test_unsupported_encoding_cannot_load(tmp_path):
    path = _write(tmp_path, "climate", _climate(commandsEncoding="Raw"))
    assert list(check_codes.check_file(path, "climate")) == ["load"]


def test_every_repository_code_file_loads():
    """Every file under codes/ is checked and none fails to load.

    Also keeps the script working when controller.py changes, since the script
    checks command values with the controllers' own conversion code.
    """
    results = check_codes.check_paths([REPO / "codes"])
    assert len(results) == len(list((REPO / "codes").glob("*/*.json")))
    assert {n: i["load"] for n, i in results.items() if i.get("load")} == {}
    assert check_codes.main([str(REPO / "codes"), "--json"]) == 0


@pytest.mark.parametrize("code", PRODUCTION_CLIMATE_CODES)
def test_production_climate_codes_are_complete(code):
    issues = check_codes.check_file(REPO / "codes" / "climate" / f"{code}.json", "climate")
    assert not check_codes.is_incomplete(issues), issues
