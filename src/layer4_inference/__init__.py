# ==============================================================================
# ÍNDICE DE CONTENIDO — src/layer4_inference/__init__.py
# Descripción: Exportación pública del motor de inferencia local (Capa 4).
# ------------------------------------------------------------------------------
# 1. Docstring descriptivo del módulo [L10-L12]
# 2. Importaciones y dependencias del módulo [L13-L13]
# 3. Constante / variable __all__ [L15-L15]
# ==============================================================================

"""
NetDiagBench-L7: Layer 4 - Local Inference Engine
"""
from src.layer4_inference.engine import LocalInferenceEngine

__all__ = ["LocalInferenceEngine"]
