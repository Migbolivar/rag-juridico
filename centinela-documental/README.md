# Centinela Documental - RAG Jurídico Individual

Sistema de inteligencia artificial para verificación de documentos oficiales, detección de fraude y protección de privacidad.

## Entregables

- **salida.json**: Output estructurado con diagnóstico de riesgo, anomalías detectadas y texto anonimizado
- **Aplicación web interactiva**: Portal de carga institucional y portal de verificación ciudadana
- **Hashes criptográficos**: SHA-256 para certificación de integridad de documentos

## Marco

Hackatón Venezuela INNOVA 2026 - Reto Individual (IA y Ciberseguridad)
Duración: 2 días (jueves 26 y viernes 27 de noviembre)

## Estructura del Repositorio

```
centinela-documental/
├── .github/
│   └── workflows/              # AI-DLC workflow automation
│       ├── ai-validation.yml
│       ├── security-scan.yml
│       ├── documentation.yml
│       └── deployment.yml
├── docs/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── DESIGN.md
│   ├── DATABASE.md
│   └── AGENTS.md
├── src/
│   ├── main.py               # Punto de entrada del pipeline
│   ├── vision/
│   │   └── anomaly_detector.py  # Detección de fraude visual
│   ├── nlp/
│   │   └── pii_detector.py      # Detector de información personal
│   ├── crypto/
│   │   └── document_hasher.py   # Hashing criptográfico SHA-256
│   ├── api/
│   │   └── routes.py            # Endpoints API FastAPI
│   └── models/
│       ├── fraud_detector.py
│       └── anonymizer.py
├── data/
│   ├── catalog_documents.json     # Taxonomía de documentos
│   ├── anomaly_codes.json         # Códigos de anomalía
│   └── test_cases/                # Casos de prueba y outputs esperados
├── tests/
│   ├── test_basic.py
│   ├── test_vision.py
│   ├── test_nlp.py
│   ├── test_crypto.py
│   └── test_integration.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/Migbolivar/centinela-documental.git
cd centinela-documental

# 2. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Process a test document
python src/main.py --input /path/to/document.pdf --output salida_test.json

# 5. Run the test suite
pytest tests/ -v
```

## AI-DLC Framework

Este proyecto utiliza el framework AWS AI-Driven Lifecycle con flujos de trabajo automatizados en .github/workflows/:
- ai-validation.yml: Validación de precisión de detección
- security-scan.yml: Escaneo de vulnerabilidades de dependencias
- documentation.yml: Auto-generación de documentación
- deployment.yml: Despliegue a AWS Lambda + API Gateway
```

## Validation

The output `salida.json` follows the evaluation format:
- Dictamen: exactitud balanceada (EB) entre casos ALTO/BAJO
- Anomalías: similitud Jaccard de códigos de anomalía
- Privacidad: porcentaje de contenido no sensible conservado (≥75%)
