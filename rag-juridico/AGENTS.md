# AGENTS.md - RAG Jurídico Venezuela

## Contexto del proyecto
- App web RAG para consultar normativa venezolana (demo: https://rag-juridico.netlify.app).
- El corpus es cerrado: 17 documentos en `data/corpus_normativo/` y su texto extraído en `web/corpus/`.

## Reglas de comportamiento (importante)
- No inventar respuestas legales ni contenido fuera del corpus.
- Si la pregunta no está cubierta por el corpus, decirlo explícitamente y sugerir fuentes oficiales externas.
- Cuando se responda con evidencia, citar el documento fuente.
- Para conteos (artículos/títulos/capítulos), usar `web/corpus/metadata.json` y aclarar si el conteo es curado o detectado automáticamente.

## Estructura clave
- `web/index.html`: frontend + lógica RAG client-side.
- `web/corpus/*.json`: chunks por documento.
- `web/corpus/metadata.json`: metadatos/contadores por documento.
- `src/app.py`: API Flask local (opcional).
- `src/legal/document_parser.py`: carga/búsqueda sobre PDFs.
- `docs/PRD.md` y `docs/ARCHITECTURE.md`: contexto de producto/arquitectura.

## Comandos útiles
```bash
python -m pytest tests/ -v
python src/app.py                 # backend local en :5000
npx netlify deploy --prod --dir=web
```

## Antes de terminar cambios
- Correr tests.
- Si cambia comportamiento del RAG, actualizar README/docs.
- No commitear secretos ni artefactos locales (`.netlify/`, `__pycache__/`).
