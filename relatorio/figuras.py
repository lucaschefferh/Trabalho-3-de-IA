"""Gera as figuras do relatório: barras de regras por família, fluxo de inferência
e montagens com os prints do Expert SINTA."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import carregar as c  # noqa: E402

FIG = Path(__file__).with_name("figuras")
PRINTS = c.RAIZ / "entrega" / "prints"
FIG.mkdir(exist_ok=True)

# Paleta de uma série (dataviz: sequencial, um matiz; texto em tinta de texto, nunca na cor da série)
AZUL, TEXTO, TEXTO2, GRADE, SUPERFICIE = "#257de0", "#191919", "#666666", "#e6e6e6", "#ffffff"
plt.rcParams.update({
    "font.family": "Liberation Sans", "text.color": TEXTO, "axes.labelcolor": TEXTO2,
    "xtick.color": TEXTO2, "ytick.color": TEXTO, "figure.facecolor": SUPERFICIE,
    "axes.facecolor": SUPERFICIE, "savefig.facecolor": SUPERFICIE,
})


def barras(dados, titulo, arquivo, altura_barra=0.34):
    """Barras horizontais, ordem decrescente, valor no fim de cada barra."""
    dados = sorted(dados, key=lambda d: d[1])
    fig, ax = plt.subplots(figsize=(6.4, 0.9 + altura_barra * len(dados)))
    ys = range(len(dados))
    ax.barh(list(ys), [v for _, v in dados], height=0.62, color=AZUL, zorder=3)
    ax.set_yticks(list(ys), [r for r, _ in dados], fontsize=8.5)
    mx = max(v for _, v in dados)
    for y, (_, v) in zip(ys, dados):
        ax.text(v + mx * 0.012, y, f"{v:,}".replace(",", "."), va="center", fontsize=8.5, color=TEXTO)
    ax.set_xlim(0, mx * 1.13)
    ax.xaxis.grid(True, color=GRADE, linewidth=0.7, zorder=0)
    ax.tick_params(axis="x", labelsize=8, length=0)
    ax.tick_params(axis="y", length=0)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_title(titulo, fontsize=10, loc="left", color=TEXTO, pad=8, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG / arquivo, dpi=200)
    plt.close(fig)


def caixa(ax, x, y, w, h, texto, destaque=False, tamanho=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.012",
                                linewidth=1.1, edgecolor=AZUL if destaque else "#9c9c9c",
                                facecolor="#eaf2fc" if destaque else "#f5f5f5"))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=tamanho, color=TEXTO,
            linespacing=1.25)


def seta(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color="#666666", lw=1.2, shrinkA=0, shrinkB=0))


def fluxo():
    """Encadeamento para trás nos dois sistemas: o SINTA parte dos objetivos."""
    br = lambda n: f"{n:,}".replace(",", ".")
    ni, nf = len(c.INT_REGRAS), len(c.FIL_REGRAS)
    ni_ap = sum(n for r, n in c.INT_POR_FAMILIA if "encadeamento" in r)
    nf_ap = sum(n for r, n in c.FIL_POR_FAMILIA if "encadeamento" in r)
    ni_dv = sum(n for r, n in c.INT_POR_FAMILIA if "derivada" in r)
    nf_dv = sum(n for r, n in c.FIL_POR_FAMILIA if "derivada" in r)
    fig, ax = plt.subplots(figsize=(6.8, 5.0))
    ax.set_xlim(-0.02, 1.02); ax.set_ylim(0, 1.12); ax.axis("off")
    linhas = [
        (0.72, "Sistema 1 — Intelectuais",
         "7 perguntas\n(área, época, região,\ncontribuição,\nmulheres, Nobel,\nvivo)",
         f"área →\ngrande área\n({ni_dv} regras)",
         f"intelectual\nrecomendado\n({br(ni - ni_ap - ni_dv)} regras,\ncom CNF)",
         f"obra e\ncontribuição\nprincipal\n({ni_ap} regras)"),
        (0.24, "Sistema 2 — Filmes",
         "11 perguntas\n(gênero, clima, década,\norigem, duração,\nocasião, classificação,\nator, diretor, Oscar,\nfatos reais)",
         f"década →\nera do cinema\n({nf_dv} regras)",
         f"filme\nrecomendado\n({br(nf - nf_ap - nf_dv)} regras,\ncom CNF)",
         f"sinopse e\nficha técnica\n({nf_ap} regras)"),
    ]
    xs, w, h = [0.0, 0.285, 0.545, 0.78], [0.245, 0.215, 0.205, 0.22], 0.36
    rotulos = ["fatos informados", "variável derivada", "objetivo", "objetivo de apoio"]
    for y, nome, *textos in linhas:
        ax.text(0.0, y + h / 2 + 0.03, nome, fontsize=9.5, fontweight="bold", color=TEXTO)
        for k, (x, wi, t) in enumerate(zip(xs, w, textos)):
            caixa(ax, x, y - h / 2, wi, h, t, destaque=k >= 2, tamanho=7.8)
        for k in range(3):
            seta(ax, xs[k] + w[k] + 0.004, y, xs[k + 1] - 0.004, y)
    for x, wi, r in zip(xs, w, rotulos):
        ax.text(x + wi / 2, 1.1, r, ha="center", va="top", fontsize=7.8, color=TEXTO2, fontstyle="italic")
    fig.savefig(FIG / "fluxo.png", dpi=200, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def montagem(arquivos, largura_col, colunas, saida, recortes=None, margem=14):
    """Empacota prints em colunas (sempre na mais curta), alinhados ao topo."""
    recortes = recortes or {}
    imgs = []
    for a in arquivos:
        im = Image.open(PRINTS / a).convert("RGBA")
        fundo = Image.new("RGBA", im.size, "white")
        im = Image.alpha_composite(fundo, im).convert("RGB")
        w_, h_ = im.size
        for xy in ((0, 0), (w_ - 1, 0), (0, h_ - 1), (w_ - 1, h_ - 1)):
            if sum(im.getpixel(xy)) < 40:      # canto preto da captura da janela -> branco
                ImageDraw.floodfill(im, xy, (255, 255, 255), thresh=12)
        if a in recortes:
            im = im.crop((0, 0, im.width, recortes[a]))
        k = largura_col / im.width
        imgs.append(im.resize((largura_col, round(im.height * k)), Image.LANCZOS))
    alturas = [0] * colunas
    pos = []
    for im in imgs:
        j = alturas.index(min(alturas))
        pos.append((margem + j * (largura_col + margem), margem + alturas[j]))
        alturas[j] += im.height + margem
    tela = Image.new("RGB", (margem + colunas * (largura_col + margem), margem + max(alturas)), "white")
    for im, p in zip(imgs, pos):
        tela.paste(im, p)
    tela.save(FIG / saida)


def main():
    br = lambda n: f"{n:,}".replace(",", ".")
    barras(c.INT_POR_FAMILIA, f"Regras por família — Intelectuais ({br(len(c.INT_REGRAS))} no total)", "regras_intelectuais.png")
    barras(c.FIL_POR_FAMILIA, f"Regras por família — Filmes ({br(len(c.FIL_REGRAS))} no total)", "regras_filmes.png")
    fluxo()
    P = lambda s: sorted(p.name for p in PRINTS.glob(s))
    montagem(P("intelectuais_0[1-7]*"), 330, 3, "montagem_perguntas_intelectuais.png")
    montagem(P("filmes_0[1-9]*") + P("filmes_1[01]*"), 330, 3, "montagem_perguntas_filmes.png",
             recortes={"filmes_01_pergunta_ator.png": 330, "filmes_02_pergunta_diretor.png": 330})
    montagem(P("intelectuais_08*") + P("intelectuais_09*") + P("intelectuais_10*"), 520, 2,
             "montagem_resultados_intelectuais.png")
    montagem(P("filmes_12*") + P("filmes_13*") + P("filmes_14*"), 520, 2, "montagem_resultados_filmes.png")
    print("figuras:", ", ".join(sorted(p.name for p in FIG.glob("*.png"))))


if __name__ == "__main__":
    main()
