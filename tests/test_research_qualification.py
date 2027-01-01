import pytest

from trading_journal.research import qualify


def fixture():
    evidence = "https://example.org/fixture"
    candidate = {"ticker": "ABC", "evidence": [{"url": evidence, "source_type": "market"}],
                 "checks": {gate: {"status": "pass", "reason": "Recorded fixture evidence",
                                    "evidence_urls": [evidence]} for gate in ("tradeability", "expectations", "risk")}}
    frozen = {"market_cap_usd": "1000000000", "average_traded_value_usd": "30000000",
              "history": {"bars": [{"close": "10"}]}}
    return candidate, frozen


@pytest.mark.parametrize("field,value", [("market_cap_usd", None), ("market_cap_usd", "NaN"),
                                        ("market_cap_usd", "499999999"), ("market_cap_usd", "10000000001"),
                                        ("average_traded_value_usd", "24999999")])
def test_missing_or_failed_frozen_facts_cannot_qualify(field, value):
    candidate, frozen = fixture()
    frozen[field] = value
    with pytest.raises(ValueError):
        qualify(candidate, frozen)


def test_analysis_cannot_replace_missing_facts_and_checks_need_evidence():
    candidate, frozen = fixture()
    qualify(candidate, frozen)
    candidate["checks"]["risk"]["evidence_urls"] = ["https://example.org/not-recorded"]
    with pytest.raises(ValueError, match="recorded evidence"):
        qualify(candidate, frozen)
