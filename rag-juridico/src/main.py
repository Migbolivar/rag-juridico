#!/usr/bin/env python3
"""Main entry point for Centinela Documental RAG Jurídico."""
import argparse
import json
import hashlib
import sys
from pathlib import Path
from datetime import datetime


def compute_document_hash(filepath: Path) -> str:
    """Compute SHA-256 hash of a document."""
    sha256 = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            sha256.update(chunk)
    return sha256.hexdigest()


def process_document(filepath: Path) -> dict:
    """Process a single document through the pipeline."""
    result = {
        "archivo": filepath.name,
        "hora": datetime.utcnow().isoformat() + "-04:00",
        "tamanio_bytes": filepath.stat().st_size,
    }
    
    # Compute cryptographic hash
    result["hash_criptografico"] = compute_document_hash(filepath)
    
    # TODO: Add vision fraud detection
    # TODO: Add NLP PII redaction
    
    return result


def generate_salida_json(processed: list, cases: list) -> dict:
    """Generate the salida.json structure."""
    return {
        "reto": "centinela_documental",
        "repositorio": "hackathon-ia/participante-rag-juridico",
        "commit": "placeholder-git-commit-hash",
        "inicio": datetime.utcnow().isoformat() + "-04:00",
        "fin": datetime.utcnow().isoformat() + "-04:00",
        "procesados": processed,
        "casos": cases,
    }


def main():
    parser = argparse.ArgumentParser(description="Centinela Documental RAG Jurídico")
    parser.add_argument("--input", required=True, help="Path to input document or folder")
    parser.add_argument("--output", required=True, help="Path to output salida.json")
    parser.add_argument("--cases", help="Path to cases configuration JSON")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    processed = []
    cases = []
    
    # Process input
    if input_path.is_file():
        result = process_document(input_path)
        processed.append(result)
    elif input_path.is_dir():
        for f in sorted(input_path.glob("*.pdf")) + sorted(input_path.glob("*.png")) + sorted(input_path.glob("*.jpg")):
            result = process_document(f)
            processed.append(result)
    
    # TODO: Load and process cases from config
    
    # Generate salida.json
    salida = generate_salida_json(processed, cases)
    
    # Write output
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)
    
    print(f"✓ Processed {len(processed)} documents")
    print(f"✓ Generated salida.json at {output_path}")


if __name__ == "__main__":
    main()
