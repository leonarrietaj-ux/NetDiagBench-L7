"""
NetDiagBench-L7: Validador de Trazabilidad e Integridad Criptográfica de traza.jsonl
Verifica la presencia, tipos, congruencia de herramientas, huellas SHA-256 y esquemas
de cada registro en el archivo de trazas continuo.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, ValidationError


MANDATORY_TRACE_FIELDS: list[str] = [
    "run_id",
    "scenario_id",
    "model_id",
    "engine_mode",
    "execution_mode",
    "timestamp",
    "prompt",
    "template_sha256",
    "evaluator_version",
    "response",
    "tools_called",
    "outputs",
    "return_codes",
    "ttft_s",
    "tokens",
    "speed",
    "energy_kwh",
    "vram_peak_gb",
    "ram_gb",
    "root_cause_expected",
    "root_cause_predicted",
    "factual_accuracy_c6",
    "is_evidence_backed",
]


class TraceEntryContract(BaseModel):
    """Esquema riguroso de cada línea en traza.jsonl."""
    run_id: str = Field(..., description="Identificador único de la corrida")
    scenario_id: str = Field(..., description="Identificador del escenario L7")
    model_id: str = Field(..., description="Identificador del modelo evaluado")
    engine_mode: str = Field(..., description="'live_ollama' o 'deterministic_simulator'")
    execution_mode: str = Field(..., description="'sintetico_determinista' o 'emulado'")
    timestamp: str = Field(..., description="Marca temporal ISO-8601")
    prompt: str = Field(..., description="Texto completo del prompt enviado")
    template_sha256: str = Field(..., description="Hash SHA-256 de la plantilla Jinja2 o prompt base")
    prompt_sha256: str | None = Field(None, description="Hash SHA-256 del prompt final instanciado")
    evaluator_version: str = Field(..., description="Hash SHA-256 de evaluator_concepts.yaml")
    response: str = Field(..., description="Texto bruto de la respuesta generada")
    tools_called: list[str] = Field(default_factory=list, description="Lista de herramientas invocadas")
    outputs: list[str] = Field(default_factory=list, description="Salidas de las herramientas invocadas")
    return_codes: list[int] = Field(default_factory=list, description="Códigos de retorno de las herramientas")
    ttft_s: float = Field(..., ge=0.0, description="Time to first token en segundos")
    tokens: int = Field(..., ge=0, description="Total de tokens generados")
    speed: float = Field(..., ge=0.0, description="Velocidad en tokens/segundo")
    energy_kwh: float = Field(..., ge=0.0, description="Energía estimada en kWh")
    vram_peak_gb: float | None = Field(None, description="VRAM pico en GB (null si no medible físicamente)")
    ram_gb: float = Field(..., ge=0.0, description="RAM del proceso en GB")
    root_cause_expected: str = Field(..., description="Causa raíz de referencia (Ground Truth)")
    root_cause_predicted: str = Field(..., description="Causa raíz predicha por el modelo")
    factual_accuracy_c6: int = Field(..., ge=0, le=2, description="Exactitud factual C6: 0, 1 o 2")
    is_evidence_backed: bool = Field(..., description="Sustentado en evidencia técnica")


def calculate_prompt_sha256(prompt: str) -> str:
    """Calcula el hash SHA-256 del prompt."""
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def calculate_file_sha256(file_path: Path | str) -> str:
    """Calcula el resumen SHA-256 de un archivo en disco."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def validate_trace_entry(entry: dict[str, Any], verify_prompt_hash: bool = True) -> tuple[bool, str]:
    """
    Valida un registro individual contra el esquema TraceEntryContract.
    Retorna (is_valid: bool, error_msg: str).
    """
    missing = [f for f in MANDATORY_TRACE_FIELDS if f not in entry]
    if missing:
        return False, f"Faltan campos obligatorios: {missing}"

    try:
        parsed = TraceEntryContract(**entry)
    except ValidationError as e:
        return False, f"Error de validación de contrato Pydantic: {e.errors()}"

    # Congruencia de listas de herramientas
    n_tools = len(parsed.tools_called)
    n_outs = len(parsed.outputs)
    n_codes = len(parsed.return_codes)
    if not (n_tools == n_outs == n_codes):
        return (
            False,
            f"Desalineación en longitud de pasos de herramientas: tools_called ({n_tools}), "
            f"outputs ({n_outs}), return_codes ({n_codes}) deben ser iguales.",
        )

    # Verificación de hash SHA-256 del prompt
    if verify_prompt_hash and parsed.prompt:
        expected_hash = calculate_prompt_sha256(parsed.prompt)
        if parsed.prompt_sha256:
            if parsed.prompt_sha256.lower() != expected_hash.lower():
                return (
                    False,
                    f"Discrepancia criptográfica: prompt_sha256 '{parsed.prompt_sha256}' "
                    f"no coincide con sha256(prompt) '{expected_hash}'",
                )
        elif parsed.template_sha256:
            # Si sólo template_sha256 está presente, validar que sea un hash SHA-256 válido (64 caracteres hex)
            if len(parsed.template_sha256) != 64 or not all(c in "0123456789abcdefABCDEF" for c in parsed.template_sha256):
                return (
                    False,
                    f"Discrepancia criptográfica: template_sha256 '{parsed.template_sha256}' "
                    "no es un hash SHA-256 válido",
                )

    return True, ""


