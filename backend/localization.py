"""Text for the Analysis tab in Hindi or English.

The validated Analysis object always keeps its English text and the fixed official help.
This module only builds the display copy the web page shows, so the whole page can be
switched to Hindi. The Hindi wording has not been reviewed by a native speaker.
"""
from typing import Dict, List

from analyzer import Analysis, Confidence, RiskLevel, ScamType
from pydantic import BaseModel

SCAM_TYPE_HI: Dict[ScamType, str] = {
    ScamType.fake_kyc: "फर्जी KYC",
    ScamType.phishing: "फिशिंग",
    ScamType.fake_courier: "फर्जी कूरियर",
    ScamType.fake_job_offer: "फर्जी नौकरी का ऑफर",
    ScamType.investment: "निवेश ठगी",
    ScamType.digital_arrest: "डिजिटल अरेस्ट",
    ScamType.otp_fraud: "OTP ठगी",
    ScamType.impersonation: "नकली पहचान",
    ScamType.payment_scam: "भुगतान ठगी",
    ScamType.fake_customer_support: "फर्जी कस्टमर सपोर्ट",
    ScamType.other_suspicious: "अन्य संदिग्ध गतिविधि",
    ScamType.not_clearly_scam: "स्पष्ट रूप से ठगी नहीं",
}
RISK_HI = {RiskLevel.low: "कम", RiskLevel.medium: "मध्यम", RiskLevel.high: "उच्च"}
CONFIDENCE_HI = {Confidence.low: "कम", Confidence.medium: "मध्यम", Confidence.high: "उच्च"}
UNCERTAINTY_HI = {
    Confidence.low: "सबूत कमजोर हैं। कृपया संदेश की अलग से पुष्टि करें।",
    Confidence.medium: "यह ठगी का एक आम तरीका लगता है, लेकिन पक्का नहीं है।",
}
OFFICIAL_RESOURCES_HI = [
    "1930 पर कॉल करें (राष्ट्रीय साइबर क्राइम हेल्पलाइन)",
    "https://cybercrime.gov.in पर शिकायत करें",
    "Sanchar Saathi पर Chakshu: https://sancharsaathi.gov.in",
]

