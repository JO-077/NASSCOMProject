import easyocr
import spacy
from googletrans import Translator
import re

# Initialize OCR and NLP tools once
ocr_reader = easyocr.Reader(['en'], gpu=False)
nlp = spacy.load("en_core_web_sm")
translator = Translator()

PII_LABELS = {"PERSON", "GPE", "ORG", "DATE", "CARDINAL", "MONEY", "LOC", "EMAIL", "PHONE"}

def extract_text(image_path):
    """ Extracts text from an image using EasyOCR. """
    results = ocr_reader.readtext(image_path, detail=0)
    return " ".join(results)

def detect_pii(text):
    """ Identifies potential PII entities using spaCy's NER. """
    doc = nlp(text)
    pii_entities = [ent for ent in doc.ents if ent.label_ in PII_LABELS]
    return pii_entities

def redact_text(text, pii_entities):
    """ Redacts the detected PII entities in the text. """
    redacted_text = text
    for ent in pii_entities:
        redacted_text = redacted_text.replace(ent.text, "[REDACTED]")
    return redacted_text

def translate_text(text, dest_language="fr"):
    """ Translates text to a given language (default is French). """
    try:
        translated = translator.translate(text, dest=dest_language)
        return translated.text
    except Exception as e:
        print("Translation failed:", e)
        return text
