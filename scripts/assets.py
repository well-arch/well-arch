"""Generate every README visual as plain SVG (GitHub renders them as <img>, no JS).
Run: python3 scripts/assets.py   -> assets/*.svg"""
import json
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

# ---- Design system: midnight surfaces, cyan primary, purple secondary, cloud white. Nothing else.
CYAN, PURPLE, CLOUD = "#00D9F5", "#9B5CFF", "#F2F0FF"
BG0, BG1, PANEL, SURF = "#070a1f", "#140b33", "#0c1130", "#141a42"
TEXT, MUTED, DIM, LINE = "#e8ebff", "#aab1da", "#6f77a8", "#262d63"
MONO = "'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "'Inter','Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"
ACC = [CYAN, PURPLE]  # alternate per item, never more colours

GLOW = ('<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.4" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
BORDER = (f'<linearGradient id="border" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".75"/>'
          f'<stop offset=".5" stop-color="{PURPLE}" stop-opacity=".35"/><stop offset="1" stop-color="{PURPLE}" stop-opacity=".8"/></linearGradient>'
          f'<linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PANEL}"/><stop offset="1" stop-color="{BG1}"/></linearGradient>')


def svg(w, h, label, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">\n'
            f'<defs>{GLOW}{BORDER}{defs}</defs>\n'
            f'<style>text {{ font-family: {MONO}; }} .s {{ font-family: {SANS}; }}</style>\n{body}\n</svg>\n')


def panel(w, h, x=0, y=0):
    """HUD panel: gradient surface, glowing cyan->purple border, corner ticks."""
    t = 18
    ticks = "".join(f'<path d="M{a} {b}h{dx}M{a} {b}v{dy}" stroke="{CYAN}" stroke-width="2.5"/>' for a, b, dx, dy in
                    [(x + 8, y + 8, t, t), (x + w - 8, y + 8, -t, t), (x + 8, y + h - 8, t, -t), (x + w - 8, y + h - 8, -t, -t)])
    return (f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="16" fill="url(#panel)" stroke="url(#border)" stroke-width="2" filter="url(#glow)"/>'
            f'<g fill="none" stroke-linecap="round">{ticks}</g>')


def icon(d, x, y, size, color, sw=2):
    """24x24 line icon placed at (x, y)."""
    return (f'<g transform="translate({x} {y}) scale({size / 24})" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{"".join(f"<path d={chr(34)}{p}{chr(34)}/>" for p in d.split("|"))}</g>')


def clouds(fid, seed, freq, color, alpha=3.2, bias=-1.5):
    """Animated fractal-noise cloud filter, coloured `color`."""
    r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return (f'<filter id="{fid}" x="0" y="0" width="100%" height="100%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="4" seed="{seed}">'
            f'<animate attributeName="baseFrequency" dur="20s" values="{freq};{" ".join(str(float(f) * 1.18) for f in freq.split())};{freq}" repeatCount="indefinite"/></feTurbulence>'
            f'<feColorMatrix values="0 0 0 0 {r:.3f}  0 0 0 0 {g:.3f}  0 0 0 0 {b:.3f}  {alpha} 0 0 0 {bias}"/><feGaussianBlur stdDeviation="1"/></filter>')


def write(name, content):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print(f"wrote assets/{name} ({len(content) // 1024} KiB)")


# Line icons (24x24, '|' separates sub-paths). Original drawings.
IC = {
    "user": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z|M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7",
    "bolt": "M13 2L4 14h7l-1 8 9-12h-7z",
    "folder": "M3 6h6l2 2h10v11H3z",
    "wrench": "M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z",
    "chart": "M4 20V10|M10 20V4|M16 20v-8|M22 20H2",
    "commit": "M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8z|M2 12h6|M16 12h6",
    "shield": "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z|M8.5 12l2.5 2.5 4.5-5",
    "cube": "M12 2l9 5v10l-9 5-9-5V7z|M3 7l9 5 9-5|M12 12v10",
    "pen": "M4 20l4-1 11-11-3-3L5 16z|M14 6l3 3|M13 21h8",
    "rocket": "M12 2c3 2 5 6 5 10l-2 4H9l-2-4c0-4 2-8 5-10z|M9 16l-3 4|M15 16l3 4|M12 8.5v.1",
    "monitor": "M3 4h18v12H3z|M8 20h8|M12 16v4|M6 12l3-3 3 2 5-5",
    "briefcase": "M3 7h18v12H3z|M8 7V5h8v2|M3 12h18",
    "chip": "M7 7h10v10H7z|M10 10h4v4h-4z|M9 3v4|M15 3v4|M9 17v4|M15 17v4|M3 9h4|M3 15h4|M17 9h4|M17 15h4",
    "antenna": "M12 12v9|M8 21h8|M8.5 8.5a5 5 0 0 1 7 0|M5.5 5.5a9 9 0 0 1 13 0|M12 12.5v-.1",
    "building": "M4 21V5l8-3 8 3v16z|M9 21v-5h6v5|M8 8h2|M14 8h2|M8 12h2|M14 12h2",
    "house": "M3 11l9-8 9 8|M5 10v11h14V10|M10 21v-6h4v6",
    "pin": "M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z|M12 12.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z",
    "target": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z|M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8z|M12 12.2v-.4",
    "chat": "M4 5h16v11H9l-5 4z",
}

# ================================================================ HERO
W, H = 1200, 520
CX, CY = 330, 235
rnd = random.Random(5)
stars = "".join(f'<circle cx="{rnd.uniform(560, 1190):.0f}" cy="{rnd.uniform(10, 300):.0f}" r="{rnd.choice([.8, 1, 1.4])}" fill="{CLOUD}" opacity="{rnd.uniform(.3, .9):.2f}">'
                + (f'<animate attributeName="opacity" values="1;.2;1" dur="{rnd.uniform(2, 5):.1f}s" repeatCount="indefinite"/>' if n % 4 == 0 else "") + "</circle>"
                for n in range(70))
aura = "".join(f'<circle cx="{CX}" cy="{CY}" r="{r}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{da}" stroke-linecap="round" opacity=".8" filter="url(#glow)">'
               f'<animateTransform attributeName="transform" type="rotate" from="{0 if d > 0 else 360} {CX} {CY}" to="{360 if d > 0 else 0} {CX} {CY}" dur="{abs(d)}s" repeatCount="indefinite"/></circle>'
               for r, c, sw, da, d in [(196, CYAN, 2.5, "120 60 40 300", 16), (212, PURPLE, 2, "60 140 200 90", -22), (228, CLOUD, 1.2, "20 50", 30)])
TYPED = "→ scan → sign → deploy → chill"
steps = len(TYPED) + 14
hero = svg(W, H, "Snowell (Abel Tiene), DevSecOps, infrastructure and cybersecurity. A full moon, "
           "wrapped in purple-lit clouds and a cyan energy aura.", f'''
<rect width="{W}" height="{H}" rx="20" fill="url(#sky)"/>
{stars}
<circle cx="{CX}" cy="{CY}" r="250" fill="url(#halo)"/>
<circle cx="{CX}" cy="{CY}" r="170" fill="url(#moon)"/>
<circle cx="{CX}" cy="{CY}" r="170" fill="#fff" filter="url(#crater)" opacity=".5"/>
{aura}
<g mask="url(#cloudMask)" clip-path="url(#heroClip)">
  <rect x="-60" width="{W + 120}" height="{H}" filter="url(#cPurple)"><animateTransform attributeName="transform" type="translate" values="0 0;-24 -6;0 0" dur="16s" repeatCount="indefinite"/></rect>
  <rect x="-60" width="{W + 120}" height="{H}" filter="url(#cWhite)"><animateTransform attributeName="transform" type="translate" values="0 0;20 -4;0 0" dur="12s" repeatCount="indefinite"/></rect>
</g>
<text x="640" y="118" font-size="18" fill="{CYAN}" letter-spacing="7">ABEL TIENE AKA</text>
<text class="s" x="630" y="212" font-size="104" font-weight="900" font-style="italic" fill="url(#title)" filter="url(#glow)" letter-spacing="2">SNOWELL</text>
<text x="642" y="262" font-size="20" fill="{TEXT}">DevSecOps • Infrastructure • Cybersecurity</text>
<text class="s" x="642" y="310" font-size="28" font-style="italic" font-weight="600" fill="{PURPLE}" filter="url(#glow)">Automate. Secure. Monitor. Repeat.</text>
<rect x="642" y="350" width="170" height="48" rx="24" fill="{SURF}" stroke="{CYAN}" stroke-width="2" filter="url(#glow)"/>
<text x="727" y="381" font-size="20" fill="{CYAN}" text-anchor="middle">$ git push</text>
<rect x="826" y="350" width="350" height="48" rx="24" fill="{SURF}" stroke="{PURPLE}" stroke-width="2"/>
<text x="848" y="380" font-size="16" fill="{CLOUD}" clip-path="url(#type)">{TYPED}</text>
<circle cx="652" cy="448" r="6" fill="{CYAN}"><animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>
<text x="668" y="454" font-size="17" fill="{MUTED}">open to work · Feb 2027 · Paris / Rennes</text>''', f'''
<linearGradient id="sky" x1="0" y1="0" x2=".4" y2="1"><stop offset="0" stop-color="{BG0}"/><stop offset=".6" stop-color="#0d0d35"/><stop offset="1" stop-color="{BG1}"/></linearGradient>
<linearGradient id="title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#bff7ff"/><stop offset="1" stop-color="{PURPLE}"/></linearGradient>
<radialGradient id="moon" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#fffaf0"/><stop offset=".7" stop-color="#ece4f8"/><stop offset="1" stop-color="#b9aee0"/></radialGradient>
<radialGradient id="halo"><stop offset=".55" stop-color="{PURPLE}" stop-opacity=".35"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
<filter id="crater"><feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="3" seed="2"/><feColorMatrix values="0 0 0 0 .55  0 0 0 0 .5  0 0 0 0 .7  1.6 0 0 0 -.75"/><feComposite in2="SourceGraphic" operator="in"/></filter>
{clouds("cWhite", 7, "0.010 0.018", CLOUD)}
{clouds("cPurple", 11, "0.008 0.014", PURPLE, 3.0, -1.2)}
<radialGradient id="cm1" cx="{CX}" cy="{CY + 60}" r="360" gradientUnits="userSpaceOnUse"><stop offset=".45" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<linearGradient id="cm2" x1="0" y1="0" x2="0" y2="1"><stop offset=".72" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>
<clipPath id="heroClip"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<mask id="cloudMask"><rect width="{W}" height="{H}" fill="url(#cm1)"/><rect width="{W}" height="{H}" fill="url(#cm2)"/></mask>
<clipPath id="type"><rect x="846" y="356" height="36" width="0"><animate attributeName="width" dur="7s" repeatCount="indefinite" calcMode="discrete" values="{";".join(str(min(i, len(TYPED)) * 10.4) for i in range(steps))}"/></rect></clipPath>''')
write("hero.svg", hero)


# ================================================================ SECTION HEADERS
def header(slug, num, title, ic, sub=""):
    body = (f'{icon(IC[ic], 6, 14, 34, CYAN)}'
            f'<text class="s" x="58" y="44" font-size="30" font-weight="800" fill="{CYAN}">{num}</text>'
            f'<text class="s" x="104" y="44" font-size="30" font-weight="800" fill="{TEXT}" letter-spacing="1">— {escape(title)}</text>'
            f'<line x1="{120 + len(title) * 21}" y1="34" x2="1196" y2="34" stroke="url(#hl)" stroke-width="2"/>'
            + (f'<text x="104" y="74" font-size="16" fill="{MUTED}">{escape(sub)}</text>' if sub else ""))
    write(f"sections/{slug}.svg", svg(1200, 84 if sub else 60, f"{num} {title}", body,
                                      f'<linearGradient id="hl"><stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></linearGradient>'))


header("whoami", "01", "WHOAMI", "user")
header("pipeline", "02", "THE PIPELINE", "bolt", "Every project follows the same security-first workflow, from commit to monitoring.")
header("work", "03", "SELECTED WORK", "folder")
header("toolbox", "04", "TOOLBOX", "wrench")
header("telemetry", "05", "TELEMETRY", "chart", "GitHub + GitLab activity, regenerated every day.")

# ================================================================ WHOAMI
rows = [("Name", "Abel Tiene"), ("Alias", "Snowell"), ("Role", "Final-year engineering student"), ("School", "EPITA"), ("Major", "DevSecOps")]
mid = [("pin", "Location", ["Paris / Rennes"]),
       ("target", "Focus", ["Cloud & infra security", "Infrastructure as Code", "CI/CD security", "Network security", "Observability"]),
       ("chat", "Languages", ["French (native) · English (C1)"])]
y, mcol = 52, []
for ic, k, vals in mid:
    mcol.append(icon(IC[ic], 500, y - 4, 22, PURPLE) + f'<text x="534" y="{y + 12}" font-size="16" fill="{PURPLE}">{k}</text>'
                + "".join(f'<text x="534" y="{y + 36 + j * 24}" font-size="16" fill="{TEXT}">{escape(v)}</text>' for j, v in enumerate(vals)))
    y += 36 + len(vals) * 24 + 8
WH = max(y, 270) + 10
left = "".join(f'<text x="56" y="{WH // 2 - 70 + i * 38}" font-size="17"><tspan fill="{CYAN}">{k:<7}</tspan><tspan fill="{DIM}">: </tspan><tspan fill="{TEXT}">{escape(v)}</tspan></text>'
               for i, (k, v) in enumerate(rows))
quote = (f'<text class="s" x="1135" y="{WH // 2 - 50}" font-size="27" font-style="italic" fill="{CLOUD}" text-anchor="end" filter="url(#glow)">'
         f'<tspan x="1135" dy="0">“Build secure systems.</tspan><tspan x="1135" dy="38">Automate the boring.</tspan><tspan x="1135" dy="38">Stay curious.”</tspan></text>'
         f'<text class="s" x="1135" y="{WH // 2 + 72}" font-size="22" font-style="italic" fill="{PURPLE}" text-anchor="end">— Snowell</text>')
write("whoami.svg", svg(1200, WH, "whoami: Abel Tiene, alias Snowell, final-year engineering student at EPITA, DevSecOps major. Paris / Rennes. "
                        "Focus: cloud and infrastructure security, infrastructure as code, CI/CD security, network security, observability. "
                        "French native, English C1. Motto: build secure systems, automate the boring, stay curious.",
                        panel(1200, WH) + left + f'<line x1="476" y1="36" x2="476" y2="{WH - 36}" stroke="{LINE}" stroke-width="2"/>' + "".join(mcol) + quote))

# ================================================================ PIPELINE
STAGES = [("COMMIT", "GitLab CI", "commit"), ("ANALYSE", "Semgrep · Gitleaks", "shield"), ("BUILD", "Docker · Trivy", "cube"),
          ("SIGN", "Cosign", "pen"), ("DEPLOY", "Ansible · K8s", "rocket"), ("MONITOR", "Prometheus · Wazuh", "monitor")]
PDUR, BW, BH, X0, GAP = 6, 168, 150, 36, 22
boxes = []
for i, (name, tools, ic) in enumerate(STAGES):
    x, c = X0 + i * (BW + GAP), ACC[i % 2]
    k = i / len(STAGES)
    lit = f'keyTimes="0;{k:.3f};{min(k + .08, 1):.3f};{min(k + .2, 1):.3f};1" values=".35;.35;1;.35;.35"'
    hexa = f"M{x + 14} 46H{x + BW - 14}L{x + BW} 60V{46 + BH - 14}L{x + BW - 14} {46 + BH}H{x + 14}L{x} {46 + BH - 14}V60Z"
    boxes.append(f'<path d="{hexa}" fill="{SURF}" stroke="{c}" stroke-width="2" stroke-opacity=".35" filter="url(#glow)">'
                 f'<animate attributeName="stroke-opacity" dur="{PDUR}s" repeatCount="indefinite" {lit}/></path>'
                 f'<circle cx="{x + BW / 2}" cy="46" r="17" fill="{BG0}" stroke="{c}" stroke-width="2"/>'
                 f'<text x="{x + BW / 2}" y="52" font-size="15" fill="{c}" text-anchor="middle">{i + 1:02d}</text>'
                 + icon(IC[ic], x + BW / 2 - 19, 76, 38, c)
                 + f'<text x="{x + BW / 2}" y="150" font-size="18" font-weight="700" fill="{TEXT}" text-anchor="middle" letter-spacing="1">{name}</text>'
                 f'<text x="{x + BW / 2}" y="176" font-size="14" fill="{MUTED}" text-anchor="middle">{tools}</text>')
    if i < len(STAGES) - 1:
        ax = x + BW + 3
        boxes.append(f'<path d="M{ax} 121h{GAP - 8}m-6 -6l6 6-6 6" fill="none" stroke="{CYAN}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
write("pipeline.svg", svg(1200, 230, "Secure delivery pipeline: commit (GitLab CI), analyse (Semgrep, Gitleaks), build (Docker, Trivy), "
                          "sign (Cosign), deploy (Ansible, Kubernetes), monitor (Prometheus, Wazuh).", panel(1200, 230) + "".join(boxes)))

# ================================================================ PROJECT CARDS
PROJECTS = [  # slug, title, category, icon, metric, metric label, two lines, stack — facts from abel.bailo.space only
    ("bailo", "Bailo", "SaaS · live", "briefcase", "4", "blocking scans in CI",
     ["Rental management platform for", "landlords in Côte d'Ivoire."], ["React", "Node.js", "PostgreSQL", "Flutter", "Trivy"]),
    ("ia-corp", "IA-Corp", "On-prem AI", "chip", "0", "outbound flows",
     ["Private company AI assistant,", "deployed on-premise, SSO-only."], ["Ansible", "Keycloak", "vLLM", "Qdrant"]),
    ("ids-ml", "ML Intrusion Detection", "Security", "shield", "99.22%", "detection rate",
     ["Two-stage XGBoost on 2.3 M flows", "(CICIDS2017), 0.10 % false alarms."], ["Python", "XGBoost", "CICIDS2017"]),
    ("epimesh", "EpiMesh", "LoRa", "antenna", "", "",
     ["Secure offline messaging network.", "Post-quantum crypto is planned."], ["LoRa", "MeshCore", "Raspberry Pi"]),
    ("epitacorp", "EpitaCorp IaC", "IaC", "building", "13", "VMs as code",
     ["33-employee company infrastructure:", "Active Directory, internal PKI."], ["OpenTofu", "Ansible", "Proxmox"]),
    ("homelab", "Homelab", "Self-hosted", "house", "", "",
     ["Segmented network, zero inbound", "port, rebuilt with one command."], ["Proxmox", "OPNsense", "SOPS/age"]),
]
CW, CH = 600, 230
for n, (slug, title, cat, ic, metric, mlabel, lines, stack) in enumerate(PROJECTS):
    c = ACC[n % 2]
    tw = len(title) * 14.3  # ~0.55em per char, 26px bold sans
    assert 110 + tw < (CW - 150 if metric else CW - 30), f"{title}: header too wide"
    chips, x = [], 110
    for t in stack:
        w = len(t) * 8.4 + 22
        chips.append(f'<rect x="{x:.0f}" y="180" width="{w:.0f}" height="28" rx="8" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-opacity=".5"/>'
                     f'<text x="{x + w / 2:.0f}" y="199" font-size="14" fill="{TEXT}" text-anchor="middle">{escape(t)}</text>')
        x += w + 8
    assert x < CW - 20, f"{title}: chips overflow"
    pill_x = 110
    body = (panel(CW, CH)
            + f'<rect x="30" y="30" width="62" height="62" rx="14" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".6"/>' + icon(IC[ic], 44, 44, 34, c)
            + f'<text class="s" x="110" y="60" font-size="26" font-weight="800" fill="{TEXT}">{escape(title)}</text>'
            + f'<rect x="{pill_x:.0f}" y="74" width="{len(cat) * 8 + 20:.0f}" height="24" rx="12" fill="{c}" fill-opacity=".18"/>'
            + f'<text x="{pill_x + (len(cat) * 8 + 20) / 2:.0f}" y="91" font-size="13" fill="{c}" text-anchor="middle">{escape(cat)}</text>'
            + "".join(f'<text x="110" y="{126 + i * 24}" font-size="17" fill="{MUTED}">{escape(l)}</text>' for i, l in enumerate(lines))
            + (f'<text class="s" x="{CW - 34}" y="72" font-size="36" font-weight="800" fill="{c}" text-anchor="end" filter="url(#glow)">{metric}</text>'
               f'<text x="{CW - 34}" y="96" font-size="13" fill="{DIM}" text-anchor="end">{escape(mlabel)}</text>' if metric else "")
            + "".join(chips))
    write(f"projects/{slug}.svg", svg(CW, CH, f"{title} ({cat}): {' '.join(lines)} {metric} {mlabel}. Stack: {', '.join(stack)}.", body))

# ================================================================ TOOLBOX (columns with real logos)
ICONS = json.loads(Path(__file__).with_name("icons.json").read_text())  # simple-icons (CC0) paths
SLUG = {"Docker": "docker", "Kubernetes": "kubernetes", "OpenTofu": "opentofu", "Terraform": "terraform", "Ansible": "ansible",
        "Proxmox": "proxmox", "Rancher*": "rancher", "Trivy": "trivy", "Keycloak": "keycloak", "HackTheBox": "hackthebox",
        "OPNsense": "opnsense", "OpenVPN": "openvpn", "Caddy": "caddy", "Guacamole": "apacheguacamole", "GitLab CI": "gitlab",
        "GitHub Actions": "githubactions", "Prometheus": "prometheus", "Grafana": "grafana", "C": "c", "C++": "cplusplus",
        "Python": "python", "Java": "openjdk", "TypeScript": "typescript", "Bash": "gnubash", "Spring": "spring", "Quarkus": "quarkus",
        "Node.js": "nodedotjs", "FastAPI": "fastapi", "React": "react", "Flutter": "flutter", "PostgreSQL": "postgresql",
        "Redis": "redis", "Kafka": "apachekafka"}
assert all(v in ICONS for v in SLUG.values()), "icon missing from icons.json"
GROUPS = [("INFRA & CLOUD", ["Docker", "Kubernetes", "OpenTofu", "Terraform", "Ansible", "Proxmox", "AWS*", "Rancher*"]),
          ("SECURITY", ["Wazuh", "Semgrep", "Trivy", "Gitleaks", "Syft", "Cosign", "Keycloak", "step-ca", "SOPS/age", "HackTheBox"]),
          ("NETWORK", ["OPNsense", "nftables", "OpenVPN", "Caddy", "Guacamole", "LoRa mesh"]),
          ("CI/CD & OBS", ["GitLab CI", "GitHub Actions", "Prometheus", "Grafana", "Zabbix", "Langfuse"]),
          ("LANGUAGES", ["C", "C++", "Python", "Java", "TypeScript", "Bash", "PowerShell", "x86-64 asm"]),
          ("APPS & DATA", ["Spring", "Quarkus", "Node.js", "FastAPI", "React", "Flutter", "PostgreSQL", "Redis", "Kafka"])]


def logo_color(h):
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"#{h}" if 0.2126 * r + 0.7152 * g + 0.0722 * b > 70 else CLOUD  # near-black brands stay visible


COLW, ROWH = 188, 33
TH = 96 + max(len(t) for _, t in GROUPS) * ROWH + 40
cols = []
for i, (label, tools) in enumerate(GROUPS):
    x, c = 34 + i * COLW, ACC[i % 2]
    cols.append(f'<text x="{x}" y="62" font-size="15" font-weight="700" fill="{c}" letter-spacing="1">{escape(label)}</text>'
                f'<line x1="{x}" y1="74" x2="{x + COLW - 26}" y2="74" stroke="{c}" stroke-opacity=".4" stroke-width="2"/>')
    for j, t in enumerate(tools):
        y = 96 + j * ROWH
        if t in SLUG:
            ic = ICONS[SLUG[t]]
            mark = f'<svg x="{x}" y="{y}" width="20" height="20" viewBox="0 0 24 24"><path d="{ic["d"]}" fill="{logo_color(ic["hex"])}"/></svg>'
        else:
            mark = f'<circle cx="{x + 10}" cy="{y + 10}" r="5" fill="{c}"/>'
        assert len(t) * 9.6 + 30 < COLW, f"{t} too long for its column"
        cols.append(f'{mark}<text x="{x + 30}" y="{y + 16}" font-size="16" fill="{TEXT}">{escape(t)}</text>')
cols.append(f'<text x="1166" y="{TH - 22}" font-size="14" fill="{DIM}" text-anchor="end">* in progress</text>')
write("toolbox.svg", svg(1200, TH, "Toolbox. " + ". ".join(f"{g}: {', '.join(t)}" for g, t in GROUPS) + ". * = in progress",
                         panel(1200, TH) + "".join(cols)))

# ================================================================ FOOTER (original snowflake emblem for "Snowell")
arm = "M0 0V-54|M0 -18l-13 -13|M0 -18l13 -13|M0 -36l-10 -10|M0 -36l10 -10"
flake = "".join(f'<g transform="rotate({a})">' + "".join(f'<path d="{p}"/>' for p in arm.split("|")) + "</g>" for a in range(0, 360, 60))
footer = svg(1200, 200, "Footer: a glowing snowflake emblem and the signature Build secure systems, automate the boring, stay curious.",
             panel(1200, 200) + f'''
<g transform="translate(120 100)" fill="none" stroke="{CYAN}" stroke-width="4" stroke-linecap="round" filter="url(#glow)">
  <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="40s" repeatCount="indefinite" additive="sum"/>
  {flake}<circle r="9" stroke="{PURPLE}"/></g>
<text class="s" x="650" y="96" font-size="30" font-weight="700" fill="{TEXT}" text-anchor="middle" letter-spacing="1">Build Secure Systems  ·  Automate the Boring  ·  Stay Curious</text>
<text class="s" x="650" y="140" font-size="22" font-style="italic" fill="{PURPLE}" text-anchor="middle" filter="url(#glow)">Powered by curiosity and a lot of cloud energy.</text>''')
write("footer.svg", footer)
