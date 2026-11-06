"""
NetDiagBench-L7: Ejecución de las 27 Corridas Emuladas con Reemplazo en Resultados Consolidados
Ejecuta los 3 escenarios emulados en Docker (DNS-SRV-01, HTTP-502-01, TLS-EXP-01)
contra la terna oficial de modelos (qwen3-8b, phi-4-mini-instruct, glm-4-9b-chat)
y las 3 semillas formales (42, 1337, 2026), con inferencia real en Ollama.

Reemplaza en el archivo consolidado general (data/benchmark_results/resultados.csv)
exclusivamente esas 27 filas sin alterar las 135 restantes, creando respaldo previo.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.layer7_evaluator.harness import BenchmarkEvaluatorHarness

EMULATED_SCENARIOS = ["DNS-SRV-01", "HTTP-502-01", "TLS-EXP-01"]
TERNA_MODELS = ["qwen3-8b", "phi-4-mini-instruct", "glm-4-9b-chat"]
SEEDS = [42, 1337, 2026]

def main():
    print("=" * 80)
    print("INICIANDO 27 CORRIDAS EMULADAS EN DOCKER (INFERENCIA REAL OLLAMA)")
    print(f"Modelos (3):    {', '.join(TERNA_MODELS)}")
    print(f"Escenarios (3): {', '.join(EMULATED_SCENARIOS)}")
    print(f"Semillas (3):   {', '.join(map(str, SEEDS))}")
    print("Modo:           Reemplazo in-place en data/benchmark_results/resultados.csv")
    print("=" * 80)

    harness = BenchmarkEvaluatorHarness()
    harness.inference_engine.force_simulation = False  # Inferencia real obligatoria

    results = harness.run_benchmark(
        model_ids=TERNA_MODELS,
        scenario_ids=EMULATED_SCENARIOS,
        seeds=SEEDS,
        repetitions=1,
        output_csv_filename="resultados.csv",
        generate_report=True,
        replace_existing=True
    )

    print("\n" + "=" * 80)
    print(f"FINALIZADO CON ÉXITO: {len(results)} corridas consolidadas en resultados.csv")
    print("=" * 80)

if __name__ == "__main__":
    main()
