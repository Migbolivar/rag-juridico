"""NLP module for PII (Personally Identifiable Information) detection."""

import re
from typing import Dict, List, Set, Tuple


class PIIDetector:
    """
    Detects personally identifiable information in text using:
    - Regex patterns for Venezuelan identification numbers, phones, addresses
    - spaCy Named Entity Recognition (when model available)
    - Custom keywords for medical/legal contexts
    """
    
    # Venezuelan identification pattern (cédula): 8-9 digits with possible prefix
    VENEZUELA_CEDULA_PATTERN = re.compile(r'\b\d{8,9}\b')
    
    # Venezuelan phone pattern: +58 4xx-xxxxx or 04xx-xxxxx
    VENEZUELA_PHONE_PATTERN = re.compile(r'(?:\+58\s?)?4\d{2}[-.\s]?\d{3}[-.\s]?\d{4}')
    
    # Email pattern
    EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
    
    # Venezuelian address keywords (indicative)
    ADDRESS_KEYWORDS = {
        'av', 'calle', 'carrera', 'cl', 'urbanización', 'zona', 'edificio',
        'apartamento', 'piso', 'cuarto', ' residencia', ' sector'
    }
    
    # Medical diagnosis keywords (indicative)
    MEDICAL_KEYWORDS = {
        'diagnóstico', 'diagnostico', 'enfermedad', 'padecimiento',
        'tratamiento', 'receta', 'medicamento', 'consulta', 'hospital',
        'clínica', 'consultorio', 'patología', 'patologia'
    }
    
    # CIE-10 code pattern (medical classification)
    CIE10_PATTERN = re.compile(r'\b[A-Z]\d{2}\.\d\b')
    
    def __init__(self, use_spacy: bool = False):
        self.use_spacy = use_spacy
        self.spacy_entities = set()
        self._spacy_nlp = None
        
        if use_spacy:
            try:
                import spacy
                self._spacy_nlp = spacy.load("es_core_news_md")
            except Exception:
                self._spacy_nlp = None
                self.use_spacy = False
    
    def detect_pii(self, text: str) -> Dict[str, List[str]]:
        """
        Detect all PII in text and categorize by type.
        
        Returns dict with categories as keys and lists of detected values as values.
        Categories: cedula, phone, email, address, medical, cie10
        """
        detected = {
            "cedula": [],
            "phone": [],
            "email": [],
            "address": [],
            "medical": [],
            "cie10": [],
        }
        
        # Regex-based detection
        cedulas = self.VENEZUELA_CEDULA_PATTERN.findall(text)
        detected["cedula"] = list(set(cedulas))
        
        phones = self.VENEZUELA_PHONE_PATTERN.findall(text)
        detected["phone"] = list(set(phones))
        
        emails = self.EMAIL_PATTERN.findall(text)
        detected["email"] = list(set(emails))
        
        # CIE-10 codes
        cie10s = self.CIE10_PATTERN.findall(text)
        detected["cie10"] = list(set(cie10s))
        
        # NLP-based detection if spaCy available
        if self._spacy_nlp:
            try:
                doc = self._spacy_nlp(text)
                for ent in doc.ents:
                    if ent.label_ == "PERSON":
                        # Could be patient name or doctor name
                        # We'll be conservative and mark all PERSON entities
                        detected["medical"].append(ent.text)
                    elif ent.label_ == "ORG":
                        pass  # Organizations - not our focus
                    elif ent.label_ == "LOC":
                        detected["address"].append(ent.text)
            except Exception:
                pass
        
        # Keyword-based detection for addresses
        text_lower = text.lower()
        address_indicators = sum(1 for kw in self.ADDRESS_KEYWORDS if kw in text_lower)
        if address_indicators >= 2:
            # Likely contains address - try regex extraction for numbered patterns
            address_matches = re.findall(r'\d+\s+(?:av|calle|cl|urbaniz|zona)', text_lower)
            detected["address"].extend(address_matches)
        
        # Keyword-based detection for medical content
        medical_indicators = sum(1 for kw in self.MEDICAL_KEYWORDS if kw in text_lower)
        if medical_indicators >= 1:
            # Extract sentences likely containing medical info
            sentences = re.split(r'[.!?]+', text)
            for sentence in sentences:
                if any(kw in sentence.lower() for kw in self.MEDICAL_KEYWORDS):
                    cie10_matches = self.CIE10_PATTERN.findall(sentence)
                    detected["cie10"].extend(cie10_matches)
                    if cie10_matches:
                        detected["medical"].append(sentence.strip())
        
        # Deduplicate all lists
        for key in detected:
            detected[key] = list(set(detected[key]))
        
        return detected
    
    def get_detection_stats(self, detected: Dict[str, List[str]]) -> Dict:
        """Get statistics about PII detection."""
        total_items = sum(len(v) for v in detected.values() if v)
        categories_with_data = sum(1 for v in detected.values() if v)
        return {
            "total_pii_items": total_items,
            "categories_detected": categories_with_data,
            "detail": detected,
        }


def redact_pii(text: str, detected: Dict[str, List[str]], 
                replacement: str = "[DATO_PROTEGIDO]") -> str:
    """
    Redact/PIIreplace detected personal information in text.
    
    Args:
        text: Original text
        detected: Output from detector.detect_pii()
        replacement: String to use as replacement (default: [DATO_PROTEGIDO])
    
    Returns:
        Text with PII replaced
    """
    redacted = text
    
    # Sort by length descending to avoid partial replacements
    all_items = []
    for category, items in detected.items():
        for item in items:
            all_items.append((item, category, len(item)))
    
    # Sort by length descending (longest first to avoid partial matches)
    all_items.sort(key=lambda x: x[2], reverse=True)
    
    for item, category, length in all_items:
        # Create pattern that matches the item with flexible delimiters
        pattern = re.escape(item)
        # Replace with the replacement string, preserving surrounding context
        redacted = re.sub(pattern, replacement, redacted, count=1)
    
    return redacted


def main():
    """CLI entry point for PII detection."""
    import sys
    if len(sys.argv) < 2:
        print("Usage: python pii_detector.py <text> [--spacy]")
        sys.exit(1)
    
    use_spacy = "--spacy" in sys.argv
    text = sys.argv[1] if len(sys.argv) > 2 and sys.argv[1] != "--spacy" else " ".join(sys.argv[2:])
    
    if use_spacy and len(sys.argv) <= 2:
        print("Text argument required")
        sys.exit(1)
    
    detector = PIIDetector(use_spacy=use_spacy)
    detected = detector.detect_pii(text)
    
    print("=== PII Detection Results ===")
    print(json.dumps(detected, indent=2, ensure_ascii=False))
    
    stats = detector.get_detection_stats(detected)
    print(f"\n=== Statistics ===")
    print(f"Total PII items: {stats['total_pii_items']}")
    print(f"Categories detected: {stats['categories_detected']}")
    
    # Demonstrate redaction
    if any(detected.values()):
        redacted = redact_pii(text, detected)
        print(f"\n=== Original ===")
        print(text)
        print(f"\n=== Redacted ===")
        print(redacted)


if __name__ == "__main__":
    main()
