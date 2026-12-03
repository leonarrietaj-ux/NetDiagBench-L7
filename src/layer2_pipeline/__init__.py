# ==============================================================================
# ÍNDICE DE CONTENIDO — src/layer2_pipeline/__init__.py
# Descripción: Exportaciones públicas de parser Drain3 y agregador de telemetría (Capa 2).
# ------------------------------------------------------------------------------
# 1. Docstring descriptivo del módulo [L10-L12]
# 2. Importaciones y dependencias del módulo [L13-L14]
# 3. Constante / variable __all__ [L16-L16]
# ==============================================================================

"""
NetDiagBench-L7: Layer 2 - Data Pipeline & Preprocessing
"""
from src.layer2_pipeline.aggregator import DataPipelineAgent
from src.layer2_pipeline.parser import Drain3LogParser

__all__ = ["DataPipelineAgent", "Drain3LogParser"]