CONTENT_HI: Dict[ScamType, dict] = {
    ScamType.fake_kyc: dict(
        summary="संदेश कहता है कि KYC अपडेट न करने पर आपका बैंक खाता बंद हो जाएगा और लिंक पर क्लिक करने को कहता है।",
        signs=["खाता बंद होने की धमकी", "KYC की जानकारी या OTP मांगने वाला लिंक", "आज ही कार्रवाई करने का दबाव"],
        audience="बैंक खाताधारक",
        actions=["लिंक पर क्लिक न करें", "अपने कार्ड पर दिए नंबर या बैंक के आधिकारिक ऐप से बैंक से संपर्क करें", "1930 पर शिकायत करें"],
        takeaway="बैंक संदेश में लिंक भेजकर OTP या KYC नहीं मांगते।",
    ),
    ScamType.fake_courier: dict(
        summary="संदेश कहता है कि आपका पार्सल रुका है और लिंक के जरिए छोटी फीस मांगता है।",
        signs=["पार्सल छुड़ाने के लिए छोटी फीस की मांग", "जल्दबाजी में भुगतान करने वाला लिंक", "कम समय सीमा या पार्सल वापस भेजने की धमकी"],
        audience="ऑनलाइन खरीदारी करने वाले या पार्सल का इंतजार करने वाले लोग",
        actions=["लिंक से भुगतान न करें", "ऑर्डर की जांच कूरियर या शॉपिंग के आधिकारिक ऐप में करें", "1930 पर शिकायत करें"],
        takeaway="पार्सल की जांच केवल आधिकारिक ऐप में करें, संदेश के लिंक से नहीं।",
    ),
    ScamType.fake_job_offer: dict(
        summary="संदेश आसान नौकरी और ऊंची कमाई का वादा करता है, लेकिन पहले फीस मांगता है।",
        signs=["बहुत कम काम के बदले ऊंची कमाई", "जॉइन करने से पहले फीस की मांग", "ऑफर बहुत कम समय के लिए मान्य"],
        audience="नौकरी खोजने वाले और छात्र",
        actions=["जॉइनिंग या रजिस्ट्रेशन फीस न दें", "कंपनी की जांच उसकी आधिकारिक वेबसाइट पर करें", "1930 पर शिकायत करें"],
        takeaway="असली नियोक्ता नौकरी देने के लिए पैसे नहीं मांगता।",
    ),
    ScamType.digital_arrest: dict(
        summary="कॉल करने वाले किसी को 'डिजिटल अरेस्ट' में बताकर वीडियो कॉल पर पैसे या आज्ञापालन की मांग करते हैं।",
        signs=["कॉल या वीडियो कॉल पर गिरफ्तारी का दावा", "मामला बंद करने के लिए पैसे की मांग", "कॉल पर बने रहने और किसी को न बताने का आदेश"],
        audience="अनजान अधिकारियों के कॉल पाने वाला कोई भी व्यक्ति",
        actions=["कॉल काट दें", "पैसे न भेजें", "1930 पर शिकायत करें"],
        takeaway="असली एजेंसियां वीडियो कॉल पर गिरफ्तारी नहीं करतीं और पैसे नहीं मांगतीं।",
    ),
    ScamType.investment: dict(
        summary="संदेश निवेश पर बहुत ऊंचे या पक्के रिटर्न का वादा करता है।",
        signs=["पक्के या बहुत ऊंचे रिटर्न का वादा", "जल्दी निवेश करने का दबाव", "अनजान लोग या ग्रुप टिप्स दे रहे हैं"],
        audience="पहली बार निवेश करने वाले लोग",
        actions=["पैसे न भेजें", "जांचें कि कंपनी नियामक के पास पंजीकृत है या नहीं", "1930 पर शिकायत करें"],
        takeaway="बहुत ऊंचा पक्का रिटर्न खतरे का संकेत है।",
    ),
    ScamType.otp_fraud: dict(
        summary="संदेश आपसे कोई कोड, पिन या ऐसा ही गुप्त नंबर साझा करने को कहता है।",
        signs=["OTP, पिन या कोड की मांग", "तुरंत कार्रवाई करने का दावा", "अनजान व्यक्ति का संपर्क"],
        audience="बैंक खाते या फोन वाला कोई भी व्यक्ति",
        actions=["कोई कोड या पिन साझा न करें", "कॉल काट दें या संदेश को अनदेखा करें", "1930 पर शिकायत करें"],
        takeaway="आपका OTP और पिन केवल आपके लिए हैं।",
    ),
    ScamType.fake_customer_support: dict(
        summary="सहायता का रूप धरकर कोई ऐप इंस्टॉल करने या स्क्रीन साझा करने को कहता है।",
        signs=["ऐप इंस्टॉल करने या स्क्रीन साझा करने की मांग", "संदेश या विज्ञापन में मिला सहायता नंबर", "समस्या तुरंत ठीक करने का दबाव"],
        audience="बैंक, ऐप और ऑनलाइन सेवाओं के उपयोगकर्ता",
        actions=["ऐप इंस्टॉल न करें और स्क्रीन साझा न करें", "आधिकारिक वेबसाइट या ऐप पर दिया सहायता नंबर इस्तेमाल करें", "1930 पर शिकायत करें"],
        takeaway="असली सहायता को आपके फोन का नियंत्रण नहीं चाहिए।",
    ),
    ScamType.impersonation: dict(
        summary="संदेश बैंक, अधिकारी या रिश्तेदार बनकर भरोसा जीतने की कोशिश करता है।",
        signs=["भेजने वाला खुद को अधिकारी या रिश्तेदार बताता है", "पैसे या जानकारी की अचानक मांग", "जांच न करने का दबाव"],
        audience="अनजान कॉल या संदेश पाने वाला कोई भी व्यक्ति",
        actions=["अपने पहले से पास मौजूद नंबर पर व्यक्ति की पुष्टि करें", "पैसे या जानकारी न भेजें", "1930 पर शिकायत करें"],
        takeaway="भेजने वाले की पुष्टि किसी भरोसेमंद माध्यम से करें।",
    ),
    ScamType.phishing: dict(
        summary="संदेश आपको लिंक पर क्लिक करके निजी जानकारी भरने के लिए उकसाता है।",
        signs=["अचानक आए संदेश में लिंक", "निजी जानकारी भरने की मांग", "जल्दी कार्रवाई करने का दबाव"],
        audience="ईमेल, संदेश या ऑनलाइन खातों का उपयोग करने वाला कोई भी व्यक्ति",
        actions=["लिंक पर क्लिक न करें", "आधिकारिक ऐप या वेबसाइट खुद खोलें", "1930 पर शिकायत करें"],
        takeaway="क्लिक करने के बजाय आधिकारिक पता खुद टाइप करें।",
    ),
    ScamType.payment_scam: dict(
        summary="संदेश किसी अस्पष्ट कारण से फीस भरने या पैसे भेजने को कहता है।",
        signs=["फीस भरने या पैसे भेजने की मांग", "भुगतान का कारण साफ नहीं", "भुगतान की कम समय सीमा"],
        audience="UPI या लिंक से भुगतान करने वाला कोई भी व्यक्ति",
        actions=["जांच किए बिना भुगतान न करें", "संस्था से उसके आधिकारिक माध्यम से संपर्क करें", "1930 पर शिकायत करें"],
        takeaway="भुगतान से पहले जांचें कि मांगने वाला कौन है।",
    ),
    ScamType.other_suspicious: dict(
        summary="संदेश में कुछ चेतावनी संकेत हैं, लेकिन यह किसी जानी-पहचानी ठगी से साफ मेल नहीं खाता।",
        signs=["जल्दी कार्रवाई करने का दबाव", "पैसे या जानकारी की अचानक मांग"],
        audience="अनचाहे संदेश पाने वाला कोई भी व्यक्ति",
        actions=["अभी कोई कार्रवाई न करें", "भेजने वाले से आधिकारिक माध्यम से पुष्टि करें", "संदेह हो तो 1930 पर शिकायत करें"],
        takeaway="संदेह हो तो कार्रवाई से पहले अलग से जांच करें।",
    ),
    ScamType.not_clearly_scam: dict(
        summary="इस पाठ में ठगी के स्पष्ट चेतावनी संकेत नहीं मिले।",
        signs=["ठगी से जुड़े मजबूत शब्द नहीं मिले", "इसका मतलब यह नहीं कि संदेश सुरक्षित है"],
        audience="संदेश को लेकर असमंजस में कोई भी व्यक्ति",
        actions=["संदेह हो तो भेजने वाले की अलग से पुष्टि करें", "OTP, पिन या पासवर्ड साझा न करें", "बाद में ठगी निकले तो 1930 पर शिकायत करें"],
        takeaway="यह जांच गारंटी नहीं दे सकती कि संदेश सुरक्षित है।",
    ),
}


