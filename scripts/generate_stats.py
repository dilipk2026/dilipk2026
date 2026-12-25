"""Generate a self-hosted, animated GitHub profile stats SVG using only Python stdlib."""

import html
import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER") or "dilipk2026"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = os.path.join("dist", "github-live-stats.svg")

LANG_COLORS = {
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


def main() -> None:
    user = api_get(f"https://api.github.com/users/{USERNAME}")
    repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")

    non_fork = [r for r in repos if not r.get("fork")]
    public_repos = user.get("public_repos", len(non_fork))
    followers = user.get("followers", 0)
    total_stars = sum(r.get("stargazers_count", 0) for r in non_fork)
    total_forks = sum(r.get("forks_count", 0) for r in non_fork)

    lang_totals: dict[str, int] = {}
    for r in non_fork:
        if r.get("name", "").lower() == USERNAME.lower():
            continue
        langs = api_get(r["languages_url"])
        for lang, b in langs.items():
            lang_totals[lang] = lang_totals.get(lang, 0) + int(b)

    total_bytes = sum(lang_totals.values()) or 1
    top_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)[:6]

    created_raw = user.get("created_at", "")
    active_since = created_raw[:4] if len(created_raw) >= 4 else "2026"
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # Stacked progress bar segments
    bar_x = 580
    bar_w = 560
    bar_segments = []
    cx = bar_x
    for lang, b in top_langs:
        w = max(4.0, (b / total_bytes) * bar_w)
        if cx + w > bar_x + bar_w:
            w = (bar_x + bar_w) - cx
        color = LANG_COLORS.get(lang, "#94A3B8")
        bar_segments.append(
            f'<rect x="{cx:.1f}" y="82" width="{w:.1f}" height="14" fill="{color}"/>'
        )
        cx += w

    # Language legend grid (2 columns x 3 rows)
    legend_items = []
    for idx, (lang, b) in enumerate(top_langs):
        col = idx % 2
        row = idx // 2
        lx = 580 + col * 288
        ly = 128 + row * 34
        pct = (b / total_bytes) * 100
        color = LANG_COLORS.get(lang, "#94A3B8")
        safe_lang = html.escape(lang)
        legend_items.append(
            f'<g transform="translate({lx}, {ly})">'
            f'<circle cx="6" cy="-4" r="5" fill="{color}"/>'
            f'<text x="20" y="0" font-family="Segoe UI, system-ui, sans-serif" font-size="13.5" font-weight="600" fill="#E2E8F0">{safe_lang}</text>'
            f'<text x="262" y="0" text-anchor="end" font-family="Fira Code, monospace" font-size="12" fill="#94A3B8">{pct:.1f}% ({fmt_bytes(b)})</text>'
            f'</g>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 250" width="1200" height="250" role="img" aria-label="Live GitHub Analytics for {html.escape(USERNAME)}">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B1120"/>
      <stop offset="55%" stop-color="#0F172A"/>
      <stop offset="100%" stop-color="#170E36"/>
    </linearGradient>
    <linearGradient id="border" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00F7FF" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="#7B2FF7" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#10F5A0" stop-opacity="0.65"/>
    </linearGradient>
    <clipPath id="barClip">
      <rect x="{bar_x}" y="82" width="{bar_w}" height="14" rx="7"/>
    </clipPath>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.2" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <rect x="4" y="4" width="1192" height="242" rx="20" fill="url(#bg)" stroke="url(#border)" stroke-width="1.6"/>

  <!-- Header -->
  <circle cx="38" cy="36" r="4.5" fill="#10F5A0" filter="url(#glow)">
    <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="54" y="41" font-family="Fira Code, monospace" font-size="13" font-weight="700" letter-spacing="1.4" fill="#00F7FF">LIVE GITHUB ANALYTICS // @{html.escape(USERNAME.upper())}</text>
  <text x="1140" y="41" text-anchor="end" font-family="Fira Code, monospace" font-size="11" fill="#64748B">AUTO-UPDATED: {html.escape(updated)}</text>
  <line x1="30" y1="56" x2="1170" y2="56" stroke="#1E293B" stroke-width="1.2"/>

  <!-- Left KPI Cards -->
  <g transform="translate(36, 74)">
    <rect x="0" y="0" width="154" height="68" rx="12" fill="#050816" fill-opacity="0.68" stroke="#00F7FF" stroke-opacity="0.3"/>
    <text x="16" y="24" font-family="Fira Code, monospace" font-size="10.5" fill="#94A3B8">PUBLIC REPOS</text>
    <text x="16" y="53" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="#00F7FF">{public_repos}</text>

    <rect x="168" y="0" width="154" height="68" rx="12" fill="#050816" fill-opacity="0.68" stroke="#A855F7" stroke-opacity="0.35"/>
    <text x="184" y="24" font-family="Fira Code, monospace" font-size="10.5" fill="#94A3B8">CODE VOLUME</text>
    <text x="184" y="53" font-family="Segoe UI, system-ui, sans-serif" font-size="24" font-weight="800" fill="#C084FC">{fmt_bytes(total_bytes)}</text>

    <rect x="336" y="0" width="154" height="68" rx="12" fill="#050816" fill-opacity="0.68" stroke="#10F5A0" stroke-opacity="0.3"/>
    <text x="352" y="24" font-family="Fira Code, monospace" font-size="10.5" fill="#94A3B8">ACTIVE SINCE</text>
    <text x="352" y="53" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="#10F5A0">{html.escape(active_since)}</text>

    <rect x="0" y="82" width="154" height="68" rx="12" fill="#050816" fill-opacity="0.68" stroke="#F59E0B" stroke-opacity="0.3"/>
    <text x="16" y="106" font-family="Fira Code, monospace" font-size="10.5" fill="#94A3B8">TOTAL STARS</text>
    <text x="16" y="135" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="#FCD34D">{total_stars}</text>

    <rect x="168" y="82" width="154" height="68" rx="12" fill="#050816" fill-opacity="0.68" stroke="#38BDF8" stroke-opacity="0.3"/>
    <text x="184" y="106" font-family="Fira Code, monospace" font-size="10.5" fill="#94A3B8">TOTAL FORKS</text>
    <text x="184" y="135" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="#7DD3FC">{total_forks}</text>

    <rect x="336" y="82" width="154" height="68" rx="12" fill="#050816" fill-opacity="0.68" stroke="#EC4899" stroke-opacity="0.3"/>
    <text x="352" y="106" font-family="Fira Code, monospace" font-size="10.5" fill="#94A3B8">FOLLOWERS</text>
    <text x="352" y="135" font-family="Segoe UI, system-ui, sans-serif" font-size="27" font-weight="800" fill="#F9A8D4">{followers}</text>
  </g>

  <!-- Vertical Divider -->
  <line x1="552" y1="74" x2="552" y2="224" stroke="#1E293B" stroke-width="1.2"/>

  <!-- Right Language Breakdown -->
  <text x="{bar_x}" y="74" font-family="Fira Code, monospace" font-size="11.5" letter-spacing="1.2" fill="#CBD5E1">TOP LANGUAGES (ALL PUBLIC REPOS)</text>
  <rect x="{bar_x}" y="82" width="{bar_w}" height="14" rx="7" fill="#1E293B"/>
  <g clip-path="url(#barClip)">
    {"".join(bar_segments)}
  </g>
  {"".join(legend_items)}

  <text x="{bar_x}" y="223" font-family="Fira Code, monospace" font-size="10.5" fill="#64748B">SOURCE: GITHUB REST API • SELF-HOSTED VIA GITHUB ACTIONS</text>
</svg>
'''

    os.makedirs("dist", exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {OUT_PATH} ({len(svg)} bytes) — {len(top_langs)} languages, {total_bytes} bytes total")


if __name__ == "__main__":
    main()
