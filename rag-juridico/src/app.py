#!/usr/bin/env python3
"""Flask backend para Rag Jurídico - Reto 3 Hackatón Venezuela INNOVA 2026."""

import os
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from flask import Flask, render_template, request, jsonify

# Importar módulos del proyecto
from src.crypto.document_hasher import DocumentHasher
from src.nlp.pii_detector import PIIDetector
from src.vision.anomaly_detector import AnomalyDetector
from src.legal.document_parser import init_legal_registry, query_legal_document, get_legal_titles, search_legal_documents

app = Flask(__name__)

# Configuración
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max

# Instanciar módulos (singleton pattern)
_hasher = DocumentHasher()
_pii_detector = PIIDetector()
_anomaly_detector = AnomalyDetector
_legal_registry = init_legal_registry()

# Ruta de datos de práctica
DATA_DIR = Path(__file__).parent / "data"


def compute_eb_score(altos_acertados, altos_totales, bajos_acertados, bajos_totales):
    """Calcula el score de exactitud balanceada EB."""
    if altos_totales == 0 and bajos_totales == 0:
        return 0.0
    alto_rate = altos_acertados / altos_totales if altos_totales > 0 else 0
    bajo_rate = bajos_acertados / bajos_totales if bajos_totales > 0 else 0
    return round((alto_rate + bajo_rate) / 2, 4)


def generate_salida_json(cases):
    """Genera la estructura salida.json."""
    return {
        "reto": "centinela_documental",
        "repositorio": "hackathon-ia/participante-rag-juridico",
        "commit": "placeholder-git-commit-hash",
        "inicio": datetime.now(timezone.utc).isoformat(),
        "fin": datetime.now(timezone.utc).isoformat(),
        "procesados": [],
        "casos": cases,
    }


@app.route("/api/health")
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "servicio": "rag-juridico",
        "version": "2.0.0",
        "modulos": [
            "hashing",
            "pii-detection",
            "anomaly-detection",
            "legal-consultation"
        ]
    })


ALLOWED_UPLOADS = {
    ".pdf": {"mime": "application/pdf", "signatures": [b"%PDF-"]},
    ".png": {"mime": "image/png", "signatures": [b"\x89PNG\r\n\x1a\n"]},
    ".jpg": {"mime": "image/jpeg", "signatures": [b"\xff\xd8\xff"]},
    ".jpeg": {"mime": "image/jpeg", "signatures": [b"\xff\xd8\xff"]},
}


