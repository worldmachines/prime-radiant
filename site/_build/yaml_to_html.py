#!/usr/bin/env python3
"""Generate Machine Card HTML pages from YAML source files.
Run from repo root: uv run python site/_build/yaml_to_html.py
"""

import os
import glob
import html as html_mod
import re
from pathlib import Path

try:
    import yaml
except ImportError:
    import subprocess
    subprocess.run(["uv", "add", "pyyaml"], check=True)
    import yaml

CARDS_DIR = Path("data/cards")
OUT_DIR = Path("site/phase-1/cards")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------- load all YAMLs ----------
cards = []
errors = []
for yamlpath in sorted(CARDS_DIR.glob("*.yaml")):
    slug = yamlpath.stem
    try:
        with open(yamlpath) as f:
            data = yaml.safe_load(f)
        if data is None:
            data = {}
        data["_slug"] = slug
        cards.append(data)
    except Exception as exc:
        errors.append((slug, str(exc)))
        print(f"ERROR loading {slug}: {exc}")

# Build slug set and slug->name map
slug_set = {c["_slug"] for c in cards}
slug_to_name = {}
for c in cards:
    slug_to_name[c["_slug"]] = str(c.get("name", c["_slug"])).strip('"')

# ---------- helpers ----------

def e(s):
    if s is None:
        return ""
    return html_mod.escape(str(s))

def safe_str(v):
    if v is None:
        return ""
    return str(v).strip('"').strip()

def resolve_ref(ref_id):
    if not ref_id:
        return None, False
    ref_str = str(ref_id)
    slug = re.sub(r"^(machine:|place:|path:|coupling:|cross[_\-]era[_\-]?:|snapshot[_\-]?:)", "", ref_str)
    return slug, slug in slug_set

def render_ref(ref_id, display_name=None):
    slug, on_disk = resolve_ref(ref_id)
    if slug is None:
        return ""
    if on_disk:
        name = display_name or slug_to_name.get(slug, slug)
        return '<a href="' + e(slug) + '.html">' + e(name) + "</a>"
    else:
        return '<span class="stub-ref">' + e(str(ref_id)) + "</span>"

def era_badge(pm):
    pm = str(pm or "").upper()
    if pm in ("MM", "DM", "LM"):
        cls = pm.lower()
        return '<span class="era-badge era-badge--' + cls + '">' + pm + "</span>"
    return ""

def canon_tag(flag):
    flag = str(flag or "")
    if "[CANON]" in flag:
        return '<span class="tag tag--canon">CANON</span>'
    if "[EXTRAP]" in flag:
        return '<span class="tag tag--extrap">EXTRAP</span>'
    return ""

def description_paras(desc):
    if not desc:
        return ""
    text = safe_str(desc)
    paras = [p.strip() for p in re.split(r"\n\s*\n", text)]
    paras = [p.replace("\n", " ") for p in paras if p]
    if not paras:
        paras = [text]
    return "\n".join("<p>" + e(p) + "</p>" for p in paras)

def render_state_variables(svs):
    if not svs:
        return ""
    items = []
    for sv in svs[:12]:
        name = e(safe_str(sv.get("name")))
        val = sv.get("value")
        if isinstance(val, float):
            val_str = f"{val:.2f}"
        elif val is True:
            val_str = "true"
        elif val is False:
            val_str = "false"
        elif val is None:
            val_str = "—"
        else:
            val_str = str(val)
        flag = canon_tag(sv.get("canon_flag"))
        items.append(
            '<div class="sv-item">'
            '<div class="sv-item__name">' + name + "</div>"
            '<div class="sv-item__value">' + e(val_str) + "</div>"
            '<div class="sv-item__flag">' + flag + "</div>"
            "</div>"
        )
    return '<div class="sv-grid">' + "".join(items) + "</div>"

def render_couplings(couplings):
    if not couplings:
        return ""
    items = []
    for c in couplings[:10]:
        kind = e(safe_str(c.get("kind")))
        target_id = c.get("target_id")
        strength = c.get("strength")
        flag = canon_tag(c.get("canon_flag"))
        str_s = f" · {strength:.2f}" if isinstance(strength, float) else ""
        target_html = render_ref(target_id) if target_id else ""
        items.append(
            '<li class="coupling-item">'
            '<span class="coupling-item__kind">' + kind + "</span> "
            '<span class="coupling-item__target">' + target_html + "</span>"
            + e(str_s) + " " + flag
            + "</li>"
        )
    return '<ul class="coupling-list">' + "".join(items) + "</ul>"

