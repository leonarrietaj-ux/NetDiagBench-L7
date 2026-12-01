# Validación Técnica y Normativa de Causas Raíz Esperadas y Evidencia Mínima (18 Escenarios)

Este documento respalda la validez técnica de la `expected_root_cause` (causa raíz esperada) y la `minimum_evidence` (evidencia mínima requerida) definidas para los 18 escenarios del catálogo de **NetDiagBench-L7**, contrastando cada ficha YAML contra los estándares normativos IETF (RFC) y la documentación oficial de los servicios emulados (ISC BIND 9, Nginx, OpenSSL y Linux `tc-netem`).

---

## 1. Escenarios DNS (5 fichas)

| Escenario | Clase de Falla | Evidencia Mínima Verificada | Soporte Normativo y Técnico (Fuentes) |
|---|---|---|---|
| `DNS-DEL-01` | `DELEGATION_ERROR` | `dig ... NS -> SERVFAIL/REFUSED`; log BIND9: `lame server resolving ...` | **RFC 1034** (sección 4.2.2, delegación de zonas) y **RFC 1035** (sección 4.1.1, RCODE 2 `SERVFAIL` / RCODE 5 `REFUSED`); **ISC BIND 9 Administrator Reference Manual** (registro `lame-servers` cuando un NS delegado no tiene autoridad sobre la zona hija). |
| `DNS-NXD-01` | `NXDOMAIN` | `dig ... A -> status: NXDOMAIN`; log BIND9: `result NXDOMAIN` | **RFC 1035** (sección 4.1.1, RCODE 3: Name Error / `NXDOMAIN` emitido por servidor autoritativo cuando el nombre de dominio no existe en la zona). |
| `DNS-REF-01` | `DNS_REFUSED` | `dig ... A -> status: REFUSED`; log BIND9: `query refused by ACL` | **RFC 1035** (sección 4.1.1, RCODE 5: `REFUSED` por política del servidor); **ISC BIND 9 Administrator Reference Manual** (directivas `allow-query` y `match-clients` en `named.conf`). |
| `DNS-SRV-01` | `SERVFAIL` | `dig ... A -> status: SERVFAIL`; log BIND9: `connection timed out resolving ...` | **RFC 1035** (sección 4.1.1, RCODE 2: `SERVFAIL` ante fallo interno o indisponibilidad del servidor autoritativo remoto); **ISC BIND 9 ARM** (timeouts de resolución recursiva sobre UDP/53). |
| `DNS-TRUNC-01` | `DNS_TRUNCATED_EDNS` | `dig ... +bufsize=512 +notcp -> flags: qr tc rd`; log BIND9: `truncated to 512 bytes` | **RFC 1035** (sección 4.2.1, límite de 512 bytes en UDP y bit `TC=1` para conmutar a TCP) y **RFC 6891** (EDNS0, registro pseudo-RR `OPT` para negociación de tamaño de búfer UDP > 512 bytes). |

---

## 2. Escenarios HTTP / API Gateway y Red (9 fichas)

| Escenario | Clase de Falla | Evidencia Mínima Verificada | Soporte Normativo y Técnico (Fuentes) |
|---|---|---|---|
| `HTTP-403-01` | `HTTP_403_FORBIDDEN` | `HTTP/1.1 403 Forbidden`; log Nginx: `access forbidden by rule` | **RFC 9110** (*HTTP Semantics*, sección 15.5.4: `403 Forbidden`); **Nginx `ngx_http_access_module`** (directiva `deny all` / bloqueo por IP). |
| `HTTP-429-01` | `HTTP_429_RATE_LIMITED` | `HTTP/1.1 429 Too Many Requests`; log Nginx: `limiting requests ... by zone` | **RFC 6585** (*Additional HTTP Status Codes*, sección 4: `429 Too Many Requests`); **Nginx `ngx_http_limit_req_module`** (`limit_req_zone` / algoritmo *leaky bucket*). |
| `HTTP-500-01` | `HTTP_500_INTERNAL` | `HTTP/1.1 500 Internal Server Error`; log backend: `Traceback ... KeyError` | **RFC 9110** (*HTTP Semantics*, sección 15.6.1: `500 Internal Server Error` por condición inesperada no controlada en el servidor de origen). |
| `HTTP-502-01` | `HTTP_502_BAD_GATEWAY` | `HTTP/1.1 502 Bad Gateway`; log Nginx: `connect() failed (111: Connection refused)` | **RFC 9110** (*HTTP Semantics*, sección 15.6.3: `502 Bad Gateway` en proxy/gateway); **Nginx `ngx_http_proxy_module`** (error TCP 111 `ECONNREFUSED` hacia `upstream`). |
| `HTTP-503-01` | `HTTP_503_SERVICE_UNAVAILABLE` | `HTTP/1.1 503 Service Unavailable`; log Nginx: `upstream temporarily unavailable` | **RFC 9110** (*HTTP Semantics*, sección 15.6.4: `503 Service Unavailable` por sobrecarga temporal o mantenimiento). |
| `HTTP-504-01` | `HTTP_504_GATEWAY_TIMEOUT` | `HTTP/1.1 504 Gateway Time-out`; log Nginx: `upstream timed out (110: Connection timed out)` | **RFC 9110** (*HTTP Semantics*, sección 15.6.5: `504 Gateway Timeout`); **Nginx `ngx_http_proxy_module`** (superación de `proxy_read_timeout`). |
| `HTTP-ORIGIN-01` | `ORIGIN_DOWN` | `HTTP/1.1 502 Bad Gateway`; log Nginx: `no live upstreams while connecting to upstream` | **RFC 9110** (sección 15.6.3: `502 Bad Gateway`); **Nginx `ngx_http_upstream_module`** (todos los servidores del grupo `upstream` marcados como inactivos/inalcanzables). |
| `HTTP-POOL-01` | `CONNECTION_POOL_EXHAUSTED` | `HTTP/1.1 503 Service Unavailable`; log Nginx: `connection pool exhausted or limit exceeded` | **RFC 9110** (sección 15.6.4: `503 Service Unavailable` por saturación de recursos); **Nginx `ngx_http_upstream_module`** (agotamiento de conexiones persistentes `keepalive` / límites de cola hacia `upstream`). |
| `NET-LAT-01` | `NETWORK_LATENCY_TC` | `ping -> rtt avg > 2000ms`; log Nginx: `upstream timed out` | **Linux `tc-netem(8)`** (*Network Emulator* del paquete `iproute2`, parámetros `delay` y `jitter`) y **RFC 9110** (sección 15.6.5, timeout resultante en capa de aplicación). *(Nota: en la campaña offline este escenario se ejecuta en modo sintético controlado).* |

