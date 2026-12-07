# Arquitectura - RAG Jurídico Venezuela

## Resumen
Sistema RAG liviano para consulta legal sobre un corpus fijo de 17 documentos venezolanos.

- **Frontend (Netlify, estático):** `web/index.html` + `web/styles.css`
- **Datos RAG web:** `web/corpus/*.json` (chunks extraídos) + `web/corpus/metadata.json` (conteos/estructura)
- **Backend opcional (Flask):** `src/app.py` + `src/legal/document_parser.py` para consulta sobre PDFs
- **Corpus fuente:** `data/corpus_normativo/*.pdf`

## Flujo (frontend / web)
1. Usuario escribe pregunta.
2. `detectIntent()` clasifica (conteo artículos/títulos/capítulos o consulta general).
3. `pickRelevantDocs()` puntúa documentos por alias/tokens con umbral de relevancia.
4. Si no hay evidencia suficiente: responde "no está en el corpus" + fuentes externas sugeridas.
5. Si es conteo/estructura: responde desde `metadata.json` (curado o detectado del corpus).
6. Si es consulta general: carga chunks (`web/corpus/<id>.json`), selecciona pasajes relevantes y responde con fuente.

## Flujo (backend / API)
- `LegalCorpus` (`src/legal/document_parser.py`) carga PDFs de `data/corpus_normativo/`.
- Extrae texto por página (PyPDF2) y busca coincidencias por términos de la pregunta.
- `POST /api/legal/consult` devuelve coincidencias/fuentes; `GET /api/legal/fichas` expone fichas.

## Componentes
- `web/index.html`: UI + lógica RAG client-side (intención, relevancia, respuesta honesta).
- `web/corpus/metadata.json`: metadatos/contadores por documento.
- `src/app.py`: API Flask.
- `src/legal/document_parser.py`: carga/búsqueda en PDFs.
- `tests/`: pruebas básicas.

## Decisiones clave
- **Corpus cerrado:** no se responde fuera de los 17 documentos.
- **Honestidad sobre completitud:** si falta texto/evidencia (PDF escaneado), se declara.
- **Deploy simple:** frontend estático en Netlify; backend opcional para entorno local/integración.

## Limitaciones conocidas
- Conteos automáticos dependen del texto extraído del PDF (pueden ser parciales).
- No hay OCR en el flujo actual.
- La recuperación es léxica (tokens/aliases), no embeddings/vector DB.
