# NetDiagBench-L7 • Manual Técnico del Sistema
**Proyecto de Grado — Universidad de Pamplona**  
**Facultad de Ingenierías y Arquitectura — Departamento E.E.S.T.**  
**Autor:** Juan David León Arrieta (`juan.leon22@unipamplona.edu.co`)  
**Director:** Mg. Richard Eliseo Mendoza Gáfaro (`richard.mendoza@unipamplona.edu.co`)  
**Versión:** 1.0.0 | **Fecha:** Noviembre 2026 | **Aislamiento:** 100% Local (Ejecución en CPU / 8 GB presupuesto)

---

## 1. Introducción y Arquitectura General
NetDiagBench-L7 es un framework experimental diseñado para evaluar de forma reproducible el desempeño de Modelos de Lenguaje Pequeños (SLMs) en el diagnóstico de fallas complejas de Capa 7 (DNS, HTTP y TLS) bajo restricciones estrictas de recursos (presupuesto de 8 GB de memoria para pesos y caché KV).

### Principios Fundamentales
1. **Ejecución 100% Local:** Ningún dato, registro ni petición sale a internet.
2. **Cuantización a 4 bits:** Formato GGUF con Ollama / llama.cpp (`Q4_K_M` en Qwen3-8B y Phi-4-mini-instruct; `Q4_0` efectiva en GLM-4-9B-Chat según `ollama show --modelfile`).
3. **Terna Independiente:** Qwen3-8B (`8.2 B`), GLM-4-9B-Chat (`9.4 B` reportados en manifiesto) y Phi-4-mini-instruct (`3.8 B`).
4. **RAG BM25 Ultraliviano:** Corpus de 36 fragmentos normativos (RFC 1035, 9110, 8446 y 2 SOP), recuperando **`k = 2`** fragmentos por consulta; huella en RAM ≤ 0.05 MB (frente al límite máximo de 0.45 GB).
5. **Seguridad Read-Only:** El agente solo opera herramientas de red no invasivas (`dig`, `curl`, `openssl s_client`) en modo emulado (3 escenarios activos) o sintético determinista (15 escenarios).
6. **Determinismo Científico:** Temperatura = `0.0`, `top_p = 0.9`, `num_ctx = 8192`, `max_tokens = 1024`, semillas `[42, 1337, 2026]` y 3 réplicas por escenario (`162` corridas).

---

## 2. Contratos de Intercambio de Artefactos (src/core/contracts.py)
El sistema opera desacoplado en 8 capas funcionales mediante contratos Pydantic v2:
- **Capa 1 (Laboratorio):** `EscenarioLabContract` (`escenario.yaml` + Logs de contenedor Docker Compose o plantillas sintéticas).
- **Capa 2 (Preproceso):** `VentanaLogContract` (`ventana.jsonl` con Drain3 `0.9.11` y telemetría propia).
- **Capa 3 (RAG):** `ContextoRAGContract` (`contexto.md` con `k = 2` fragmentos BM25 de RFCs 1035/9110/8446 y SOP).
- **Capa 4 (Inferencia Local):** `RespuestaInferenciaContract` (`respuesta.json` con TTFT y tok/s).
- **Capa 5 (Orquestación):** `TrazaOrquestacionContract` (`traza.jsonl` del grafo LangGraph de 6 nodos).
- **Capa 6 (Interfaz y Observabilidad):** `DiagnosticoFinalContract` (`diagnostico.json` y `diagnostico.md`).
- **Capa 7 (Evaluación y MLOps):** `BenchmarkTrialResultContract` (`resultados.csv` con **98 columnas normalizadas** y `traza.jsonl`).
- **Capa 8 (Validación Humana y Calibración Inter-Evaluador):** `EtiquetaExperto`, `ClaveCegamientoEntry` (`respuestas_A/B/C.csv`, `concordancia.json`).

---

## 2.1. Arquitectura de Hardware, Telemetría y Modos de Ejecución

### Hardware Físico y Sensores
1. **Host Experimental:** Procesador AMD Ryzen 5 7520U (4 núcleos físicos y 8 hilos, 2.80 GHz), 16 GB LPDDR5 (13.8 GB utilizables), sistema operativo Windows 11, Docker Desktop `28.4.0` sobre WSL2, Ollama `0.34.2`.
2. **GPU Integrada (AMD Radeon 610M):**
   - Utiliza arquitectura de memoria unificada/compartida con la RAM del sistema.
   - **Ausencia de sensor NVML:** Al no disponer de instrumentación física directa de VRAM dedicada, el sistema registra `vram_measurement_valid = False`, `vram_measurement_method = "integrated_gpu_shared_unmeasured"` y `vram_peak_gb = null`, y mide en su lugar la **memoria residente (RSS)** del servidor `llama-server.exe` en CPU (`3.381 GB` Phi-4, `5.407 GB` GLM-4, `6.049 GB` Qwen3-8B con `num_ctx = 8192`).
