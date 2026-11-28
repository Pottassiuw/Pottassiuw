#!/usr/bin/env python3
"""Gera as artes SVG do README a partir dos assets do Metapholio.

O GitHub exibe SVGs do README como <img>, e nesse modo o SVG não carrega
nada externo. Por isso as fontes (recortadas só nos glifos usados) e as
imagens entram embutidas em base64.

Uso:
    pip install fonttools brotli pillow
    python3 scripts/build-art.py ../Metapholio

Saída: assets/*.svg
"""
from __future__ import annotations

import base64
import io
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

INK = "#101c20"
PAPER = "#f4f3e9"
AQUA = "#73c9c5"
ROSE = "#ff3461"
ORANGE = "#ff9463"

# Cores das salas do Metapholio (src/data/portfolio.ts)
ACCENTS = {
    "sobre": ("#ff4054", INK),
    "trabalho": ("#e7cd90", INK),
    "projetos": ("#ff9463", INK),
    "laboratorio": ("#a6bd81", INK),
    "formacao": ("#c29dbf", INK),
    "contato": ("#9b2948", PAPER),
}


# ---------------------------------------------------------------- utilidades
def font_face(family: str, path: Path, text: str) -> str:
    """Recorta a fonte só com os glifos de `text` e devolve um @font-face."""
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    opts.name_IDs = []
    opts.notdef_outline = True
    font = TTFont(path)
    sub = subset.Subsetter(opts)
    sub.populate(text=text + " ·→")
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{b64}) format('woff2')}}"


def image_uri(img: Image.Image, quality: int = 70) -> str:
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def brush_path(meta: Path, n: int) -> str:
    raw = (meta / f"src/assets/brush/brush-{n}.svg").read_text()
    return re.search(r'd="([^"]+)"', raw).group(1)


def brush(meta: Path, n: int, x, y, w, h, fill, rotate=0.0, opacity=1.0) -> str:
    """Pincelada do Metapholio (viewBox 1000x200, esticável)."""
    cx, cy = x + w / 2, y + h / 2
    return (
        f'<g transform="rotate({rotate} {cx} {cy})" opacity="{opacity}">'
        f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 1000 200" preserveAspectRatio="none">'
        f'<path d="{brush_path(meta, n)}" fill="{fill}"/></svg></g>'
    )


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def smallcaps(word: str, big: float, small: float) -> str:
    """Versalete à moda do menu: primeira letra maior, resto em caixa-alta menor."""
    w = word.upper()
    return f'<tspan font-size="{big}">{esc(w[0])}</tspan><tspan font-size="{small}">{esc(w[1:])}</tspan>'


def write(name: str, svg: str) -> None:
    svg = re.sub(r">\s+<", "><", svg.strip())
    (OUT / name).write_text(svg + "\n")
    print(f"  {name:<24} {len(svg.encode()) / 1024:6.1f} KB")


