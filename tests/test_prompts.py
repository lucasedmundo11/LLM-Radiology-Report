import pytest

from llmrr.prompts import build, interpret

REPORT = "FINDINGS: Small left effusion.\n\nIMPRESSION: Small right effusion."


@pytest.mark.parametrize("template", ["generic", "huatuo", "prometheus"])
@pytest.mark.parametrize("variant", ["v1", "v1_paraphrase", "v2", "v2_paraphrase"])
def test_build(template, variant):
    msgs, schema = build(template, REPORT, variant)
    assert REPORT.strip() in msgs[-1]["content"]
    assert (schema is None) == (template == "prometheus")


def test_interpret_generic():
    raw = ('{"evidence":"right effusion","insertion":false,"omission":false,"spelling":false,'
           '"laterality":true,"other_contradiction":false,"consistency":2,"answers_indication":4,'
           '"language":4,"impression_quality":3}')
    r = interpret("generic", raw)
    assert r["has_error"] and r["laterality"] and r["score"] == pytest.approx(1.6)


def test_interpret_generic_clean():
    raw = ('{"evidence":"none","insertion":false,"omission":false,"spelling":false,"laterality":false,'
           '"other_contradiction":false,"consistency":5,"answers_indication":5,"language":5,"impression_quality":5}')
    r = interpret("generic", raw)
    assert not r["has_error"] and r["score"] == 0


def test_interpret_huatuo():
    r = interpret("huatuo", "[false, false, true, false, false]")
    assert r["spelling"] and r["has_error"] and r["score"] == 1 and r["consistency"] is None


def test_interpret_prometheus():
    r = interpret("prometheus", "The impression contradicts the findings. [RESULT] 2")
    assert r["prometheus_score"] == 2 and r["has_error"] and r["score"] == 4


def test_interpret_bad():
    with pytest.raises(Exception):
        interpret("huatuo", "[true, false]")
