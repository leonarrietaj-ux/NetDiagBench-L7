# ==============================================================================
# ÍNDICE DE CONTENIDO — src/layer6_interface/__init__.py
# Descripción: Exportaciones públicas de las aplicaciones CLI y Web FastAPI (Capa 6).
# ------------------------------------------------------------------------------
# 1. Docstring descriptivo del módulo [L10-L12]
# 2. Importaciones y dependencias del módulo [L13-L14]
# 3. Constante / variable __all__ [L16-L16]
# ==============================================================================

"""
NetDiagBench-L7: Layer 6 - User Interface (CLI & Web)
"""
from src.layer6_interface.cli import app as cli_app
from src.layer6_interface.web import app as web_app

__all__ = ["cli_app", "web_app"]
