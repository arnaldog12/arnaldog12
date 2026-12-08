"""Draws the README cards (stats, languages, monthly activity) as SVG, with no external service.

Runs in GitHub Actions (snake.yml) and writes to assets/.
"""
import json
import os
import urllib.request
from collections import OrderedDict
from datetime import date

USER = os.environ.get("GITHUB_USER", "arnaldog12")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.environ.get("OUT_DIR", "assets")

# Profile palette
BG, BORDER, TEXT, MUTED, ACC, ACC_SOFT = "#0b1733", "#2c4070", "#c9d1d9", "#94a2bb", "#8fa8d3", "#d3dbe8"
FONT = "font-family=\"Segoe UI, Ubuntu, Helvetica, Arial, sans-serif\""
MESES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Cores das linguagens (as mesmas que o GitHub usa)
LANG_COLORS = {
    "Python": "#3572A5", "Jupyter Notebook": "#DA5B0B", "R": "#198CE7", "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6", "HTML": "#e34c26", "CSS": "#663399", "C++": "#f34b7d", "C": "#555555",
    "Java": "#b07219", "Shell": "#89e051", "SQL": "#e38c00", "PLpgSQL": "#336790", "Dockerfile": "#384d54", "CMake": "#DA3434",
}


NOMES_CURTOS = {"Jupyter Notebook": "Jupyter"}
LANG_COLORS["Jupyter"] = LANG_COLORS["Jupyter Notebook"]


def api(url, payload=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "cards-readme"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def contribuicoes_por_dia():
    """Contribuições do último ano (inclui as privadas, se o perfil permitir)."""
    q = """query($login:String!){ user(login:$login){ contributionsCollection{
             contributionCalendar{ weeks{ contributionDays{ date contributionCount }}}}}}"""
    res = api("https://api.github.com/graphql", {"query": q, "variables": {"login": USER}})
    semanas = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in semanas for d in w["contributionDays"]}


def repos():
    """Own public repositories, forks left out."""
    out, page = [], 1
    while True:
        lote = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&page={page}")
        out += [r for r in lote if not r.get("fork") and not r.get("private")]
        if len(lote) < 100:
            return out
        page += 1


def numeros():
    q = """query($login:String!){ user(login:$login){ followers{totalCount} pullRequests{totalCount}
             contributionsCollection{ totalCommitContributions }}}"""
    u = api("https://api.github.com/graphql", {"query": q, "variables": {"login": USER}})["data"]["user"]
    return (u["followers"]["totalCount"], u["contributionsCollection"]["totalCommitContributions"],
            u["pullRequests"]["totalCount"])


def por_mes(dias):
    """Agrupa as contribuições nos últimos 12 meses (o mês atual por último)."""
    hoje = date.today()
    meses = OrderedDict()
    for i in range(11, -1, -1):
        m, a = hoje.month - i, hoje.year
        while m <= 0:
            m, a = m + 12, a - 1
        meses[(a, m)] = 0
    for d, n in dias.items():
        a, m = int(d[:4]), int(d[5:7])
        if (a, m) in meses:
            meses[(a, m)] += n
    return meses


