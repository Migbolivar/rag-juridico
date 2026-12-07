# RAG Jurídico Venezuela - RAG Jurídico Individual

Sistema de inteligencia artificial para verificación de documentos oficiales, detección de fraude y protección de privacidad.

## Contexto del Hackatón

**Hackatón Venezuela INNOVA 2026 - Reto Individual (IA y Ciberseguridad)**
- **Duración:** 2 días (jueves 26 y viernes 27 de noviembre)
- **Categoría:** Individual – Inteligencia Artificial y Ciberseguridad

## Entregables Obligatorios

- **salida.json**: Output estructurado con diagnóstico de riesgo, anomalías detectadas y texto anonimizado
- **Aplicación web interactiva**: Portal de carga institucional y portal de verificación ciudadana
- **Hashes criptográficos**: SHA-256 para certificación de integridad de documentos

## Material de Práctica (Usado en este Proyecto)

Directorio: `individual_reto3_rag_juridico/reto3_rag_juridico_practica/`

### Componentes del Material:

1. **catalogo_documentos.json**: Taxonomía de 17 documentos oficiales (LOTTT, CRBV, LOPCYMAT, COT, etc.)
2. **preguntas_participante.json**: 8 preguntas jurídicas (P01-P08) sobre legislación laboral venezolana
3. **corpus_normativo/**: 21 PDFs con leyes y decretos venezolanos
4. **IA_RETO_INDIVIDUAL_3_RAG_JURIDICO_enunciado.pdf**: Enunciado oficial del reto

### Estructura de Casos de Práctica:

- 8 casos (caso_01 a caso_08) con formato PDF e imagen PNG
- Cada caso: documento legal en dos formatos
- Mitad legítimos y mitad fraudulentos (en evaluación real)

## Marco de Evaluación (20 puntos total)

| Componente | Peso | Descripción |
|------------|------|-------------|
| **Dictamen** | 10 pts | Exactitud balanceada EB = (ALTOS correctos/ALTOS + BAJOS correctos/BAJOS) |
| **Anomalías** | 6 pts | Similitud Jaccar de códigos de anomalía en casos fraudulentos |
| **Privacidad** | 4 pts | Mínimo 75% contenido no sensible conservado en texto anonimizado |

### Formato de Salida Obligatorio (salida.json)

```json
{
  "reto": "centinela_documental",
  "repositorio": "hackathon-ia/participante-XXX",
  "commit": "hash-git",
  "inicio": "2026-11-27T16:04:12-04:00",
  "fin": "2026-11-27T16:21:08-04:00",
  "procesados": [{"archivo": "caso_09.pdf", "hora": "2026-11-27T16:04:15-04:00"}],
  "casos": [
    {"caso": "caso_09", "nivel_riesgo": "BAJO RIESGO", "anomalias": [], "texto_anonimizado": "..."},
    {"caso": "caso_10", "nivel_riesgo": "ALTO RIESGO", "anomalias": ["firma_clonada"], "texto_anonimizado": null}
  ]
}
```

## Instrucciones de Uso

```bash
# 1. Clonar repositorio
git clone https://github.com/Migbolivar/rag-juridico.git
cd rag-juridico

# 2. Crear entorno virtual
python -m venv .venv
source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Procesar un caso de práctica
python src/main.py --input data/corpus_normativo/ --output salida_test.json

# 5. Ejecutar validación
pytest tests/ -v
```

## AI-DLC Framework

Este proyecto utiliza el framework AWS AI-Driven Lifecycle con flujos de trabajo automatizados:
- `.github/workflows/ai-validation.yml`: Validación de precisión de detección
- `.github/workflows/security-scan.yml`: Escaneo de vulnerabilidades de dependencias
- `.github/workflows/documentation.yml`: Auto-generación de documentación
- `.github/workflows/deployment.yml`: Despliegue a AWS Lambda + API Gateway