class AnalysisDisplay(BaseModel):
    language: str
    scam_type: str
    risk_level: str
    confidence: str
    summary: str
    warning_signs: List[str]
    safe_actions: List[str]
    takeaway: str
    target_audience: str
    uncertainty_note: str
    official_resources: List[str]


def display_analysis(analysis: Analysis, language: str) -> AnalysisDisplay:
    """Display copy for the web page, in 'hi' or 'en'."""
    if language == "hi":
        c = CONTENT_HI[analysis.scam_type]
        return AnalysisDisplay(
            language="hi",
            scam_type=SCAM_TYPE_HI[analysis.scam_type],
            risk_level=RISK_HI[analysis.risk_level],
            confidence=CONFIDENCE_HI[analysis.confidence],
            summary=c["summary"],
            warning_signs=list(c["signs"]),
            safe_actions=list(c["actions"]),
            takeaway=c["takeaway"],
            target_audience=c["audience"],
            uncertainty_note=UNCERTAINTY_HI.get(analysis.confidence, ""),
            official_resources=list(OFFICIAL_RESOURCES_HI),
        )
    return AnalysisDisplay(
        language="en",
        scam_type=analysis.scam_type.value,
        risk_level=analysis.risk_level.value,
        confidence=analysis.confidence.value,
        summary=analysis.summary,
        warning_signs=list(analysis.warning_signs),
        safe_actions=list(analysis.safe_actions),
        takeaway=analysis.takeaway,
        target_audience=analysis.target_audience,
        uncertainty_note=analysis.uncertainty_note,
        official_resources=list(analysis.official_resources),
    )
