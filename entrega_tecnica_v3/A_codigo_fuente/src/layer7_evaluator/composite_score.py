"""
NetDiagBench-L7: Layer 7 - Cálculo Normativo Unificado del Puntaje Compuesto Multicriterio
Implementa la ponderación estandarizada 40/20/20/20 y el filtrado por umbral de exactitud (>= 70%).
"""

from typing import Any
import math


ACCURACY_THRESHOLD_PCT: float = 70.0

WEIGHTS: dict[str, float] = {
    "accuracy": 0.40,
    "rubric": 0.20,
    "speed": 0.20,
    "vram_efficiency": 0.20,
}


def calculate_model_composite_scores(
    models_summary: dict[str, dict[str, Any]],
    threshold_pct: float = ACCURACY_THRESHOLD_PCT,
) -> dict[str, dict[str, Any]]:
    """
    Calcula el puntaje compuesto normalizado para cada modelo según la ponderación 40/20/20/20:
    - Precisión diagnóstica (40%): acc / 100.0
    - Rúbrica explicativa (20%): rub / 5.0
    - Velocidad de decodificación (20%): tok_s / max(tok_s)
    - Eficiencia de VRAM (20%): min(vram) / vram

    Aplica el umbral de viabilidad técnica (>= 70.0% de exactitud diagnóstica) ANTES
    de determinar la elegibilidad para el ranking de selección.
    """
    if not models_summary:
        return {}

    # Filtrar modelos con métricas presentes y válidas
    valid_speeds = [
        float(m.get("tokens_per_sec", 0.0) or 0.0)
        for m in models_summary.values()
        if m.get("tokens_per_sec") is not None and not math.isnan(float(m.get("tokens_per_sec", 0.0)))
    ]
    max_tok_s = max(valid_speeds) if valid_speeds and max(valid_speeds) > 0 else 1.0

    valid_vrams = [
        float(m.get("vram_gb", m.get("vram", m.get("peak_vram_gb", 0.0))) or 0.0)
        for m in models_summary.values()
        if (m.get("vram_gb") or m.get("vram") or m.get("peak_vram_gb")) is not None
        and float(m.get("vram_gb", m.get("vram", m.get("peak_vram_gb", 0.0))) or 0.0) > 0.0
    ]
    min_vram = min(valid_vrams) if valid_vrams else 1.0

    results: dict[str, dict[str, Any]] = {}

    for model_id, m in models_summary.items():
        # Extracción y validación de componentes
        acc_raw = m.get("accuracy_pct", m.get("acc"))
        rub_raw = m.get("rubric", m.get("rub", m.get("rubric_score")))
        spd_raw = m.get("tokens_per_sec", m.get("tok_s"))
        vrm_raw = m.get("vram_gb", m.get("vram", m.get("peak_vram_gb")))
        vrm_valid = m.get("vram_measurement_valid", True if (vrm_raw is not None and float(vrm_raw or 0.0) > 0) else False)

        missing_fields = []
        if acc_raw is None or math.isnan(float(acc_raw)):
            missing_fields.append("precisión")
        if rub_raw is None or math.isnan(float(rub_raw)):
            missing_fields.append("rúbrica")
        if spd_raw is None or math.isnan(float(spd_raw)):
            missing_fields.append("velocidad")

        if missing_fields:
            results[model_id] = {
                "model_id": model_id,
                "accuracy_pct": float(acc_raw) if acc_raw is not None else None,
                "rubric": float(rub_raw) if rub_raw is not None else None,
                "tokens_per_sec": float(spd_raw) if spd_raw is not None else None,
                "vram_gb": None,
                "puntaje_precision": 0.0,
                "puntaje_rubrica": 0.0,
                "puntaje_velocidad": 0.0,
                "puntaje_vram": None,
                "puntaje_compuesto": None,
                "elegibilidad": False,
                "motivo_exclusion": f"Medición requerida no disponible: {', '.join(missing_fields)}",
                "estado_mediciones": {
                    "precision": "no_disponible" if "precisión" in missing_fields else "valida",
                    "rubrica": "no_disponible" if "rúbrica" in missing_fields else "valida",
                    "velocidad": "no_disponible" if "velocidad" in missing_fields else "valida",
                    "vram": "no_disponible",
                },
                "observacion_tecnica": "Datos insuficientes para evaluación diagnóstica.",
            }
            continue

        acc = float(acc_raw)
        rub = float(rub_raw)
        spd = float(spd_raw)

        # Verificación estricta de umbral del 70% a nivel global de modelo
        if acc >= threshold_pct:
            elegible = True
            motivo = ""
        else:
            elegible = False
            motivo = f"Exactitud diagnóstica ({acc:.1f}%) inferior al umbral técnico mínimo del {threshold_pct:.1f}%"

        # Normalizaciones canónicas
        norm_acc = min(max(acc / 100.0, 0.0), 1.0)
        norm_rub = min(max(rub / 5.0, 0.0), 1.0)
        norm_spd = min(max(spd / max_tok_s, 0.0), 1.0) if max_tok_s > 0 else 0.0

        p_acc = round(WEIGHTS["accuracy"] * norm_acc, 4)
        p_rub = round(WEIGHTS["rubric"] * norm_rub, 4)
        p_spd = round(WEIGHTS["speed"] * norm_spd, 4)

        # Manejo normativo de VRAM: si no es físicamente medible (GPU integrada), se registra como no disponible
        # y NO se redistribuye el peso del 20%.
        if vrm_raw is not None and not math.isnan(float(vrm_raw)) and float(vrm_raw) > 0 and vrm_valid:
            vrm = float(vrm_raw)
            norm_vrm = min(max(min_vram / max(vrm, 0.1), 0.0), 1.0) if vrm > 0 else 0.0
            p_vrm = round(WEIGHTS["vram_efficiency"] * norm_vrm, 4)
            p_comp = round(p_acc + p_rub + p_spd + p_vrm, 4)
            estado_vrm = "valida"
            obs_tecnica = ""
        else:
            vrm = None
            p_vrm = None
            p_comp = None
            estado_vrm = "no_disponible_gpu_integrada"
            obs_tecnica = (
                "Puntaje compuesto no calculable por limitación de hardware: "
                "GPU integrada AMD Radeon 610M sin sensor físico de VRAM dedicada. "
                "El peso normativo del 20% no se redistribuye a otros componentes."
            )

        results[model_id] = {
            "model_id": model_id,
            "accuracy_pct": acc,
            "rubric": rub,
            "tokens_per_sec": spd,
            "vram_gb": vrm,
            "puntaje_precision": p_acc,
            "puntaje_rubrica": p_rub,
            "puntaje_velocidad": p_spd,
            "puntaje_vram": p_vrm,
            "puntaje_compuesto": p_comp,
            "elegibilidad": elegible,
            "motivo_exclusion": motivo,
            "estado_mediciones": {
                "precision": "valida",
                "rubrica": "valida",
                "velocidad": "valida",
                "vram": estado_vrm,
            },
            "observacion_tecnica": obs_tecnica,
        }

    return results


