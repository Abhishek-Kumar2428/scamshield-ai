"""Bilingual (English + Hindi) slide text, built from ONE validated Analysis.

Every scam type has 4 hand-written slides in both languages with the same
meaning. Slide 5 (official help) is fixed in code, never written by a model.
"""
from typing import Dict, List

from analyzer import Analysis, ScamType

BRAND = "EnfoldAI"
MAX_WORDS_PER_SLIDE = 12

# type -> language -> [hook, what it is, warning signs, what to do]
SLIDES: Dict[ScamType, Dict[str, List[str]]] = {
    ScamType.fake_kyc: {
        "en": ["Account will be blocked? Pause first.",
               "A message pushes you to update KYC through a link.",
               "Threats, links and OTP requests are warning signs.",
               "Do not click. Check in your bank's official app."],
        "hi": ["खाता बंद होगा? पहले रुकें।",
               "संदेश लिंक के जरिए KYC अपडेट करने का दबाव डालता है।",
               "धमकी, लिंक और OTP की मांग चेतावनी के संकेत हैं।",
               "क्लिक न करें। अपने बैंक के आधिकारिक ऐप में जांचें।"],
    },
    ScamType.fake_courier: {
        "en": ["Parcel fee message? Check before paying.",
               "A message asks a small fee to release your parcel.",
               "Payment links, short deadlines and return threats are warning signs.",
               "Do not pay. Check the order in the official app."],
        "hi": ["पार्सल फीस का संदेश? भुगतान से पहले जांचें।",
               "संदेश आपका पार्सल छुड़ाने के लिए छोटी फीस मांगता है।",
               "भुगतान लिंक, कम समय और धमकी चेतावनी के संकेत हैं।",
               "भुगतान न करें। आधिकारिक ऐप में ऑर्डर जांचें।"],
    },
    ScamType.fake_job_offer: {
        "en": ["Easy job, big pay? Be careful.",
               "A message offers high pay but asks for a fee first.",
               "High pay, joining fees and short deadlines are warning signs.",
               "Do not pay. Check the company on its official website."],
        "hi": ["आसान नौकरी, ऊंची कमाई? सावधान रहें।",
               "संदेश ऊंची कमाई का वादा कर पहले फीस मांगता है।",
               "ऊंची कमाई, जॉइनिंग फीस और कम समय चेतावनी के संकेत हैं।",
               "फीस न दें। कंपनी को उसकी आधिकारिक वेबसाइट पर जांचें।"],
    },
    ScamType.digital_arrest: {
        "en": ["No agency arrests anyone over a video call.",
               "Callers claim you are under digital arrest and demand money.",
               "Arrest threats and money demands are warning signs.",
               "Hang up. Do not send money. Report it."],
        "hi": ["कोई एजेंसी वीडियो कॉल पर किसी को गिरफ्तार नहीं करती।",
               "कॉल करने वाले डिजिटल अरेस्ट बताकर पैसे मांगते हैं।",
               "गिरफ्तारी की धमकी और पैसे की मांग चेतावनी के संकेत हैं।",
               "कॉल काट दें। पैसे न भेजें। शिकायत करें।"],
    },
    ScamType.investment: {
        "en": ["Guaranteed returns? No investment is risk free.",
               "A message promises very high or guaranteed returns.",
               "Guaranteed profit, rush to invest and unknown tipsters are warning signs.",
               "Do not send money. Check the firm with the regulator."],
        "hi": ["पक्का रिटर्न? कोई निवेश जोखिम-मुक्त नहीं होता।",
               "संदेश बहुत ऊंचे या पक्के रिटर्न का वादा करता है।",
               "पक्का मुनाफा, जल्दबाजी और अनजान सलाहकार चेतावनी के संकेत हैं।",
               "पैसे न भेजें। जांचें कि फर्म नियामक के पास पंजीकृत है।"],
    },
    ScamType.otp_fraud: {
        "en": ["Someone asking for your OTP? Stop.",
               "A message asks you to share a code or PIN.",
               "Requests for OTP, PIN or CVV are warning signs.",
               "Never share it. End the call and report."],
        "hi": ["कोई आपका OTP मांग रहा है? रुकें।",
               "संदेश आपसे कोड या पिन साझा करने को कहता है।",
               "OTP, पिन या CVV की मांग चेतावनी के संकेत हैं।",
               "कभी साझा न करें। कॉल काटें और शिकायत करें।"],
    },
    ScamType.fake_customer_support: {
        "en": ["Support asking for app or screen access? Stop.",
               "Someone posing as support wants control of your phone.",
               "App installs, screen sharing and rushed fixes are warning signs.",
               "Refuse. Use the number on the official website."],
        "hi": ["सहायता ऐप या स्क्रीन एक्सेस मांग रही है? रुकें।",
               "सहायता बनकर कोई आपके फोन का नियंत्रण चाहता है।",
               "ऐप इंस्टॉल, स्क्रीन साझा करना और जल्दबाजी चेतावनी के संकेत हैं।",
               "मना करें। आधिकारिक वेबसाइट पर दिया नंबर इस्तेमाल करें।"],
    },
    ScamType.impersonation: {
        "en": ["Is the sender really who they say?",
               "Someone claims to be an official, bank or relative.",
               "Sudden money requests and pressure not to verify are warning signs.",
               "Check through a number you already know."],
        "hi": ["क्या भेजने वाला वही है जो वह कहता है?",
               "कोई खुद को अधिकारी, बैंक या रिश्तेदार बताता है।",
               "अचानक पैसे की मांग और दबाव चेतावनी के संकेत हैं।",
               "जिस नंबर को जानते हैं, उस पर पुष्टि करें।"],
    },
    ScamType.phishing: {
        "en": ["Unexpected link asking for details? Pause.",
               "A message pushes you to click a link and enter details.",
               "Surprise links, login requests and urgency are warning signs.",
               "Do not click. Open the official website yourself."],
        "hi": ["अनजान लिंक जानकारी मांग रहा है? रुकें।",
               "संदेश लिंक खोलकर जानकारी भरने का दबाव डालता है।",
               "अचानक लिंक, लॉगिन की मांग और जल्दबाजी चेतावनी के संकेत हैं।",
               "क्लिक न करें। आधिकारिक वेबसाइट खुद खोलें।"],
    },
    ScamType.payment_scam: {
        "en": ["Asked to pay a fee? Check first.",
               "A message asks for money without a clear reason.",
               "Unclear fees, short deadlines and payment links are warning signs.",
               "Do not pay. Verify through the official channel."],
        "hi": ["फीस देने को कहा गया? पहले जांचें।",
               "संदेश बिना साफ कारण के पैसे मांगता है।",
               "अस्पष्ट फीस, कम समय और भुगतान लिंक चेतावनी के संकेत हैं।",
               "भुगतान न करें। आधिकारिक माध्यम से जांचें।"],
    },
    ScamType.other_suspicious: {
        "en": ["Something feels off? Verify first.",
               "This message has some warning signs, not a clear match.",
               "Pressure to act fast and sudden requests are warning signs.",
               "Do not act yet. Check through an official channel."],
        "hi": ["कुछ ठीक नहीं लग रहा? पहले जांचें।",
               "इस संदेश में कुछ चेतावनी संकेत हैं, पर साफ मेल नहीं।",
               "जल्दी करने का दबाव और अचानक मांगें चेतावनी के संकेत हैं।",
               "अभी कार्रवाई न करें। आधिकारिक माध्यम से जांचें।"],
    },
    ScamType.not_clearly_scam: {
        "en": ["No clear warning signs found. Stay careful.",
               "This check found no strong scam patterns in the text.",
               "That does not prove the message is safe.",
               "If unsure, verify with the sender independently."],
        "hi": ["कोई साफ चेतावनी संकेत नहीं मिला। सतर्क रहें।",
               "इस जांच को पाठ में ठगी के मजबूत संकेत नहीं मिले।",
               "इससे साबित नहीं होता कि संदेश सुरक्षित है।",
               "शक हो तो भेजने वाले से अलग से पुष्टि करें।"],
    },
}