# ---------------------------------------------------------------- header
def header(meta: Path) -> str:
    W, H = 1280, 440

    ground = Image.open(meta / "src/assets/ground/menu-ground.webp").convert("RGB")
    gh = int(ground.width * H / W)
    top = (ground.height - gh) // 2 + 60
    ground = ground.crop((0, top, ground.width, top + gh)).resize((W, H), Image.LANCZOS)

    # Melencolia I: o anjo, o quadrado mágico e o sino.
    eng = Image.open(meta / "public/images/melencolia-anjo.webp").convert("L")
    eng = eng.crop((300, 300, 1200, 1500))
    eng = ImageEnhance.Contrast(eng).enhance(1.25)
    ew = 500
    eng = eng.resize((ew, int(eng.height * ew / eng.width)), Image.LANCZOS)
    eh = eng.height

    bodoni_txt = "THIAGONASCIMENTO" + "T." + "PORTFÓLIOCOMPLETO" + "Portfólio completo"
    barlow_txt = (
        "DESENVOLVEDOR · SÃO JOSÉ DOS CAMPOS" "@POTTASSIUW" "EM EXPOSIÇÃO"
        "Projetos, estágios e o que ando estudando, sala por sala."
        "VISITAR O METAPHOLIO" "Gravura: A. Dürer, Melencolia I (1514), The Met — domínio público."
    )
    css = (
        font_face("Bodoni", meta / "src/assets/fonts/bodoni.ttf", bodoni_txt)
        + font_face("Barlow", meta / "src/assets/fonts/barlow.ttf", barlow_txt)
        + ".d{font-family:Bodoni,Georgia,serif;font-weight:900}"
        ".b{font-family:Barlow,'Arial Narrow',sans-serif;font-weight:500}"
        ".orb{transform-origin:640px 210px;animation:spin 90s linear infinite}"
        ".orb2{transform-origin:640px 210px;animation:spin 140s linear infinite reverse}"
        "@keyframes spin{to{transform:rotate(360deg)}}"
        "@media (prefers-reduced-motion:reduce){.orb,.orb2{animation:none}}"
    )

    name_shadow = f'<filter id="sh" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="5" dy="6" stdDeviation="0" flood-color="{INK}" flood-opacity=".55"/></filter>'

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"
  aria-label="Thiago Nascimento, desenvolvedor em São José dos Campos. Arte inspirada no portfólio Metapholio, com a gravura Melencolia I de Albrecht Dürer.">
<defs>
  <style>{css}</style>
  {name_shadow}
  <linearGradient id="tint" x1="0" x2="1" y1="0" y2="0">
    <stop offset="0" stop-color="#3f8f8c" stop-opacity=".7"/>
    <stop offset=".45" stop-color="{AQUA}" stop-opacity=".18"/>
    <stop offset="1" stop-color="#e79aa3" stop-opacity=".35"/>
  </linearGradient>
  <linearGradient id="fade" x1="0" x2="1" y1="0" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".22" stop-color="#fff" stop-opacity="1"/>
  </linearGradient>
  <mask id="engm"><rect x="{W-ew}" y="0" width="{ew}" height="{H}" fill="url(#fade)"/></mask>
  <clipPath id="frame"><rect width="{W}" height="{H}"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <image href="{image_uri(ground, 72)}" width="{W}" height="{H}"/>

  <g mask="url(#engm)" style="mix-blend-mode:multiply">
    <image href="{image_uri(eng, 62)}" x="{W-ew}" y="-165" width="{ew}" height="{eh}"/>
    <rect x="{W-ew}" y="0" width="{ew}" height="{H}" fill="url(#tint)"/>
  </g>

  <!-- órbitas, como no menu -->
  <g fill="none" stroke="{PAPER}" stroke-width="1" opacity=".55">
    <g class="orb"><ellipse cx="640" cy="210" rx="120" ry="44" transform="rotate(-24 640 210)"/>
      <circle cx="530" cy="250" r="3.5" fill="{PAPER}" stroke="none"/></g>
    <g class="orb2"><ellipse cx="640" cy="210" rx="78" ry="150" transform="rotate(30 640 210)" stroke="{ORANGE}" opacity=".9"/>
      <circle cx="700" cy="78" r="3" fill="{ROSE}" stroke="none"/></g>
  </g>

  <!-- selo -->
  <g transform="rotate(-4 76 64)">
    <rect x="48" y="36" width="56" height="56" fill="{PAPER}"/>
    <text x="76" y="78" text-anchor="middle" class="d" font-size="34" fill="{INK}">T.</text>
  </g>
  <text x="124" y="58" class="b" font-size="15" letter-spacing="3" fill="{PAPER}">DESENVOLVEDOR · SÃO JOSÉ DOS CAMPOS</text>
  <text x="124" y="82" class="b" font-size="14" letter-spacing="2.4" fill="{INK}" opacity=".7">@POTTASSIUW</text>

  <!-- nome, como dois itens do menu -->
  <text x="92" y="212" class="d" fill="{PAPER}" filter="url(#sh)" letter-spacing="-3"
        transform="rotate(-6 92 212)">{smallcaps("Thiago", 104, 80)}</text>

  {brush(meta, 2, 40, 238, 620, 128, ORANGE, rotate=-4)}
  <text x="84" y="334" class="d" fill="{INK}" letter-spacing="-3"
        transform="rotate(-4 84 334)">{smallcaps("Nascimento", 104, 80)}</text>

  <!-- cartão -->
  <g transform="rotate(-3 1050 360)">
    <rect x="884" y="292" width="340" height="122" fill="{INK}" transform="translate(6 6)" opacity=".35"/>
    <rect x="884" y="292" width="340" height="122" fill="{PAPER}"/>
    <rect x="884" y="268" width="128" height="22" fill="{INK}"/>
    <text x="896" y="284" class="b" font-size="12" letter-spacing="2" fill="{PAPER}">EM EXPOSIÇÃO</text>
    <text x="904" y="332" class="d" font-size="28" fill="{INK}">Portfólio completo</text>
    <text x="904" y="356" class="b" font-size="15" fill="{INK}" opacity=".8">Projetos, estágios e o que ando estudando, sala por sala.</text>
    <rect x="904" y="370" width="300" height="30" fill="{INK}"/>
    <text x="918" y="390" class="b" font-size="13" letter-spacing="2" fill="{PAPER}">VISITAR O METAPHOLIO</text>
    <text x="1188" y="391" class="b" font-size="16" fill="{PAPER}" text-anchor="end">→</text>
  </g>

  <text x="48" y="{H-18}" class="b" font-size="12" fill="{INK}" opacity=".65">Gravura: A. Dürer, Melencolia I (1514), The Met — domínio público.</text>
