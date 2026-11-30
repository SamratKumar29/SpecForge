import json

import pytest
from pydantic import ValidationError

from specforge.cli import main
from specforge.jsonio import dumps, read_json, write_json
from specforge.models import (
    SCHEMA_MODELS,
    AttemptRecord,
    Category,
    TaskSpec,
    TestSuite,
)

SHA = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"


def spec_dict(**over):
    d = {
        "task_id": "click-8.5.1-path-extensions",
        "slug": "path-extensions",
        "title": "Restrict click.Path to file extensions",
        "category": "new_option_or_param",
        "subsystem": "types",
        "repo": "pallets/click",
        "base_tag": "8.5.1",
        "base_commit": SHA,
        "summary": "Add an extensions argument to click.Path.",
        "requirements": [{"id": "R1", "text": "Path MUST accept extensions."}],
        "interface": [
            {
                "kind": "parameter",
                "qualified_name": "click.Path.extensions",
                "signature": "extensions: Sequence[str] | None = None",
                "semantics": "allowed suffixes",
            }
        ],
        "examples": [{"title": "reject", "code": "x", "expected": "must end with one of: .json.", "exact": True}],
        "out_of_scope": ["to_info_dict()"],
        "exact_strings": ["must end with one of: .json."],
    }
    d.update(over)
    return d


def test_taskspec_roundtrip_via_canonical_json():
    spec = TaskSpec.model_validate(spec_dict())
    assert spec.category is Category.NEW_OPTION
    text = dumps(spec)
    assert '"category": "new_option_or_param"' in text
    assert TaskSpec.model_validate(json.loads(text)) == spec


@pytest.mark.parametrize(
    "over",
    [
        {"unexpected": 1},
        {"base_commit": SHA[:12]},
        {"base_commit": SHA.upper()},
        {"category": "bug_fix"},
        {"requirements": [{"id": "R0", "text": "x"}]},
    ],
)
def test_taskspec_rejects_invalid(over):
    with pytest.raises(ValidationError):
        TaskSpec.model_validate(spec_dict(**over))


def test_testsuite_coverage_ids_and_not_collected():
    base = {"filename": "tests/test_sf_x.py", "content": "", "fail_to_pass": [], "pass_to_pass": [], "dropped": []}
    TestSuite.model_validate({**base, "coverage": {"t::a": ["R1", "R12"]}})
    with pytest.raises(ValidationError):
        TestSuite.model_validate({**base, "coverage": {"t::a": ["req1"]}})
    assert "__test__" not in TestSuite.model_fields


def test_attempt_manual_fix_defaults_false():
    rec = AttemptRecord(
        run_id="r", candidate_id="c", stage="spec", attempt=1, outcome="ok", reason=None,
        llm_calls=0, tokens_in=0, tokens_out=0, cost_usd=0.0, duration_s=0.0,
    )
    assert rec.manual_fix is False


def test_dumps_is_canonical():
    a = dumps({"b": 1, "a": {"y": [2, 1], "x": "é"}})
    b = dumps({"a": {"x": "é", "y": [2, 1]}, "b": 1})
    assert a == b
    assert a.endswith("}\n") and "\r" not in a
    assert a.index('"a"') < a.index('"b"')
    assert '"é"' in a
    assert '[\n      2,\n      1\n    ]' in a  # list order is the caller's job


def test_write_json_bytes(tmp_path):
    p = write_json(tmp_path / "sub" / "x.json", {"k": "v"})
    assert p.read_bytes() == b'{\n  "k": "v"\n}\n'
    assert read_json(p) == {"k": "v"}


def test_schema_command_is_deterministic(tmp_path, capsys):
    out1, out2 = tmp_path / "s1", tmp_path / "s2"
    assert main(["schema", "--out", str(out1)]) == 0
    assert main(["schema", "--out", str(out2)]) == 0
    names = sorted(p.name for p in out1.iterdir())
    assert names == sorted(f"{m.__name__}.json" for m in SCHEMA_MODELS)
    for name in names:
        assert (out1 / name).read_bytes() == (out2 / name).read_bytes()
        assert read_json(out1 / name)["title"] == name.removesuffix(".json")