def _detect_upload_type(filename: str, content: bytes):
    ext = Path(filename or "").suffix.lower()
    spec = ALLOWED_UPLOADS.get(ext)
    if not spec:
        return None
    if not any(content.startswith(sig) for sig in spec["signatures"]):
        return None
    return ext


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """Endpoint principal de análisis de documentos."""
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]
    filename = (file.filename or "").strip()
    if not filename:
        return jsonify({"error": "No selected file"}), 400

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_UPLOADS:
        return jsonify({"error": "File type not supported. Use PDF, PNG o JPG."}), 400

    max_bytes = int(app.config.get("MAX_CONTENT_LENGTH", 100 * 1024 * 1024))
    content = file.read(max_bytes + 1)
    if not content:
        return jsonify({"error": "Empty file"}), 400
    if len(content) > max_bytes:
        return jsonify({"error": "File too large"}), 413

    detected_ext = _detect_upload_type(filename, content)
    if not detected_ext:
        return jsonify({"error": "File content does not match the allowed type"}), 400

    import tempfile

    with tempfile.NamedTemporaryFile(delete=False, suffix=detected_ext) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Análisis de hash SHA-256
        hash_result = _hasher.hash_file(tmp_path)

        # Detección de PII
        pii_result = _pii_detector.detect_pii_from_file(tmp_path)

        # Detección de anomalías visuales
        vision_result = (
            _anomaly_detector.analyze_image(tmp_path)
            if detected_ext in {".png", ".jpg", ".jpeg"}
            else {"fraude_visual": {"anomalias": [], "score": 0}, "mensaje": "Análisis de visión solo para imágenes"}
        )

        # Consulta legal básica - verificar si es un documento conocido
        legal_info = {
            "documento_consultado": None,
            "hallazgos": [],
            "sugerencias": []
        }

        # Intentar identificar el tipo de documento y hacer consulta legal
        filename_lower = filename.lower()
        for doc_key, doc_info in LEGAL_FICHAS.items():
            if doc_key in filename_lower or any(kw in filename_lower for kw in doc_info["palabras_clave"]):
                legal_info["documento_consultado"] = doc_key
                legal_info["hallazgos"] = [f"Documento potencial: {doc_info['titulo']}"]
                legal_info["sugerencias"] = doc_info["sugerencias"][:2]
                break

        # Si no se identificó por nombre, intentar extraer texto para consulta
        if not legal_info["documento_consultado"]:
            try:
                parser = type(_legal_registry.documents.get('test', None))(_legal_registry) if hasattr(_legal_registry, 'documents') else None
                if parser and hasattr(parser, 'extract_text'):
                    text = parser.extract_text()
                    if text.strip():
                        key_findings = parser.detect_keywords([
                            "trabajador", "empleado", "contrato", "impuesto", "derecho", "seguro"
                        ])
                        key_words_found = [k for k, v in key_findings.items() if v > 0]
                        if key_words_found:
                            legal_info["documento_consultado"] = "texto_analizado"
                            legal_info["hallazgos"] = [f"Palabras clave encontradas: {', '.join(key_words_found)} en el documento"]
                            legal_info["sugerencias"] = [
                                "Revisa la ficha legal correspondiente para más detalles",
                                "Utiliza la sección de consultas para preguntas específicas"
                            ]
            except Exception:
                pass

    finally:
        os.unlink(tmp_path)

    # Respuesta completa
    result = {
        "hash": hash_result.get("hash") if hash_result else None,
        "hash_sha256": hash_result.get("hash") if hash_result else None,
        "pii": pii_result.get("detected", []),
        "pii_percentage": pii_result.get("percentage", 0),
        "anomalias": vision_result.get("anomalias", []),
        "fraude_score": vision_result.get("score", 0),
        "dictamen": pii_result.get("dictamen", "SIN_DEFINIR"),
        "eb_score": pii_result.get("eb_score", 0.0),
        "privacidad_pct": pii_result.get("privacy_pct", 0.0),
        "legal": legal_info,
        "metadata": {
            "tamanio_archivo": pii_result.get("file_size", 0),
            "tipo_archivo": detected_ext.lstrip(".").upper()
        }
    }

    return jsonify(result)


@app.route("/api/legal/fichas", methods=["GET"])
def legal_fichas():
    """Endpoint para obtener todas las fichas legales disponibles."""
    fichas = {}
    for key, info in LEGAL_FICHAS.items():
        fichas[key] = {
            "titulo": info["titulo"],
            "pregunta_ejemplo": info["pregunta_ejemplo"],
            "sugerencias": info["sugerencias"],
            "palabras_clave": info["palabras_clave"]
        }
    return jsonify({
        "fichas": fichas,
        "total": len(fichas),
        "mensaje": "Consulta cualquier ficha legal venezolana haciendo click en ellas o ingresando una pregunta"
    })


@app.route("/api/legal/consult", methods=["POST"])
def legal_consult():
    """Endpoint para consultar documentos legales con preguntas específicas."""
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    if not question:
        return jsonify({"error": "Parámetro 'question' requerido"}), 400

    doc_name = (data.get("doc_name") or "").strip() or None

    # Si no se especifica documento, buscar en todos
    if not doc_name:
        result = search_legal_documents(question.lower())
        relevant = []
        for name, occurrences in list(result.items())[:3]:
            for occ in occurrences[:1]:
                relevant.append({
                    "documento": name,
                    "contexto": occ["contexto"],
                    "titulo": get_legal_titles().get(name, name)
                })
        response = {
            "resultados": relevant,
            "total_documentos": len(result),
            "pregunta": question,
            "en_corpus": len(relevant) > 0,
        }
        if not relevant:
            response["mensaje"] = (
                "No se encontró evidencia en el corpus cargado para esta consulta. "
                "Este RAG responde solo con base en sus 17 documentos; verifica fuentes oficiales si el tema está fuera del corpus."
            )
        return jsonify(response)

    # Consultar documento específico
    result = query_legal_document(doc_name, question)
    return jsonify({
        "resultado": result,
        "pregunta": question,
        "documento": doc_name,
        "en_corpus": bool(result.get("highlightes")),
    })


