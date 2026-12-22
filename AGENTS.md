# AGENTS.md — Instrucciones de mantenimiento del perfil `Almucero/Almucero`

Este repositorio (`Almucero/Almucero`) es el **README de presentación pública del perfil de GitHub** de Álvaro Jiménez Muñoz, sincronizado en datos con su CV web (`Almucero/CV`, desplegado en `https://almucero.github.io/CV/`) y su perfil de LinkedIn (`https://www.linkedin.com/in/almucero/`).

Estas reglas son **obligatorias** para cualquier usuario o agente de IA en cualquier IDE (Antigravity, Cursor, Windsurf, VS Code / GitHub Copilot, Claude Code, Codex, etc.).

---

## 1. Regla principal: Diseño y estructura INMUTABLES (solo actualizar contenido)

Cuando cambie la información profesional o académica en el futuro (nuevas experiencias laborales, actualización de LinkedIn/CV, finalización del Máster FP en IA y Big Data, nuevas certificaciones o proyectos):

- **QUÉ SÍ CAMBIAR:** únicamente el **texto, cifras, etiquetas tecnológicas, fechas y enlaces (`href` / `alt` / nodos `<text>`)** dentro de las tarjetas existentes.
- **QUÉ NO CAMBIAR NUNCA (salvo petición explícita del propietario):**
  1. **La estructura y orden de secciones** del `README.md`:
     - Cabecera Hero (`header-wave.svg` + fila de 5 tarjetas rápidas `badge-*.svg` + `terminal-card.svg` + `typing-card.svg`)
     - `01 · Sobre mí` (`sec-01-about.svg` + `card-about-v2.svg`)
     - `02 · Trayectoria y formación` (`sec-02-timeline.svg` + `card-timeline.svg` + fila de 2 entregables `btn-dual-*.svg` + fila de 3 repositorios de curso `btn-curso-*.svg`)
     - `03 · Proyectos destacados` (`sec-03-projects.svg` + cuadrícula 2×2 de exactamente **4 proyectos destacados** `proj-*.svg` con sus botones inferiores acoplados `btn-*.svg`)
     - `04 · Stack técnico` (`sec-04-stack.svg` + `card-stack.svg` con 6 filas exactas)
     - `05 · Certificaciones clave` (`sec-05-certs.svg` + `card-certs.svg` con 4 tarjetas independientes en cuadrícula 2×2, sin recuadro contenedor exterior ni texto CTA inferior)
     - `06 · Actividad en GitHub` (`sec-06-activity.svg` + `activity-grid.svg`)
  2. **La cantidad, proporción y ancho de las tarjetas:** todas las secciones ocupan exactamente el **100 % del ancho del contenedor** (`848px` de referencia), alineadas de extremo a extremo.
  3. **El sistema visual y bordes animados:**
     - Degradado de fondo oscuro integrado con la interfaz de GitHub (`#11161D` → `#151C24` → `#1A2431`).
     - **Todas** las tarjetas (principales, cabeceras de sección, tarjetas pequeñas/botones, etiquetas internas de `card-about-v2.svg`, píldoras de fecha en `card-timeline.svg`, etiquetas tecnológicas en `proj-*.svg`, las 4 subtarjetas dentro de `card-certs.svg` y todas las tarjetas internas de categoría y tecnología dentro de `card-stack.svg`) llevan el **borde animado rotativo `url(#borderGrad)` / `url(#innerBorder)`** en tonalidades sobrias gris pizarra y azul acero oscuro acordes a GitHub (`#262D36` / `#30363D` / `#3B4F66` / `#47617E`, `dur="9s"`), sin colores neón ni dorados.
     - Las 4 tarjetas de proyectos (`proj-*.svg`) **no** llevan barra sólida superior de color.
  4. **Las separaciones verticales y horizontales:**
     - Separación uniforme entre bloques independientes; las subtarjetas acopladas a una tarjeta padre (`card-timeline.svg`, `btn-dual-*.svg`, `proj-*.svg`) integran ~`7–8px` de margen inferior transparente dentro de su propio `viewBox` y se unen con `<br/>` dentro del mismo `<p align="center">`.
     - **Cero saltos de línea ni espacios dentro de `<a href="..."><img .../></a>`:** cada enlace con imagen debe ir en una sola línea continua (`<a href="..."><img .../></a>`) para evitar que GitHub renderice puntos o guiones azules subrayados entre tarjetas.

