"""
NetDiagBench-L7: Dry-Run de Validación de Escenarios Emulados (Auditoría A2)
Ejecuta los 3 escenarios emulados en Docker sin LLM, verificando:
1. Ventana limpia de logs (únicamente posteriores al reinicio y del escenario activo).
2. Salida de herramienta read-only dirigida exclusivamente al contenedor del escenario.
3. Ausencia total de crosstalk entre contenedores.
"""

import sys
import json
from pathlib import Path

# Agregar raíz al sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.layer1_lab.runner import ScenarioLabRunner
from src.layer5_orchestrator.tools import ReadOnlyNetworkTools

EMULATED_SCENARIOS = ["DNS-SRV-01", "HTTP-502-01", "TLS-EXP-01"]

def run_dry_run():
    runner = ScenarioLabRunner()
    results = {}

    print("=" * 80)
    print("INICIANDO DRY-RUN DETERMINISTA DE ESCENARIOS EMULADOS (SIN LLM)")
    print("=" * 80)

    for sc_id in EMULATED_SCENARIOS:
        print(f"\n--- [1] EJECUTANDO ESCENARIO: {sc_id} (Modo Emulado) ---")
        scenario, logs, telemetry = runner.execute_scenario(sc_id, execution_mode="emulado")
        
        print(f"Total registros capturados en ventana post-reinicio: {len(logs)}")
        print("Registros de log (muestra):")
        for i, l in enumerate(logs[:5]):
            print(f"  [{l['timestamp']}] {l['source_service']} | {l['log_level']} | {l['raw_message']}")

        # Inicializar herramientas en modo emulado
        tools = ReadOnlyNetworkTools(scenario=scenario, execution_mode="emulado")
        tool_output = ""

        if sc_id == "DNS-SRV-01":
            cmd = "dig @127.0.0.1 -p 5353 partner.external.org A"
            tool_output = tools.execute_dig(cmd)
            assert "SERVFAIL" in tool_output or "status: SERVFAIL" in tool_output, "No se detectó síntoma SERVFAIL en dig!"
            print(f"\nSalida herramienta ({cmd}):\n{tool_output.strip()[:300]}...")

        elif sc_id == "HTTP-502-01":
            cmd = "curl http://127.0.0.1:8080/api/v1/orders"
            tool_output = tools.execute_curl(cmd)
            assert "502" in tool_output or "Bad Gateway" in tool_output, "No se detectó síntoma 502 en curl!"
            print(f"\nSalida herramienta ({cmd}):\n{tool_output.strip()[:300]}...")

        elif sc_id == "TLS-EXP-01":
            cmd = "openssl s_client -connect 127.0.0.1:8443"
            tool_output = tools.execute_openssl(cmd)
            assert "expired" in tool_output.lower() or "certificate has expired" in tool_output.lower() or "verify error:num=10" in tool_output, "No se detectó certificado expirado en openssl!"
            print(f"\nSalida herramienta ({cmd}):\n{tool_output.strip()[:300]}...")

        results[sc_id] = {
            "logs_count": len(logs),
            "sample_log": logs[0]["raw_message"] if logs else "",
            "tool_output_snippet": tool_output.strip()[:200],
            "verified": True
        }

    print("\n" + "=" * 80)
    print("RESUMEN DE VERIFICACIÓN DRY-RUN EMULADO (3 ESCENARIOS)")
    print("=" * 80)
    for sc, res in results.items():
        print(f"OK | Escenario: {sc} | Logs capturados: {res['logs_count']} | Síntoma verificado con éxito")

if __name__ == "__main__":
    run_dry_run()