@app.route("/api/legal/titles", methods=["GET"])
def legal_titles():
    """Endpoint para obtener títulos descriptivos de todos los documentos."""
    titles = get_legal_titles()
    return jsonify({"titulos": titles})


# Datos de fichas legales - 6 documentos jurídicos venezolanos clave
LEGAL_FICHAS = {
    "constitucion": {
        "titulo": "Constitución de la República Bolivariana de Venezuela",
        "pregunta_ejemplo": "¿Cuáles son los derechos fundamentales garantizados?",
        "sugerencias": [
            "Busca artículos relacionados con derechos sociales y deberes",
            "Considers reformas constitucionales recientes",
            "Relaciona con garantías procesales en casos legales"
        ],
        "palabras_clave": ["derecho", "garantía", "poder", "ciudadano", "article"]
    },
    "lottt": {
        "titulo": "Ley Orgánica del Trabajo, los Trabajadores y las Trabajadoras (LOTTT)",
        "pregunta_ejemplo": "¿Cuáles son las normas sobre jornada de trabajo?",
        "sugerencias": [
            "Consulta artículos sobre jornada máxima y horas extras",
            "Revisa protecciones contra despidos injustificados",
            "Busca disposiciones sobre seguridad y salud en el trabajo"
        ],
        "palabras_clave": ["jornada", "salario", "despido", "artículo", "trabajador"]
    },
    "codigo_organico_tributario": {
        "titulo": "Código Orgánico Tributario (COT)",
        "pregunta_ejemplo": "¿Qué dice sobre los impuestos a las personas jurídicas?",
        "sugerencias": [
            "Busca artículos sobre tributación de empresas",
            "Considera regulaciones de IVA y retenciones",
            "Revisa disposiciones sobre fiscalización"
        ],
        "palabras_clave": ["impuesto", "empresa", "IVA", "retención", "artículo"]
    },
    "ley_seguro_social": {
        "titulo": "Ley del Seguro Social (IVSS)",
        "pregunta_ejemplo": "¿Qué beneficios cubre el Seguro Social?",
        "sugerencias": [
            "Consulta artículos sobre pensiones y jubilación",
            "Busca disposiciones sobre salud ocupacional",
            "Revisa procedimientos para acceder a beneficios"
        ],
        "palabras_clave": ["pensión", "beneficio", "jubilación", "artículo", "seguro"]
    },
    "loptt": {
        "titulo": "Ley Orgánica de Prevención, Condiciones y Medio Ambiente de Trabajo (LOPCYMAT)",
        "pregunta_ejemplo": "¿Qué dice sobre condiciones de seguridad?",
        "sugerencias": [
            "Busca artículos sobre condiciones ergonómicas",
            "Consulte regulaciones de riesgo laboral",
            "Revisa disposiciones sobre inspección trabajo"
        ],
        "palabras_clave": ["riesgo", "seguridad", "condiciones", "artículo", "trabajo"]
    },
    "crbv": {
        "titulo": "Constitución de la República Bolivariana de Venezuela (CRBV)",
        "pregunta_ejemplo": "¿Cuáles son los derechos y deberes ciudadanos?",
        "sugerencias": [
            "Artículos sobre derechos fundamentales",
            "Considere garantías electorales",
            "Relacione con otras normativas venezolanas"
        ],
        "palabras_clave": ["derecho", "ciudadano", "garantía", "article", "poder"]
    }
}


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "").lower() in {"1", "true", "yes"}
    app.run(host=host, port=port, debug=debug)