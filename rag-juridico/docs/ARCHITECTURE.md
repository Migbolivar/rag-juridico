# ARCHITECTURE.md - System Architecture

## Recommended Tech Stack
- **Backend**: Python 3.11, FastAPI
- **Computer Vision**: OpenCV, scikit-image para detección de manipulación visual
- **NLP**: spaCy 3.x con modelo español (es_core_news_md) para PII detection
- **Database**: PostgreSQL para metadatos, SQLite para MVP
- **Cloud Storage**: AWS S3 para documentos originales y redactados
- **Cloud Computing**: AWS Lambda + API Gateway, o procesamiento local

## Architecture Overview
1. **Document Ingestion Layer**: Recibe PDFs, imágenes PNG/JPG
2. **Vision Analysis Module**: Detecta manipulación gráfica (análisis de nivel de error, filtros CV)
3. **NLP Redaction Module**: Identifica y oculta PII (nombres, cédulas, teléfonos, direcciones, diagnósticos médicos)
4. **Cryptographic Module**: Genera hash SHA-256, gestiona almacenamiento seguro
5. **API Layer**: FastAPI endpoints para upload, verification, redaction
6. **User Interface**: HTML/CSS plantillas para portales institucional y ciudadano

## Data Flow
Documento Entrada → Vision Analysis → NLP Redaction → Hash Generation → salida.json → Portals

## AI-DLC Integration
GitHub Actions workflows automatizados:
- ai-validation.yml: Validación de precisión
- security-scan.yml: Scanning de dependencias
- documentation.yml: Auto-generación docs
- deployment.yml: Despliegue AWS
