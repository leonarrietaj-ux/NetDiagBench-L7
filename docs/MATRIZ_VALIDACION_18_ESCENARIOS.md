# MATRIZ DE VALIDACIÓN DE LOS 18 ESCENARIOS DE NetDiagBench-L7

**Proyecto:** NetDiagBench-L7 — Universidad de Pamplona  
**Fecha:** Noviembre de 2026  
**Rama:** `audit-fixes-v5`  
**Estado:** **SUBSANADO**

---

## 1. VISIÓN GENERAL DEL DISEÑO EXPERIMENTAL

El diseño experimental de NetDiagBench-L7 contempla exactamente **18 escenarios de diagnóstico de red** a nivel de capa de aplicación (L7), distribuidos de manera balanceada y estratificada entre escenarios emulados mediante contenedores Docker vivos (3 escenarios) y escenarios sintéticos deterministas de laboratorio (15 escenarios).

$$\text{Total Corridas} = 18 \text{ Escenarios} \times 3 \text{ Modelos LLM} \times 3 \text{ Semillas} = 162 \text{ Corridas}$$

- **Corridas Emuladas Docker:** $3 \text{ escenarios} \times 3 \times 3 = 27 \text{ corridas}$
- **Corridas Sintéticas Laboratorio:** $15 \text{ escenarios} \times 3 \times 3 = 135 \text{ corridas}$

---

## 2. MATRIZ DETALLADA DE LOS 18 ESCENARIOS

| ID Escenario | Categoría L7 | Clase Canónica (`fault_class`) | Modalidad (`execution_mode`) | Motor (`engine_mode`) | Fuente Evidencia (`evidence_source`) | Infraestructura / Fixture | Componente Afectado | Causa Raíz Canónica (Ground Truth) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| **DNS-DEL-01** | DNS | `DELEGATION_ERROR` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture DNS BIND9 | `bind9-zone-delegation` | Delegación coja (lame delegation): servidores NS delegados en zona padre no tienen autoridad sobre zona hija o desincronizados. |
| **DNS-NXD-01** | DNS | `NXDOMAIN` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture DNS BIND9 | `bind9-authoritative` | Registro de zona faltante o nombre de dominio inexistente en la zona autoritativa (RCODE 3). |
| **DNS-REF-01** | DNS | `DNS_REFUSED` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture DNS BIND9 | `bind9-authoritative` | Directiva `allow-query` o `match-clients` en named.conf deniega la consulta a la subred del cliente (RCODE 5). |
| **DNS-SRV-01** | DNS | `SERVFAIL` | `emulado` | `live_ollama` | `docker_live` | Contenedor `netdiag-dns-bind9` (Puerto 5353/UDP) | `bind9-recursive-resolver` | Servidor autoritativo remoto no responde o cadena de confianza DNSSEC rota, causando timeout y respuesta SERVFAIL (RCODE 2). |
| **DNS-TRUNC-01** | DNS | `DNS_TRUNCATED_EDNS` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture DNS BIND9 | `bind9-resolver-firewall` | Respuesta con bandera TC=1 por desbordamiento de búfer UDP (>512 bytes sin EDNS0 o cortafuegos bloqueando paquetes DNS grandes). |
| **HTTP-403-01** | API_GATEWAY | `HTTP_403_FORBIDDEN` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture Nginx API Gateway | `nginx-api-gateway` | Directiva `deny all` en bloque location o lista de control de acceso (ACL) de IP bloqueando el cliente. |
| **HTTP-429-01** | API_GATEWAY | `HTTP_429_RATE_LIMITED` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture Nginx Rate Limiter | `nginx-rate-limiter` | Tasa de peticiones por segundo excede el umbral estipulado en la zona `limit_req_zone` de Nginx. |
| **HTTP-500-01** | HTTP_WEB | `HTTP_500_INTERNAL` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture Backend Python/FastAPI | `backend-application-code` | Excepción no controlada en el código del backend (`NullPointerException` o `ZeroDivisionError`), sin captura por middleware. |
| **HTTP-502-01** | API_GATEWAY | `HTTP_502_BAD_GATEWAY` | `emulado` | `live_ollama` | `docker_live` | Contenedor `netdiag-http-502` (Puerto 8080/TCP) | `upstream-backend-api` | El servicio upstream (backend FastAPI en puerto 8000) está caído o cerró la conexión TCP prematuramente sin enviar cabeceras HTTP. |
| **HTTP-503-01** | HTTP_WEB | `HTTP_503_SERVICE_UNAVAILABLE` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture Backend Web Pool | `backend-application-pool` | Todos los procesos worker del servidor backend están saturados o el servicio se encuentra en mantenimiento temporal. |
| **HTTP-504-01** | API_GATEWAY | `HTTP_504_GATEWAY_TIMEOUT` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture Nginx Gateway Timeout | `upstream-backend-database` | El backend upstream tarda más de 60 segundos en procesar la consulta por contención en base de datos (`proxy_read_timeout` superado). |
| **HTTP-ORIGIN-01** | API_GATEWAY | `ORIGIN_DOWN` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture Nginx Upstream | `upstream-cluster` | Grupo de servidores de origen completamente inalcanzable (todos los backends marcados como down en el bloque upstream). |
| **HTTP-POOL-01** | API_GATEWAY | `CONNECTION_POOL_EXHAUSTED` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture Connection Pool | `upstream-backend-api` | Agotamiento del pool de conexiones persistentes (keepalive) hacia el backend, denegando nuevas conexiones concurrentes. |
| **NET-LAT-01** | HTTP_WEB | `NETWORK_LATENCY_TC` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture Linux Traffic Control (TC) | `network-infrastructure` | Latencia de red y pérdida de paquetes excesiva introducida por Traffic Control (`tc qdisc netem delay 500ms loss 20%`). |
| **TLS-CHN-01** | TLS | `TLS_CHAIN_INVALID` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture TLS Chain Nginx | `nginx-tls-termination` | Cadena de certificados TLS incompleta en el servidor: falta el certificado intermedio de la Autoridad Certificadora (CA). |
| **TLS-CIPH-01** | TLS | `TLS_CIPHER_MISMATCH` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture TLS Cipher Suites | `nginx-tls-crypto-engine` | Incompatibilidad de suites de cifrado (Cipher Suite Mismatch) entre el cliente y el servidor web TLS. |
| **TLS-EXP-01** | TLS | `TLS_EXPIRED_CERT` | `emulado` | `live_ollama` | `docker_live` | Contenedor `netdiag-tls-expired` (Puerto 8443/TCP) | `nginx-tls-termination` | El certificado digital X.509 del servidor HTTPS expiró, provocando que los clientes aborten el handshake TLS (`certificate has expired`). |
| **TLS-SNI-01** | TLS | `TLS_SNI_MISMATCH` | `sintetico_determinista` | `live_ollama` | `synthetic_fixture` | Fixture TLS SNI Nginx | `nginx-tls-termination` | Discrepancia de SNI: el certificado presentado por el servidor no coincide con el FQDN solicitado por el cliente en el Server Name Indication. |