def render_snapshots(snaps):
    if not snaps:
        return ""
    items = []
    for s in snaps:
        era = safe_str(s.get("era", ""))
        phase = safe_str(s.get("phase", ""))
        yr = s.get("year_range", [])
        if isinstance(yr, list) and len(yr) >= 2:
            end = yr[1] if yr[1] is not None else "ongoing"
            yr_str = str(yr[0]) + "–" + str(end)
        else:
            yr_str = ""
        phase_cls = phase.lower() if phase.lower() in ("dawn", "day", "dusk") else ""
        regime = safe_str(s.get("regime", ""))
        regime_tag = ('<span class="tag">' + e(regime) + "</span>") if regime else ""
        items.append(
            '<div class="snapshot snapshot--' + phase_cls + '">'
            '<div class="snapshot__head">'
            '<span class="snapshot__label">' + e(era) + "-" + e(phase.capitalize()) + "</span>"
            '<span class="snapshot__years">' + e(yr_str) + "</span>"
            + regime_tag
            + "</div></div>"
        )
    return '<div class="snapshots">' + "".join(items) + "</div>"

def render_sources(sources):
    if not sources:
        return ""
    items = []
    for src in sources[:6]:
        author = safe_str(src.get("author", ""))
        work = safe_str(src.get("work", ""))
        year = src.get("year", "")
        conf = src.get("confidence")
        conf_str = f" · {conf:.0%}" if isinstance(conf, float) else ""
        items.append(
            '<li class="source-item">'
            "<strong>" + e(author) + "</strong>"
            " (" + e(str(year)) + "). "
            "<em>" + e(work) + "</em>"
            + e(conf_str) + "</li>"
        )
    return '<ul class="sources-list">' + "".join(items) + "</ul>"

def render_notable_instances(instances):
    if not instances:
        return ""
    items = []
    for inst in instances[:8]:
        name = safe_str(inst.get("name", ""))
        start = inst.get("t_active_start", "")
        notes = safe_str(inst.get("notes", ""))[:120]
        yr_s = ("(" + str(start) + ")") if start else ""
        ellipsis = "…" if len(safe_str(inst.get("notes", ""))) > 120 else ""
        items.append(
            "<li style='padding:0.25rem 0;border-bottom:1px dotted var(--rule-soft)'>"
            "<strong>" + e(name) + "</strong> " + e(yr_s) + " — " + e(notes) + ellipsis
            + "</li>"
        )
    return '<ul style="list-style:none;margin:0;padding:0">' + "".join(items) + "</ul>"


# ---------- shared HTML fragments ----------

FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,300..700;1,6..72,300..700'
    '&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">'
)

MASTHEAD_MARK = (
    '<div class="masthead__mark">'
    '<svg width="20" height="20" viewBox="0 0 20 20" fill="none">'
    '<circle cx="10" cy="10" r="9" stroke="currentColor" stroke-width="1.5"/>'
    '<circle cx="10" cy="10" r="4" fill="currentColor" opacity="0.3"/>'
    '<circle cx="10" cy="10" r="1.5" fill="currentColor"/>'
    "</svg></div>"
)

MASTHEAD_CARD = (
    '<header class="masthead"><div class="masthead__inner">'
    '<a class="masthead__home" href="../../">'
    + MASTHEAD_MARK
    + '<div class="masthead__text">'
    '<span class="masthead__project">Prime Radiant</span>'
    '<span class="masthead__sep">/</span>'
    '<span class="masthead__phase">Machine Cards</span>'
    "</div>"
    "</a>"
    '<nav class="masthead__nav" aria-label="Site">'
    '<a href="../../index.html">Home</a>'
    '<a href="../index.html">Phase 1</a>'
    '<a href="index.html">All Cards</a>'
    "</nav></div></header>"
)

FOOTER_CARD = (
    '<footer class="page-footer"><div class="container">'
    '<p class="page-footer__line">'
    'Prime Radiant <span class="page-footer__dot">·</span> '
    'Machine Cards <span class="page-footer__dot">·</span> '
    '182 cards on main <span class="page-footer__dot">·</span> '
    '<a href="../../index.html">Home</a>'
    "</p></div></footer>"
)


# ---------- card page generator ----------