def validate_trace_file(file_path: Path | str, verify_prompt_hash: bool = True) -> dict[str, Any]:
    """
    Lee y valida cada línea de un archivo traza.jsonl.
    Retorna reporte con total de líneas, válidas, inválidas, errores y SHA-256 del archivo.
    """
    path = Path(file_path)
    if not path.is_file():
        return {
            "file_exists": False,
            "file_path": str(path),
            "total_lines": 0,
            "valid_lines": 0,
            "invalid_lines": 0,
            "is_valid": False,
            "errors": [f"El archivo no existe: {path}"],
            "sha256": "",
        }

    file_sha256 = calculate_file_sha256(path)
    total = 0
    valid = 0
    invalid = 0
    errors: list[dict[str, Any]] = []

    with open(path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            line_str = line.strip()
            if not line_str:
                continue
            total += 1
            try:
                data = json.loads(line_str)
            except json.JSONDecodeError as e:
                invalid += 1
                errors.append({"line": idx, "error": f"JSON inválido: {str(e)}"})
                continue

            ok, err = validate_trace_entry(data, verify_prompt_hash=verify_prompt_hash)
            if ok:
                valid += 1
            else:
                invalid += 1
                errors.append({"line": idx, "error": err, "run_id": data.get("run_id", "")})

    return {
        "file_exists": True,
        "file_path": str(path),
        "total_lines": total,
        "valid_lines": valid,
        "invalid_lines": invalid,
        "is_valid": (invalid == 0 and total > 0),
        "errors": errors,
        "sha256": file_sha256,
    }


def main():
    parser = argparse.ArgumentParser(description="Validador de Trazas JSONL para NetDiagBench-L7")
    parser.add_argument("file", help="Ruta al archivo traza.jsonl")
    parser.add_argument("--skip-hash", action="store_true", help="Omitir validación estricta de hash de prompt")
    args = parser.parse_args()

    report = validate_trace_file(args.file, verify_prompt_hash=not args.skip_hash)
    print(f"Archivo: {report['file_path']}")
    print(f"Líneas totales: {report['total_lines']} | Válidas: {report['valid_lines']} | Inválidas: {report['invalid_lines']}")
    print(f"SHA-256: {report['sha256']}")
    if report["is_valid"]:
        print("ESTADO: VALIDO (100% de registros íntegros)")
    else:
        print("ESTADO: ERRORES DETECTADOS")
        for err in report["errors"][:10]:
            print(f" - Línea {err.get('line')}: {err.get('error')}")


if __name__ == "__main__":
    main()