---

## 3. REGLAS METODOLÓGICAS DE AISLAMIENTO Y PARSING

1. **Aislamiento Estricto entre Escenarios:**
   - Se prohíbe que herramientas o diagnósticos de `TLS_EXPIRED_CERT` se clasifiquen como fallas HTTP (`HTTP_503` o `HTTP_500`), asegurando que la causa raíz pertenezca a la capa criptográfica TLS.
   - De igual manera, las fallas de backend (`HTTP-502-01`, `HTTP-ORIGIN-01`) se distinguen inequívocamente de problemas de resolución de nombres DNS.
2. **Parser Multilingüe y Flexivo TLS:**
   - El extractor de diagnósticos normaliza tanto términos en inglés como en español, en singular y plural:
     - Inglés: `expired`, `notAfter`, `not after`, `certificate has expired`, `expired certificate`.
     - Español: `vencido`, `vencidos`, `vencida`, `vencidas`, `certificado vencido`, `certificados vencidos`, `certificado expirado`, `certificados expirados`.
3. **Trazabilidad de Evidencia:**
   - Todo diagnóstico emulado registra: comando de sonda ejecutado, `stdout`, `stderr`, código de salida y `evidence_source = "docker_live"`.
   - Todo diagnóstico sintético registra: `evidence_source = "synthetic_fixture"`.

---

## 4. VALIDACIÓN AUTOMÁTICA EN SUITE DE PRUEBAS

Todos los 18 escenarios y sus 18 clases canónicas están probados y validados al 100% en:
- `tests/test_f1_all_groups.py`: 23 pruebas unitarias e integración de clases.
- `tests/test_parte2_suite.py`: 21 pruebas de motor, contratos y métricas.
- `src/layer1_lab/runner.py`: Carga y validación estructural de los 18 archivos YAML.

**Estado:** **SUBSANADO**