3. **Muestreo Periódico de RAM:** Se implementa sondeo en tiempo real con `psutil.virtual_memory()` y `Process.memory_info()`, manteniendo la memoria del arnés por debajo de `0.21 GB`.
4. **Energía:** Modalidad etiquetada como `energy_measurement_type = "estimada"` mediante el modelo lineal de CPU portátil P = 5 + 15·u W (TDP de 15 W del Ryzen 5 7520U) y factor de emisión `0.280 kg CO₂e/kWh` (`2.17 Wh` GLM-4, `3.90 Wh` Qwen3-8B, `0.88 Wh` Phi-4 por corrida).

### Modos de Ejecución y Telemetría de Recursos
- **Inferencia:** `live_ollama` (162 corridas oficiales vía HTTP local al puerto `11434`) frente a `deterministic_simulator` (para pruebas sin pesos).
- **Laboratorio:** `emulado` (3 contenedores Docker Compose activos: `netdiag-dns-bind9`, `netdiag-http-502`, `netdiag-tls-expired`, 27 corridas) frente a `sintetico_determinista` (15 escenarios sintéticos, 135 corridas).

### Capa 8: Validación Humana y Calibración Inter-Evaluador
- **Sesión Oficial (`SESION_OFICIAL_20261130`, `2026-11-30`, códigos `EV-109` a `EV-977`, asignados al azar y no consecutivos, N = 54):**
  - Consenso directo entre E1 y E2: 44 casos; dirimidos por E3: 10 casos.
  - Acuerdo exacto en C1: `0.852`; Kappa ponderado cuadrático de C1: `0.842`; Kappa de Cohen de S: `0.845`.
  - ICC(2,1) del puntaje humano (0–5): `0.786`; Alfas ordinales de Krippendorff: `C1=0.802`, `C2=0.984`, `C3=0.857`, `C4=0.750`, `C5=0.696`, `C6=0.862`. *(Los kappas `0.932` y `0.955` de la sesión piloto `TS-nnn` fueron retirados).*

## 3. Catálogo de los 18 Escenarios de Falla L7
| ID Escenario | Categoría | Clase de Falla | Componente Afectado | Causa Raíz Esperada |
|---|---|---|---|---|
| `DNS-DEL-01` | DNS | DELEGATION_ERROR | `bind9-zone-delegation` | Error de delegación NS cojo (Lame Delegation) |
| `DNS-NXD-01` | DNS | NXDOMAIN | `bind9-authoritative` | Registro de zona faltante o FQDN inexistente (RCODE 3) |
| `DNS-REF-01` | DNS | DNS_REFUSED | `bind9-authoritative` | Consulta rechazada por lista de control de acceso ACL |
| `DNS-SRV-01` | DNS | SERVFAIL | `bind9-recursive-resolver` | Falla de resolución recursiva o timeout hacia servidor raíz |
| `DNS-TRUNC-01` | DNS | DNS_TRUNCATED_EDNS | `bind9-resolver-firewall` | Respuesta truncada TC=1 por buffer EDNS0 bloqueado |
| `HTTP-POOL-01` | API_GATEWAY | CONNECTION_POOL_EXHAUSTED | `upstream-backend-api` | Agotamiento de pool de conexiones concurrentes en backend |
| `HTTP-403-01` | API_GATEWAY | HTTP_403_FORBIDDEN | `nginx-api-gateway` | Acceso denegado por reglas de autorización o IP |
| `HTTP-429-01` | API_GATEWAY | HTTP_429_RATE_LIMITED | `nginx-rate-limiter` | Límite de tasa de peticiones excedido (Rate Limiting) |
| `HTTP-500-01` | HTTP_WEB | HTTP_500_INTERNAL | `backend-application-code` | Excepción no controlada en el código backend |
| `HTTP-502-01` | API_GATEWAY | HTTP_502_BAD_GATEWAY | `upstream-backend-api` | Conexión rechazada o caída del servicio upstream |
| `HTTP-503-01` | HTTP_WEB | HTTP_503_SERVICE_UNAVAILABLE | `backend-application-pool` | Servicio sobrecargado o en mantenimiento temporal |
| `HTTP-504-01` | API_GATEWAY | HTTP_504_GATEWAY_TIMEOUT | `upstream-backend-database` | Timeout de espera de respuesta desde microservicio |
| `NET-LAT-01` | HTTP_WEB | NETWORK_LATENCY_TC | `network-infrastructure` | Degradación por latencia anómala simulada (modelo tc-netem) |
| `HTTP-ORIGIN-01`| API_GATEWAY | ORIGIN_DOWN | `upstream-cluster` | Servidor de origen fuera de línea o sin conectividad |
| `TLS-CHN-01` | TLS | TLS_CHAIN_INVALID | `nginx-tls-termination` | Cadena de confianza rota por omisión de certificado CA |
| `TLS-CIPH-01` | TLS | TLS_CIPHER_MISMATCH | `nginx-tls-crypto-engine` | Negociación fallida por conjuntos de cifrado incompatibles |
| `TLS-EXP-01` | TLS | TLS_EXPIRED_CERT | `nginx-tls-termination` | Certificado digital X.509 expirado en endpoint seguro |
| `TLS-SNI-01` | TLS | TLS_SNI_MISMATCH | `nginx-tls-termination` | Discrepancia entre SNI y certificado presentado |

