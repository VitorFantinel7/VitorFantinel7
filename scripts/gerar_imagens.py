"""Gera as imagens do perfil (assets/pt e assets/en) a partir de dados.json.

Uso: pip install -r scripts/requirements.txt && python scripts/gerar_imagens.py
O texto vira contorno para a fonte aparecer igual em qualquer aparelho.
"""

import json
import re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "scripts/fontes/Archivo.ttf"
ICONES = RAIZ / "scripts/icones"
DADOS = json.loads((RAIZ / "dados.json").read_text(encoding="utf-8"))
INGLES = json.loads((RAIZ / "scripts/ingles.json").read_text(encoding="utf-8"))
idioma = "pt"


def tr(texto):
    """Devolve o texto no idioma atual; sem tradução, mantém o original."""
    return INGLES.get(texto, texto) if idioma == "en" else texto


def carregar_fonte(**a):
    t = inst(TTFont(FONTE), a)
    return t, t.getGlyphSet(), t.getBestCmap(), t["head"].unitsPerEm


FONTES = {
    "d": carregar_fonte(wdth=116, wght=680),
    "t": carregar_fonte(wdth=100, wght=430),
    "b": carregar_fonte(wdth=102, wght=620),
}


def largura(s, z, f="t"):
    s = tr(s)
    t, gs, cm, u = FONTES[f]
    return sum(gs[cm[ord(c)]].width for c in s) * z / u


def texto(x, y, s, z=16, c="#F3F5F8", f="t", a="s", ex=""):
    s = tr(s)
    t, gs, cm, u = FONTES[f]
    k = z / u
    if a == "m":
        x -= largura(s, z, f) / 2
    if a == "e":
        x -= largura(s, z, f)
    o = ""
    ax = 0
    for ch in s:
        g = cm[ord(ch)]
        i = f"{f}{ord(ch)}"
        if ch != " ":
            if i not in GLIFOS:
                p = SVGPathPen(gs, ntos=lambda v: str(round(v)))
                gs[g].draw(p)
                GLIFOS[i] = p.getCommands()
            o += f'<use href="#{i}" x="{round(ax)}"/>'
        ax += gs[g].width
    return (
        f'<g fill="{c}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" {ex}>{o}</g>'
    )


GLIFOS = {}


def definicoes(b):
    return (
        "<defs>"
        + "".join(
            f'<path id="{i}" d="{GLIFOS[i]}"/>'
            for i in sorted(set(re.findall(r'href="#(\w+)"', b)))
        )
        + "</defs>"
    )


def paragrafo(x, y, s, z, w, c=None, f="t", lh=1.45):
    o = ""
    line = ""
    for q in tr(s).split():
        n = (line + " " + q).strip()
        if largura(n, z, f) > w and line:
            o += texto(x, y, line, z, c, f)
            y += z * lh
            line = q
        else:
            line = n
    return o + texto(x, y, line, z, c, f), y


FUNDO, PAINEL, LINHA, TEXTO, SUAVE, CORAL, AZUL = (
    "#0C0F14",
    "#141922",
    "#2A323F",
    "#F3F5F8",
    "#A3ADBB",
    "#FF7D5C",
    "#7FB2FF",
)


