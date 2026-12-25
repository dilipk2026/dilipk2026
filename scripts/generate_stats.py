"""Generate dual-theme (dark & light) self-hosted GitHub analytics & recent activity SVGs."""

import html
import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER") or "dilipk2026"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

LANG_COLORS_DARK = {
    "Java": "#ED8B00",
    "JavaScript": "#F7DF1E",
    "Kotlin": "#7F52FF",
    "Batchfile": "#10F5A0",
    "HTML": "#E34F26",
    "CSS": "#38BDF8",
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "Shell": "#89E051",
}

LANG_COLORS_LIGHT = {
    "Java": "#D97706",
    "JavaScript": "#CA8A04",
    "Kotlin": "#7C3AED",
    "Batchfile": "#059669",
    "HTML": "#EA580C",
    "CSS": "#0284C7",
    "Python": "#2563EB",
    "TypeScript": "#1D4ED8",
    "Shell": "#16A34A",
}

THEMES = {
    "dark": {
        "bg1": "#0B1120",
        "bg2": "#0F172A",
        "bg3": "#170E36",
        "b1": "#00F7FF",
        "b2": "#7B2FF7",
        "b3": "#10F5A0",
        "card_bg": "#050816",
        "card_op": "0.68",
        "title": "#00F7FF",
        "text": "#E2E8F0",
        "sub": "#94A3B8",
        "muted": "#64748B",
        "divider": "#1E293B",
        "track": "#1E293B",
        "k1": "#00F7FF",
        "k2": "#C084FC",
        "k3": "#10F5A0",
        "k4": "#FCD34D",
        "k5": "#7DD3FC",
        "k6": "#F9A8D4",
        "langs": LANG_COLORS_DARK,
        "badge_bg": "#064E3B",
        "badge_fg": "#6EE7B7",
    },
    "light": {
        "bg1": "#FFFFFF",
        "bg2": "#F8FAFC",
        "bg3": "#EEF2FF",
        "b1": "#0284C7",
        "b2": "#7C3AED",
        "b3": "#059669",
        "card_bg": "#FFFFFF",
        "card_op": "0.95",
        "title": "#0284C7",
        "text": "#0F172A",
        "sub": "#475569",
        "muted": "#64748B",
        "divider": "#E2E8F0",
        "track": "#E2E8F0",
        "k1": "#0284C7",
        "k2": "#7C3AED",
        "k3": "#059669",
        "k4": "#D97706",
        "k5": "#2563EB",
        "k6": "#DB2777",
        "langs": LANG_COLORS_LIGHT,
        "badge_bg": "#D1FAE5",
        "badge_fg": "#047857",
    },
}