def generate_card_html(card):
    slug = card["_slug"]
    name = safe_str(card.get("name", slug))
    pm = safe_str(card.get("parent_machine", ""))
    phase = safe_str(card.get("phase_in_parent", ""))
    pace = safe_str(card.get("pace_layer", ""))
    lifespan = card.get("machine_lifespan")
    t_start = card.get("t_active_start")
    t_end = card.get("t_active_end")
    motor = safe_str(card.get("motor", ""))
    substrate = card.get("substrate", [])
    if isinstance(substrate, str):
        substrate = [substrate]
    machine_type = safe_str(card.get("machine_type", ""))
    plasticity = safe_str(card.get("plasticity", ""))
    canon = safe_str(card.get("canon_flag", ""))
    wave_src = safe_str(card.get("wave_source", ""))
    is_class = card.get("class_card", False)

    # Year range string
    yr_range = str(t_start) if t_start else ""
    if t_end:
        yr_range += "–" + str(t_end)
    elif t_start:
        yr_range += "–ongoing"

    subtitle_parts = []
    if pace:
        subtitle_parts.append(pace + " pace layer")
    if yr_range:
        subtitle_parts.append(yr_range)
    subtitle = " · ".join(subtitle_parts)

    desc_html = description_paras(card.get("description", ""))
    couplings = card.get("couplings", []) or []
    cross_couplings = card.get("cross_era_couplings", []) or []
    state_vars = card.get("state_variables", []) or []
    snapshots = card.get("phase_snapshots", []) or []
    sources = card.get("sources", []) or []
    notable = card.get("notable_instances", []) or []
    inputs_list = card.get("inputs", []) or []
    outputs_list = card.get("outputs", []) or []
    pressures = card.get("landscape_pressure", []) or []

    sub_pills = " ".join('<span class="tag">' + e(s) + "</span>" for s in (substrate or []) if s)

    # Pressure HTML
    if pressures:
        p_items = []
        for p in pressures[:5]:
            pname = safe_str(p.get("name", ""))
            intensity = p.get("intensity")
            i_s = f" ({intensity:.0%} intensity)" if isinstance(intensity, float) else ""
            p_items.append("<li>" + e(pname) + e(i_s) + "</li>")
        pressure_html = '<ul class="machine-card__panel-list">' + "".join(p_items) + "</ul>"
    else:
        pressure_html = ""

    # Inputs/outputs
    if inputs_list or outputs_list:
        inp = "".join("<li>" + e(safe_str(i.get("name", ""))) + "</li>" for i in inputs_list[:4])
        out = "".join("<li>" + e(safe_str(o.get("name", ""))) + "</li>" for o in outputs_list[:4])
        io_html = (
            '<div class="machine-card__panels">'
            '<div class="machine-card__panel">'
            '<p class="machine-card__panel-label">Inputs</p>'
            '<ul class="machine-card__panel-list">' + inp + "</ul>"
            "</div>"
            '<div class="machine-card__panel">'
            '<p class="machine-card__panel-label">Outputs</p>'
            '<ul class="machine-card__panel-list">' + out + "</ul>"
            "</div></div>"
        )
    else:
        io_html = ""

    # Optional meta line
    meta_parts = []
    if lifespan:
        meta_parts.append("lifespan: " + str(lifespan) + " yrs")
    if motor:
        meta_parts.append("motor: " + motor)
    meta_line = ('<p class="machine-card__sub">' + e(" · ".join(meta_parts)) + "</p>") if meta_parts else ""

    # Wave source
    wave_panel = ""
    if wave_src:
        wave_panel = (
            '<div class="machine-card__panel">'
            '<p class="machine-card__panel-label">Wave source</p>'
            '<p style="font-size:0.85rem;color:var(--ink-mute);margin:0"><code>' + e(wave_src) + "</code></p>"
            "</div>"
        )

    class_tag = '<span class="tag">class card</span>' if is_class else ""

    sections = ""
    if io_html:
        sections += io_html
    if pressure_html:
        sections += (
            '<div class="card-section">'
            '<p class="card-section__title">Landscape pressures</p>'
            + pressure_html
            + "</div>"
        )
    if couplings:
        sections += (
            '<div class="card-section">'
            '<p class="card-section__title">Intra-era couplings</p>'
            + render_couplings(couplings)
            + "</div>"
        )
    if cross_couplings:
        sections += (
            '<div class="card-section">'
            '<p class="card-section__title">Cross-era couplings</p>'
            + render_couplings(cross_couplings)
            + "</div>"
        )
    if state_vars:
        sections += (
            '<div class="card-section">'
            '<p class="card-section__title">State variables</p>'
            + render_state_variables(state_vars)
            + "</div>"
        )
    if snapshots:
        sections += (
            '<div class="card-section">'
            '<p class="card-section__title">Phase snapshots</p>'
            + render_snapshots(snapshots)
            + "</div>"
        )
    if notable:
        sections += (
            '<div class="card-section">'
            '<p class="card-section__title">Notable instances</p>'
            + render_notable_instances(notable)
            + "</div>"
        )
    if sources:
        sections += (
            '<div class="card-section">'
            '<p class="card-section__title">Sources</p>'
            + render_sources(sources)
            + "</div>"
        )

    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
        '<meta charset="UTF-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>" + e(name) + " · Prime Radiant</title>\n"
        + FONTS + "\n"
        '<link rel="stylesheet" href="../../styles.css">\n'
        "</head>\n<body>\n"
        '<a class="skip-link" href="#main">Skip to content</a>\n'
        + MASTHEAD_CARD + "\n"
        '<main id="main">\n'
        '<div class="container container--narrow" style="padding-top:1.25rem;padding-bottom:0.5rem;">\n'
        '<nav class="breadcrumb" aria-label="Breadcrumb">\n'
        '<a href="../../index.html">Home</a>'
        '<span class="breadcrumb__sep">/</span>'
        '<a href="../index.html">Phase 1</a>'
        '<span class="breadcrumb__sep">/</span>'
        '<a href="index.html">Cards</a>'
        '<span class="breadcrumb__sep">/</span>'
        "<span>" + e(name) + "</span>"
        "</nav></div>\n"
        '<div class="container container--narrow" style="padding-bottom:4rem;">\n'
        '<article class="machine-card">\n'
        '<div class="machine-card__hero">\n'
        '<div class="machine-card__badges">'
        + era_badge(pm)
        + '<span class="tag">' + e(phase.capitalize() if phase else "") + "</span>"
        + canon_tag(canon)
        + class_tag
        + "</div>\n"
        '<h1 class="machine-card__name">' + e(name) + "</h1>\n"
        '<p class="machine-card__sub">' + e(subtitle) + "</p>\n"
        + meta_line
        + "</div>\n"  # /hero
        '<div class="machine-card__body">\n'
        '<div class="machine-card__desc">' + desc_html + "</div>\n"
        '<div class="machine-card__panels" style="padding-top:1rem;border-top:1px solid var(--rule-soft);">\n'
        '<div class="machine-card__panel">'
        '<p class="machine-card__panel-label">Machine type</p>'
        '<p style="font-size:0.95rem;color:var(--ink-soft);margin:0">' + e(machine_type) + "</p>"
        "</div>\n"
        '<div class="machine-card__panel">'
        '<p class="machine-card__panel-label">Plasticity</p>'
        '<p style="font-size:0.95rem;color:var(--ink-soft);margin:0">' + e(plasticity) + "</p>"
        "</div>\n"
        '<div class="machine-card__panel">'
        '<p class="machine-card__panel-label">Substrate</p>'
        "<div>" + sub_pills + "</div>"
        "</div>\n"
        + wave_panel
        + "</div>\n"  # /panels
        "</div>\n"  # /body
        + sections
        + "</article>\n"
        "</div>\n"
        "</main>\n"
        + FOOTER_CARD
        + "\n</body>\n</html>"
    )