def rank_models_by_composite_score(
    scored_models: dict[str, dict[str, Any]]
) -> tuple[list[str], list[str]]:
    """
    Retorna dos listas ordenadas:
    1. ranking_elegibles: Modelos elegibles (exactitud >= 70%) ordenados por puntaje compuesto descendente
       (o por subtotal de métricas validadas si el puntaje compuesto completo no es calculable por VRAM).
    2. ranking_excluidos: Modelos excluidos ordenados por exactitud descendente.
    """
    elegibles = []
    for mid, data in scored_models.items():
        if data.get("elegibilidad") is True:
            score = data.get("puntaje_compuesto")
            if score is None:
                # Subtotal validado normativo (40% precision + 20% rubrica + 20% velocidad)
                score = (
                    (data.get("puntaje_precision") or 0.0) +
                    (data.get("puntaje_rubrica") or 0.0) +
                    (data.get("puntaje_velocidad") or 0.0)
                )
            elegibles.append((mid, score, data.get("accuracy_pct", 0.0) or 0.0))

    elegibles.sort(key=lambda x: (x[1], x[2]), reverse=True)

    excluidos = [
        (mid, data.get("accuracy_pct", 0.0) or 0.0)
        for mid, data in scored_models.items()
        if not data.get("elegibilidad")
    ]
    excluidos.sort(key=lambda x: x[1], reverse=True)

    return [x[0] for x in elegibles], [x[0] for x in excluidos]
