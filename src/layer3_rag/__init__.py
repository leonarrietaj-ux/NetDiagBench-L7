# ==============================================================================
# ÍNDICE DE CONTENIDO — src/layer3_rag/__init__.py
# Descripción: Exportación pública del motor de recuperación léxica RAG (Capa 3).
# ------------------------------------------------------------------------------
# 1. Docstring descriptivo del módulo [L10-L12]
# 2. Importaciones y dependencias del módulo [L13-L13]
# 3. Constante / variable __all__ [L15-L15]
# ==============================================================================

"""
NetDiagBench-L7: Layer 3 - RAG Knowledge Engine
"""
from src.layer3_rag.retriever import RAGKnowledgeEngine

__all__ = ["RAGKnowledgeEngine"]