</g>
</svg>"""


# ---------------------------------------------------------------- placas de projeto
def plate(meta: Path, *, img: Image.Image, title: str, kicker: str, caption: str,
          accent: str, ground: str, title_size: int, aria: str, frame: bool) -> str:
    """Placa de sala do Metapholio: imagem à direita, título monumental vazando."""
    W, H = 1200, 400
    iw = 560 if frame else 690
    ih = int(img.height * iw / img.width)
    kw = 50 + len(kicker) * 13.6
    bodoni_txt = title.upper() + kicker
    barlow_txt = caption + "VER A SALA NO PORTFÓLIO"
    css = (
        font_face("Bodoni", meta / "src/assets/fonts/bodoni.ttf", bodoni_txt)
        + font_face("Barlow", meta / "src/assets/fonts/barlow.ttf", barlow_txt)
        + ".d{font-family:Bodoni,Georgia,serif;font-weight:900}"
        ".b{font-family:Barlow,'Arial Narrow',sans-serif;font-weight:500}"
    )
    if frame:  # captura de tela: entra como um quadro inclinado sobre o papel
        picture = f"""
  <g transform="rotate(2.5 {W-iw/2-40} {H/2})">
    <rect x="{W-iw-46}" y="{(H-ih)/2+14}" width="{iw}" height="{ih}" fill="{INK}" opacity=".35"/>
    <rect x="{W-iw-60}" y="{(H-ih)/2-4}" width="{iw+16}" height="{ih+16}" fill="{PAPER}"/>
    <image href="{image_uri(img, 74)}" x="{W-iw-52}" y="{(H-ih)/2+4}" width="{iw}" height="{ih}"/>
  </g>"""
    else:  # gravura: sangra para fora da borda direita
        picture = f'<image href="{image_uri(img, 70)}" x="{W-iw}" y="{(H-ih)/2}" width="{iw}" height="{ih}"/>'

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(aria)}">
<defs><style>{css}</style><clipPath id="c"><rect width="{W}" height="{H}"/></clipPath></defs>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="{ground}"/>
  {brush(meta, 3, -60, 250, 640, 210, INK, rotate=-3, opacity=.08)}
  {picture}
  <text x="36" y="{title_size*0.86}" class="d" font-size="{title_size}" letter-spacing="-4" fill="{PAPER}"
        stroke="{INK}" stroke-width="2" paint-order="stroke">{esc(title.upper())}</text>
  <g transform="rotate(-2 220 250)">
    <rect x="40" y="214" width="{kw}" height="58" fill="{INK}"/>
    <text x="58" y="252" class="d" font-size="25" fill="{PAPER}">{esc(kicker)}</text>
  </g>
  <rect x="44" y="300" width="6" height="56" fill="{accent}"/>
  <text x="64" y="324" class="b" font-size="19" fill="{INK}">{esc(caption)}</text>
  <text x="64" y="352" class="b" font-size="14" letter-spacing="2.4" fill="{INK}" opacity=".7">VER A SALA NO PORTFÓLIO →</text>
</g>
</svg>"""


