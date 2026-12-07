#!/usr/bin/env python3
"""Módulo para extraer y procesar texto de documentos legales venezolanos."""

import logging
import re
from pathlib import Path
from typing import Dict, List, Optional, Any

import pdfplumber

logger = logging.getLogger(__name__)


class LegalDocumentParser:
    """Extrae y procesa texto de documentos legales venezolanos."""
    
    def __init__(self, pdf_path: Path):
        self.pdf_path = pdf_path
        self._text = None
        self._sections = {}
    
    def extract_text(self) -> str:
        """Extrae todo el texto del documento PDF."""
        if self._text is not None:
            return self._text
        
        full_text = ""
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page in pdf.pages:
                    if page.extract_text():
                        full_text += page.extract_text() + "\n"
        except Exception as e:
            logger.warning("Error extrayendo %s: %s", self.pdf_path, e)
            return ""
        
        self._text = full_text
        return full_text
    
    def detect_keywords(self, keywords: List[str]) -> Dict[str, int]:
        """Detecta la presencia de palabras clave en el documento."""
        text = self.extract_text()
        text_lower = text.lower()
        results = {}
        for kw in keywords:
            # Buscar la palabra con límites adecuados
            pattern = r'\b' + re.escape(kw.lower()) + r'\b'
            count = len(re.findall(pattern, text_lower))
            results[kw] = count
        return results
    
    def get_section_content(self, section_marker: str) -> Optional[str]:
        """Obtiene el contenido alrededor de un marcador de sección."""
        text = self.extract_text()
        # Buscar la sección por marcador
        pattern = re.escape(section_marker)
        match = re.search(pattern, text, re.IGNORECASE)
        if not match:
            return None
        
        # Obtener contenido después del marcador
        start = match.end()
        # Buscar el próximo marcador importante o el final
        remaining = text[start:]
        # Buscar próóximo encabezado de sección (palabras en mayúsculas o NUMEROS)
        next_section = re.search(r'\n\s*([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ\s]{5,}|^\\d+\\.)', remaining, re.MULTILINE)
        if next_section:
            content = remaining[:next_section.start()].strip()
        else:
            content = remaining.strip()
        
        return content if content else None
    
    def get_key_statistics(self) -> Dict[str, Any]:
        """Obtiene estadísticas clave del documento."""
        text = self.extract_text()
        if not text.strip():
            return {}
        
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
        words = text.split()
        
        return {
            "total_palabras": len(words),
            "total_oraciones": len(sentences),
            "palabras_unicas": len(set(word.lower() for word in words)),
            "tamaño_archivo": self.pdf_path.stat().st_size,
        }