def retangulo(x, y, w, h, r=10, fill=PAINEL, st=LINHA, ex=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{st}" {ex}/>'


def icone(n, x, y, z, c=TEXTO):
    d = re.search(r' d="([^"]+)"|<path d="([^"]+)"', (ICONES / f"{n}.svg").read_text())
    d = d[1] or d[2]
    return f'<path transform="translate({x} {y}) scale({z / 24})" fill="{c}" d="{d}"/>'


def salvar(name, w, h, body, css="", title=""):
    title = tr(title)
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title><style>{css}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{definicoes(body)}{retangulo(0.5, 0.5, w - 1, h - 1, 16, FUNDO, LINHA)}{body}</svg>'''
    pasta = RAIZ / "assets" / idioma
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / f"{name}.svg").write_text(s, encoding="utf-8")


ENTRADA = "@keyframes in{from{opacity:0;transform:translateY(10px)}}.i{animation:in .7s cubic-bezier(.2,.7,.2,1) both}.i2{animation-delay:.12s}.i3{animation-delay:.24s}"
# ---------- abertura
ETAPAS = [
    ("Requisição", "HTTPS"),
    ("Sessão", "JWT em cookie"),
    ("Assinatura", "ativa ou 402"),
    ("Transação", "tenant definido"),
]


def abertura(celular):
    W, altura = (400, 770) if celular else (860, 486)
    css = ENTRADA
    o = ""
    X = 28 if celular else 40
    o += '<g class="i">' + texto(X, 58 if celular else 64, "Olá, eu sou", 18, SUAVE) + "</g>"
    o += (
        '<g class="i i2">'
        + texto(X - 2, 106 if celular else 128, "Vitor Fantinel", 44 if celular else 68, TEXTO, "d")
        + "</g>"
    )
    if celular:
        o += (
            '<g class="i i3">'
            + texto(X, 142, "Backend e arquitetura", 20, TEXTO)
            + texto(X, 168, "de sistemas SaaS", 20, TEXTO)
            + "</g>"
        )
    else:
        o += (
            '<g class="i i3">'
            + texto(X, 168, "Backend e arquitetura de sistemas SaaS", 23, TEXTO)
            + "</g>"
        )
    for i, (n, s) in enumerate(ETAPAS):
        if celular:
            x, y, w, h = 28, 206 + i * 66, 344, 48
        else:
            x, y, w, h = 40 + i * 146, 262, 124, 72
        if celular:
            o += f'<path d="M50 {y + 48}v18" stroke="{LINHA}" stroke-width="2"/>'
        else:
            o += f'<path d="M{x + w} {y + 36}h22" stroke="{LINHA}" stroke-width="2"/>'
        o += retangulo(x, y, w, h)
        for k, c in enumerate((CORAL, AZUL)):
            st = k * 50 + 3 + i * 6
            css += f"@keyframes n{k}{i}{{0%,{st}%{{opacity:0}}{st + 2}%,{k * 50 + 42}%{{opacity:1}}{k * 50 + 46}%,100%{{opacity:0}}}}.n{k}{i}{{animation:n{k}{i} 11s linear infinite;opacity:{1 - k}}}"
            o += retangulo(x, y, w, h, 10, "none", c, f'stroke-width="1.6" class="n{k}{i}"')
        if celular:
            o += texto(x + 16, y + 30, n, 16, TEXTO, "b") + texto(
                x + w - 16, y + 30, s, 13, SUAVE, "t", "e"
            )
        else:
            o += texto(x + 14, y + 31, n, 16, TEXTO, "b") + texto(x + 14, y + 53, s, 13, SUAVE)
    dx, dy, dw, dh = (28, 470, 344, 206) if celular else (624, 206, 196, 184)
    o += (
        retangulo(dx, dy, dw, dh)
        + icone("postgresql", dx + 14, dy + 13, 20)
        + texto(dx + 42, dy + 28, "PostgreSQL", 16, TEXTO, "b")
    )
    own = [0, 1, 1, 0, 1, 0]
    lh = 24 if celular else 21
    for r in range(6):
        y = dy + 48 + r * lh
        c = (CORAL, AZUL)[own[r]]
        g = lambda col: (
            f'<rect x="{dx + 14}" y="{y}" width="{dw - 28}" height="{lh - 6}" rx="4" fill="{col}" fill-opacity=".2"/><circle cx="{dx + 25}" cy="{y + (lh - 6) / 2}" r="3.5" fill="{col}"/>'
            + "".join(
                f'<rect x="{dx + 38 + q * (dw - 60) / 3}" y="{y + (lh - 6) / 2 - 2}" width="{(dw - 60) / 3 - [10, 22, 14][(q + r) % 3]}" height="4" rx="2" fill="{col}"/>'
                for q in range(3)
            )
        )
        o += f'<g opacity=".55">{g("#4A5566")}</g><g class="d{own[r]}">{g(c)}</g>'
    for k in (0, 1):
        css += f"@keyframes d{k}{{0%,{k * 50 + 28}%{{opacity:0}}{k * 50 + 31}%,{k * 50 + 42}%{{opacity:1}}{k * 50 + 46}%,100%{{opacity:0}}}}.d{k}{{animation:d{k} 11s linear infinite;opacity:{1 - k}}}"
    # pontos que percorrem as ligações entre as etapas
    for k, c in enumerate((CORAL, AZUL)):
        if celular:
            x0, y0 = 50, 206
            mv = [(0, i * 66 - 9) for i in range(1, 4)] + [(0, 4 * 66 - 9)]
        else:
            x0, y0 = 40, 298
            mv = [(i * 146 - 11, 0) for i in range(1, 5)]
        fr = ""
        for i, (mx, my) in enumerate(mv):
            st = k * 50 + 5.5 + i * 6
            q = 6 if celular else 9
            a = (mx - q * (not celular), my - q * celular)
            b = (mx + q * (not celular), my + q * celular)
            fr += f"{st - 0.1}%{{opacity:0;transform:translate({a[0]}px,{a[1]}px)}}{st}%{{opacity:1;transform:translate({a[0]}px,{a[1]}px)}}{st + 3}%{{opacity:1;transform:translate({b[0]}px,{b[1]}px)}}{st + 3.1}%{{opacity:0;transform:translate({b[0]}px,{b[1]}px)}}"
        css += f"@keyframes p{k}{{0%{{opacity:0}}{fr}100%{{opacity:0}}}}.p{k}{{animation:p{k} 11s linear infinite;opacity:0}}"
        o += f'<circle class="p{k}" cx="{x0}" cy="{y0}" r="4.5" fill="{c}"/>'
    cy = 712 if celular else 372
    if celular:
        o += (
            f'<circle cx="33" cy="{cy - 5}" r="5" fill="{CORAL}"/>'
            + texto(46, cy, "Empresa A", 14, TEXTO)
            + f'<circle cx="137" cy="{cy - 5}" r="5" fill="{AZUL}"/>'
            + texto(150, cy, "Empresa B", 14, TEXTO)
        )
        o += texto(28, 740, "Cada uma só lê as próprias linhas.", 14, SUAVE)
    else:
        o += (
            f'<circle cx="46" cy="{cy - 5}" r="5" fill="{CORAL}"/>'
            + texto(59, cy, "Empresa A", 14, TEXTO)
            + f'<circle cx="150" cy="{cy - 5}" r="5" fill="{AZUL}"/>'
            + texto(163, cy, "Empresa B", 14, TEXTO)
        )
        o += f'<path d="M40 418H820" stroke="{LINHA}"/>' + texto(
            40,
            450,
            "O caminho de uma requisição no Fideliza: cada empresa só lê as próprias linhas.",
            15,
            SUAVE,
        )
    salvar(
        "hero-mobile" if celular else "hero",
        W,
        altura,
        o,
        css,
        "Vitor Fantinel, backend e arquitetura de sistemas SaaS",
    )


# ---------- cenas animadas dos projetos, em 300x220
def cena_selos():
    o = (
        retangulo(0, 0, 300, 220, 14, PAINEL)
        + texto(20, 36, "Café Aurora", 17, TEXTO, "b")
        + texto(280, 36, "cartão de selos", 13, SUAVE, "t", "e")
    )
    css = ""
    for i in range(10):
        x = 42 + (i % 5) * 54
        y = 86 + (i // 5) * 56
        o += f'<circle cx="{x}" cy="{y}" r="20" fill="none" stroke="#465163" stroke-width="1.5" stroke-dasharray="3 4"/>'
        s = 4 + i * 7
        css += f"@keyframes s{i}{{0%,{s}%{{opacity:0;transform:scale(1.5)}}{s + 3}%,92%{{opacity:1;transform:scale(1)}}97%,100%{{opacity:0;transform:scale(1)}}}}.s{i}{{animation:s{i} 9s ease-out infinite;transform-box:fill-box;transform-origin:center}}"
        o += f'<g class="s{i}"><circle cx="{x}" cy="{y}" r="20" fill="{CORAL}"/><path d="M{x - 7} {y}l5 5 9-10" fill="none" stroke="{FUNDO}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>'
    css += "@keyframes w{0%,74%{opacity:0}78%,92%{opacity:1}97%,100%{opacity:0}}.w{animation:w 9s linear infinite}@keyframes v{0%,72%{opacity:1}75%,95%{opacity:0}100%{opacity:1}}.v{animation:v 9s linear infinite;opacity:0}"
    return o + '<g class="v">' + texto(
        150, 198, "10 selos valem um prêmio", 14, SUAVE, "t", "m"
    ) + '</g><g class="w">' + texto(150, 198, "Prêmio liberado", 16, TEXTO, "b", "m") + "</g>", css


def cena_kanban():
    o = ""
    css = "@keyframes k{0%,18%{transform:none}30%,52%{transform:translate(101px,0)}64%,88%{transform:translate(202px,0)}96%,100%{transform:translate(202px,0);opacity:0}}.k{animation:k 9s cubic-bezier(.5,0,.2,1) infinite}"
    for i, n in enumerate(("A fazer", "Fazendo", "Pronto")):
        x = i * 101
        o += retangulo(x, 0, 98, 220, 12, PAINEL) + texto(x + 12, 28, n, 14, TEXTO, "b")
        for j in range([2, 1, 1][i]):
            y = 106 + j * 54
            o += (
                retangulo(x + 8, y, 82, 46, 8, "#1D2430")
                + f'<rect x="{x + 17}" y="{y + 13}" width="{[54, 40, 48][(i + j) % 3]}" height="5" rx="2.5" fill="#66748A"/><rect x="{x + 17}" y="{y + 26}" width="30" height="5" rx="2.5" fill="#465163"/>'
            )
    return (
        o
        + f'<g class="k">{retangulo(8, 44, 82, 54, 8, "#22304A", AZUL)}<rect x="17" y="58" width="56" height="5" rx="2.5" fill="{TEXTO}"/><rect x="17" y="74" width="34" height="8" rx="4" fill="{AZUL}"/></g>',
        css,
    )


def cena_transferencia():
    o = ""
    css = "@keyframes a{0%,22%{opacity:1}26%,92%{opacity:0}97%,100%{opacity:1}}@keyframes z{0%,46%{opacity:0}50%,92%{opacity:1}97%,100%{opacity:0}}@keyframes m{0%,18%{opacity:0;transform:none}22%{opacity:1;transform:none}46%{opacity:1;transform:translateY(74px)}50%,100%{opacity:0;transform:translateY(74px)}}@keyframes f{0%,22%{opacity:0}26%,92%{opacity:1}97%,100%{opacity:0}}@keyframes h{0%,46%{opacity:1}50%,92%{opacity:0}97%,100%{opacity:1}}.a{animation:a 8s linear infinite}.f{animation:f 8s linear infinite}.z{animation:z 8s linear infinite}.h{animation:h 8s linear infinite;opacity:0}.a{opacity:0}.m{animation:m 8s ease-in-out infinite;opacity:0}"
    for y, n, s, b, c, c0, c1 in (
        (0, "João", "pagador", "1.000", "900", "a", "f"),
        (150, "Maria", "recebedora", "500", "600", "h", "z"),
    ):
        o += (
            retangulo(0, y, 300, 70, 12, PAINEL)
            + texto(18, y + 31, n, 17, TEXTO, "b")
            + texto(18, y + 52, s, 13, SUAVE)
        )
        o += (
            f'<g class="{c0}">'
            + texto(282, y + 43, "R$ " + b, 20, TEXTO, "b", "e")
            + f'</g><g class="{c1}">'
            + texto(282, y + 43, "R$ " + c, 20, CORAL if y == 0 else AZUL, "b", "e")
            + "</g>"
        )
    o += f'<path d="M40 70V150" stroke="{LINHA}" stroke-width="2" stroke-dasharray="4 5"/>'
    o += texto(62, 115, "uma transação: tudo ou nada", 14, SUAVE)
    return o + f'<circle class="m" cx="40" cy="73" r="6" fill="{TEXTO}"/>', css


def cartao(name, title, desc, facts, icons, vis, celular):
    v, css = vis()
    W = 400 if celular else 860
    X = 28 if celular else 40
    tw = 344 if celular else 420
    o = texto(X - 1, 66, title, 30 if celular else 34, TEXTO, "d")
    p, y = paragrafo(X, 100, desc, 16, tw, SUAVE)
    o += p
    y += 34
    for f in facts:
        o += f'<circle cx="{X + 3}" cy="{y - 5}" r="2.5" fill="{SUAVE}"/>'
        q, y = paragrafo(X + 16, y, f, 15, tw - 16, TEXTO)
        o += q
        y += 26
    y += 6
    for i, n in enumerate(icons):
        o += icone(n, X + i * 36, y, 22, SUAVE)
    y += 22
    if celular:
        o += f'<g transform="translate(50 {y + 30})">{v}</g>'
        altura = y + 30 + 220 + 32
    else:
        altura = max(y + 38, 292)
        o += f'<g transform="translate(520 {(altura - 220) / 2})">{v}</g>'
    salvar(name + ("-mobile" if celular else ""), W, round(altura), o, css, title)


PROJETOS = [
    (
        "fideliza",
        "Fideliza",
        "Cartão fidelidade digital para pequenos negócios, sem app e sem criar conta para o cliente final.",
        [
            "Isolamento entre empresas garantido pelo banco (RLS)",
            "Histórico imutável de selos, pontos e resgates",
            "Testes de isolamento e deploy automatizado",
        ],
        [
            "typescript",
            "nodedotjs",
            "fastify",
            "postgresql",
            "prisma",
            "redis",
            "nextdotjs",
            "docker",
        ],
        cena_selos,
    ),
    (
        "saas-agency",
        "SaaS Agency",
        "Gestão para agências: clientes, contratos, projetos, tarefas e financeiro em um só lugar.",
        [
            "Um contrato gera projetos e receitas de toda a vigência",
            "Permissões por módulo e ação, negadas por padrão",
            "Etapas do kanban configuráveis por empresa",
        ],
        ["nodedotjs", "express", "postgresql", "react", "vite", "nginx"],
        cena_kanban,
    ),
    (
        "picpay",
        "PicPay Simplificado",
        "API de transferências feita como desafio técnico, com código aberto para leitura.",
        [
            "Débito e crédito na mesma transação do banco",
            "Autorizador externo e notificação assíncrona",
            "Testes unitários e de integração",
        ],
        ["nodedotjs", "express", "prisma", "postgresql", "docker", "jest"],
        cena_transferencia,
    ),
]
# ---------- tecnologias
GRUPOS = [
    (
        "API",
        [
            ("nodedotjs", "Node.js"),
            ("typescript", "TypeScript"),
            ("fastify", "Fastify"),
            ("express", "Express"),
        ],
    ),
    ("Dados", [("postgresql", "PostgreSQL"), ("prisma", "Prisma"), ("redis", "Redis")]),
    ("Interface", [("react", "React"), ("nextdotjs", "Next.js"), ("vite", "Vite")]),
    (
        "Operação",
        [
            ("docker", "Docker"),
            ("nginx", "Nginx"),
            ("githubactions", "GitHub Actions"),
            ("linux", "Linux"),
        ],
    ),
]


def tecnologias(celular):
    o = ""
    c = 2 if celular else 4
    cw = 172 if celular else 198
    X = 28 if celular else 40
    for i, (g, it) in enumerate(GRUPOS):
        x = X + (i % c) * cw
        y = 52 + (i // c) * 206
        if i % c:
            o += f'<path d="M{x - (18 if celular else 22)} {y - 16}v{170}" stroke="{LINHA}"/>'
        o += texto(x, y, g, 18, TEXTO, "b")
        for j, (n, l) in enumerate(it):
            o += icone(n, x, y + 22 + j * 34, 20, CORAL if i == 0 else TEXTO) + texto(
                x + 32, y + 38 + j * 34, l, 16, TEXTO if i == 0 else SUAVE
            )
    salvar(
        "stack" + ("-mobile" if celular else ""),
        400 if celular else 860,
        430 if celular else 224,
        o,
        "",
        "Tecnologias",
    )


# ---------- números
CORES = {"TypeScript": CORAL, "JavaScript": AZUL, "SQL": "#E8EBF0"}


def linguagens():
    d = DADOS["linguagens"]
    p = [(n, d.get(n, 0), c) for n, c in CORES.items()]
    return p + [("Outras", sum(d.values()) - sum(x[1] for x in p), "#66748A")]


def percentual(v):
    t = f"{v * 100:.1f}%"
    return t if idioma == "en" else t.replace(".", ",")


def numeros(celular):
    W = 400 if celular else 860
    X = 28 if celular else 40
    w = 344 if celular else 350
    langs = linguagens()
    meses = DADOS["commits_por_mes"]
    totais = [m["total"] for m in meses]
    tot = sum(l[1] for l in langs)
    css = "@keyframes g{from{transform:scaleY(0)}}.g{animation:g .9s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box;transform-origin:bottom}"
    o = texto(X, 54, "Linguagens dos projetos em destaque", 17, TEXTO, "b")
    x = X
    for n, v, c in langs:
        q = max(3, v / tot * (w - 9))
        o += f'<rect x="{x:.1f}" y="78" width="{q:.1f}" height="14" rx="3" fill="{c}"/>'
        x += q + 3
    for i, (n, v, c) in enumerate(langs):
        a = X + (i % 2) * (w / 2)
        b = 128 + (i // 2) * 34
        o += (
            f'<circle cx="{a + 5}" cy="{b - 5}" r="5" fill="{c}"/>'
            + texto(a + 18, b, n, 15, TEXTO)
            + texto(a + w / 2 - 20, b, percentual(v / tot), 15, SUAVE, "t", "e")
        )
    gx, gy = (28, 270) if celular else (460, 54)
    gw = 344 if celular else 360
    o += texto(gx, gy, "Commits nos últimos 12 meses", 17, TEXTO, "b")
    base = gy + 146
    bw = gw / 12
    maior = max(max(totais), 1)
    pico = totais.index(max(totais))
    for i, v in enumerate(totais):
        h = max(2, v / maior * 92)
        o += f'<rect class="g" style="animation-delay:{i * 0.05:.2f}s" x="{gx + i * bw + 3:.1f}" y="{base - h:.1f}" width="{bw - 6:.1f}" height="{h:.1f}" rx="3" fill="{CORAL if i == pico else "#56657C"}"/>'
        o += texto(
            gx + i * bw + bw / 2,
            base + 20,
            "JFMAMJJASOND"[int(meses[i]["mes"][5:]) - 1],
            13,
            SUAVE,
            "t",
            "m",
        )
        if i == pico:
            o += texto(gx + i * bw + bw / 2, base - h - 8, str(v), 14, TEXTO, "b", "m")
    o += texto(gx, gy + 190, "Inclui repositórios privados.", 13, SUAVE)
    salvar(
        "numeros" + ("-mobile" if celular else ""),
        W,
        486 if celular else 272,
        o,
        css,
        "Linguagens e commits por mês",
    )


def botao(name, l, main):
    w = round(largura(l, 15, "b") + 40)
    t = texto(20, 25.5, l, 15, FUNDO if main else TEXTO, "b")
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 40" width="{w}" height="40" role="img"><title>{l}</title>{retangulo(0.5, 0.5, w - 1, 39, 10, CORAL if main else PAINEL, CORAL if main else LINHA)}{definicoes(t)}{t}</svg>'
    pasta = RAIZ / "assets" / idioma
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / f"{name}.svg").write_text(s, encoding="utf-8")


def main():
    global idioma
    for idioma in ("pt", "en"):
        for m in (False, True):
            abertura(m)
            tecnologias(m)
            numeros(m)
            for c in PROJETOS:
                cartao(*c, m)
        botao("btn-linkedin", "LinkedIn", True)
        botao("btn-synduo", "Synduo", False)


if __name__ == "__main__":
    main()