def api_get(url: str):
    headers = {
        "User-Agent": "dilipk2026-profile-stats",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fmt_bytes(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f} MB"
    if n >= 1_000:
        return f"{n / 1_000:.0f} KB"
    return f"{n} B"


def fmt_date(iso: str) -> str:
    if not iso:
        return "—"
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.strftime("%b %d, %Y")
    except ValueError:
        return iso[:10]


def render_stats_svg(theme_name: str, data: dict) -> str:
    t = THEMES[theme_name]
    langs_map = t["langs"]
    total_bytes = data["total_bytes"]
    top_langs = data["top_langs"]
    bar_x, bar_w = 580, 560

    bar_segments = []
    cx = bar_x
    for lang, b in top_langs:
        w = max(4.0, (b / total_bytes) * bar_w)
        if cx + w > bar_x + bar_w:
            w = (bar_x + bar_w) - cx
        bar_segments.append(
            f'<rect x="{cx:.1f}" y="82" width="{w:.1f}" height="14" fill="{langs_map.get(lang, "#94A3B8")}"/>'
        )
        cx += w

    legend_items = []
    for idx, (lang, b) in enumerate(top_langs):
        col = idx % 2
        row = idx // 2
        lx = 580 + col * 288
        ly = 128 + row * 34
        pct = (b / total_bytes) * 100
        color = langs_map.get(lang, "#94A3B8")
        legend_items.append(
            f'<g transform="translate({lx}, {ly})">'
            f'<circle cx="6" cy="-4" r="5" fill="{color}"/>'
            f'<text x="20" y="0" font-family="Segoe UI, system-ui, sans-serif" font-size="13.5" font-weight="600" fill="{t["text"]}">{html.escape(lang)}</text>'
            f'<text x="262" y="0" text-anchor="end" font-family="Fira Code, monospace" font-size="12" fill="{t["sub"]}">{pct:.1f}% ({fmt_bytes(b)})</text>'
            f'</g>'
        )

    stroke_op = "0.32" if theme_name == "dark" else "0.28"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 250" width="1200" height="250" role="img" aria-label="Live GitHub Analytics for {html.escape(USERNAME)} ({theme_name})">
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["bg1"]}"/>
      <stop offset="55%" stop-color="{t["bg2"]}"/>
      <stop offset="100%" stop-color="{t["bg3"]}"/>
    </linearGradient>
    <linearGradient id="border-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["b1"]}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{t["b2"]}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{t["b3"]}" stop-opacity="0.65"/>
    </linearGradient>
    <clipPath id="barClip-{theme_name}">
      <rect x="{bar_x}" y="82" width="{bar_w}" height="14" rx="7"/>
    </clipPath>
  </defs>

  <rect x="4" y="4" width="1192" height="242" rx="20" fill="url(#bg-{theme_name})" stroke="url(#border-{theme_name})" stroke-width="1.6"/>

  <circle cx="38" cy="36" r="4.5" fill="{t["k3"]}">
    <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="54" y="41" font-family="Fira Code, monospace" font-size="13" font-weight="700" letter-spacing="1.4" fill="{t["title"]}">LIVE GITHUB ANALYTICS // @{html.escape(USERNAME.upper())}</text>
  <text x="1140" y="41" text-anchor="end" font-family="Fira Code, monospace" font-size="11" fill="{t["muted"]}">AUTO-UPDATED: {html.escape(data["updated"])}</text>
  <line x1="30" y1="56" x2="1170" y2="56" stroke="{t["divider"]}" stroke-width="1.2"/>

  <g transform="translate(36, 74)">
    <rect x="0" y="0" width="154" height="68" rx="12" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["k1"]}" stroke-opacity="{stroke_op}"/>
    <text x="16" y="24" font-family="Fira Code, monospace" font-size="10.5" fill="{t["sub"]}">PUBLIC REPOS</text>
    <text x="16" y="53" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="{t["k1"]}">{data["public_repos"]}</text>

    <rect x="168" y="0" width="154" height="68" rx="12" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["k2"]}" stroke-opacity="{stroke_op}"/>
    <text x="184" y="24" font-family="Fira Code, monospace" font-size="10.5" fill="{t["sub"]}">CODE VOLUME</text>
    <text x="184" y="53" font-family="Segoe UI, system-ui, sans-serif" font-size="24" font-weight="800" fill="{t["k2"]}">{fmt_bytes(total_bytes)}</text>

    <rect x="336" y="0" width="154" height="68" rx="12" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["k3"]}" stroke-opacity="{stroke_op}"/>
    <text x="352" y="24" font-family="Fira Code, monospace" font-size="10.5" fill="{t["sub"]}">ACTIVE SINCE</text>
    <text x="352" y="53" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="{t["k3"]}">{html.escape(data["active_since"])}</text>

    <rect x="0" y="82" width="154" height="68" rx="12" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["k4"]}" stroke-opacity="{stroke_op}"/>
    <text x="16" y="106" font-family="Fira Code, monospace" font-size="10.5" fill="{t["sub"]}">TOTAL STARS</text>
    <text x="16" y="135" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="{t["k4"]}">{data["total_stars"]}</text>

    <rect x="168" y="82" width="154" height="68" rx="12" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["k5"]}" stroke-opacity="{stroke_op}"/>
    <text x="184" y="106" font-family="Fira Code, monospace" font-size="10.5" fill="{t["sub"]}">TOTAL FORKS</text>
    <text x="184" y="135" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="{t["k5"]}">{data["total_forks"]}</text>

    <rect x="336" y="82" width="154" height="68" rx="12" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["k6"]}" stroke-opacity="{stroke_op}"/>
    <text x="352" y="106" font-family="Fira Code, monospace" font-size="10.5" fill="{t["sub"]}">FOLLOWERS</text>
    <text x="352" y="135" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="{t["k6"]}">{data["followers"]}</text>
  </g>

  <line x1="552" y1="74" x2="552" y2="224" stroke="{t["divider"]}" stroke-width="1.2"/>

  <text x="{bar_x}" y="74" font-family="Fira Code, monospace" font-size="11.5" letter-spacing="1.2" fill="{t["text"]}">TOP LANGUAGES (ALL PUBLIC REPOS)</text>
  <rect x="{bar_x}" y="82" width="{bar_w}" height="14" rx="7" fill="{t["track"]}"/>
  <g clip-path="url(#barClip-{theme_name})">
    {"".join(bar_segments)}
  </g>
  {"".join(legend_items)}

  <text x="{bar_x}" y="223" font-family="Fira Code, monospace" font-size="10.5" fill="{t["muted"]}">SOURCE: GITHUB REST API • SELF-HOSTED VIA GITHUB ACTIONS</text>