---

## 4. Orquestación Agéntica LangGraph y Herramientas Read-Only
El agente opera un `StateGraph` de 6 nodos:
1. `ingest_telemetry`: Recibe logs preprocesados por Drain3.
2. `retrieve_rag_knowledge`: Indexa normativas RFC vía BM25.
3. `formulate_hypothesis`: El modelo plantea una causa probable y elije una herramienta.
4. `execute_read_only_tool`: Invoca `dig`, `curl` u `openssl s_client` bajo sandbox seguro.
5. `evaluate_evidence`: Verifica la concordancia del síntoma técnico.
6. `synthesize_diagnosis`: Estructura el veredicto y plan de mitigación SOP.

---

## 5. Referencia de API REST y CLI
Comandos principales de la CLI Typer:
```bash
# Listar escenarios y modelos
benchapp list-scenarios
benchapp list-models

# Ejecutar escenario individual
benchapp run-scenario DNS-NXD-01 --model phi-4-mini-instruct --seed 42

# Ejecutar benchmark y análisis correlacional
benchapp run-benchmark --quick
benchapp analyze-correlation
benchapp export-excel
benchapp export-pdf --type all

# Servidor web interactivo
benchapp serve-dashboard --port 8000
```

---

## 6. Arquitectura de Seguridad, Sandboxing y Guardrails Defensivos

NetDiagBench-L7 implementa una arquitectura de seguridad por capas (*Defense-in-Depth*) orientada a mitigar vectores de riesgo OWASP Top 10, CWE-78/88 (Command/Argument Injection), CWE-22 (Path Traversal) y CWE-918 (SSRF). Todos los hallazgos y mitigaciones están auditados formalmente en [`docs/INFORME_SEGURIDAD.md`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/INFORME_SEGURIDAD.md).

### 6.1. Herramientas de Red en Modo Read-Only Estricto (`src/layer5_orchestrator/tools.py`)
- **Prohibición de Mutación:** El agente solo tiene acceso a `dig`, `curl` y `openssl s_client`. Banderas que alteren estado (`-X POST`, `-X PUT`, `-d`, `-F`, `-T`) son interceptadas y bloqueadas en tiempo de ejecución.
- **Protección Anti-SSRF Multicloud:** El método `_assert_read_only` valida cada destino de red bloqueando rangos de metadatos de proveedores en la nube y clústeres orquestados:
  - AWS IPv4/IPv6: `169.254.169.254`, `fd00:ec2::254`, `instance-data`.
  - Alibaba Cloud: `100.100.100.200`.
  - Google Cloud Platform: `metadata.google.internal`.
  - Tencent Cloud: `169.254.0.2`.
  - Kubernetes CoreDNS: `kubernetes.default`, `kubernetes.default.svc`.
- **Ejecución sin Shell:** Todos los subprocesos de herramientas se despachan con argumentos como listas (`List[str]`), con `shell=False`, anulando la inyección de metacaracteres shell.

### 6.2. Aislamiento de Contenedores y Validación de Nombres (`src/layer1_lab/docker_manager.py`)
- Los nombres de contenedores Docker son validados contra la expresión regular estricta `^[a-zA-Z0-9_\-]+$` y longitud <= 64 caracteres antes de ser pasados a comandos CLI (`docker inspect`, `docker exec`, `docker compose`), previniendo inyección de opciones (`--privileged`, `--volume`).