def card_atividade(meses):
    w, h = 900, 260
    left, right, top, bottom = 50, 25, 62, 40
    cw, ch = w - left - right, h - top - bottom
    maximo = max(max(meses.values()), 1)
    total = sum(meses.values())
    n = len(meses)
    slot = cw / n
    bw = slot * 0.56
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="Contributions per month: {total}">',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="8" fill="{BG}" stroke="{BORDER}"/>',
        f'<text x="{left}" y="36" {FONT} font-size="18" font-weight="600" fill="{ACC}">GitHub activity</text>',
        f'<text x="{w-right}" y="36" {FONT} font-size="13" fill="{MUTED}" text-anchor="end">'
        f'{total} contributions in the last 12 months</text>',
    ]
    # linhas de grade
    for frac in (0, 0.5, 1):
        y = top + ch - ch * frac
        partes.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w-right}" y2="{y:.1f}" stroke="{BORDER}" stroke-dasharray="3 4"/>')
        partes.append(f'<text x="{left-10}" y="{y+4:.1f}" {FONT} font-size="11" fill="{MUTED}" text-anchor="end">'
                      f'{round(maximo*frac)}</text>')
    for i, ((a, m), v) in enumerate(meses.items()):
        x = left + i * slot + (slot - bw) / 2
        bh = ch * v / maximo
        y = top + ch - bh
        cor = ACC if v else BORDER
        if v:
            partes.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{max(bh,2):.1f}" rx="4" fill="{cor}">'
                          f'<title>{MESES[m-1]}/{a}: {v}</title></rect>')
            partes.append(f'<text x="{x+bw/2:.1f}" y="{y-6:.1f}" {FONT} font-size="11" fill="{ACC_SOFT}" '
                          f'text-anchor="middle">{v}</text>')
        else:
            partes.append(f'<rect x="{x:.1f}" y="{top+ch-2:.1f}" width="{bw:.1f}" height="2" rx="1" fill="{cor}"/>')
        rotulo = MESES[m - 1] + (f" {str(a)[2:]}" if m == 1 or i == 0 else "")
        partes.append(f'<text x="{x+bw/2:.1f}" y="{h-16}" {FONT} font-size="12" fill="{MUTED}" '
                      f'text-anchor="middle">{rotulo}</text>')
    partes.append("</svg>")
    return "\n".join(partes)


def moldura(titulo):
    w, h = 440, 195
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{titulo}">',
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="8" fill="{BG}" stroke="{BORDER}"/>',
            f'<text x="25" y="38" {FONT} font-size="18" font-weight="600" fill="{ACC}">{titulo}</text>']


def card_numeros(linhas):
    p = moldura("GitHub stats")
    for i, (nome, v) in enumerate(linhas):
        y = 70 + i * 26
        p.append(f'<rect x="25" y="{y-9}" width="9" height="9" fill="{ACC}"/>'
                 f'<text x="46" y="{y}" {FONT} font-size="14" fill="{TEXT}">{nome}</text>'
                 f'<text x="415" y="{y}" {FONT} font-size="14" font-weight="600" fill="{ACC_SOFT}" text-anchor="end">{v:,}</text>')
    return "\n".join(p + ["</svg>"])


def card_linguagens(lista, max_itens=5):
    """Counts repositories by main language."""
    cont = {}
    for r in lista:
        if r.get("language"):
            nome = NOMES_CURTOS.get(r["language"], r["language"])
            cont[nome] = cont.get(nome, 0) + 1
    itens = sorted(cont.items(), key=lambda kv: -kv[1])
    if len(itens) > max_itens:
        itens = itens[:max_itens] + [("Other", sum(v for _, v in itens[max_itens:]))]
    total = sum(v for _, v in itens) or 1
    p = moldura("Repositories by main language")
    p.append('<clipPath id="c"><rect x="25" y="58" width="390" height="12" rx="3"/></clipPath><g clip-path="url(#c)">')
    x = 25.0
    for nome, v in itens:
        lw = 390 * v / total
        p.append(f'<rect x="{x:.2f}" y="58" width="{lw+.5:.2f}" height="12" fill="{LANG_COLORS.get(nome, MUTED)}"/>')
        x += lw
    p.append("</g>")
    for i, (nome, v) in enumerate(itens):
        lx, ly = 25 + i % 2 * 200, 104 + i // 2 * 30
        p.append(f'<rect x="{lx}" y="{ly-10}" width="10" height="10" fill="{LANG_COLORS.get(nome, MUTED)}"/>'
                 f'<text x="{lx+18}" y="{ly}" {FONT} font-size="14" fill="{TEXT}">{nome} <tspan fill="{MUTED}">{v}</tspan></text>')
    return "\n".join(p + ["</svg>"])


def main():
    lista, (seguidores, commits, prs) = repos(), numeros()
    cards = {
        "stats": card_numeros([("Stars earned", sum(r["stargazers_count"] for r in lista)),
                               ("Forks", sum(r["forks_count"] for r in lista)), ("Followers", seguidores),
                               ("Commits (last year)", commits), ("Pull requests", prs)]),
        "languages": card_linguagens(lista),
        "activity": card_atividade(por_mes(contribuicoes_por_dia())),
    }
    for nome, svg in cards.items():
        with open(os.path.join(OUT, f"card-{nome}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)


if __name__ == "__main__":
    main()