# Slide 5: official help only. Fixed text, never model-generated.
HELP_SLIDE = {
    "en": "Report it: call 1930 or visit cybercrime.gov.in\nChakshu: sancharsaathi.gov.in",
    "hi": "शिकायत करें: 1930 पर कॉल करें या cybercrime.gov.in देखें\nChakshu: sancharsaathi.gov.in",
}
SLIDE_LABELS = {
    "en": ["Warning", "What it is", "Warning signs", "What to do", "Get help"],
    "hi": ["चेतावनी", "यह क्या है", "चेतावनी संकेत", "क्या करें", "मदद पाएं"],
}


def build_slides(analysis: Analysis, language: str) -> List[Dict[str, str]]:
    """Return 5 slides: [{label, text}]. language is 'en' or 'hi'."""
    if language not in ("en", "hi"):
        raise ValueError("language must be 'en' or 'hi'")
    texts = list(SLIDES[analysis.scam_type][language]) + [HELP_SLIDE[language]]
    labels = SLIDE_LABELS[language]
    return [{"label": labels[i], "text": texts[i]} for i in range(5)]


def build_caption(analysis: Analysis, language: str) -> str:
    """Short caption to copy with the post. Official help comes from the fixed list."""
    slides = build_slides(analysis, language)
    lines = [slides[0]["text"], slides[1]["text"], slides[3]["text"], slides[4]["text"], BRAND]
    return "\n".join(lines)
