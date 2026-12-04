import re

import pytest

from analyzer import CONTENT, Confidence, RiskLevel, ScamType, build_analysis
from localization import CONTENT_HI, OFFICIAL_RESOURCES_HI, SCAM_TYPE_HI, display_analysis

DEVANAGARI = re.compile(r"[ऀ-ॿ]")


def test_every_scam_type_has_hindi_text_matching_the_english_shape():
    assert set(CONTENT_HI) == set(ScamType) == set(SCAM_TYPE_HI)
    for scam_type in ScamType:
        english, hindi = CONTENT[scam_type], CONTENT_HI[scam_type]
        assert len(hindi["signs"]) == len(english["signs"])
        assert len(hindi["actions"]) == len(english["actions"])
        for text in [hindi["summary"], hindi["audience"], hindi["takeaway"], *hindi["signs"], *hindi["actions"]]:
            assert DEVANAGARI.search(text)


def test_hindi_help_lines_keep_the_official_details():
    joined = " ".join(OFFICIAL_RESOURCES_HI)
    assert "1930" in joined and "cybercrime.gov.in" in joined and "sancharsaathi.gov.in" in joined


@pytest.mark.parametrize("scam_type", list(ScamType))
def test_hindi_advice_never_asks_for_secrets_or_money(scam_type):
    text = " ".join(CONTENT_HI[scam_type]["actions"])
    assert not re.search(r"(OTP|पिन|कोड|पासवर्ड).{0,15}(भेजें|दें|बताएं)(?!.*न)", text.replace("न भेजें", "").replace("न दें", "").replace("साझा न करें", ""))
    assert "1930" in text


def test_english_display_matches_the_analysis_and_hindi_is_marked():
    analysis = build_analysis(ScamType.fake_kyc, RiskLevel.high, Confidence.high)
    en, hi = display_analysis(analysis, "en"), display_analysis(analysis, "hi")
    assert en.scam_type == "fake KYC" and en.summary == analysis.summary
    assert hi.language == "hi" and DEVANAGARI.search(hi.scam_type) and DEVANAGARI.search(hi.risk_level)
    assert en.official_resources == analysis.official_resources
