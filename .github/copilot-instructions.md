# GitHub Copilot & IDE Agent Instructions — `Almucero/Almucero`

Antes de realizar cualquier edición en este repositorio, **lee y cumple íntegramente [`AGENTS.md`](../AGENTS.md)**.

Resumen obligatorio:
- **Diseño y maquetación fijos:** la estructura del `README.md`, las secciones (`01` a `06` + cabecera), la cantidad y distribución de tarjetas, sus anchos al 100 %, márgenes, paleta oscura azulada y el borde animado rotativo `url(#borderGrad)` en todas las tarjetas (incluidas las subtarjetas internas de Stack y Certificaciones) **deben permanecer intactos**.
- **Actualizaciones futuras (LinkedIn / CV / estudios / experiencia):** modifica **únicamente el texto, cifras, fechas y enlaces** dentro de las tarjetas existentes.
- **Stack técnico (`assets/card-stack.svg`):** edita `ROWS` en `scripts/build_stack.py` y ejecuta `python scripts/build_stack.py` para garantizar que todas las filas empiecen exactamente en `x=162` y terminen exactamente en `x=828`.
- **Actividad (`assets/activity-*.svg`):** gestionada automáticamente por `scripts/update_activity.py` y `.github/workflows/update-activity.yml` con métricas históricas generales y título `Estadísticas de GitHub`.
- **Enlaces de imágenes en `README.md`:** mantén cada `<a href="..."><img .../></a>` en una única línea sin espacios internos.