---

## 2. Guía rápida para actualizar cada sección sin romper la maquetación

| Sección | Archivos a editar | Reglas técnicas al actualizar texto |
| :--- | :--- | :--- |
| **Cabecera y JSON** | `assets/header-wave.svg`, `assets/terminal-card.svg`, `assets/typing-card.svg` | Mantener el título centrado verticalmente en `header-wave.svg`, las claves JSON en español en `terminal-card.svg` y las 4 frases rotativas (`dur="16s"`) dentro del ancho `848px` en `typing-card.svg`. |
| **01 · Sobre mí** | `assets/card-about-v2.svg`, `README.md` (`alt`) | Mantener las 2 líneas superiores ocupando el ancho útil del recuadro (`x=28..~820`), el separador horizontal y las 3 filas (`EXPERIENCIA`, `IDIOMAS`, `CV WEB`) con margen superior e inferior simétrico. |
| **02 · Trayectoria** | `assets/card-timeline.svg`, `assets/btn-dual-*.svg`, `assets/btn-curso-*.svg` | Orden cronológico inverso coherente en la línea temporal. Si se añade una 5.ª etapa en el futuro, aumentar proporcionalmente `height`/`viewBox` de `card-timeline.svg` (+50px por etapa) conservando los `8.5px` transparentes inferiores (`viewBox_h = rect_h + 10`) y mantener las 2 filas inferiores al `49.45%` (`×2`) y `32.6%` (`×3`) con `&nbsp;&nbsp;`. |
| **03 · Proyectos (4)** | `assets/proj-*.svg`, `assets/btn-*.svg`, `README.md` | Mantener siempre la cuadrícula 2×2 de **4 proyectos destacados** (`viewBox="0 0 412 147"`, cuerpo `height="138"` para conservar el hueco acoplado de `7px` con sus botones). |
| **04 · Stack técnico** | `scripts/build_stack.py` → genera `assets/card-stack.svg` | **No editar `card-stack.svg` a mano.** Editar la lista `ROWS` en `scripts/build_stack.py` y ejecutar `python scripts/build_stack.py`: el script ajusta automáticamente los anchos para que las 6 filas empiecen exactamente en `x=162` y terminen exactamente en `x=828` con `borderGrad`. Actualizar también el `alt` en `README.md`. |
| **05 · Certificados** | `assets/card-certs.svg`, `README.md` (`alt`) | Mantener las 4 tarjetas independientes en cuadrícula `2×2` (sin recuadro exterior ni línea CTA inferior), cada una con `stroke="url(#borderGrad)"`. Actualizar la cifra total en la píldora derecha de `assets/sec-05-certs.svg` (`XX VERIFICADAS`). |
| **06 · Actividad** | `scripts/update_activity.py` (automático vía `.github/workflows/update-activity.yml`) | Se actualiza solo cada día en GitHub Actions (o ejecutando `python scripts/update_activity.py`). Mantener título limpio `Estadísticas de GitHub` y métricas generales/históricas (sin `"El año pasado"`). |

---

## 3. Consistencia de idioma y privacidad

1. **Idioma consistente:** redactar todo el texto descriptivo en **español** natural y limpio. Conservar en inglés únicamente los términos técnicos y nombres propios (`Big Data`, `Full-Stack`, `RAG`, `LLMs`, `streaming`, `Spring Boot`, `Cloud`, etc.), sin mezclar conectores como `&` ni etiquetas sueltas en inglés (`Open to work`, `Software Developer`, etc.).
2. **Privacidad (repositorio público):** nunca publicar dirección postal, fecha de nacimiento, teléfono personal en este README, ni credenciales, cookies, archivos `.env` o tokens.
3. **Validación:** tras modificar cualquier SVG, comprobar que sea XML válido (`xml.etree.ElementTree.fromstring`) y que no existan etiquetas `<a>` multilínea alrededor de `<img>` en `README.md`.