# ---------------------------------------------------------------- divisórias
def divider(meta: Path, numeral: str, label: str, key: str, n: int) -> str:
    """Item de menu selecionado: numeral, palavra em versalete e a pincelada da sala."""
    fill, on = ACCENTS[key]
    css = (
        font_face("Bodoni", meta / "src/assets/fonts/bodoni.ttf", numeral + label.upper())
        + ".d{font-family:Bodoni,Georgia,serif;font-weight:900}"
    )
    bw = 150 + 22 * len(numeral) + 40 * len(label)
    W, H = bw + 12, 96
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(label)}">
<defs><style>{css}</style></defs>
{brush(meta, n, 0, 8, bw, 84, fill, rotate=-1.6)}
<g transform="rotate(-1.6 {bw/2} 50)">
  <text x="26" y="68" class="d" font-size="34" fill="{on}" opacity=".75">{esc(numeral)}</text>
  <text x="{40 + 22*len(numeral)}" y="70" class="d" fill="{on}" letter-spacing="-1">{smallcaps(label, 52, 40)}</text>
</g>
</svg>"""


# ---------------------------------------------------------------- main
def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    meta = Path(sys.argv[1]).resolve()
    OUT.mkdir(exist_ok=True)
    print("assets/")
    write("header.svg", header(meta))

    cidade = Image.open(meta / "public/images/helios/cidade.webp").convert("RGB")
    cidade = cidade.resize((760, int(cidade.height * 760 / cidade.width)), Image.LANCZOS)
    write("plate-helios.svg", plate(
        meta, img=cidade, title="Helios", kicker="Planejamento de manutenção · EDP",
        caption="A carteira de manutenção saiu da planilha.", accent="#28ff52",
        ground="#e7cd90", title_size=150, frame=False,
        aria="Helios — planejamento de manutenção na EDP. Gravura alegórica de uma cidade com a rede elétrica.",
    ))

    shot = Image.open(meta / "public/images/demos/api-altave/01.webp").convert("RGB")
    write("plate-altave.svg", plate(
        meta, img=shot, title="Altave", kicker="Ordens de serviço · API FATEC",
        caption="Cada ordem de serviço, do chamado ao encerramento.", accent=ORANGE,
        ground="#ffb58f", title_size=128, frame=True,
        aria="Ordens de serviço para a Altave — tela de tickets com filtros, prazo de SLA e prioridade (dados fictícios).",
    ))

    sections = [
        ("I", "Sobre", "sobre", 1),
        ("II", "Trabalho", "trabalho", 2),
        ("III", "Projetos", "projetos", 3),
        ("IV", "Laboratório", "laboratorio", 1),
        ("V", "Formação", "formacao", 2),
        ("VI", "Contato", "contato", 3),
    ]
    for numeral, label, key, n in sections:
        write(f"sec-{key}.svg", divider(meta, numeral, label, key, n))


if __name__ == "__main__":
    main()
