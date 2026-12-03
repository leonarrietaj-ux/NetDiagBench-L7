# ==============================================================================
# ÍNDICE DE CONTENIDO — src/core/logger.py
# Descripción: Configuración del logger estructurado con formato enriquecido (Rich).
# ------------------------------------------------------------------------------
# 1. Docstring descriptivo del módulo [L11-L13]
# 2. Importaciones y dependencias del módulo [L15-L17]
# 3. Función get_logger [L20-L36]
# 4. Constante / variable logger [L39-L39]
# ==============================================================================

"""
NetDiagBench-L7 Structured Logger
"""

import logging

from rich.logging import RichHandler


def get_logger(name: str = "NetDiagBench") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        rich_handler = RichHandler(
            rich_tracebacks=True,
            markup=True,
            show_time=True,
            show_path=False
        )
        formatter = logging.Formatter(
            fmt="%(message)s",
            datefmt="[%X]"
        )
        rich_handler.setFormatter(formatter)
        logger.addHandler(rich_handler)
    return logger


logger = get_logger()