---

## 3. Escenarios TLS / X.509 (4 fichas)

| Escenario | Clase de Falla | Evidencia Mínima Verificada | Soporte Normativo y Técnico (Fuentes) |
|---|---|---|---|
| `TLS-CHN-01` | `TLS_CHAIN_INVALID` | `openssl s_client -> verify error:num=20:unable to get local issuer certificate` | **RFC 5280** (sección 6: validación de ruta de certificación X.509) y **RFC 8446** (sección 4.4.2: envío de cadena de certificados en `Certificate`); **OpenSSL `openssl-verification-options(1)`** (código `20`: `X509_V_ERR_UNABLE_TO_GET_ISSUER_CERT_LOCALLY`). |
| `TLS-CIPH-01` | `TLS_CIPHER_MISMATCH` | `openssl s_client -> alert handshake failure (code 40)`; log Nginx: `sslv3 alert handshake failure` | **RFC 8446** (sección 6.2 / Anexo B.2: alerta fatal `handshake_failure(40)` cuando servidor y cliente no comparten parámetros o *cipher suites* compatibles); **Nginx `ngx_http_ssl_module`** (`ssl_protocols` / `ssl_ciphers`). |
| `TLS-EXP-01` | `TLS_EXPIRED_CERT` | `openssl s_client -> verify error:num=10:certificate has expired` | **RFC 5280** (sección 4.1.2.5: periodo de validez `notBefore` / `notAfter` en certificados X.509); **OpenSSL `openssl-verification-options(1)`** (código `10`: `X509_V_ERR_CERT_HAS_EXPIRED`). |
| `TLS-SNI-01` | `TLS_SNI_MISMATCH` | `openssl s_client -> verify error:num=62:Hostname mismatch`; log Nginx: `no matching SSL certificate for SNI host` | **RFC 6066** (sección 3: extensión TLS `server_name` / SNI) y **RFC 5280** (sección 4.2.1.6: *Subject Alternative Name* `SAN`); **OpenSSL `openssl-verification-options(1)`** (código `62`: `X509_V_ERR_HOSTNAME_MISMATCH`). |

---

## 4. Referencias Normativas Citadas
- **RFC 1034** (Mockapetris, 1987): *Domain Names - Concepts and Facilities*. IETF.
- **RFC 1035** (Mockapetris, 1987): *Domain Names - Implementation and Specification*. IETF.
- **RFC 5280** (Cooper et al., 2008): *Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile*. IETF.
- **RFC 6066** (Eastlake, 2011): *Transport Layer Security (TLS) Extensions: Extension Definitions*. IETF.
- **RFC 6585** (Nottingham & Fielding, 2012): *Additional HTTP Status Codes*. IETF.
- **RFC 6891** (Damas, Graff & Vixie, 2013): *Extension Mechanisms for DNS (EDNS(0))*. IETF.
- **RFC 8446** (Rescorla, 2018): *The Transport Layer Security (TLS) Protocol Version 1.3*. IETF.
- **RFC 9110** (Fielding, Nottingham & Reschke, 2022): *HTTP Semantics*. IETF.
- **ISC BIND 9 Administrator Reference Manual** (`allow-query`, `match-clients`, `lame-servers`).
- **Nginx Documentation** (`ngx_http_access_module`, `ngx_http_limit_req_module`, `ngx_http_proxy_module`, `ngx_http_upstream_module`, `ngx_http_ssl_module`).
- **OpenSSL Documentation** (`openssl-s_client(1)`, `openssl-verification-options(1)`).
- **Linux `iproute2` Manual** (`tc-netem(8)`).
