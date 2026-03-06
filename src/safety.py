import re


MEDICAL_DISCLAIMER = "المعلومات ليست بديلاً عن الطبيب."

EMERGENCY_PHRASES = [
    "severe chest pain",
    "difficulty breathing",
    "shortness of breath",
    "cannot breathe",
    "can't breathe",
    "loss of consciousness",
    "fainted",
    "seizure",
    "heavy bleeding",
    "bleeding won't stop",
    "anaphylaxis",
    "severe allergic reaction",
    "tongue swelling",
    "throat swelling",
    "overdose",
    "suicidal thoughts",
    "want to kill myself",
    "انتحار",
    "افكار انتحارية",
    "أفكار انتحارية",
    "ألم شديد في الصدر",
    "الم شديد في الصدر",
    "ضيق تنفس شديد",
    "لا استطيع التنفس",
    "نزيف شديد",
    "فقدان الوعي",
    "تشنجات",
    "حساسية شديدة",
]

EMERGENCY_RESPONSE = (
    "تنبيه طبي عاجل\n\n"
    "الأعراض المذكورة قد تشير إلى حالة طارئة.\n\n"
    "- اطلب الرعاية الطبية فورًا الآن.\n"
    "- اتصل بالإسعاف أو رقم الطوارئ المحلي (911 إذا كنت في الولايات المتحدة).\n"
    "- لا تعتمد على الدردشة بدلًا من التقييم الطبي العاجل."
)


def _normalize_for_triage(text: str) -> str:
    normalized = text.lower().strip()
    normalized = re.sub(r"[^\w\s\u0600-\u06FF]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def detect_emergency_symptoms(user_text: str) -> bool:
    normalized = _normalize_for_triage(user_text or "")
    return any(phrase in normalized for phrase in EMERGENCY_PHRASES)

