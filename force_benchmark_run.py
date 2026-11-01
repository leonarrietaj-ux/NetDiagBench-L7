#!/usr/bin/env python3
"""
NetDiagBench-L7: Script de Re-ejecución Forzada de Benchmark Completo (Hallazgo N3)
1. Vacía el contenido de data/benchmark_results/resultados.csv (eliminando las 162 filas previas).
2. Ejecuta el benchmark completo nuevamente con la terna oficial (Qwen3, GLM-4, Phi-4)
   y las 3 semillas reglamentarias (42, 1337, 2026) sobre los 18 escenarios RFC.
3. Regenera todos los reportes (Excel, PDF, MD, HTML, dataset_bundle.json) a partir del nuevo CSV.
"""

import sys
import hashlib
import json
from pathlib import Path

# Añadir raíz al PYTHONPATH
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.config import PROJECT_ROOT as ROOT_DIR
from src.layer7_evaluator.harness import BenchmarkEvaluatorHarness
from src.layer7_evaluator.excel_exporter import export_benchmark_to_excel
from src.layer7_evaluator.pdf_exporter import (
    export_consolidated_report_pdf,
    export_comparative_report_pdf,
    export_correlation_report_pdf,
)
from src.layer7_evaluator.report_generator import generate_html_benchmark_report
from src.layer7_evaluator.model_management import export_selection_json
from src.layer7_evaluator.statistical_analysis import (
    load_benchmark_csv,
    run_correlation_analysis,
    generate_correlation_report,
)

