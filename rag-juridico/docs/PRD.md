# PRD - RAG Jurídico Venezuela

## Problema
Consultar normativa venezolana es lento porque la información está dispersa en PDFs largos y técnicos. Los usuarios necesitan respuestas directas, con fuente, sin leer documentos completos.

## Propuesta de valor
Una app web (RAG) que responde preguntas en lenguaje natural usando un corpus normativo venezolano local, con dos reglas clave:
- **Evidencia primero:** responder solo con base en documentos del corpus.
- **Honestidad:** si la pregunta está fuera del corpus, decirlo claramente y sugerir fuentes oficiales externas.

## Usuarios
- Ciudadanos que necesitan orientación rápida sobre leyes venezolanas.
- Estudiantes/analistas que consultan normativa.
- Participantes/evaluadores del reto hackathon.

## Alcance actual (MVP)
- Frontend web en Netlify (`web/`).
- Corpus de 17 documentos (`data/corpus_normativo/` PDFs + `web/corpus/*.json` texto extraído).
- Consulta en lenguaje natural con ranking de documentos/chunks.
- Respuestas directas de conteo/estructura (artículos/títulos/capítulos) para los 17 documentos usando `web/corpus/metadata.json` (curado o detectado del texto extraído).
- Respuesta honesta cuando no hay evidencia en el corpus + sugerencias de fuentes externas.
- Backend Flask opcional (`src/app.py`) con endpoints `/api/health`, `/api/legal/fichas`, `/api/legal/titles`, `/api/legal/consult`.

## Fuera de alcance (por ahora)
- Asesoría legal personalizada o vinculante.
- Cobertura de leyes fuera del corpus.
- OCR avanzado para PDFs escaneados sin texto extraíble.
- Citas artículo-por-artículo verificadas automáticamente para todo el corpus.

## Criterios de calidad
- No inventar respuestas fuera del corpus.
- Mostrar fuente del documento cuando se responde con evidencia.
- Conteos: indicar si son curados o detectados automáticamente del texto extraído.
- Pruebas básicas en `tests/` pasando.
