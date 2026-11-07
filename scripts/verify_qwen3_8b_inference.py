#!/usr/bin/env python3
"""
NetDiagBench-L7: Verificación de Identificación y Ejecución Real de Qwen3-8B
==========================================================================
Este script ejecuta una inferencia real sobre el modelo Qwen3-8B en Ollama,
inspecciona los metadatos internos reportados por la API de Ollama (/api/show y /api/tags),
ejecuta una prueba de diagnóstico L7 en vivo y registra toda la evidencia criptográfica.
"""

import json
import time
import urllib.request
from pathlib import Path
from src.core.config import PROJECT_ROOT
from src.core.contracts import EscenarioLabContract
from src.core.trace_validator import calculate_prompt_sha256, compute_canonical_config_sha256
from src.layer1_lab.runner import ScenarioLabRunner
from src.layer4_inference.engine import LocalInferenceEngine
from src.layer5_orchestrator.agent import DiagnosticOrchestratorAgent
from src.layer7_evaluator.harness import BenchmarkEvaluatorHarness


def main():
    print("=" * 80)
    print("VERIFICACIÓN DE IDENTIFICACIÓN Y EJECUCIÓN REAL DE Qwen3-8B EN OLLAMA")
    print("=" * 80)

    # 1. Metadatos de Ollama para Qwen3-8B
    req_show = urllib.request.Request(
        "http://127.0.0.1:11434/api/show",
        data=json.dumps({"name": "qwen3:8b"}).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req_show) as resp:
        show_data = json.loads(resp.read().decode("utf-8"))

    req_tags = urllib.request.Request("http://127.0.0.1:11434/api/tags")
    with urllib.request.urlopen(req_tags) as resp:
        tags_data = json.loads(resp.read().decode("utf-8"))

    model_tag_info = next((m for m in tags_data.get("models", []) if m["name"] == "qwen3:8b"), None)

    details = show_data.get("details", {})
    model_info = show_data.get("model_info", {})

    evidence = {
        "model_name": "Qwen3-8B",
        "canonical_id": "qwen3-8b",
        "ollama_tag": "qwen3:8b",
        "ollama_alias_tag": "qwen3:8b-q4_K_M",
        "ollama_digest": model_tag_info["digest"] if model_tag_info else "unknown",
        "ollama_size_bytes": model_tag_info["size"] if model_tag_info else 0,
        "ollama_size_gb": round(model_tag_info["size"] / 1e9, 2) if model_tag_info else 0,
        "architecture": model_info.get("general.architecture"),
        "basename": model_info.get("general.basename"),
        "parameter_count": model_info.get("general.parameter_count"),
        "parameter_size": details.get("parameter_size"),
        "quantization_level": details.get("quantization_level"),
        "context_length": model_info.get("qwen3.context_length"),
        "family": details.get("family"),
    }

    print("\n--- [1] METADATOS FÍSICOS VERIFICADOS EN OLLAMA ---")
    for k, v in evidence.items():
        print(f"  {k}: {v}")

    assert evidence["architecture"] == "qwen3", f"Arquitectura incorrecta: {evidence['architecture']}"
    assert evidence["parameter_size"] == "8.2B", f"Tamaño incorrecto: {evidence['parameter_size']}"
    assert evidence["basename"] == "Qwen3", f"Basename incorrecto: {evidence['basename']}"

    # 2. Inferencia de prueba diagnóstica en vivo
    print("\n--- [2] EJECUTANDO INFERENCIA DIAGNÓSTICA DE PRUEBA L7 ---")
    inference_engine = LocalInferenceEngine(strict_ollama=True)
    orchestrator = DiagnosticOrchestratorAgent(inference_engine=inference_engine)
    runner = ScenarioLabRunner()
    scenario = runner.get_scenario("TLS-EXP-01")

    prompt = (
        "Eres un agente experto en diagnóstico de redes L7 para NetDiagBench-L7.\n"
        "Escenario bajo análisis: TLS-EXP-01.\n"
        "Evidencia observada: curl: (60) SSL certificate problem: certificate has expired.\n"
        "Emite tu diagnóstico indicando claramente la causa raíz."
    )

    t0 = time.time()
    res = inference_engine.generate(
        model_id="qwen3-8b",
        prompt=prompt,
        max_tokens=256,
        temperature=0.0
    )
    latency = time.time() - t0

    resp_text = res.raw_response_text
    prompt_hash = calculate_prompt_sha256(prompt)
    resp_hash = calculate_prompt_sha256(resp_text)

    inference_evidence = {
        "prompt": prompt,
        "prompt_sha256": prompt_hash,
        "raw_response": resp_text,
        "response_sha256": resp_hash,
        "latency_seconds": round(latency, 2),
        "ttft_ms": getattr(res.telemetry, "ttft_ms", None),
        "tokens_per_sec": getattr(res.telemetry, "tokens_per_sec", None),
        "total_time_ms": getattr(res.telemetry, "total_time_ms", None),
        "engine_mode": res.engine_mode,
        "model_id_executed": res.model_id,
    }

    print("\n--- [3] EVIDENCIA DE EJECUCIÓN OBTENIDA ---")
    print(f"  Latencia: {inference_evidence['latency_seconds']} s")
    print(f"  TTFT: {inference_evidence['ttft_ms']} ms")
    print(f"  Velocidad: {inference_evidence['tokens_per_sec']} tok/s")
    print(f"  Prompt SHA-256: {inference_evidence['prompt_sha256']}")
    print(f"  Response SHA-256: {inference_evidence['response_sha256']}")
    print(f"  Texto de respuesta:\n{inference_evidence['raw_response']}")

    # Guardar acta de evidencia en disco
    out_path = PROJECT_ROOT / "docs" / "EVIDENCIA_IDENTIFICACION_QWEN3_8B.json"
    full_report = {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "model_metadata": evidence,
        "live_inference": inference_evidence,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(full_report, f, indent=2, ensure_ascii=False)

    print(f"\n[OK] Evidencia forense archivada en: {out_path}")
    print("=" * 80)


if __name__ == "__main__":
    main()
