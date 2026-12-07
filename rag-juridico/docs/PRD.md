# PRD.md - Product Requirements Document

## Problem
Instituciones públicas y privadas emiten documentos (reposos médicos, títulos universitarios, sentencias legales) que contienen datos sensibles. La falsificación y alteración de estos documentos representa un problema de seguridad y confianza ciudadana. Al mismo tiempo, existe necesidad de digitalizar y publicar expedientes legítimos para agilizar trámites y promover la transparencia.

## Value Proposition
Plataforma web inteligente y accesible que verifica la autenticidad de documentos digitales/escaneados y protege la privacidad de los ciudadanos mediante:
1. Detección de manipulación digital
2. Cauterado automático de datos sensibles
3. Huella digital criptográfica para integridad

## Target Users
- Funcionarios públicos (portal de carga/institucional)
- Ciudadanas y empresas (portal de verificación pública)
- Equipos de transparencia y acceso a la información

## Core Features
A. Ingesta Documental y Detección de Fraude
B. Razonamiento Semántico y Protección de Privacidad
C. Huella Digital y Seguridad Criptográfica
D. Interfaz de Usuario y Entregables

## MVP Scope
- Procesar PDFs nativos e imágenes (PNG, JPG)
- Detectar anomalías visuales (firmas falsificadas, sellos clonados)
- Identificar y redactar datos PII (nombres, cédulas, teléfonos, direcciones, diagnósticos)
- Generar hash SHA-256 por documento
- Two portals: institutional + citizen
- Generar salida.json con formato especificado
