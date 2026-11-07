import re
from pathlib import Path

target_file = Path("src/layer7_evaluator/statistical_analysis.py")
content = target_file.read_text(encoding="utf-8")

# 1. Update compute_classification_metrics bootstrap
old_f1_boot = '''    # Paired Bootstrap para F1 Macro (1000 remuestreos pareados con semilla fija)
    rng = np.random.default_rng(seed)
    n = len(rows)
    boot_f1s = []
    y_t_arr = np.array(y_true)
    y_p_arr = np.array(y_pred)

    for _ in range(n_bootstrap):
        sample_idx = rng.integers(0, n, size=n)
        sample_yt = y_t_arr[sample_idx]
        sample_yp = y_p_arr[sample_idx]
        score = f1_score(sample_yt, sample_yp, labels=labels, average="macro", zero_division=0)
        boot_f1s.append(score)

    boot_f1s.sort()
    lo_idx = int(0.025 * n_bootstrap)
    hi_idx = int(0.975 * n_bootstrap) - 1
    ci_f1 = (round(float(boot_f1s[lo_idx]), 4), round(float(boot_f1s[hi_idx]), 4))'''

new_f1_boot = '''    # Cluster Bootstrap para F1 Macro por conglomerados (escenarios) cuando sea aplicable
    rng = np.random.default_rng(seed)
    n = len(rows)
    boot_f1s = []

    scenarios_present = sorted(list(set(str(r.get("scenario_id")) for r in rows if r.get("scenario_id"))))
    if len(scenarios_present) > 1:
        sc_map: dict[str, list[tuple[str, str]]] = {}
        for r, yt, yp in zip(rows, y_true, y_pred):
            sc_map.setdefault(str(r.get("scenario_id")), []).append((yt, yp))

        for _ in range(n_bootstrap):
            sampled_scs = rng.choice(scenarios_present, size=len(scenarios_present), replace=True)
            sample_yt, sample_yp = [], []
            for sc in sampled_scs:
                for yt, yp in sc_map[sc]:
                    sample_yt.append(yt)
                    sample_yp.append(yp)
            eval_labels = [c for c in labels if c in sample_yt or c in sample_yp]
            score = f1_score(sample_yt, sample_yp, labels=eval_labels, average="macro", zero_division=0)
            boot_f1s.append(score)
    else:
        y_t_arr = np.array(y_true)
        y_p_arr = np.array(y_pred)
        for _ in range(n_bootstrap):
            sample_idx = rng.integers(0, n, size=n)
            sample_yt = y_t_arr[sample_idx]
            sample_yp = y_p_arr[sample_idx]
            eval_labels = [c for c in labels if c in sample_yt or c in sample_yp]
            score = f1_score(sample_yt, sample_yp, labels=eval_labels, average="macro", zero_division=0)
            boot_f1s.append(score)

    boot_f1s.sort()
    lo_idx = int(0.025 * n_bootstrap)
    hi_idx = min(int(0.975 * n_bootstrap), len(boot_f1s) - 1)
    ci_f1 = (round(float(boot_f1s[lo_idx]), 4), round(float(boot_f1s[hi_idx]), 4))'''

# Normalize newlines for matching
content_norm = content.replace("\r\n", "\n")
old_f1_norm = old_f1_boot.replace("\r\n", "\n")
new_f1_norm = new_f1_boot.replace("\r\n", "\n")

if old_f1_norm in content_norm:
    content_norm = content_norm.replace(old_f1_norm, new_f1_norm, 1)
    print("compute_classification_metrics bootstrap successfully patched.")
else:
    print("WARNING: old_f1_norm not found in content!")