# ---------- generate all card pages ----------
generated = 0
for card in cards:
    slug = card["_slug"]
    html_out = generate_card_html(card)
    out_path = OUT_DIR / (slug + ".html")
    with open(out_path, "w") as f:
        f.write(html_out)
    generated += 1

print(f"Generated {generated} card pages")


# ---------- INDEX PAGE ----------

from collections import defaultdict

era_order = ["MM", "DM", "LM"]
phase_order = ["dawn", "day", "dusk"]

def card_era(c):
    pm = str(c.get("parent_machine", "")).upper()
    return pm if pm in era_order else "MM"

def card_phase(c):
    ph = str(c.get("phase_in_parent", "")).lower()
    return ph if ph in phase_order else "dawn"

grouped = defaultdict(lambda: defaultdict(list))
for card in cards:
    grouped[card_era(card)][card_phase(card)].append(card)

ERA_LABELS = {
    "MM": "Modernity Machine",
    "DM": "Divergence Machine",
    "LM": "Liveness Machine",
}

groups_html_parts = []
for era in era_order:
    if era not in grouped:
        continue
    era_cards = grouped[era]
    era_count = sum(len(v) for v in era_cards.values())
    phase_rows = []
    for phase in phase_order:
        if phase not in era_cards:
            continue
        pcards = sorted(era_cards[phase], key=lambda c: c.get("t_active_start") or 9999)
        for card in pcards:
            slug = card["_slug"]
            name = safe_str(card.get("name", slug))
            pace = safe_str(card.get("pace_layer", ""))
            t_start = card.get("t_active_start")
            t_end = card.get("t_active_end")
            yr = str(t_start) if t_start else ""
            if t_end:
                yr += "–" + str(t_end)
            phase_rows.append(
                '<a class="card-row" href="' + e(slug) + '.html" data-era="' + e(era) + '" data-phase="' + e(phase) + '">'
                '<span class="card-row__name">' + e(name) + "</span>"
                '<span class="card-row__sub">' + e(pace) + "</span>"
                '<span class="card-row__sub" style="font-family:var(--ff-mono);font-size:0.78rem">' + e(yr) + "</span>"
                "</a>"
            )
    groups_html_parts.append(
        '<div class="card-group" data-era="' + e(era) + '">'
        '<div class="card-group__header">'
        '<span class="era-badge era-badge--' + era.lower() + '">' + era + "</span>"
        '<h2 class="card-group__era">' + e(ERA_LABELS.get(era, era)) + "</h2>"
        '<span class="card-group__count">' + str(era_count) + " cards</span>"
        "</div>"
        + "".join(phase_rows)
        + "</div>"
    )

