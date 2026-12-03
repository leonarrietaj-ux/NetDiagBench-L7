# ==============================================================================
# ÍNDICE DE CONTENIDO — src/core/__init__.py
# Descripción: Exportaciones públicas de contratos de datos del núcleo compartido.
# ------------------------------------------------------------------------------
# 1. Docstring descriptivo del módulo [L10-L12]
# 2. Importaciones y dependencias del módulo [L13-L26]
# 3. Constante / variable __all__ [L28-L41]
# ==============================================================================

"""
NetDiagBench-L7 Core Module
"""
from src.core.contracts import (
    ClaveCegamientoEntry,
    ContextoRAGContract,
    CorridaAnonimizada,
    DiagnosticoFinalContract,
    EscenarioLabContract,
    EtiquetaExperto,
    FaultClass,
    RespuestaInferenciaContract,
    ResultadoEvaluacionContract,
    ServiceCategory,
    TrazaOrquestacionContract,
    VentanaLogContract,
)

__all__ = [
    "ClaveCegamientoEntry",
    "ContextoRAGContract",
    "CorridaAnonimizada",
    "DiagnosticoFinalContract",
    "EscenarioLabContract",
    "EtiquetaExperto",
    "FaultClass",
    "RespuestaInferenciaContract",
    "ResultadoEvaluacionContract",
    "ServiceCategory",
    "TrazaOrquestacionContract",
    "VentanaLogContract"
]