</svg>
'''


def render_activity_svg(theme_name: str, recent_repos: list[dict], updated: str) -> str:
    t = THEMES[theme_name]
    langs_map = t["langs"]
    rows = []
    for i, r in enumerate(recent_repos[:5]):
        ry = 76 + i * 38
        name = html.escape(r.get("name", ""))
        lang = r.get("language") or "Docs"
        lang_color = langs_map.get(lang, "#94A3B8")
        pushed = fmt_date(r.get("pushed_at", ""))
        has_pages = bool(r.get("has_pages"))
        desc = (r.get("description") or "No description yet.").strip()
        if len(desc) > 68:
            desc = desc[:65].rstrip() + "..."
        badge = ""
        if has_pages:
            badge = (
                f'<rect x="920" y="{ry - 14}" width="84" height="20" rx="10" fill="{t["badge_bg"]}"/>'
                f'<text x="962" y="{ry}" text-anchor="middle" font-family="Fira Code, monospace" font-size="9.5" font-weight="700" fill="{t["badge_fg"]}">LIVE PAGES</text>'
            )
        rows.append(
            f'<g>'
            f'<circle cx="44" cy="{ry - 4}" r="4.5" fill="{lang_color}"/>'
            f'<text x="60" y="{ry}" font-family="Fira Code, monospace" font-size="13" font-weight="700" fill="{t["text"]}">{name}</text>'
            f'<text x="292" y="{ry}" font-family="Segoe UI, system-ui, sans-serif" font-size="12.5" fill="{t["sub"]}">{html.escape(desc)}</text>'
            f'{badge}'
            f'<text x="1052" y="{ry}" text-anchor="end" font-family="Fira Code, monospace" font-size="11" fill="{lang_color}">{html.escape(lang)}</text>'
            f'<text x="1164" y="{ry}" text-anchor="end" font-family="Fira Code, monospace" font-size="11" fill="{t["muted"]}">{html.escape(pushed)}</text>'
            f'</g>'
        )
        if i < 4:
            rows.append(f'<line x1="36" y1="{ry + 14}" x2="1164" y2="{ry + 14}" stroke="{t["divider"]}" stroke-width="0.9"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 264" width="1200" height="264" role="img" aria-label="Recent Repository Activity for {html.escape(USERNAME)} ({theme_name})">
  <defs>
    <linearGradient id="abg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["bg1"]}"/>
      <stop offset="100%" stop-color="{t["bg3"]}"/>
    </linearGradient>
    <linearGradient id="aborder-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["b2"]}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t["b1"]}" stop-opacity="0.7"/>
    </linearGradient>
  </defs>

  <rect x="4" y="4" width="1192" height="256" rx="20" fill="url(#abg-{theme_name})" stroke="url(#aborder-{theme_name})" stroke-width="1.6"/>
  <circle cx="38" cy="34" r="4.5" fill="{t["b1"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <text x="54" y="39" font-family="Fira Code, monospace" font-size="13" font-weight="700" letter-spacing="1.4" fill="{t["title"]}">RECENT REPOSITORY PULSE</text>
  <text x="1164" y="39" text-anchor="end" font-family="Fira Code, monospace" font-size="11" fill="{t["muted"]}">UPDATED: {html.escape(updated)}</text>
  <line x1="30" y1="52" x2="1170" y2="52" stroke="{t["divider"]}" stroke-width="1.2"/>

  {"".join(rows)}
</svg>
'''


def main() -> None:
    user = api_get(f"https://api.github.com/users/{USERNAME}")
    repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")

    non_fork = [r for r in repos if not r.get("fork")]
    code_repos = [r for r in non_fork if r.get("name", "").lower() != USERNAME.lower()]

    lang_totals: dict[str, int] = {}
    for r in code_repos:
        langs = api_get(r["languages_url"])
        for lang, b in langs.items():
            lang_totals[lang] = lang_totals.get(lang, 0) + int(b)

    total_bytes = sum(lang_totals.values()) or 1
    top_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)[:6]
    created_raw = user.get("created_at", "")
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    data = {
        "public_repos": user.get("public_repos", len(non_fork)),
        "followers": user.get("followers", 0),
        "total_stars": sum(r.get("stargazers_count", 0) for r in non_fork),
        "total_forks": sum(r.get("forks_count", 0) for r in non_fork),
        "total_bytes": total_bytes,
        "top_langs": top_langs,
        "active_since": created_raw[:4] if len(created_raw) >= 4 else "2026",
        "updated": updated,
    }

    recent = sorted(code_repos, key=lambda r: r.get("pushed_at", ""), reverse=True)[:5]

    os.makedirs("dist", exist_ok=True)
    outputs = {
        "github-live-stats.svg": render_stats_svg("dark", data),
        "github-live-stats-light.svg": render_stats_svg("light", data),
        "github-activity.svg": render_activity_svg("dark", recent, updated),
        "github-activity-light.svg": render_activity_svg("light", recent, updated),
    }
    for fname, content in outputs.items():
        path = os.path.join("dist", fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Wrote {path} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