### 6.3. Guardrails de la Interfaz Web y API FastAPI (`src/layer6_interface/`)
- **Cabeceras HTTP de Seguridad (OWASP):** Implementadas en `SecurityHeadersMiddleware`:
  - `Content-Security-Policy`: Restringe fuentes de scripts, estilos, imágenes y conexiones a dominios autorizados y locales.
  - `X-Frame-Options: DENY` (anti-Clickjacking).
  - `X-Content-Type-Options: nosniff` (anti-MIME sniffing).
  - `Referrer-Policy: strict-origin-when-cross-origin`.
  - `Permissions-Policy: geolocation=(), camera=(), microphone=()`.
  - `Cross-Origin-Opener-Policy: same-origin`.
- **Validación de Esquemas Pydantic:** El endpoint `/api/diagnose` valida `scenario_id` contra regex `^[A-Z0-9_\-]+$` (longitud 3-64), `model` contra `^[a-zA-Z0-9_\-\.:]+$` y restringe `seed` al rango no negativo.
- **Validación de Etiquetas de Modelos Ollama:** En `POST /api/models/pull`, el nombre del modelo es sanitizado contra `^[a-zA-Z0-9][a-zA-Z0-9_\-\./]*(:[a-zA-Z0-9_\-\.]+)?$`, impidiendo inyección de banderas al binario CLI de Ollama (CWE-88).
- **Sanitización de Identificadores de Lote:** En `/api/execute-suite`, el parámetro `run_id` es normalizado eliminando cualquier secuencia fuera de `[a-zA-Z0-9_\-]`, neutralizando intentos de salto de directorio (CWE-22).

### 6.4. Verificación Automatizada de Seguridad y Pruebas del Repositorio
El repositorio reúne **351 pruebas automatizadas en 33 archivos** (`pytest tests/`), incluyendo la suite de seguridad en [`tests/test_security_audit.py`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/tests/test_security_audit.py):
```bash
pytest tests/test_security_audit.py -v
```
Verifica el bloqueo de inyecciones, cabeceras CSP, SSRF multicloud y sanitización de esquemas con 100% de éxito.

---

## 7. Resultados Consolidados de la Campaña Oficial (162 Corridas)

| Métrica Oficial | GLM-4-9B-Chat | Qwen3-8B | Phi-4-mini-instruct | TOTAL / Promedio |
|---|---:|---:|---:|---:|
| **Aciertos Diagnósticos Completos (`full_text`)** | 40 / 54 (74.1%) | 47 / 54 (87.0%) | 35 / 54 (64.8%) | **122 / 162 (75.3%)** |
| **Aciertos Estrictos (`root_cause`)** | 33 / 54 (61.1%) | 24 / 54 (44.4%) | 14 / 54 (25.9%) | **71 / 162 (43.8%)** |
| **Sustentados en Servicios Reales Emulados (n = 9)** | 4 / 9 (44.4%) | 2 / 9 (22.2%) | 0 / 9 (0.0%) | **6 / 27 (22.2%)** |
| **Rúbrica Técnica Recalculada (0 a 5)** | 3.50 ± 1.26 | 3.67 ± 0.97 | 2.93 ± 1.00 | — |
| **Rúbrica Humana v3.0.0 (n = 18, 0 a 5)** | 3.74 (0.91) | 3.58 (0.95) | 3.65 (0.82) | — |
| **Memoria RSS Medida en CPU (`ctx=8192`)** | 5.407 GB | 6.049 GB | 3.381 GB | Min: 3.381 GB |
| **Energía Estimada por Corrida (15 W TDP)** | 2.17 Wh | 3.90 Wh | 0.88 Wh | — |
| **Puntaje Compuesto (40/20/20/20)** | **0.738** | 0.713 | 0.776 *(no elegible)* | **Mejor compromiso: GLM-4-9B-Chat** |

- **Prueba de Friedman (completo / estricto):** χ² = 6.82 (p = 0.033) / χ² = 8.33 (p = 0.016).
- **Post-hoc Wilcoxon con corrección de Holm (completo):** Qwen3-8B vs. Phi-4-mini (p_adj = 0.041), GLM-4-9B vs. Qwen3-8B (p_adj = 0.053), GLM-4-9B vs. Phi-4-mini (p_adj = 0.370).

### Evidencias Visuales del Sistema
![Regímenes emulado vs sintético](evidencias_jurado/r2_flujo_herramientas_emulado_vs_sintetico.png)
![Resumen comparativo OE4 actualizado (0.738 / 0.713 / 0.776)](evidencias_jurado/oe4_comparativo_resumen.png)
![Gráficas y descomposición del score OE4](evidencias_jurado/oe4_comparativo_graficas.png)
![Energía (mWh, mg, tok/kWh) y matriz multidimensional OE4](evidencias_jurado/oe4_comparativo_energia_matriz.png)

