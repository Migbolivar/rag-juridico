"""Basic tests for Centinela Documental modules."""
import sys
import os
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


def test_imports():
    """Test that core modules can be imported."""
    from src.main import process_document, generate_salida_json
    from src.crypto.document_hasher import DocumentHasher
    from src.nlp.pii_detector import PIIDetector
    from src.vision.anomaly_detector import AnomalyDetector
    
    # Test DocumentHasher
    hasher = DocumentHasher()
    assert hasher is not None, "DocumentHasher should instantiate"
    
    # Test PIIDetector
    detector = PIIDetector(use_spacy=False)
    test_text = "El paciente Juan Pérez con cédula 12345678 y diagnóstico Diabetes tipo 2."
    detected = detector.detect_pii(test_text)
    assert "cedula" in detected, "Should detect cedula"
    # medical might not trigger with just 1 keyword, that's ok
    
    # Test AnomalyDetector
    detector_vision = AnomalyDetector()
    # Should not crash on creation
    assert detector_vision is not None
    
    # Test salida.json structure generation
    cases = [
        {"caso": "caso_01", "nivel_riesgo": "BAJO RIESGO", "anomalias": [], "texto_anonimizado": "El paciente [DATO_PROTEGIDO] con diagnóstico [DATO_PROTEGIDO]."},
        {"caso": "caso_02", "nivel_riesgo": "ALTO RIESGO", "anomalias": ["firma_clonada"], "texto_anonimizado": None}
    ]
    salida = generate_salida_json([], cases)
    
    # Validate required fields
    required_fields = ['reto', 'repositorio', 'commit', 'inicio', 'fin', 'procesados', 'casos']
    for field in required_fields:
        assert field in salida, f'Missing field: {field}'
    
    # Validate reto
    assert salida["reto"] == "centinela_documental", f"Invalid reto: {salida['reto']}"
    
    # Validate cases structure
    assert len(salida["casos"]) == 2, f"Expected 2 cases, got {len(salida['casos'])}"
    
    for caso in salida["casos"]:
        assert "caso" in caso, "Missing 'caso' in case"
        assert "nivel_riesgo" in caso, "Missing 'nivel_riesgo' in case"
        assert "anomalias" in caso, "Missing 'anomalias' in case"
        assert "texto_anonimizado" in caso, "Missing 'texto_anonimizado' in case"
        assert caso["nivel_riesgo"] in ["BAJO RIESGO", "ALTO RIESGO"], \
            f"Invalid riesgo level: {caso['nivel_riesgo']}"
    
    print("✓ All basic imports and tests passed")


def test_salida_json_structure():
    """Test salida.json structure generation."""
    from src.main import generate_salida_json
    
    cases = [
        {"caso": "caso_01", "nivel_riesgo": "BAJO RIESGO", "anomalias": [], "texto_anonimizado": "texto"},
        {"caso": "caso_02", "nivel_riesgo": "ALTO RIESGO", "anomalias": ["firma_clonada"], "texto_anonimizado": None}
    ]
    
    salida = generate_salida_json([], cases)
    
    # Validate required fields
    assert "reto" in salida, "Missing 'reto' field"
    assert "repositorio" in salida, "Missing 'repositorio' field"
    assert "commit" in salida, "Missing 'commit' field"
    assert "inicio" in salida, "Missing 'inicio' field"
    assert "fin" in salida, "Missing 'fin' field"
    assert "procesados" in salida, "Missing 'procesados' field"
    assert "casos" in salida, "Missing 'casos' field"
    
    # Validate reto
    assert salida["reto"] == "centinela_documental", f"Invalid reto: {salida['reto']}"
    
    # Validate cases structure
    assert len(salida["casos"]) == 2, f"Expected 2 cases, got {len(salida['casos'])}"
    
    for caso in salida["casos"]:
        assert "caso" in caso, "Missing 'caso' in case"
        assert "nivel_riesgo" in caso, "Missing 'nivel_riesgo' in case"
        assert "anomalias" in caso, "Missing 'anomalias' in case"
        assert "texto_anonimizado" in caso, "Missing 'texto_anonimizado' in case"
        assert caso["nivel_riesgo"] in ["BAJO RIESGO", "ALTO RIESGO"], \
            f"Invalid riesgo level: {caso['nivel_riesgo']}"
    
    print("✓ salida.json structure validation passed")


def test_venezuela_patterns():
    """Test Venezuelan PII patterns."""
    from src.nlp.pii_detector import PIIDetector
    
    detector = PIIDetector(use_spacy=False)
    
    # Test cedula detection
    text_with_cedula = "Cédula: 12345678, nombre: María"
    detected = detector.detect_pii(text_with_cedula)
    assert len(detected["cedula"]) > 0, "Should detect Venezuelan cedula"
    
    # Test phone detection
    text_with_phone = "Teléfono: 0412-1234567"
    detected = detector.detect_pii(text_with_phone)
    assert len(detected["phone"]) > 0, "Should detect Venezuelan phone"
    
    # Test email detection
    text_with_email = "Email: usuario@ejemplo.com"
    detected = detector.detect_pii(text_with_email)
    assert len(detected["email"]) > 0, "Should detect email"
    
    print("✓ Venezuelan PII patterns validated")


if __name__ == "__main__":
    test_imports()
    test_salida_json_structure()
    test_venezuela_patterns()
    print("\n✅ All tests passed!")
