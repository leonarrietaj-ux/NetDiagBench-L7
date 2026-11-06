import os
import shutil
from pathlib import Path

ROOT = Path(".")
OUT = ROOT / "entrega_tecnica_v3"
OUT.mkdir(parents=True, exist_ok=True)

# Define subdirectories A to H
dirs = {
    "A_codigo_fuente": ["src", "scripts"],
    "B_configuraciones": ["configs"],
    "C_escenarios": ["scenarios"],
    "D_pruebas": ["tests"],
    "E_dataset_resultados": [],
    "F_evaluacion_humana": [],
    "G_evidencias_estadisticas_trazabilidad": [],
    "H_documentacion": ["docs"],
}

for d in dirs:
    (OUT / d).mkdir(parents=True, exist_ok=True)

# Copy src and scripts to A_codigo_fuente
if (ROOT / "src").exists():
    shutil.copytree(ROOT / "src", OUT / "A_codigo_fuente" / "src", dirs_exist_ok=True)
if (ROOT / "scripts").exists():
    shutil.copytree(ROOT / "scripts", OUT / "A_codigo_fuente" / "scripts", dirs_exist_ok=True)

# Copy configs to B_configuraciones
if (ROOT / "configs").exists():
    shutil.copytree(ROOT / "configs", OUT / "B_configuraciones" / "configs", dirs_exist_ok=True)

# Copy scenarios to C_escenarios
if (ROOT / "scenarios").exists():
    shutil.copytree(ROOT / "scenarios", OUT / "C_escenarios" / "scenarios", dirs_exist_ok=True)

# Copy tests to D_pruebas
if (ROOT / "tests").exists():
    shutil.copytree(ROOT / "tests", OUT / "D_pruebas" / "tests", dirs_exist_ok=True)

# Copy datasets to E_dataset_resultados
e_files = [
    "data/benchmark_results/resultados.csv",
    "data/benchmark_results/resultados_auditados_v1.1.csv",
    "data/benchmark_results/resultados_recalculados.csv",
    "entrega_tecnica/E_dataset_resultados/traza.jsonl",
    "data/benchmark_results/dataset_bundle.json",
    "data/benchmark_results/benchmark_l7_consolidado.xlsx",
]
for ef in e_files:
    p = ROOT / ef
    if p.exists():
        shutil.copy(p, OUT / "E_dataset_resultados" / p.name)

# Copy human evaluation to F_evaluacion_humana
f_files = [
    "data/human_eval/v2/evaluaciones_originales.csv",
    "data/human_eval/v2/evaluaciones_adjudicadas.csv",
    "data/human_eval/v2/NOTA_METODOLOGICA_EVALUACION_HUMANA.md",
    "data/human_eval/informe_concordancia.md",
    "data/human_eval/concordancia_resultados.csv",
]
for ff in f_files:
    p = ROOT / ff
    if p.exists():
        shutil.copy(p, OUT / "F_evaluacion_humana" / p.name)

# Copy SESION_KIT_CASO2 summary to F_evaluacion_humana
kit_dir = ROOT / "data" / "human_eval" / "SESION_KIT_CASO2"
if kit_dir.exists():
    shutil.copytree(kit_dir, OUT / "F_evaluacion_humana" / "SESION_KIT_CASO2", dirs_exist_ok=True)

# Copy evidences to G_evidencias_estadisticas_trazabilidad
g_files = [
    "entrega_tecnica/E_dataset_resultados/traza.jsonl",
    "data/benchmark_results/analisis_correlacional.md",
    "data/benchmark_results/analisis_correlacional.pdf",
    "data/benchmark_results/informe_consolidado_netdiagbench.pdf",
    "data/benchmark_results/informe_comparativo_oe4.pdf",
    "data/benchmark_results/informe_consolidado.html",
]
for gf in g_files:
    p = ROOT / gf
    if p.exists():
        shutil.copy(p, OUT / "G_evidencias_estadisticas_trazabilidad" / p.name)

# Copy documentation to H_documentacion
doc_files = [
    "README.md",
    "pyproject.toml",
    "requirements.txt",
    "docs/INVENTARIO_TECNICO_V3.md",
    "docs/INFORME_CONCILIACION_TRAZAS_V3.md",
    "docs/PROPUESTA_ACTUALIZACION_ACADEMICA.md",
    "docs/E4_conjunto_datos_y_tabla_comparativa_v2.md",
    "docs/E5_informe_tecnico_evaluacion_comparativa_v2.md",
    "docs/INFORME_ESTADISTICO_V2.md",
    "docs/MANUAL_TECNICO_SISTEMA.md",
    "docs/MANUAL_USUARIO_SISTEMA.md",
    "docs/GUIA_REPRODUCIBILIDAD.md",
]
for df in doc_files:
    p = ROOT / df
    if p.exists():
        shutil.copy(p, OUT / "H_documentacion" / p.name)

print("entrega_tecnica_v3 structure assembled successfully!")
