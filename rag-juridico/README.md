# RAG Jurídico Venezuela

Aplicación web para **consultar legislación venezolana** en lenguaje natural, basada en un corpus normativo local (RAG).

## Demo en vivo

- **App (Netlify):** https://rag-juridico.netlify.app
- **Repositorio:** https://github.com/Migbolivar/rag-juridico

## ¿Qué hace?

- Permite escribir preguntas sobre leyes de Venezuela y obtener respuestas con contexto del corpus.
- Responde preguntas de estructura/conteo (ej. “¿Cuántos artículos tiene la Constitución?”) usando metadatos del corpus (respuesta directa cuando hay evidencia).
- Soporta consultas de conteo/estructura para los **17 documentos** del RAG (cuando el texto del corpus lo permite).
- Si una pregunta **no está en el corpus**, el sistema lo indica de forma honesta y sugiere fuentes oficiales externas (no inventa respuestas).
- Muestra un catálogo de documentos normativos (Constitución, LOTTT, COT, IVSS, LOPCYMAT, reglamentos, decretos y anexos).
- Incluye filtros por categoría y preguntas sugeridas para facilitar la consulta.

## Corpus normativo incluido (17 documentos)

Ubicación: `data/corpus_normativo/` (PDFs) y `web/corpus/` (texto extraído para el RAG web)

- Constitución de la República Bolivariana de Venezuela (CRBV)
- Ley Orgánica del Trabajo, los Trabajadores y las Trabajadoras (LOTTT)
- Reglamento Parcial de la LOTTT (Tiempo de Trabajo)
- Ley Orgánica Procesal del Trabajo
- LOPCYMAT (Prevención, Condiciones y Medio Ambiente de Trabajo)
- Providencia INPSASEL (Comités de Salud Laboral)
- Decreto de Inamovilidad Laboral
- Código Orgánico Tributario (COT)
- Ley del Seguro Social (IVSS)
- Reglamento General de la Ley del Seguro Social
- Ley Orgánica de Educación
- Ley de Infogobierno
- Ley de Simplificación de Trámites Administrativos
- Decreto N° 4.198 Cestaticket (histórico)
- Gaceta Oficial - Decreto Cestaticket
- Anexo: Acta de Auditoría de Nómina
- Anexo: Recibo de Pago y Liquidación

## Comportamiento del RAG (importante)

- **Con evidencia en corpus:** responde con pasajes relevantes y fuente del documento.
- **Conteos (artículos/títulos/capítulos):** usa `web/corpus/metadata.json` (curado o detectado automáticamente del texto extraído).
- **Sin evidencia / fuera del corpus:** responde que no está en el corpus y sugiere fuentes oficiales externas (Gaceta Oficial, Asamblea Nacional, TSJ, etc.).

## Ejecutar en local

### 1. Clonar e instalar

```bash
git clone https://github.com/Migbolivar/rag-juridico.git
cd rag-juridico
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Levantar el backend (API)

```bash
python src/app.py
```

El backend quedará disponible en `http://localhost:5000`.

### 3. Abrir el frontend

- Opción rápida: abre `web/index.html` en el navegador (o usa la demo en Netlify).
- La web incluye un RAG client-side (sobre `web/corpus/*.json`) para funcionar también en Netlify.

## Estructura del proyecto

```text
rag-juridico/
├── web/                    # Frontend (HTML/CSS/JS) - desplegado en Netlify
│   └── corpus/             # Texto extraído + metadata.json (RAG web)
├── src/
│   ├── app.py              # API Flask (/api/health, /api/legal/*)
│   ├── legal/              # Parser y búsqueda sobre PDFs legales
│   ├── nlp/                # Utilidades de detección PII
│   ├── vision/             # Utilidades de análisis de imagen
│   └── crypto/             # Utilidades de hash
├── data/
│   └── corpus_normativo/   # PDFs de leyes venezolanas
├── tests/                  # Pruebas básicas
└── netlify.toml            # Configuración de despliegue
```

## API (resumen)

- `GET /api/health` — estado del servicio
- `GET /api/legal/fichas` — fichas/documentos disponibles
- `GET /api/legal/titles` — títulos de documentos
- `POST /api/legal/consult` — consulta por pregunta (`{"question": "..."}`)

## Pruebas

```bash
pytest tests/ -v
```

## Nota

Esta herramienta es informativa y no sustituye asesoría legal profesional. Verifica siempre con la fuente oficial.
