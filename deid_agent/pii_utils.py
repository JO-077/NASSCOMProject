import re
import spacy

# Load spaCy small English model
# (Make sure to run: python -m spacy download en_core_web_sm)
nlp = spacy.load("en_core_web_sm")

# Regex patterns for common PII
PII_PATTERNS = {
    "EMAIL": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}",
    "PHONE": r"\+?\d{1,3}[-.\s]?\d{3,}[-.\s]?\d+",
    "AADHAAR": r"\b\d{4}\s\d{4}\s\d{4}\b",
    "PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
    "PASSPORT": r"\b[A-Z]\d{7}\b",
    "DATE": r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
}


def detect_pii(text: str):
    """
    Detect PII using spaCy NER + Regex
    Returns a list of (entity_text, label)
    """
    pii_entities = []

    # 1. Named Entity Recognition
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ in ["PERSON", "GPE", "ORG", "DATE"]:
            pii_entities.append((ent.text, ent.label_))

    # 2. Regex-based detection
    for label, pattern in PII_PATTERNS.items():
        matches = re.findall(pattern, text)
        for match in matches:
            pii_entities.append((match, label))

    return pii_entities


def redact_text(text: str):
    """
    Redacts detected PII and replaces with [LABEL_REDACTED]
    Returns (redacted_text, entities_detected)
    """
    pii_entities = detect_pii(text)
    redacted_text = text

    for entity, label in pii_entities:
        redacted_text = redacted_text.replace(entity, f"[{label}_REDACTED]")

    return redacted_text, pii_entities