class LegalDocumentRegistry:
    """Registro y catálogo de documentos legales venezolanos."""
    
    def __init__(self, corpus_dir: Path):
        self.corpus_dir = corpus_dir
        self.documents: Dict[str, LegalDocumentParser] = {}
        self._index_keywords: Dict[str, Dict[str, int]] = {}
    
    def load_all_documents(self) -> Dict[str, LegalDocumentParser]:
        """Carga todos los documentos del directorio corpus."""
        for pdf_file in self.corpus_dir.glob("*.pdf"):
            parser = LegalDocumentParser(pdf_file)
            name = pdf_file.stem  # Nombre sin extensión
            self.documents[name] = parser
            self._index_keywords[name] = parser.detect_keywords([
                "artículo", " artículo", " Ley", " Decreto", " artículo",
                "reforma", "norma", "publicación", "venezuela", "venezolano"
            ])
        return self.documents
    
    def query_document(self, doc_name: str, question: str) -> Dict[str, Any]:
        """Consulta un documento específico con una pregunta."""
        if doc_name not in self.documents:
            return {"error": f"Documento '{doc_name}' no encontrado"}
        
        parser = self.documents[doc_name]
        text = parser.extract_text()
        
        # Búsqueda simple de palabras clave de la pregunta
        question_lower = question.lower()
        found_keywords = [w for w in question_lower.split() if len(w) > 3]
        
        # Buscar estas palabras en el documento
        highlights = []
        for kw in found_keywords:
            # Encontrar contexto de 100 caracteres alrededor
            pattern = re.escape(kw)
            matches = list(re.finditer(pattern, text, re.IGNORECASE))
            for m in matches[:1]:  # Solo el primero por palabra
                start = max(0, m.start() - 100)
                end = min(len(text), m.end() + 100)
                context = text[start:end]
                highlights.append({
                    "keyword": kw,
                    "context": "... " + context.strip() + " ..."
                })
        
        return {
            "documento": doc_name,
            "pregunta": question,
            "texto_disponible": bool(text.strip()),
            "palabras_clave_encontradas": len(found_keywords),
            "highlightes": highlights[:5],  # Máximo 5 highlights
            "estadisticas": parser.get_key_statistics(),
        }
    
    def get_all_document_titles(self) -> Dict[str, str]:
        """Obtiene títulos o nombres descriptivos de todos los documentos."""
        titles = {}
        for name in self.documents.keys():
            # Mapeo de nombres reales de archivos a descripciones más legibles
            mapping = {
                "anexo_acta_auditoria_nomina_p14": "Acta de Auditoría de Nómina",
                "anexo_recibo_pago_liquidacion_p07": "Recibo de Pago y Liquidación",
                "codigo_organico_tributario": "Código Orgánico Tributario (COT)",
                "constitucion_republica_bolivariana_venezuela": "Constitución de la República Bolivariana de Venezuela (CRBV)",
                "decreto_4198_cestaticket_historico_derogado": "Decreto N° 4.810 Cestaticket Socialista (Histórico)",
                "decreto_inamovilidad_laboral": "Decreto N° 4.414 (Inamovilidad Laboral)",
                "gaceta_oficial_decreto_cestaticket": "Gaceta Oficial Decreto Cestaticket",
                "ley_infogobierno_simplificacion_tramites": "Ley de Infogobierno (Simplificación de Trámites)",
                "ley_organica_educacion_titulos": "Ley Orgánica de Educación (Títulos y Certificaciones)",
                "ley_organica_procesal_del_trabajo": "Ley Orgánica Procesal del Trabajo",
                "ley_seguro_social_ivss": "Ley del Seguro Social (IVSS)",
                "ley_simplificacion_tramites_administrativos": "Decreto de Simplificación de Trámites Administrativos",
                "lopcymat_prevencion_condiciones_medio_ambiente": "LOPCYMAT (Prevención y Condiciones de Trabajo)",
                "lottt_ley_organica_del_trabajo": "Ley Orgánica del Trabajo, los Trabajadores y las Trabajadoras (LOTTT)",
                "providencia_inpsasel_comites_salud_laboral": "Provisión ISSAEL (Comités de Salud Laboral)",
                "reglamento_general_ley_seguro_social": "Reglamento General de la Ley del Seguro Social",
                "reglamento_parcial_lottt_tiempo_trabajo": "Reglamento Parcial LOTTT (Tiempo de Trabajo)",
            }
            # Buscar coincidencia exacta o parcial por palabras clave
            name_lower = name.lower()
            matched = False
            for key, title in mapping.items():
                # Coincidencia exacta del key en el name
                if key in name_lower:
                    titles[name] = title
                    matched = True
                    break
                # Coincidencia por substring importante
                for mapping_key in ["lottt", "crbv", "codigo_organico", "constitucion", "ley_seguro", "lopcymat"]:
                    if mapping_key in key and mapping_key in name_lower.split("_")[0]:
                        titles[name] = title
                        matched = True
                        break
            if not matched:
                # Fallback: nombre descriptivo
                titles[name] = name.replace("_", " ").title()
        return titles
    
    def search_across_documents(self, keyword: str, min_occurrences: int = 1) -> Dict[str, List[Dict]]:
        """Busca un término en todos los documentos y devuelve resultados."""
        results = {}
        for doc_name, parser in self.documents.items():
            keywords = parser.detect_keywords([keyword])
            if keywords.get(keyword, 0) >= min_occurrences:
                text = parser.extract_text()
                # Encontrar ocurrencias (usando re.escape sin el segundo argumento)
                pattern = re.escape(keyword)
                matches = list(re.finditer(pattern, text, re.IGNORECASE))
                occurrences = []
                for m in matches[:3]:  # Máximo 3 por documento
                    start = max(0, m.start() - 150)
                    end = min(len(text), m.end() + 150)
                    occurrences.append({
                        "documento": doc_name,
                        "contexto": "... " + text[start:end].strip() + " ...",
                        "posición": m.start()
                    })
                if occurrences:
                    results[doc_name] = occurrences
        return results


# Instancia global para fácil acceso
document_registry = None


def init_legal_registry(corpus_dir: Path = None) -> LegalDocumentRegistry:
    """Inicializa el registro legal con los documentos del corpus."""
    global document_registry
    if corpus_dir is None:
        corpus_dir = Path(__file__).parent.parent / "data" / "corpus_normativo"
    document_registry = LegalDocumentRegistry(corpus_dir)
    document_registry.load_all_documents()
    return document_registry


def query_legal_document(doc_name: str, question: str) -> Dict[str, Any]:
    """Función conveniente para consultar un documento."""
    if document_registry is None:
        init_legal_registry()
    return document_registry.query_document(doc_name, question)


def get_legal_titles() -> Dict[str, str]:
    """Obtiene títulos descriptivos de todos los documentos."""
    if document_registry is None:
        init_legal_registry()
    return document_registry.get_all_document_titles()


def search_legal_documents(keyword: str) -> Dict[str, List[Dict]]:
    """Busca un término en todos los documentos legales."""
    if document_registry is None:
        init_legal_registry()
    return document_registry.search_across_documents(keyword)