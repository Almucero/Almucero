#!/usr/bin/env python3
"""
Regenerates assets/card-stack.svg for Almucero/Almucero.
Guarantees:
- Every row's left category card spans x=20..148 with animated borderGrad.
- Every row's technology cards start at exact x=162 and end at exact x=828,
  matching the divider lines (x=20..828) and wearing animated borderGrad.
When updating technologies in the future, edit ONLY the ROWS items list below
and re-run: python scripts/build_stack.py
"""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = REPO_ROOT / "assets" / "card-stack.svg"

START_X = 162
END_X = 828
TOTAL_SPAN = END_X - START_X  # 666px exact on every row
GAP = 5

ROWS = [
    {
        "cat": "LENGUAJES",
        "color": "#4D88CC",
        "items": [
            "Java", "Python", "TypeScript", "JavaScript", "Kotlin",
            "SQL", "T-SQL", "C#", "C++", "HTML5", "CSS3", "SCSS", "XML",
        ],
    },
    {
        "cat": "FRONTEND Y MÓVIL",
        "color": "#7974CF",
        "items": [
            "Angular", "React", "Vite", "Oracle JET", "Three.js", "Plotly",
            "Android (Kotlin)", "Jetpack Compose", "Streamlit", "Figma",
        ],
    },
    {
        "cat": "BACKEND Y APIs",
        "color": "#37A37C",
        "items": [
            "Spring Boot", "FastAPI", "Node.js", "Express",
            "Oracle SOA / OSB", "REST / SOAP", "OpenAPI", "JPA / JDBC", "Strapi", "Bruno",
        ],
    },
    {
        "cat": "IA, ML Y BIG DATA",
        "color": "#DA9B40",
        "items": [
            "Scikit-learn", "TensorFlow", "Keras", "Pandas", "PySpark",
            "Hadoop", "Kafka", "RAG / ChromaDB", "FuzzyCLIPS", "Power BI",
        ],
    },
    {
        "cat": "BASES DE DATOS",
        "color": "#569ECF",
        "items": [
            "PostgreSQL", "Supabase", "NeonDB", "MySQL", "SQL Server",
            "MongoDB", "Cassandra", "ChromaDB", "SQLite / Room", "Prisma",
        ],
    },
    {
        "cat": "CLOUD Y DEVOPS",
        "color": "#8896A6",
        "items": [
            "Docker", "Compose", "AWS", "Azure", "Google Cloud",
            "Vercel", "Netlify", "Git / GitHub", "Linux", "Jira / Scrum", "UML",
        ],
    },
]


def est_text_width(text: str) -> float:
    w = 0.0
    for ch in text:
        if ch in "ilI1.,:;|!'":
            w += 3.0
        elif ch in "fjrt()-/ ":
            w += 3.9
        elif ch in "MWG@OQD#":
            w += 7.8
        elif ch.isupper():
            w += 6.6
        else:
            w += 5.7
    return w


def compute_exact_widths(items: list[str]) -> list[int]:
    n = len(items)
    avail = TOTAL_SPAN - GAP * (n - 1)
    raw = [est_text_width(it) for it in items]
    pad_each = (avail - sum(raw)) / n
    if pad_each < 10.0:
        raise ValueError(
            f"Row has too many items ({n}); horizontal padding would drop to {pad_each:.1f}px."
        )
    ideals = [r + pad_each for r in raw]
    floors = [int(math.floor(v)) for v in ideals]
    rem = avail - sum(floors)
    order = sorted(range(n), key=lambda i: -(ideals[i] - floors[i]))
    for idx in order[:rem]:
        floors[idx] += 1
    assert sum(floors) + GAP * (n - 1) == TOTAL_SPAN
    return floors


def main():
    svg_elements = []
    row_ys = [24, 62, 100, 138, 176, 214]
    div_ys = [54, 92, 130, 168, 206]

    for idx, row in enumerate(ROWS):
        ry = row_ys[idx]
        cat = row["cat"]
        col = row["color"]
        items = row["items"]
        widths = compute_exact_widths(items)

        # Left category card (x=20..148, animated innerBorder)
        svg_elements.append(
            f'    <rect x="20" y="{ry}" width="128" height="24" rx="6" fill="{col}" fill-opacity="0.14" stroke="url(#innerBorder)" stroke-width="1.35"/>'
            f'<text x="84" y="{ry+15.5}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, \'JetBrains Mono\', Menlo, monospace" font-size="9.6" font-weight="700" fill="{col}" letter-spacing="0.4">{cat}</text>'
        )

        cx = START_X
        for it, pw in zip(items, widths):
            tx = cx + pw / 2.0
            esc_it = it.replace("&", "&amp;")
            svg_elements.append(
                f'    <rect x="{cx}" y="{ry}" width="{pw}" height="24" rx="6" fill="#11161D" fill-opacity="0.78" stroke="url(#innerBorder)" stroke-width="1.3"/>'
                f'<text x="{tx:.1f}" y="{ry+15.5}" text-anchor="middle" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" font-size="10.4" font-weight="600" fill="#CFD8E3">{esc_it}</text>'
            )
            cx += pw + GAP

        end_x = cx - GAP
        assert end_x == END_X, f"Expected {END_X}, got {end_x}"
        print(f"Row {idx+1} ({cat:17s}): {len(items):2d} items, start={START_X}, end={end_x}")

        if idx < len(div_ys):
            svg_elements.append(
                f'    <line x1="20" y1="{div_ys[idx]}" x2="828" y2="{div_ys[idx]}" stroke="#1B2330" stroke-width="0.8"/>'
            )

    body_str = "\n".join(svg_elements)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 848 256" width="848" height="256" role="img" aria-label="Stack técnico completo de Álvaro Jiménez Muñoz">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#11161D"/>
      <stop offset="60%" stop-color="#151C24"/>
      <stop offset="100%" stop-color="#1A2533"/>
    </linearGradient>
    <clipPath id="cp"><rect x="1.5" y="1.5" width="845" height="253" rx="14"/></clipPath>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#4175B5" stop-opacity="0.95">
        <animate attributeName="stop-color" values="#4175B5;#6372C7;#4F8ED1;#4175B5" dur="8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="50%" stop-color="#568FD1" stop-opacity="0.82">
        <animate attributeName="stop-color" values="#568FD1;#3E6DA8;#6372C7;#568FD1" dur="8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="#3B689E" stop-opacity="0.95">
        <animate attributeName="stop-color" values="#3B689E;#4F8ED1;#6372C7;#3B689E" dur="8s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>
    <linearGradient id="innerBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#39669E" stop-opacity="0.9">
        <animate attributeName="stop-color" values="#39669E;#5866B8;#4680BF;#39669E" dur="8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="50%" stop-color="#4A7FBE" stop-opacity="0.76">
        <animate attributeName="stop-color" values="#4A7FBE;#365D8F;#5866B8;#4A7FBE" dur="8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="#345B8C" stop-opacity="0.9">
        <animate attributeName="stop-color" values="#345B8C;#4680BF;#5866B8;#345B8C" dur="8s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>
  </defs>
  <g clip-path="url(#cp)">
    <rect x="1.5" y="1.5" width="845" height="253" fill="url(#bg)"/>
{body_str}
  </g>
  <rect x="1.5" y="1.5" width="845" height="253" rx="14" fill="none" stroke="url(#borderGrad)" stroke-width="1.8"/>
</svg>
"""

    ET.fromstring(svg)
    OUT_PATH.write_text(svg, encoding="utf-8", newline="\n")
    print("Wrote and validated:", OUT_PATH)


if __name__ == "__main__":
    main()