FILTER_JS = """<script>
(function() {
  var chips = document.querySelectorAll('.chip[data-filter]');
  var groups = document.querySelectorAll('.card-group[data-era]');
  chips.forEach(function(chip) {
    chip.addEventListener('click', function() {
      chip.classList.toggle('active');
      var active = Array.from(chips).filter(function(c){ return c.classList.contains('active'); });
      var activeEras = active.map(function(c){ return c.dataset.filter; });
      groups.forEach(function(g) {
        if (activeEras.length === 0 || activeEras.indexOf(g.dataset.era) !== -1) {
          g.style.display = '';
        } else {
          g.style.display = 'none';
        }
      });
    });
  });
})();
</script>"""

MASTHEAD_INDEX = (
    '<header class="masthead"><div class="masthead__inner">'
    '<a class="masthead__home" href="../../">'
    + MASTHEAD_MARK
    + '<div class="masthead__text">'
    '<span class="masthead__project">Prime Radiant</span>'
    '<span class="masthead__sep">/</span>'
    '<span class="masthead__phase">Machine Cards — Browse</span>'
    "</div>"
    "</a>"
    '<nav class="masthead__nav" aria-label="Site">'
    '<a href="../../index.html">Home</a>'
    '<a href="../index.html">Phase 1</a>'
    "</nav></div></header>"
)

total = len(cards)
index_html = (
    '<!DOCTYPE html>\n<html lang="en">\n<head>\n'
    '<meta charset="UTF-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    "<title>Machine Cards — Browse · Prime Radiant</title>\n"
    + FONTS + "\n"
    '<link rel="stylesheet" href="../../styles.css">\n'
    "</head>\n<body>\n"
    '<a class="skip-link" href="#main">Skip to content</a>\n'
    + MASTHEAD_INDEX + "\n"
    '<main id="main">\n'
    '<div class="container" style="padding-top:2.5rem;padding-bottom:4rem;">\n'
    '<div class="section-head">\n'
    '<p class="kicker kicker--accent">Phase 1 — Machine Cards</p>\n'
    '<h1 class="h-display">Browse all ' + str(total) + " cards</h1>\n"
    '<p class="lede lede--small">182 hand-curated Machine Cards spanning the Modernity, Divergence, and Liveness world-machine eras. '
    'Each card describes a class of civilizational machine with its operational substrate, phase trajectory, state variables, and cross-era couplings.</p>\n'
    "</div>\n"
    '<div class="filter-bar" role="group" aria-label="Filter by era">\n'
    '<span style="font-family:var(--ff-sans);font-size:0.78rem;color:var(--ink-mute);align-self:center;">Filter by era:</span>\n'
    '<button class="chip chip--mm" data-filter="MM">MM — Modernity</button>\n'
    '<button class="chip chip--dm" data-filter="DM">DM — Divergence</button>\n'
    '<button class="chip chip--lm" data-filter="LM">LM — Liveness</button>\n'
    "</div>\n"
    '<div class="card-index">\n'
    + "\n".join(groups_html_parts)
    + "\n</div>\n"  # /card-index
    "</div>\n"  # /container
    "</main>\n"
    '<footer class="page-footer"><div class="container">'
    '<p class="page-footer__line">'
    'Prime Radiant <span class="page-footer__dot">·</span> '
    + str(total) + ' Machine Cards <span class="page-footer__dot">·</span> '
    '<a href="../../index.html">Home</a> <span class="page-footer__dot">·</span> '
    '<a href="../index.html">Phase 1</a>'
    "</p></div></footer>\n"
    + FILTER_JS
    + "\n</body>\n</html>"
)

with open(OUT_DIR / "index.html", "w") as f:
    f.write(index_html)

print(f"Generated index.html with {total} cards")
if errors:
    print(f"Errors: {errors}")
else:
    print("No YAML errors")
