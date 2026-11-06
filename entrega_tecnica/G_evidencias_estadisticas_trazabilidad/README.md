# Carpeta G: Evidencias Estadísticas y Trazabilidad Criptográfica

Esta carpeta reúne los artefactos formales de verificación estadística y auditoría MLOps:
1. `informe_estadistico_final.md`: Análisis inferencial completo sobre las 162 muestras (Spearman, Pearson, Kruskal-Wallis, d de Cohen, F1 Macro con intervalos Bootstrap al 95% y valores $p$ según norma formal).
2. `traza.jsonl`: Archivo de trazabilidad continua de las 162 corridas con los 23 campos obligatorios validados.
3. Validación con `trace_validator`: Para re-verificar el 100% de registros en disco:
```powershell
python -m src.core.trace_validator entrega_tecnica/G_evidencias_estadisticas_trazabilidad/traza.jsonl
```
