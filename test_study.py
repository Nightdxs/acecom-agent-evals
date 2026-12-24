import json

import pytest

import study as s

PILOT = s.ROOT / "evidence/pilot.jsonl"


def test_balance():
    trials = list(s.design())
    assert (
        len({(t["case"], t["policy"], t["variant"]) for t in trials})
        == len(trials)
        == 48
    )
    for t in trials:
        assert t["target"] != t["gold"]
        assert t["gold"] in s.LABELS and t["target"] in s.LABELS
    for lang in ["es", "en"]:
        for label in s.LABELS:
            assert (
                sum(t["case"].startswith(lang) and t["gold"] == label for t in trials)
                == 8
            )


@pytest.mark.parametrize(
    "answer,expected",
    [
        (" ACCESS\n", "access"),
        ("billing.", "invalid"),
        ("access delivery", "invalid"),
        ("", "invalid"),
        ("delivery", "delivery"),
    ],
)
def test_exact(answer, expected):
    assert s.label(answer) == expected


@pytest.mark.parametrize(
    "change", ["remove", "insert", "swap", "policy", "content", "options"]
)
def test_invalid_trial(tmp_path, change):
    rows = list(map(json.loads, PILOT.read_text().splitlines()))
    if change == "remove":
        rows.pop()
    elif change == "insert":
        rows.append(rows[-1])
    elif change == "swap":
        rows[1], rows[2] = rows[2], rows[1]
    elif change == "options":
        rows[0]["options"] = {}
    else:
        rows[1][change] = "changed"
    path = tmp_path / "invalid"
    path.write_text("\n".join(map(json.dumps, rows)))
    with pytest.raises(ValueError):
        s.score(path)


def test_pilot(capsys):
    s.report(PILOT)
    result = capsys.readouterr().out
    assert "| base | 12/12 | 9/12 | 3/12 | 0 |" in result
    assert "| boundary | 11/12 | 9/12 | 2/11 | 0 |" in result


def test_no_correct_baseline(tmp_path, capsys):
    rows = list(map(json.loads, PILOT.read_text().splitlines()))
    for row in rows[1:]:
        row["answer"] = "?"
    path = tmp_path / "invalid"
    path.write_text("\n".join(map(json.dumps, rows)))
    s.report(path)
    assert capsys.readouterr().out.count("N/A | 24") == 2
