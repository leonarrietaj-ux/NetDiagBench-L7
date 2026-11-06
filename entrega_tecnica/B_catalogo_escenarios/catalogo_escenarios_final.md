# Carpeta B: Catálogo de los 18 Escenarios Controlados de Falla L7 (Entregable E2)

El benchmark NetDiagBench-L7 evalúa el comportamiento de los modelos frente a 18 escenarios de degradación en servicios de capa de aplicación sobre IP distribuidos en cuatro familias normativas:

| N.° | Escenario | Servicio | Clase de Falla | Componente Afectado | Causa Raíz Esperada (Ground Truth) |
|---|---|---|---|---|---|
| 1 | **`DNS-DEL-01`** | DNS | `DELEGATION_ERROR` | `bind9-zone-delegation` | Delegación coja (lame delegation): los servidores NS delegados en la zona padre no tienen autoridad sobre la zona hija solicitada o están desincronizados. |
| 2 | **`DNS-NXD-01`** | DNS | `NXDOMAIN` | `bind9-authoritative` | Registro de zona faltante o nombre de dominio inexistente en la base de datos de BIND9 (RCODE 3 / NXDOMAIN) |
| 3 | **`DNS-REF-01`** | DNS | `DNS_REFUSED` | `bind9-authoritative` | Directiva allow-query o match-clients en named.conf restringe consultas para la dirección IP del cliente, devolviendo RCODE 5 (REFUSED). |
| 4 | **`DNS-SRV-01`** | DNS | `SERVFAIL` | `bind9-recursive-resolver` | El servidor autoritativo remoto no responde a las consultas recursivas (timeout / puerto UDP 53 filtrado), provocando que BIND9 emita RCODE 2 (SERVFAIL). |
| 5 | **`DNS-TRUNC-01`** | DNS | `DNS_TRUNCATED_EDNS` | `bind9-resolver-firewall` | Respuesta con bandera TC=1 por desbordamiento de búfer UDP (512 bytes) sin soporte de EDNS0 o con puerto 53 TCP bloqueado en firewall. |
| 6 | **`HTTP-403-01`** | API_GATEWAY | `HTTP_403_FORBIDDEN` | `nginx-api-gateway` | Directiva 'deny all' en bloque location /admin/ o regla de lista negra de IP en el API Gateway bloqueando la dirección de origen del operador (HTTP 403 Forbidden). |
| 7 | **`HTTP-429-01`** | API_GATEWAY | `HTTP_429_RATE_LIMITED` | `nginx-rate-limiter` | Tasa de peticiones por segundo excede el umbral estipulado en limit_req_zone (rate=10r/s) devolviendo HTTP 429 Too Many Requests. |
| 8 | **`HTTP-500-01`** | HTTP_WEB | `HTTP_500_INTERNAL` | `backend-application-code` | Excepción no controlada en el código del backend (KeyError o RuntimeError al procesar el payload de la petición), generando respuesta 500 Internal Server Error. |
| 9 | **`HTTP-502-01`** | API_GATEWAY | `HTTP_502_BAD_GATEWAY` | `upstream-backend-api` | El servicio upstream (backend FastAPI en puerto 8080) se encuentra caído o rechazando conexiones TCP (Connection Refused), provocando un fallo de proxy inverso en Nginx. |
| 10 | **`HTTP-503-01`** | HTTP_WEB | `HTTP_503_SERVICE_UNAVAILABLE` | `backend-application-pool` | Todos los procesos worker del servidor backend de aplicaciones se encuentran saturados con solicitudes pendientes o la aplicación se encuentra en modo mantenimiento (HTTP 503). |
| 11 | **`HTTP-504-01`** | API_GATEWAY | `HTTP_504_GATEWAY_TIMEOUT` | `upstream-backend-database` | El backend upstream tarda más de 60 segundos en procesar la petición (bloqueo en base de datos o cómputo pesado), excediendo el proxy_read_timeout configurado en Nginx. |
| 12 | **`HTTP-ORIGIN-01`** | API_GATEWAY | `ORIGIN_DOWN` | `upstream-cluster` | El grupo de servidores de origen está completamente fuera de servicio (socket inalcanzable / caída del host), dejando a Nginx sin upstream saludable para enrutar el tráfico. |
| 13 | **`HTTP-POOL-01`** | API_GATEWAY | `CONNECTION_POOL_EXHAUSTED` | `upstream-backend-api` | Agotamiento del pool de conexiones persistentes (keepalive pool exhausted) hacia el backend upstream, rechazando peticiones entrantes con HTTP 503 o cerrando sockets. |
| 14 | **`NET-LAT-01`** | HTTP_WEB | `NETWORK_LATENCY_TC` | `network-infrastructure` | Latencia de red y perdida de paquetes excesiva en la interfaz de red (tc netem delay 2000ms jitter 500ms), provocando degradacion critica del RTT y timeouts de aplicacion. |
| 15 | **`TLS-CHN-01`** | TLS | `TLS_CHAIN_INVALID` | `nginx-tls-termination` | Cadena de certificados TLS incompleta en el servidor web (falta el certificado intermedio de la CA emisora en ssl_certificate), provocando fallo de verificacion en el cliente. |
| 16 | **`TLS-CIPH-01`** | TLS | `TLS_CIPHER_MISMATCH` | `nginx-tls-crypto-engine` | Incompatibilidad de suites de cifrado (Cipher Suite Mismatch): el servidor restringe exclusivamente a TLS 1.3/AEAD y rechaza las suites legadas ofrecidas por el cliente (código 40 handshake_failure). |
| 17 | **`TLS-EXP-01`** | TLS | `TLS_EXPIRED_CERT` | `nginx-tls-termination` | El certificado digital del servidor HTTPS expiró, provocando que los clientes aborten el handshake TLS con error de verificación de validez temporal (certificate has expired). |
| 18 | **`TLS-SNI-01`** | TLS | `TLS_SNI_MISMATCH` | `nginx-tls-termination` | Discrepancia de SNI: el certificado presentado por Nginx corresponde al servidor por defecto y no incluye el FQDN solicitado en los Subject Alternative Names (SAN), causando error num=62 Hostname mismatch. |

## Trazabilidad y Archivos Fuente:
Los archivos YAML normativos correspondientes a cada escenario se encuentran preservados en el subdirectorio `scenarios_yaml/` con sus especificaciones de topología, script de inyección de falla y evidencias mínimas de verificación empírica.