def sha256_of_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=====================================================================")
    print("      NETDIAGBENCH-L7: RE-EJECUCIÓN OBLIGATORIA DEL BENCHMARK        ")
    print("=====================================================================\n")

    csv_path = ROOT_DIR / "data" / "benchmark_results" / "resultados.csv"
    
    # 1. Respaldar y vaciar contenido de resultados.csv (Hallazgo T5)
    print("1. Respaldando y vaciando data/benchmark_results/resultados.csv...")
    if csv_path.exists():
        import shutil
        from datetime import datetime
        backup_dir = ROOT_DIR / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"resultados_{ts}.csv"
        shutil.copy2(csv_path, backup_file)
        print(f"   [OK] Respaldo de seguridad creado en: {backup_file}")
        csv_path.unlink()
        print(f"   [OK] Archivo {csv_path.name} eliminado para garantizar corrida limpia desde cero.")

    # 1.1 Verificación previa obligatoria de contenedores emulados (Hallazgo C1 / Capa 1)
    if "--simulation" not in sys.argv and "--synthetic" not in sys.argv:
        from src.layer1_lab.docker_manager import verify_all_emulated_containers_active, is_docker_available
        print("1.1 Verificando estado activo de los contenedores para escenarios emulados (TLS-EXP-01, HTTP-502-01, DNS-SRV-01)...")
        if not is_docker_available():
            print("   [ERROR CRÍTICO] Docker no está disponible en el entorno del sistema.")
            print("   Se requieren los 3 contenedores activos para los escenarios emulados (TLS-EXP-01, HTTP-502-01, DNS-SRV-01).")
            print("   La corrida del benchmark fue abortada antes de iniciar (no se permite fallback silencioso al simulador).")
            sys.exit(1)
        active, err_msg = verify_all_emulated_containers_active()
        if not active:
            print(f"   [ERROR CRÍTICO] Verificación de contenedores emulados fallida: {err_msg}")
            print("   La corrida del benchmark fue abortada antes de iniciar.")
            sys.exit(1)
        print("   [OK] Verificación previa exitosa: los 3 contenedores Docker están activos y listos.")

    # 2. Ejecutar el benchmark completo nuevamente
    models = ["qwen3-8b", "glm-4-9b-chat", "phi-4-mini-instruct"]
    seeds = [42, 1337, 2026]
    print(f"\n2. Iniciando ejecución de benchmark:")
    print(f"   - Modelos: {models}")
    print(f"   - Semillas: {seeds}")
    print(f"   - Escenarios: 18 (Catálogo oficial RFC)")
    print(f"   - Total corridas esperadas: {len(models) * len(seeds) * 18} = 162\n")

    harness = BenchmarkEvaluatorHarness()
    # Modo real (LIVE) por defecto (Hallazgo T5) salvo que se pase --simulation o --synthetic
    if "--simulation" in sys.argv or "--synthetic" in sys.argv:
        harness.inference_engine.force_simulation = True
        print("   [INFO] Modo simulación sintética activado.")
    else:
        harness.inference_engine.force_simulation = False
        print("   [INFO] Modo real (LIVE) activo por defecto.")
    results = harness.run_benchmark(
        model_ids=models,
        seeds=seeds,
        repetitions=1,
        output_csv_filename="resultados.csv",
        generate_report=True,
        resume=False
    )
    print(f"\n   [OK] Benchmark finalizado exitosamente con {len(results)} corridas registradas en CSV.")

    # 3. Regenerar todos los reportes desde el nuevo CSV
    print("\n3. Regenerando todos los reportes y entregables...")
    rows = [r.model_dump() for r in results]

    # 3.1. Markdown de análisis correlacional
    corr_md = ROOT_DIR / "data" / "benchmark_results" / "analisis_correlacional.md"
    analysis = run_correlation_analysis(rows=rows)
    generate_correlation_report(analysis=analysis, output_path=corr_md)
    print(f"   [OK] {corr_md.name} generado.")

    # 3.2. Selección JSON
    sel_json = ROOT_DIR / "data" / "benchmark_results" / "informe_modelos_seleccionados.json"
    export_selection_json(output_path=sel_json)
    print(f"   [OK] {sel_json.name} generado.")

    # 3.3. Libro Excel
    excel_path = ROOT_DIR / "data" / "benchmark_results" / "benchmark_l7_consolidado.xlsx"
    export_benchmark_to_excel(output_path=excel_path, rows=rows)
    print(f"   [OK] {excel_path.name} generado.")

    # 3.4. PDFs consolidados
    pdf_cons = ROOT_DIR / "data" / "benchmark_results" / "informe_consolidado_netdiagbench.pdf"
    export_consolidated_report_pdf(output_path=pdf_cons, rows=rows)
    print(f"   [OK] {pdf_cons.name} generado.")

    pdf_oe4 = ROOT_DIR / "data" / "benchmark_results" / "informe_comparativo_oe4.pdf"
    export_comparative_report_pdf(output_path=pdf_oe4, rows=rows)
    print(f"   [OK] {pdf_oe4.name} generado.")

    pdf_corr = ROOT_DIR / "data" / "benchmark_results" / "analisis_correlacional.pdf"
    export_correlation_report_pdf(output_path=pdf_corr, rows=rows)
    print(f"   [OK] {pdf_corr.name} generado.")

    # 3.5. HTML Interactivo
    html_path = ROOT_DIR / "data" / "benchmark_results" / "informe_consolidado.html"
    generate_html_benchmark_report(output_path=html_path, rows=rows)
    print(f"   [OK] {html_path.name} generado.")

    # 3.6. Actualizar dataset_bundle.json con los hashes SHA-256 nuevos
    bundle_path = ROOT_DIR / "data" / "benchmark_results" / "dataset_bundle.json"
    if bundle_path.exists():
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        bundle["total_registros"] = len(rows)
        manifest = bundle.get("manifiesto_archivos", {})
        for fname, finfo in manifest.items():
            fpath = ROOT_DIR / "data" / "benchmark_results" / fname
            if fpath.exists():
                finfo["sha256"] = sha256_of_file(fpath)
                finfo["tamano_bytes"] = fpath.stat().st_size
        fingerprints = bundle.get("file_integrity_fingerprints_sha256", {})
        if "data/benchmark_results/resultados.csv" in fingerprints and csv_path.exists():
            fingerprints["data/benchmark_results/resultados.csv"] = sha256_of_file(csv_path).upper()
        bundle_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"   [OK] {bundle_path.name} actualizado con hashes criptográficos sincronizados.")

    print("\n=====================================================================")
    print("   RE-EJECUCIÓN Y REGENERACIÓN COMPLETADA CON ÉXITO (162 CORRIDAS)   ")
    print("=====================================================================")

if __name__ == "__main__":
    main()
