# ==============================================================================
# ÍNDICE DE CONTENIDO — scripts/fix_syntax.py
# Descripción: Utilidad puntual de corrección sintáctica en claves estadísticas del paquete release.
# ------------------------------------------------------------------------------
# 1. Importaciones y dependencias del módulo [L10-L11]
# 2. Constantes y configuración (p .. content, 4 definiciones) [L13-L25]
# 3. Expr [L27-L28]
# ==============================================================================

import re
from pathlib import Path

p = Path("release/NetDiagBench-L7-public/src/layer7_evaluator/statistical_analysis.py")
content = p.read_text(encoding="utf-8")

content = re.sub(
    r'"strict_root_cause_accuracy_all_models":.*?\n',
    '"strict_root_cause_accuracy_all_models": round(sum(1 for r in rows if (r.get("is_root_cause_correct_strict") or r.get("is_root_cause_correct"))) / n, 4),\n',
    content
)
content = re.sub(
    r'"root_cause_accuracy_all_models":.*?\n',
    '"root_cause_accuracy_all_models": round(sum(1 for r in rows if (r.get("is_full_diagnosis_correct") or r.get("is_root_cause_correct_full_text") or r.get("is_root_cause_correct"))) / n, 4),\n',
    content
)

p.write_text(content, encoding="utf-8")
print("Syntax fixed successfully!")
