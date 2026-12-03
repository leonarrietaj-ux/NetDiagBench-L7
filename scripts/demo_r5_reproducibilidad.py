# ==============================================================================
# ÍNDICE DE CONTENIDO — scripts/demo_r5_reproducibilidad.py
# Descripción: Demostración verificable de reproducibilidad determinista (T=0, semilla fija) con Ollama.
# ------------------------------------------------------------------------------
# 1. Docstring descriptivo del módulo [L13-L19]
# 2. Importaciones y dependencias del módulo [L21-L29]
# 3. Constante / variable DEFAULT_TRACE [L32-L34]
# 4. Función call_ollama [L37-L66]
# 5. Función main [L69-L116]
# 6. Bloque de ejecución principal (__main__) [L119-L120]
# ==============================================================================

"""Demostracion en vivo de reproducibilidad (R5) con prompt y marca de reloj fijados.

Lee exactamente el prompt congelado de la traza oficial de DNS-NXD-01
(semilla 42, phi-4-mini-instruct) y ejecuta N repeticiones contra Ollama local
con seed=42 y temperature=0.0 para verificar reproducibilidad funcional y
variacion textual por no-determinismo de punto flotante IEEE 754 en CPU.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path


DEFAULT_TRACE = Path(
    "data/campaign_162/runs/phi-4-mini-instruct/DNS-NXD-01_s42_r1_traza.jsonl"
)


def call_ollama(
    prompt: str,
    model: str,
    seed: int,
    temperature: float,
    url: str,
) -> tuple[str, int, float]:
    """Envia el prompt congelado a la API local de Ollama y retorna respuesta, tokens y latencia."""
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "seed": seed,
            "temperature": temperature,
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed_s = time.perf_counter() - t0
    text = data.get("response", "")
    eval_count = int(data.get("eval_count", 0))
    return text, eval_count, elapsed_s


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prueba en vivo R5 con prompt y reloj fijados en Ollama."
    )
    parser.add_argument("--trace", type=Path, default=DEFAULT_TRACE)
    parser.add_argument("--model", default="phi4-mini:instruct-q4_K_M")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--temp", type=float, default=0.0)
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--url", default="http://localhost:11434/api/generate")
    args = parser.parse_args()

    row = json.loads(args.trace.read_text(encoding="utf-8").splitlines()[0])
    prompt = row["prompt"]
    prompt_sha256 = hashlib.sha256(prompt.encode("utf-8")).hexdigest()

    print(f"Escenario         : {row.get('scenario_id', 'N/A')}")
    print(f"Modelo Ollama     : {args.model} | seed={args.seed} | temp={args.temp}")
    print(f"Prompt SHA-256    : {prompt_sha256}")
    print(f"Traza original    : {row.get('response_sha256', 'N/A')}")
    print("-" * 72)

    hashes: list[str] = []
    for idx in range(1, args.repeats + 1):
        try:
            text, tokens, elapsed_s = call_ollama(
                prompt=prompt,
                model=args.model,
                seed=args.seed,
                temperature=args.temp,
                url=args.url,
            )
        except urllib.error.URLError as exc:
            print(f"[ERROR] No se pudo conectar con Ollama en {args.url}: {exc}")
            return 1

        resp_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
        hashes.append(resp_sha)
        preview = text.replace("\n", " ")[:140]
        print(f"=== [Repeticion {idx}] ===")
        print(f"Latencia: {elapsed_s:.2f} s | Tokens: {tokens}")
        print(f"response_sha256: {resp_sha}")
        print(f"Vista previa   : {preview}...")
        print()

    identical = len(set(hashes)) == 1
    print(f"Hashes SHA-256 identicos entre repeticiones: {identical}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