# 2. Replace compute_paired_friedman_and_wilcoxon and compute_model_bootstrap_ci95
new_statistical_functions = '''def compute_paired_friedman_and_wilcoxon(
    rows: list[dict[str, Any]],
    metric: str = "accuracy",
    consensus_threshold: float = 0.66
) -> dict[str, Any]:
    """
    Realiza la comparación estadística pareada formal entre los modelos de la terna:
    1. Unidad experimental independiente: Escenario (18 conglomerados/bloques).
       Las repeticiones por semilla (3 semillas) se agregan intra-escenario (promedio).
    2. Prueba global de Friedman: Matriz de 18 escenarios x 3 modelos (df = 2).
    3. Pruebas post-hoc pareadas de Wilcoxon con corrección escalonada de Holm-Bonferroni.
    4. Prueba global complementaria de Cochran\'s Q para consenso binario (acierto >= 2/3 semillas, df = 2)
       y pruebas post-hoc de McNemar con corrección de Holm-Bonferroni.
    5. Formateo formal de valores p mediante format_p_value (nunca '0.000').
    """
    import numpy as np
    from scipy import stats

    official_models = ["glm-4-9b-chat", "qwen3-8b", "phi-4-mini-instruct"]
    filtered = [r for r in rows if r.get("model_id") in official_models]
    if not filtered:
        return {}

    # Agrupar por escenario y modelo para agregar repeticiones intra-escenario (semillas)
    scenario_model_values: dict[str, dict[str, list[float]]] = {}
    for r in filtered:
        sc_id = str(r["scenario_id"])
        m_id = str(r["model_id"])
        if metric == "accuracy":
            val = 1.0 if r.get("is_root_cause_correct") else 0.0
        elif metric == "rubric":
            val = float(r.get("rubric_score") or 0.0)
        elif metric == "speed":
            val = float(r.get("tokens_per_sec") or 0.0)
        elif metric == "latency":
            val = float(r.get("total_time_ms") or 0.0)
        else:
            val = 1.0 if r.get("is_root_cause_correct") else 0.0
        scenario_model_values.setdefault(sc_id, {}).setdefault(m_id, []).append(val)

    # Identificar bloques de escenarios completos (donde los 3 modelos tienen evaluaciones)
    complete_scenarios = sorted([
        sc for sc, m_dict in scenario_model_values.items()
        if all(m in m_dict and len(m_dict[m]) > 0 for m in official_models)
    ])
    n_blocks = len(complete_scenarios)
    if n_blocks < 3:
        return {"error": "Insuficientes bloques completos de escenarios para prueba de Friedman (mínimo 3)"}

    # Calcular puntaje medio por escenario y modelo
    g1 = [float(np.mean(scenario_model_values[sc]["glm-4-9b-chat"])) for sc in complete_scenarios]
    g2 = [float(np.mean(scenario_model_values[sc]["qwen3-8b"])) for sc in complete_scenarios]
    g3 = [float(np.mean(scenario_model_values[sc]["phi-4-mini-instruct"])) for sc in complete_scenarios]

    # 1. Prueba de Friedman
    friedman_res = stats.friedmanchisquare(g1, g2, g3)
    f_stat = float(friedman_res.statistic)
    f_p = float(friedman_res.pvalue)

    # 2. Pruebas post-hoc pareadas de Wilcoxon
    pairs = [
        ("glm-4-9b-chat", "phi-4-mini-instruct", g1, g3),
        ("qwen3-8b", "phi-4-mini-instruct", g2, g3),
        ("glm-4-9b-chat", "qwen3-8b", g1, g2),
    ]

    p_vals_wilc = []
    wilc_data = []
    for m1, m2, v1, v2 in pairs:
        diffs = [x - y for x, y in zip(v1, v2)]
        if all(d == 0.0 for d in diffs):
            stat = 0.0
            p_val = 1.0
        else:
            w_res = stats.wilcoxon(v1, v2, zero_method="pratt")
            stat = float(w_res.statistic)
            p_val = float(w_res.pvalue)
        p_vals_wilc.append(p_val)
        wilc_data.append((m1, m2, stat, p_val))

    # Corrección de Holm-Bonferroni (step-down)
    m_comp = len(p_vals_wilc)
    sorted_indices = sorted(range(m_comp), key=lambda k: p_vals_wilc[k])
    adj_p_wilc = [0.0] * m_comp
    running_max = 0.0
    for rank, idx in enumerate(sorted_indices):
        multiplier = m_comp - rank
        raw_val = p_vals_wilc[idx]
        val_adj = min(raw_val * multiplier, 1.0)
        running_max = max(running_max, val_adj)
        adj_p_wilc[idx] = min(running_max, 1.0)

    pairwise_wilcoxon = {}
    for (m1, m2, stat, raw_p), p_adj in zip(wilc_data, adj_p_wilc):
        key = f"{m1}_vs_{m2}"
        pairwise_wilcoxon[key] = {
            "model_1": m1,
            "model_2": m2,
            "statistic_W": round(stat, 4),
            "p_value_raw": raw_p,
            "p_value_adjusted": round(p_adj, 6),
            "p_formatted": format_p_value(p_adj),
            "statistically_significant": bool(p_adj < 0.05),
        }

    # 3. Cochran\'s Q para consenso binario (acierto >= consensus_threshold de semillas)
    # Matriz binaria: n_blocks x 3
    b1 = [1.0 if val >= consensus_threshold else 0.0 for val in g1]
    b2 = [1.0 if val >= consensus_threshold else 0.0 for val in g2]
    b3 = [1.0 if val >= consensus_threshold else 0.0 for val in g3]

    k = 3
    t_sums = [sum(b1), sum(b2), sum(b3)]
    r_sums = [b1[i] + b2[i] + b3[i] for i in range(n_blocks)]

    numerator = (k - 1) * (k * sum(t**2 for t in t_sums) - (sum(t_sums))**2)
    denominator = k * sum(r_sums) - sum(r**2 for r in r_sums)
    if denominator == 0:
        q_stat = 0.0
        q_p = 1.0
    else:
        q_stat = float(numerator / denominator)
        q_p = float(stats.chi2.sf(q_stat, df=k - 1))

    # McNemar post-hoc con corrección de Holm-Bonferroni
    pairs_binary = [
        ("glm-4-9b-chat", "phi-4-mini-instruct", b1, b3),
        ("qwen3-8b", "phi-4-mini-instruct", b2, b3),
        ("glm-4-9b-chat", "qwen3-8b", b1, b2),
    ]

    p_vals_mcnemar = []
    mcnemar_data = []
    for m1, m2, v1, v2 in pairs_binary:
        b = sum(1 for x, y in zip(v1, v2) if x == 1 and y == 0)
        c = sum(1 for x, y in zip(v1, v2) if x == 0 and y == 1)
        if b + c == 0:
            stat_m = 0.0
            p_m = 1.0
        else:
            stat_m = float(((abs(b - c) - 1.0) ** 2) / (b + c))
            res_bin = stats.binomtest(min(b, c), n=b + c, p=0.5, alternative="two-sided")
            p_m = float(res_bin.pvalue)
        p_vals_mcnemar.append(p_m)
        mcnemar_data.append((m1, m2, stat_m, p_m, b, c))

    adj_p_mcnemar = [0.0] * m_comp
    running_max_m = 0.0
    sorted_mcnemar_indices = sorted(range(m_comp), key=lambda k: p_vals_mcnemar[k])
    for rank, idx in enumerate(sorted_mcnemar_indices):
        multiplier = m_comp - rank
        raw_val = p_vals_mcnemar[idx]
        val_adj = min(raw_val * multiplier, 1.0)
        running_max_m = max(running_max_m, val_adj)
        adj_p_mcnemar[idx] = min(running_max_m, 1.0)

    pairwise_mcnemar = {}
    for (m1, m2, stat_m, raw_p, b, c), p_adj in zip(mcnemar_data, adj_p_mcnemar):
        key = f"{m1}_vs_{m2}"
        pairwise_mcnemar[key] = {
            "model_1": m1,
            "model_2": m2,
            "discordant_b": b,
            "discordant_c": c,
            "statistic_chi2": round(stat_m, 4),
            "p_value_exact_raw": raw_p,
            "p_value_adjusted": round(p_adj, 6),
            "p_formatted": format_p_value(p_adj),
            "statistically_significant": bool(p_adj < 0.05),
        }

    return {
        "n_blocks": n_blocks,
        "experimental_unit": "scenario_id",
        "repetitions_aggregation": "mean_across_seeds",
        "metric_evaluated": metric,
        "friedman": {
            "statistic_chi2": round(f_stat, 4),
            "degrees_of_freedom": 2,
            "p_value": f_p,
            "p_formatted": format_p_value(f_p),
            "statistically_significant": bool(f_p < 0.05),
        },
        "post_hoc_wilcoxon_holm": pairwise_wilcoxon,
        "cochran_q_consensus": {
            "consensus_threshold": consensus_threshold,
            "statistic_Q": round(q_stat, 4),
            "degrees_of_freedom": 2,
            "p_value": q_p,
            "p_formatted": format_p_value(q_p),
            "statistically_significant": bool(q_p < 0.05),
            "post_hoc_mcnemar_holm": pairwise_mcnemar,
        },
    }


def compute_model_bootstrap_ci95(
    rows: list[dict[str, Any]],
    n_bootstrap: int = 1000,
    seed: int = 42
) -> dict[str, Any]:
    """
    Calcula intervalos de confianza al 95% mediante Bootstrap por conglomerados estratificado
    (Stratified Cluster Bootstrap) utilizando el escenario como unidad de conglomerado (18 escenarios),
    preservando el diseño experimental emparejado entre modelos y las repeticiones por semilla (1000 réplicas).

    Estratificación metodológica obligatoria:
    - Estrato Emulado (3 escenarios Docker): TLS-EXP-01, HTTP-502-01, DNS-SRV-01.
    - Estrato Sintético de Laboratorio (15 escenarios).
    En cada réplica de remuestreo se seleccionan exactamente 3 escenarios emulados con reemplazo
    y 15 sintéticos con reemplazo, garantizando la proporción exacta 3:15 en el 100% de las réplicas.
    Las 3 semillas de cada escenario remuestreado se mantienen juntas.
    La misma muestra de escenarios se evalúa simultáneamente en los 3 modelos (remuestreo pareado).

    Métricas calculadas por modelo:
    - Exactitud diagnóstica
    - F1 Macro (con penalización formal de UNKNOWN y catálogo canónico normativo)
    - Rúbrica explicativa
    - Velocidad (tokens/s)
    - Latencia total (ms)

    Diferencias pareadas entre modelos (Delta CI95):
    - Delta F1 Macro
    - Delta Exactitud
    - Delta Velocidad
    """
    import numpy as np
    from sklearn.metrics import f1_score
    from src.layer7_evaluator.metrics import load_evaluator_concepts

    concepts_cat = load_evaluator_concepts().get("classes", {})
    canonical_labels = sorted(list(concepts_cat.keys())) if concepts_cat else []

    by_model: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_model.setdefault(r["model_id"], []).append(r)

    # Identificar escenarios únicos
    all_scenarios = sorted(list(set(str(r["scenario_id"]) for r in rows if r.get("scenario_id"))))
    n_clusters = len(all_scenarios)

    # Identificar estratos (Emulados vs Sintéticos)
    emulated_canonical_ids = {"TLS-EXP-01", "HTTP-502-01", "DNS-SRV-01"}
    emulated_scenarios = [
        sc for sc in all_scenarios
        if sc in emulated_canonical_ids or any(
            str(r.get("scenario_id")) == sc and str(r.get("execution_mode", "")).lower() in ("emulado", "emulated", "docker")
            for r in rows
        )
    ]
    synthetic_scenarios = [sc for sc in all_scenarios if sc not in emulated_scenarios]

    # Mapear filas por modelo y escenario
    model_scenario_rows: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for mid, mrows in by_model.items():
        model_scenario_rows[mid] = {}
        for r in mrows:
            sc_id = str(r["scenario_id"])
            model_scenario_rows[mid].setdefault(sc_id, []).append(r)

    rng = np.random.default_rng(seed)

    # Estructuras para almacenar métricas por réplica
    # model_id -> metric_name -> list of values
    boot_dist: dict[str, dict[str, list[float]]] = {
        mid: {"acc": [], "f1": [], "rub": [], "spd": [], "lat": []}
        for mid in by_model.keys()
    }

    # Pares oficiales para cálculo de diferencias pareadas
    target_pairs = [
        ("glm-4-9b-chat", "phi-4-mini-instruct"),
        ("qwen3-8b", "phi-4-mini-instruct"),
        ("glm-4-9b-chat", "qwen3-8b"),
    ]
    available_pairs = [
        (m1, m2) for m1, m2 in target_pairs
        if m1 in by_model and m2 in by_model
    ]

    boot_diffs: dict[str, dict[str, list[float]]] = {
        f"{m1}_vs_{m2}": {"delta_acc": [], "delta_f1": [], "delta_spd": []}
        for m1, m2 in available_pairs
    }

    has_stratification = len(emulated_scenarios) > 0 and len(synthetic_scenarios) > 0

    for _ in range(n_bootstrap):
        # Remuestreo de escenarios
        if has_stratification:
            sampled_emu = rng.choice(emulated_scenarios, size=len(emulated_scenarios), replace=True).tolist()
            sampled_syn = rng.choice(synthetic_scenarios, size=len(synthetic_scenarios), replace=True).tolist()
            sampled_scs = sampled_emu + sampled_syn
        elif n_clusters > 1:
            sampled_scs = rng.choice(all_scenarios, size=n_clusters, replace=True).tolist()
        else:
            sampled_scs = all_scenarios

        # Evaluar todos los modelos en la MISMA muestra de escenarios (remuestreo pareado)
        replica_metrics: dict[str, dict[str, float]] = {}
        for mid in by_model.keys():
            sample_yt, sample_yp = [], []
            sample_acc, sample_rub, sample_spd, sample_lat = [], [], [], []

            for sc in sampled_scs:
                sc_rows = model_scenario_rows[mid].get(sc, [])
                for r in sc_rows:
                    sample_yt.append(str(r.get("fault_class", "UNKNOWN")))
                    pred = str(r.get("fault_class_predicted") or "")
                    if not pred or pred == "UNKNOWN":
                        raw_t = str(r.get("root_cause") or r.get("model_diagnosis_text") or r.get("response") or "")
                        pred, _, _ = parse_fault_class_predicted(raw_t, concepts_cat)
                    sample_yp.append(pred)
                    sample_acc.append(1.0 if r.get("is_root_cause_correct") else 0.0)
                    sample_rub.append(float(r.get("rubric_score") or 0.0))
                    sample_spd.append(float(r.get("tokens_per_sec") or 0.0))
                    sample_lat.append(float(r.get("total_time_ms") or 0.0))

            if sample_yt:
                eval_labels = [c for c in canonical_labels if c in sample_yt or c in sample_yp]
                if not eval_labels:
                    eval_labels = sorted(list(set(sample_yt + sample_yp)))

                m_acc = float(np.mean(sample_acc))
                m_f1 = float(f1_score(sample_yt, sample_yp, labels=eval_labels, average="macro", zero_division=0))
                m_rub = float(np.mean(sample_rub))
                m_spd = float(np.mean(sample_spd))
                m_lat = float(np.mean(sample_lat))

                boot_dist[mid]["acc"].append(m_acc)
                boot_dist[mid]["f1"].append(m_f1)
                boot_dist[mid]["rub"].append(m_rub)
                boot_dist[mid]["spd"].append(m_spd)
                boot_dist[mid]["lat"].append(m_lat)

                replica_metrics[mid] = {"acc": m_acc, "f1": m_f1, "spd": m_spd}

        # Calcular diferencias pareadas de esta réplica
        for m1, m2 in available_pairs:
            if m1 in replica_metrics and m2 in replica_metrics:
                pair_key = f"{m1}_vs_{m2}"
                boot_diffs[pair_key]["delta_acc"].append(replica_metrics[m1]["acc"] - replica_metrics[m2]["acc"])
                boot_diffs[pair_key]["delta_f1"].append(replica_metrics[m1]["f1"] - replica_metrics[m2]["f1"])
                boot_diffs[pair_key]["delta_spd"].append(replica_metrics[m1]["spd"] - replica_metrics[m2]["spd"])

    def _calc_ci(arr: list[float]) -> tuple[float, float]:
        if not arr:
            return (0.0, 0.0)
        s = sorted(arr)
        lo = float(s[int(0.025 * len(s))])
        hi = float(s[min(int(0.975 * len(s)), len(s) - 1)])
        return round(lo, 4), round(hi, 4)

    results: dict[str, Any] = {}

    for mid, mrows in by_model.items():
        n = len(mrows)
        if n == 0:
            continue

        y_true_m = [str(r.get("fault_class", "UNKNOWN")) for r in mrows]
        y_pred_m = []
        acc_m = []
        rub_m = []
        spd_m = []
        lat_m = []
        for r in mrows:
            pred = str(r.get("fault_class_predicted") or "")
            if not pred or pred == "UNKNOWN":
                raw_t = str(r.get("root_cause") or r.get("model_diagnosis_text") or r.get("response") or "")
                pred, _, _ = parse_fault_class_predicted(raw_t, concepts_cat)
            y_pred_m.append(pred)
            acc_m.append(1.0 if r.get("is_root_cause_correct") else 0.0)
            rub_m.append(float(r.get("rubric_score") or 0.0))
            spd_m.append(float(r.get("tokens_per_sec") or 0.0))
            lat_m.append(float(r.get("total_time_ms") or 0.0))

        eval_labels_base = [c for c in canonical_labels if c in y_true_m or c in y_pred_m]
        if not eval_labels_base:
            eval_labels_base = sorted(list(set(y_true_m + y_pred_m)))

        base_f1 = float(f1_score(y_true_m, y_pred_m, labels=eval_labels_base, average="macro", zero_division=0))

        results[mid] = {
            "model_id": mid,
            "accuracy": {"mean": round(float(np.mean(acc_m)), 4), "ci95": _calc_ci(boot_dist[mid]["acc"])},
            "f1_macro": {"mean": round(base_f1, 4), "ci95": _calc_ci(boot_dist[mid]["f1"])},
            "rubric": {"mean": round(float(np.mean(rub_m)), 4), "ci95": _calc_ci(boot_dist[mid]["rub"])},
            "speed_tok_s": {"mean": round(float(np.mean(spd_m)), 4), "ci95": _calc_ci(boot_dist[mid]["spd"])},
            "latency_ms": {"mean": round(float(np.mean(lat_m)), 4), "ci95": _calc_ci(boot_dist[mid]["lat"])},
            "method": "cluster_bootstrap_percentile",
            "stratification": "emulated_vs_synthetic" if has_stratification else "unstratified",
            "cluster_unit": "scenario_id",
            "n_clusters": n_clusters,
            "n_strata_emulated": len(emulated_scenarios),
            "n_strata_synthetic": len(synthetic_scenarios),
            "n_bootstrap": n_bootstrap,
            "confidence_level": 0.95,
            "seed": seed,
            "sample_size": n,
            "limitations": "Diseño muestral finito de 18 escenarios de red L7; el remuestreo por conglomerados preserva la correlación intra-escenario (3 semillas) y la paridad entre modelos.",
        }

    # Agregar diferencias pareadas
    pairwise_summary = {}
    for pair_key, diff_dict in boot_diffs.items():
        if diff_dict["delta_acc"]:
            m1, m2 = pair_key.split("_vs_")
            pairwise_summary[pair_key] = {
                "model_1": m1,
                "model_2": m2,
                "delta_accuracy": {
                    "mean": round(float(np.mean(diff_dict["delta_acc"])), 4),
                    "ci95": _calc_ci(diff_dict["delta_acc"]),
                },
                "delta_f1_macro": {
                    "mean": round(float(np.mean(diff_dict["delta_f1"])), 4),
                    "ci95": _calc_ci(diff_dict["delta_f1"]),
                },
                "delta_speed_tok_s": {
                    "mean": round(float(np.mean(diff_dict["delta_spd"])), 4),
                    "ci95": _calc_ci(diff_dict["delta_spd"]),
                },
            }

    if pairwise_summary:
        results["pairwise_differences"] = pairwise_summary

    return results
'''

# Find def compute_paired_friedman_and_wilcoxon in content_norm
func_start = content_norm.find("def compute_paired_friedman_and_wilcoxon(")
if func_start != -1:
    content_norm = content_norm[:func_start] + new_statistical_functions
    print("compute_paired_friedman_and_wilcoxon and compute_model_bootstrap_ci95 replaced.")
else:
    print("WARNING: def compute_paired_friedman_and_wilcoxon not found!")

# Write back with CRLF preserved
content_final = content_norm.replace("\n", "\r\n")
target_file.write_text(content_final, encoding="utf-8")
print("Target file written successfully.")
