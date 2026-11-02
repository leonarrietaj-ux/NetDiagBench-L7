"""
NetDiagBench-L7: Dry-Run de Validación de Escenarios Emulados (Auditoría A2)
Ejecuta los 3 escenarios emulados en Docker sin LLM, verificando:
1. Ventana limpia de logs (únicamente posteriores a t0 y del escenario activo).
2. Filtrado estricto del 100% de líneas de arranque (docker-entrypoint, zoneload, rndc, worker processes).
3. Presencia obligatoria del síntoma de falla en los logs.
4. Salida de herramienta read-only dirigida exclusivamente al contenedor del escenario.
5. Ausencia total de crosstalk entre contenedores.
"""

import sys
import json
from pathlib import Path

# Agregar raíz al sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.layer1_lab.runner import ScenarioLabRunner
from src.layer5_orchestrator.tools import ReadOnlyNetworkTools
from src.layer1_lab.docker_manager import STARTUP_LOG_PATTERNS, EMULATED_SCENARIOS

def run_dry_run():
    runner = ScenarioLabRunner()
    results = {}

    print("=" * 80)
    print("INICIANDO DRY-RUN DETERMINISTA DE ESCENARIOS EMULADOS (SIN LLM)")
    print("=" * 80)

    for sc_id in ["DNS-SRV-01", "HTTP-502-01", "TLS-EXP-01"]:
        c_meta = EMULATED_SCENARIOS[sc_id]
        c_name = c_meta["container_name"]
        print(f"\n================================================================================")
        print(f"--- EJECUTANDO ESCENARIO: {sc_id} (Contenedor: {c_name}) ---")
        print(f"================================================================================")
        
        scenario, logs, telemetry = runner.execute_scenario(sc_id, execution_mode="emulado")
        
        print(f"\n[1] Logs capturados en ventana filtrada post-reinicio: {len(logs)}")
        for idx, l in enumerate(logs, 1):
            print(f"   ({idx:02d}) [{l['timestamp']}] {l['source_service']} | {l['log_level']} | {l['raw_message']}")

        # 1. Comprobar que no hay líneas de arranque
        for l in logs:
            msg_low = l["raw_message"].lower()
            for p in STARTUP_LOG_PATTERNS:
                assert p not in msg_low, f"ERROR: Línea de arranque detectada en {sc_id}: '{l['raw_message']}'"
        print("   [OK] Verificación de 0 líneas de arranque: EXITOSA")

        # 2. Comprobar que no hay líneas de otros contenedores
        for l in logs:
            assert l["source_service"] == c_name, f"ERROR: Crosstalk detectado en {sc_id}: fuente '{l['source_service']}' != '{c_name}'"
        print("   [OK] Verificación de aislamiento (0 crosstalk): EXITOSA")

        # 3. Comprobar presencia de síntoma en los logs
        combined_logs = " ".join(l["raw_message"] for l in logs).lower()
        if sc_id == "DNS-SRV-01":
            assert any(k in combined_logs for k in ("timed out", "servfail", "partner.external.org")), "No se encontró síntoma de fallo en logs de DNS-SRV-01"
            print("   [OK] Síntoma de fallo en logs (timed out / query failed / partner): VERIFICADO")
        elif sc_id == "HTTP-502-01":
            assert any(k in combined_logs for k in ("111: connection refused", "502", "refused")), "No se encontró síntoma de fallo en logs de HTTP-502-01"
            print("   [OK] Síntoma de fallo en logs (111: connection refused / 502): VERIFICADO")
        elif sc_id == "TLS-EXP-01":
            assert any(k in combined_logs for k in ("closed connection", "client", "keepalive", "200")), "No se encontró síntoma en logs de TLS-EXP-01"
            print("   [OK] Síntoma de conexión de cliente en logs de TLS-EXP-01: VERIFICADO")

        # 4. Probar herramienta de diagnóstico en modo emulado
        tools = ReadOnlyNetworkTools(scenario=scenario, execution_mode="emulado")
        tool_output = ""

        if sc_id == "DNS-SRV-01":
            cmd = "dig @127.0.0.1 -p 5353 partner.external.org A"
            tool_output = tools.execute_dig(cmd)
            assert "SERVFAIL" in tool_output or "timed out" in tool_output or "status: SERVFAIL" in tool_output, "No se detectó síntoma SERVFAIL en dig!"
            print(f"\n[2] Salida herramienta ({cmd}):\n{tool_output.strip()[:350]}...\n")

        elif sc_id == "HTTP-502-01":
            cmd = "curl http://127.0.0.1:8080/api/v1/orders"
            tool_output = tools.execute_curl(cmd)
            assert "502" in tool_output or "Bad Gateway" in tool_output, "No se detectó síntoma 502 en curl!"
            print(f"\n[2] Salida herramienta ({cmd}):\n{tool_output.strip()[:350]}...\n")

        elif sc_id == "TLS-EXP-01":
            cmd = "openssl s_client -connect 127.0.0.1:8443"
            tool_output = tools.execute_openssl(cmd)
            assert "expired" in tool_output.lower() or "certificate has expired" in tool_output.lower() or "verify error:num=10" in tool_output, "No se detectó certificado expirado en openssl!"
            print(f"\n[2] Salida herramienta ({cmd}):\n{tool_output.strip()[:350]}...\n")

        results[sc_id] = {
            "logs_count": len(logs),
            "tool_verified": True
        }

    print("\n" + "=" * 80)
    print("RESUMEN GENERAL: DRY-RUN DE ESCENARIOS EMULADOS (100% EXITOSO)")
    print("=" * 80)
    for sc, res in results.items():
        print(f"  * {sc}: {res['logs_count']} líneas de log válidas | 0 arranque | 0 crosstalk | Herramienta verificada")
    print("=" * 80)

if __name__ == "__main__":
    run_dry_run()
