#!/usr/bin/env python3
"""
Generates assets/activity-top.svg and assets/activity-streak.svg for Almucero/Almucero
using live GitHub REST API + public contribution calendar data (no PAT required).
"""
import datetime as dt
import json
import os
import re
import subprocess
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

USERNAME = "Almucero"
REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"

LANG_COLORS = {
    "HTML": "#E34C26",
    "Jupyter Notebook": "#DA5B0B",
    "C#": "#7355DD",
    "TypeScript": "#3178C6",
    "Java": "#B07219",
    "Kotlin": "#A97BFF",
    "Python": "#3572A5",
    "CSS": "#663399",
    "TSQL": "#E38C00",
    "JavaScript": "#F1E05A",
    "SCSS": "#C6538C",
    "PowerShell": "#38BDF8",
    "Shell": "#89E051",
    "C++": "#F34B7D",
}

MONTHS_ES = [
    "", "ene", "feb", "mar", "abr", "may", "jun",
    "jul", "ago", "sep", "oct", "nov", "dic"
]


def fmt_int_es(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def fmt_date_es(iso_date: str, include_year: bool = True) -> str:
    d = dt.date.fromisoformat(iso_date)
    if include_year:
        return f"{d.day} {MONTHS_ES[d.month]} {d.year}"
    return f"{d.day} {MONTHS_ES[d.month]}"


def fmt_range_es(start_iso: str, end_iso: str, force_year: bool = False) -> str:
    if not start_iso or not end_iso:
        return "—"
    s = dt.date.fromisoformat(start_iso)
    e = dt.date.fromisoformat(end_iso)
    today_year = dt.date.today().year
    show_year = force_year or (s.year != today_year) or (e.year != today_year)
    if s == e:
        return fmt_date_es(start_iso, include_year=show_year)
    if show_year:
        return f"{fmt_date_es(start_iso, True)} – {fmt_date_es(end_iso, True)}"
    return f"{fmt_date_es(start_iso, False)} – {fmt_date_es(end_iso, False)}"


def get_token() -> str:
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if tok:
        return tok.strip()
    try:
        res = subprocess.run(
            ["gh", "auth", "token"], capture_output=True, text=True, timeout=5
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception:
        pass
    return ""


def gh_get_json(path: str, token: str, accept: str = "application/vnd.github+json"):
    url = f"https://api.github.com/{path.lstrip('/')}"
    headers = {
        "User-Agent": "Almucero-Activity-SVG-Updater/1.0",
        "Accept": accept,
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_rest_stats_and_langs(token: str):
    user = gh_get_json(f"users/{USERNAME}", token)
    created_at = (user.get("created_at") or "2021-05-29T00:00:00Z")[:10]

    repos = []
    page = 1
    while True:
        batch = gh_get_json(
            f"users/{USERNAME}/repos?per_page=100&type=owner&page={page}", token
        )
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    non_fork_repos = [r for r in repos if not r.get("fork")]
    public_repos_count = len(non_fork_repos)
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in non_fork_repos)

    # All-time commits via GitHub REST Search API (works identically with GITHUB_TOKEN)
    commits_data = gh_get_json(
        f"search/commits?q=author:{USERNAME}&per_page=1",
        token,
        accept="application/vnd.github.cloak-preview+json",
    )
    total_commits = int(commits_data.get("total_count", 0))

    prs_data = gh_get_json(
        f"search/issues?q=author:{USERNAME}+type:pr&per_page=1", token
    )
    total_prs = int(prs_data.get("total_count", 0))

    issues_data = gh_get_json(
        f"search/issues?q=author:{USERNAME}+type:issue&per_page=1", token
    )
    total_issues = int(issues_data.get("total_count", 0))

    lang_bytes = {}
    for r in non_fork_repos:
        rname = r["name"]
        langs = gh_get_json(f"repos/{USERNAME}/{rname}/languages", token)
        for lname, bcount in langs.items():
            lang_bytes[lname] = lang_bytes.get(lname, 0) + int(bcount)

    tot_bytes = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda x: -x[1])[:10]
    top_langs = []
    for lname, bcount in sorted_langs:
        pct = (bcount / tot_bytes) * 100.0
        color = LANG_COLORS.get(lname, "#60A5FA")
        top_langs.append((lname, pct, color))

    return {
        "created_at": created_at,
        "stars": total_stars,
        "commits": total_commits,
        "prs": total_prs,
        "issues": total_issues,
        "public_repos": public_repos_count,
        "top_langs": top_langs,
    }


def fetch_contributions_and_streaks(created_at: str):
    start_year = int(created_at[:4])
    today = dt.date.today()
    daily_counts = {}

    for yr in range(start_year, today.year + 1):
        url = f"https://github.com/users/{USERNAME}/contributions?from={yr}-01-01&to={yr}-12-31"
        req = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0 (Almucero-Profile-Updater)"}
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            html = resp.read().decode("utf-8")

        id_to_date = {}
        for td_m in re.finditer(r"<td\b[^>]*>", html):
            tag = td_m.group(0)
            dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
            im = re.search(r'id="([^"]+)"', tag)
            if dm and im:
                id_to_date[im.group(1)] = dm.group(1)

        for tip_m in re.finditer(
            r'<tool-tip\b[^>]*for="([^"]+)"[^>]*>(.*?)</tool-tip>', html, re.S
        ):
            cid = tip_m.group(1)
            txt = tip_m.group(2).strip()
            if cid not in id_to_date:
                continue
            d_iso = id_to_date[cid]
            if txt.lower().startswith("no "):
                cnt = 0
            else:
                nm = re.search(r"([\d,]+)\s+contribution", txt)
                cnt = int(nm.group(1).replace(",", "")) if nm else 0
            daily_counts[d_iso] = cnt

    if not daily_counts:
        # Fallback to streak-stats JSON endpoint
        req = urllib.request.Request(
            f"https://streak-stats.demolab.com/?user={USERNAME}&type=json",
            headers={"User-Agent": "Almucero-Profile-Updater/1.0"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            j = json.loads(resp.read().decode("utf-8"))
        return {
            "total_contributions": int(j["totalContributions"]),
            "first_contribution": j.get("firstContribution", created_at),
            "longest_len": int(j["longestStreak"]["length"]),
            "longest_start": j["longestStreak"]["start"],
            "longest_end": j["longestStreak"]["end"],
            "current_len": int(j["currentStreak"]["length"]),
            "current_start": j["currentStreak"]["start"],
            "current_end": j["currentStreak"]["end"],
        }

    all_dates = sorted(d for d in daily_counts.keys() if d <= today.isoformat())
    total_contributions = sum(daily_counts[d] for d in all_dates)

    # Longest streak
    longest_len = 0
    longest_start = ""
    longest_end = ""
    cur_len = 0
    cur_start = ""
    prev_date = None

    for d_iso in all_dates:
        cnt = daily_counts[d_iso]
        d_obj = dt.date.fromisoformat(d_iso)
        if cnt > 0:
            if cur_len == 0 or (prev_date and (d_obj - prev_date).days != 1):
                cur_len = 1
                cur_start = d_iso
            else:
                cur_len += 1
            if cur_len > longest_len:
                longest_len = cur_len
                longest_start = cur_start
                longest_end = d_iso
        else:
            cur_len = 0
            cur_start = ""
        prev_date = d_obj

    # Current streak (active if today > 0, or yesterday > 0 when today has 0 so far)
    today_iso = today.isoformat()
    yesterday_iso = (today - dt.timedelta(days=1)).isoformat()
    if daily_counts.get(today_iso, 0) > 0:
        anchor = today
    elif daily_counts.get(yesterday_iso, 0) > 0:
        anchor = today - dt.timedelta(days=1)
    else:
        anchor = None

    if anchor is None:
        c_len = 0
        c_start = today_iso
        c_end = today_iso
    else:
        c_end = anchor.isoformat()
        c_len = 0
        cursor = anchor
        while daily_counts.get(cursor.isoformat(), 0) > 0:
            c_len += 1
            c_start = cursor.isoformat()
            cursor -= dt.timedelta(days=1)

    return {
        "total_contributions": total_contributions,
        "first_contribution": created_at,
        "longest_len": longest_len,
        "longest_start": longest_start,
        "longest_end": longest_end,
        "current_len": c_len,
        "current_start": c_start,
        "current_end": c_end,
    }


BORDER_GRAD = """    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#3B82F6" stop-opacity="0.85">
        <animate attributeName="stop-color" values="#3B82F6;#6366F1;#38BDF8;#3B82F6" dur="8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="50%" stop-color="#6366F1" stop-opacity="0.55">
        <animate attributeName="stop-color" values="#6366F1;#0EA5E9;#3B82F6;#6366F1" dur="8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="#2563EB" stop-opacity="0.85">
        <animate attributeName="stop-color" values="#2563EB;#38BDF8;#6366F1;#2563EB" dur="8s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>"""


def build_activity_top_svg(stats: dict) -> str:
    # Stacked language progress bar (width 366 at x=456, y=54)
    bar_x = 456.0
    bar_w = 366.0
    bar_rects = []
    cx = bar_x
    top_langs = stats["top_langs"]
    total_top_pct = sum(p for _, p, _ in top_langs) or 100.0
    for idx, (lname, pct, color) in enumerate(top_langs):
        seg_w = (pct / total_top_pct) * bar_w
        if idx == len(top_langs) - 1:
            seg_w = max(1.0, (bar_x + bar_w) - cx)
        bar_rects.append(
            f'      <rect x="{cx:.2f}" y="52" width="{seg_w:.2f}" height="8" fill="{color}"/>'
        )
        cx += seg_w

    # 2 columns x 5 rows of languages
    lang_items = []
    for idx, (lname, pct, color) in enumerate(top_langs):
        col = idx // 5
        row = idx % 5
        lx = 456 if col == 0 else 652
        ly = 82 + row * 23
        esc_name = lname.replace("&", "&amp;")
        lang_items.append(
            f'    <circle cx="{lx+5}" cy="{ly-4}" r="4.2" fill="{color}"/>'
            f'<text x="{lx+16}" y="{ly}" class="lang">{esc_name} <tspan class="lpct">{pct:.2f}%</tspan></text>'
        )

    bar_svg = "\n".join(bar_rects)
    langs_svg = "\n".join(lang_items)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 848 215" width="848" height="215" role="img" aria-label="Estadísticas de GitHub y lenguajes más usados">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B1120"/>
      <stop offset="60%" stop-color="#0F172A"/>
      <stop offset="100%" stop-color="#172554"/>
    </linearGradient>
    <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="55%" stop-color="#3B82F6"/>
      <stop offset="100%" stop-color="#6366F1"/>
    </linearGradient>
{BORDER_GRAD}
    <clipPath id="cpL"><rect x="1.5" y="1.5" width="414.5" height="199" rx="14"/></clipPath>
    <clipPath id="cpR"><rect x="432" y="1.5" width="414.5" height="199" rx="14"/></clipPath>
    <clipPath id="barClip"><rect x="456" y="52" width="366" height="8" rx="4"/></clipPath>
    <style>
      .hd {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 15.5px; font-weight: 700; fill: #93C5FD; }}
      .sub {{ font-family: ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, monospace; font-size: 9.8px; font-weight: 700; fill: #93C5FD; letter-spacing: 0.5px; }}
      .lbl {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 12.6px; font-weight: 600; fill: #CBD5E1; }}
      .val {{ font-family: ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, monospace; font-size: 13px; font-weight: 700; fill: #F8FAFC; }}
      .lang {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 11.4px; font-weight: 600; fill: #E2E8F0; }}
      .lpct {{ font-family: ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, monospace; font-size: 10.6px; font-weight: 500; fill: #94A3B8; }}
    </style>
  </defs>

  <!-- Left Card: Estadísticas de GitHub (general / histórico) -->
  <g clip-path="url(#cpL)">
    <rect x="1.5" y="1.5" width="414.5" height="199" fill="url(#bg)"/>
    <text x="26" y="34" class="hd">Estadísticas de GitHub</text>

    <!-- Row 1: Estrellas totales -->
    <g transform="translate(26,53)" fill="none" stroke="#3B82F6" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <polygon points="7.5,1 9.5,5.2 14,5.8 10.7,9 11.5,13.5 7.5,11.3 3.5,13.5 4.3,9 1,5.8 5.5,5.2"/>
    </g>
    <text x="50" y="65" class="lbl">Estrellas totales:</text>
    <text x="252" y="65" text-anchor="end" class="val">{fmt_int_es(stats['stars'])}</text>

    <!-- Row 2: Commits totales (general, todos los años) -->
    <g transform="translate(26,80)" fill="none" stroke="#3B82F6" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="7.5" cy="7.5" r="6"/><polyline points="7.5,4 7.5,7.5 10,9.2"/>
    </g>
    <text x="50" y="92" class="lbl">Commits totales:</text>
    <text x="252" y="92" text-anchor="end" class="val">{fmt_int_es(stats['commits'])}</text>

    <!-- Row 3: PRs totales -->
    <g transform="translate(26,107)" fill="none" stroke="#3B82F6" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="4" cy="3.5" r="2"/><circle cx="4" cy="11.5" r="2"/><circle cx="11" cy="11.5" r="2"/>
      <line x1="4" y1="5.5" x2="4" y2="9.5"/><path d="M11 9.5V6a2.5 2.5 0 0 0-2.5-2.5H7"/>
    </g>
    <text x="50" y="119" class="lbl">PRs totales:</text>
    <text x="252" y="119" text-anchor="end" class="val">{fmt_int_es(stats['prs'])}</text>

    <!-- Row 4: Issues totales -->
    <g transform="translate(26,134)" fill="none" stroke="#3B82F6" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="7.5" cy="7.5" r="6"/><line x1="7.5" y1="4.5" x2="7.5" y2="8"/><circle cx="7.5" cy="10.7" r="0.5" fill="#3B82F6"/>
    </g>
    <text x="50" y="146" class="lbl">Issues totales:</text>
    <text x="252" y="146" text-anchor="end" class="val">{fmt_int_es(stats['issues'])}</text>

    <!-- Row 5: Repositorios públicos (general) -->
    <g transform="translate(26,161)" fill="none" stroke="#3B82F6" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <path d="M2.5 2.5h10v10h-10z" rx="2"/><line x1="5.5" y1="2.5" x2="5.5" y2="12.5"/>
    </g>
    <text x="50" y="173" class="lbl">Repositorios públicos:</text>
    <text x="252" y="173" text-anchor="end" class="val">{fmt_int_es(stats['public_repos'])}</text>

    <!-- Right-side visual ring with GitHub Octocat mark -->
    <circle cx="334" cy="112" r="50" fill="none" stroke="#1E293B" stroke-width="7"/>
    <circle cx="334" cy="112" r="50" fill="none" stroke="url(#ringGrad)" stroke-width="7" stroke-dasharray="256 314.16" stroke-linecap="round" transform="rotate(-90 334 112)"/>
    <g transform="translate(309.2,87.2) scale(3.1)" fill="#E2E8F0">
      <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"/>
    </g>
  </g>
  <rect x="1.5" y="1.5" width="414.5" height="199" rx="14" fill="none" stroke="url(#borderGrad)" stroke-width="1.8"/>

  <!-- Right Card: Lenguajes más usados -->
  <g clip-path="url(#cpR)">
    <rect x="432" y="1.5" width="414.5" height="199" fill="url(#bg)"/>
    <text x="456" y="34" class="hd">Lenguajes más usados</text>
    <g clip-path="url(#barClip)">
{bar_svg}
    </g>
{langs_svg}
  </g>
  <rect x="432" y="1.5" width="414.5" height="199" rx="14" fill="none" stroke="url(#borderGrad)" stroke-width="1.8"/>
</svg>
"""


def build_activity_streak_svg(streak: dict) -> str:
    first_str = f"{fmt_date_es(streak['first_contribution'], True)} – Presente"
    cur_range = (
        fmt_range_es(streak["current_start"], streak["current_end"], force_year=False)
        if streak["current_len"] > 0
        else "Sin racha activa"
    )
    long_range = fmt_range_es(
        streak["longest_start"], streak["longest_end"], force_year=True
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 848 168" width="848" height="168" role="img" aria-label="Racha y contribuciones totales en GitHub">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B1120"/>
      <stop offset="60%" stop-color="#0F172A"/>
      <stop offset="100%" stop-color="#172554"/>
    </linearGradient>
{BORDER_GRAD}
    <clipPath id="cp"><rect x="1.5" y="1.5" width="845" height="165" rx="14"/></clipPath>
    <style>
      .num {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 27px; font-weight: 800; fill: #F8FAFC; }}
      .lbl {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 13px; font-weight: 600; fill: #CBD5E1; }}
      .lbl-hi {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 13px; font-weight: 700; fill: #93C5FD; }}
      .dt {{ font-family: ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, monospace; font-size: 10.8px; fill: #94A3B8; }}
    </style>
  </defs>

  <g clip-path="url(#cp)">
    <rect x="1.5" y="1.5" width="845" height="165" fill="url(#bg)"/>

    <!-- Column dividers -->
    <line x1="283" y1="28" x2="283" y2="140" stroke="#1E293B" stroke-width="1.4"/>
    <line x1="565" y1="28" x2="565" y2="140" stroke="#1E293B" stroke-width="1.4"/>

    <!-- Column 1: Contribuciones totales -->
    <text x="142" y="72" text-anchor="middle" class="num">{fmt_int_es(streak['total_contributions'])}</text>
    <text x="142" y="104" text-anchor="middle" class="lbl">Contribuciones totales</text>
    <text x="142" y="128" text-anchor="middle" class="dt">{first_str}</text>

    <!-- Column 2: Racha actual -->
    <circle cx="424" cy="64" r="34" fill="none" stroke="#3B82F6" stroke-width="4.8"/>
    <circle cx="424" cy="29" r="9" fill="#0F172A"/>
    <path d="M424 19c1.5 3.2 4.8 5.1 4.8 8.7a4.8 4.8 0 0 1-9.6 0c0-2.2 1.2-4.1 2.4-5.4.1 1.4.9 2.3 1.9 2.6-.4-1.9.1-4.1.5-5.9z" fill="#F59E0B"/>
    <text x="424" y="73" text-anchor="middle" class="num">{fmt_int_es(streak['current_len'])}</text>
    <text x="424" y="121" text-anchor="middle" class="lbl-hi">Racha actual</text>
    <text x="424" y="143" text-anchor="middle" class="dt">{cur_range}</text>

    <!-- Column 3: Racha más larga -->
    <text x="706" y="72" text-anchor="middle" class="num">{fmt_int_es(streak['longest_len'])}</text>
    <text x="706" y="104" text-anchor="middle" class="lbl">Racha más larga</text>
    <text x="706" y="128" text-anchor="middle" class="dt">{long_range}</text>
  </g>
  <rect x="1.5" y="1.5" width="845" height="165" rx="14" fill="none" stroke="url(#borderGrad)" stroke-width="1.8"/>
</svg>
"""


def main():
    token = get_token()
    stats = fetch_rest_stats_and_langs(token)
    streak = fetch_contributions_and_streaks(stats["created_at"])

    top_svg = build_activity_top_svg(stats)
    streak_svg = build_activity_streak_svg(streak)

    ET.fromstring(top_svg)
    ET.fromstring(streak_svg)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / "activity-top.svg").write_text(top_svg, encoding="utf-8", newline="\n")
    (ASSETS_DIR / "activity-streak.svg").write_text(streak_svg, encoding="utf-8", newline="\n")

    print(
        f"Updated activity SVGs: stars={stats['stars']}, commits={stats['commits']}, "
        f"prs={stats['prs']}, issues={stats['issues']}, repos={stats['public_repos']}, "
        f"total_contribs={streak['total_contributions']}, current_streak={streak['current_len']}, "
        f"longest_streak={streak['longest_len']}"
    )


if __name__ == "__main__":
    main()
