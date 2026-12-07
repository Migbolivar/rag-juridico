# RAG Jurídico Venezuela

Aplicación web para **consultar legislación venezolana** en lenguaje natural, basada en un corpus normativo local (RAG).

## Demo en vivo

- **App (Netlify):** https://rag-juridico.netlify.app
- **Repositorio:** https://github.com/Migbolivar/rag-juridico

## ¿Qué hace?

- Permite escribir preguntas sobre leyes de Venezuela y obtener respuestas con contexto del corpus.
- Muestra un catálogo de documentos normativos (Constitución, LOTTT, COT, IVSS, LOPCYMAT, reglamentos, decretos y anexos).
- Incluye filtros por categoría y preguntas sugeridas para facilitar la consulta.

## Corpus normativo incluido (17 documentos)

Ubicación: `data/corpus_normativo/`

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

## Ejecutar en local

### 1. Clonar e instalar

```bash
git clone https://github.com/Migbolivar/rag-juridico.git
cd rag-juridico
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Levantar el backend (API de consulta)

```bash
python src/app.py
```

El backend quedará disponible en `http://localhost:5000`.

### 3. Abrir el frontend

- Opción rápida: abre `web/index.html` en el navegador (o usa la demo en Netlify).
- Con backend local activo, la consulta devuelve resultados extraídos del corpus.

## Estructura del proyecto

```text
rag-juridico/
├── web/                    # Frontend (HTML/CSS/JS) - desplegado en Netlify
├── src/
│   ├── app.py              # API Flask (/api/legal/consult, /api/legal/fichas, /api/health)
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
- `POST /api/legal/consult` — consulta por pregunta (`{"question": "..."}`)

## Pruebas

```bash
pytest tests/ -v
```

## Nota

Esta herramienta es informativa y no sustituye asesoría legal profesional. Verifica siempre con la fuente oficial.
