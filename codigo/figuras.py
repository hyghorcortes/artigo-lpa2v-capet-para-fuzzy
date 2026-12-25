"""Figuras do artigo, a partir de resultados/*.json e do próprio bloco Para-Fuzzy.

Uso (na raiz):  uv run --no-project --with numpy --with matplotlib --with pymupdf python codigo/figuras.py
A Figura 1 é TikZ (codigo/fig1_capet_pf.tex) e precisa do xelatex.
Grava em manuscrito/figuras/ cada figura em PNG (600 dpi, reserva), PDF (vetorial) e SVG (embutido no Word):
  fig1_capet_pf     cadeia do nó CAPet-PF (TikZ)
  fig2_pertinencia  funções de pertinência dos eixos D_c e D_ct para dois valores de m_e_adj
  fig3_mapa_z       valor único Z no reticulado para três alturas de corte, com as regiões do para-analisador
  fig4_serie        série do estudo de caso
  fig5_subito       ampliação do desvio súbito: a anotação parada e a memória em movimento
  fig6_real         caso real (Intel Lab)
  fig8_rede         rede de nós com três motes (21, 22, 23): leituras, mu_ER dos pares, nó-objetivo e diagnóstico
  fig9_gas          segundo caso real (sensores de gás, UCI): erro por lote, contradição ao longo de 36 meses e ROC
  fig7_saida_2d     saída bidimensional (Z_c, Z_ct): mapas de Z_ct e R, a costura de Z em D_c = 0 e a série
                    espelhada (contradição negativa), em que Z passa longe de ⊥ e o vetor não
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                     # noqa: E402
import numpy as np                                  # noqa: E402
from matplotlib import font_manager                 # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FIG = RAIZ / "manuscrito" / "figuras"
EN = "en" in sys.argv[1:]                     # versão em inglês (manuscrito_q1/figuras/), por enquanto só a fig7
if EN:
    FIG = RAIZ / "manuscrito_q1" / "figuras"


def _t(pt, en):
    """Texto em português ou inglês, conforme a opção `en` da linha de comando."""
    return en if EN else pt
CM = 1 / 2.54
sys.path.insert(0, str(RAIZ / "codigo"))
from para_fuzzy import ANGULO, CICLO, ESTADOS, funcoes, para_fuzzy   # noqa: E402
from cpaet import estado as estado_pa               # noqa: E402

# Estilo das figuras: o do livro IARAP (Da Silva Filho): traço preto sobre branco, sem cor, texto em Arial,
# eixos abertos com seta, legendas fora da área dos dados. As séries distinguem-se por tracejado e espessura.
for f in ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"):
    p = Path("/mnt/c/Windows/Fonts") / f
    if p.exists():
        font_manager.fontManager.addfont(str(p))
plt.rcParams.update({
    "font.family": ["Arial", "DejaVu Sans"], "mathtext.fontset": "custom", "mathtext.rm": "Arial",
    "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold", "mathtext.default": "it",
    "font.size": 7.5, "axes.titlesize": 7.5, "axes.labelsize": 7.5, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
    "legend.fontsize": 6.5, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.edgecolor": "#000000", "xtick.color": "#000000", "ytick.color": "#000000", "text.color": "#000000",
    "axes.labelcolor": "#000000", "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 600,
    "pdf.fonttype": 42, "legend.handlelength": 2.4, "legend.borderpad": 0.3, "legend.labelspacing": 0.25,
})
# tons: preto (série principal), cinza escuro, cinza médio, cinza claro (fundos)
PRETO, CINZA_E, CINZA, CINZA_C, TEXTO = "#000000", "#606060", "#9a9a9a", "#d9d9d9", "#000000"
AZUL, LARANJA, AQUA = PRETO, CINZA_E, CINZA          # nomes antigos, agora tons de cinza
DIVERGE = LinearSegmentedColormap.from_list("zdiv", ["#1a1a1a", "#8c8c8c", "#f2f2f2", "#8c8c8c", "#1a1a1a"])
# tracejados padrão: cheio (principal), tracejado, pontilhado, traço-ponto
TRACO, PONTO, TRACOPONTO = (0, (4, 1.8)), (0, (1, 1.3)), (0, (4, 1.5, 1, 1.5))


def setas(ax, x=True, y=True):
    """Pontas de seta nas extremidades dos eixos esquerdo e inferior, como nos gráficos do livro."""
    kw = dict(transform=ax.transAxes, clip_on=False, color=PRETO, ms=4, mew=0, zorder=10)
    if x:
        ax.plot(1.0, 0.0, ">", **kw)
    if y:
        ax.plot(0.0, 1.0, "^", **kw)


def legenda_fora(ax, ncol, y=1.02, **kw):
    """Legenda acima do painel, fora da área dos dados."""
    return ax.legend(loc="lower left", bbox_to_anchor=(0.0, y), ncol=ncol, frameon=False, borderaxespad=0.0,
                     columnspacing=1.4, **kw)
VIRG = matplotlib.ticker.FuncFormatter(lambda v, _: (f"{v:.2f}".rstrip("0").rstrip(".") if EN else
                                                     f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")).replace("-", "−"))


def salva(fig, nome):
    """PNG (reserva), PDF (vetorial) e SVG com o texto em caminhos, que o Word embute e exporta como vetor."""
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{nome}.png", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(FIG / f"{nome}.pdf", bbox_inches="tight", pad_inches=0.02)
    with plt.rc_context({"svg.fonttype": "path"}):
        fig.savefig(FIG / f"{nome}.svg", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def pdf_para_svg(pdf, svg):
    """SVG de uma página PDF com o texto convertido em caminhos (sem depender de fontes no Word)."""
    import pymupdf
    doc = pymupdf.open(pdf)
    Path(svg).write_text(doc[0].get_svg_image(text_as_path=True), encoding="utf-8")
    doc.close()


def fig1():
    """Cadeia do nó CAPet-PF: compila codigo/fig1_capet_pf.tex com xelatex."""
    import shutil
    import subprocess
    import tempfile
    import pymupdf
    fonte = RAIZ / "codigo" / ("fig1_capet_pf_en.tex" if EN else "fig1_capet_pf.tex")
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={tmp}",
                            str(fonte)], capture_output=True, text=True)
        pdf = Path(tmp) / fonte.with_suffix(".pdf").name
        if r.returncode != 0 or not pdf.exists():
            raise RuntimeError("xelatex falhou na Figura 1:\n" + r.stdout[-2000:])
        FIG.mkdir(parents=True, exist_ok=True)
        shutil.copy(pdf, FIG / "fig1_capet_pf.pdf")
        doc = pymupdf.open(pdf)
        doc[0].get_pixmap(dpi=600).save(FIG / "fig1_capet_pf.png")
        doc.close()
        pdf_para_svg(pdf, FIG / "fig1_capet_pf.svg")


def _tri(ax, a, b, c, **kw):
    if a == b:
        ax.plot([-1.0, b, c], [1, 1, 0], **kw) if b == -1.0 else ax.plot([a, c], [1, 0], **kw)
    elif b == c:
        ax.plot([a, b], [0, 1], **kw)
    else:
        ax.plot([a, b, c], [0, 1, 0], **kw)


def fig2():
    """Funções de pertinência dos dois eixos para m_e_adj = 0,5 (traço cheio) e 0,8 (tracejado)."""
    fig, axs = plt.subplots(2, 1, figsize=(8.3 * CM, 6.6 * CM), gridspec_kw={"hspace": 0.75})
    eixos = (("$D_c$ " + _t("(certeza)", "(certainty)"), ("F", "QF", "RCF", "RCt", "Qt", "t"), lambda m: m),
             ("$D_{ct}$ " + _t("(contradição)", "(contradiction)"), ("⊥", "Q⊥", "RC⊥", "RC⊤", "Q⊤", "⊤"), lambda m: 1 - m))
    for ax, (rotulo, termos, vde) in zip(axs, eixos):
        for m, ls, cor, lw in ((0.5, "-", AZUL, 1.1), (0.8, (0, (4, 2)), LARANJA, 1.0)):
            v = vde(m)
            for k, (a, b, c) in enumerate(funcoes(v)):
                _tri(ax, a, b, c, color=cor, ls=ls, lw=lw, solid_capstyle="round")
            for x in (-v, v):
                ax.plot([x, x], [0, -0.14], color=cor, lw=0.8, ls=ls, clip_on=False)
        v0 = vde(0.5)
        for k, ((a, b, c), t) in enumerate(zip(funcoes(v0), termos)):
            ax.text(b, 1.06, t, ha="center", va="bottom", fontsize=7, color=TEXTO)
        ax.set_xlim(-1, 1)
        ax.set_ylim(0, 1)
        ax.set_yticks([0, 0.5, 1])
        ax.set_xticks([-1, -0.5, 0, 0.5, 1])
        ax.xaxis.set_major_formatter(VIRG)
        ax.yaxis.set_major_formatter(VIRG)
        ax.set_xlabel(rotulo, labelpad=1)
        ax.set_ylabel(_t("pertinência", "membership"))
        ax.tick_params(length=2.5, pad=2)
    axs[0].text(-0.17, 1.06, "(a)", transform=axs[0].transAxes, fontsize=8, weight="bold", ha="left", va="bottom")
    axs[1].text(-0.17, 1.06, "(b)", transform=axs[1].transAxes, fontsize=8, weight="bold", ha="left", va="bottom")
    from matplotlib.lines import Line2D
    itens = [Line2D([], [], color=AZUL, lw=1.1, label=_t("$m_{e\\_adj}=0{,}5$ ($V_c=V_{ct}=0{,}5$)", "$m_{e\\_adj}=0.5$ ($V_c=V_{ct}=0.5$)")),
             Line2D([], [], color=LARANJA, lw=1.0, ls=(0, (4, 2)), label=_t("$m_{e\\_adj}=0{,}8$ ($V_c=0{,}8$; $V_{ct}=0{,}2$)", "$m_{e\\_adj}=0.8$ ($V_c=0.8$; $V_{ct}=0.2$)"))]
    axs[0].legend(handles=itens, loc="upper center", bbox_to_anchor=(0.5, 1.72), ncol=1, frameon=False,
                  handlelength=2.2, borderaxespad=0.0)
    salva(fig, "fig2_pertinencia")


def fig3():
    """Reticulados do para-analisador do CAPet para três alturas de corte (0,50, 0,70, 0,90), em preto e branco:
    fronteiras ±V_c e ±V_ct, diagonais do retângulo interno, abstenção em cinza, estados rotulados por extenso nas
    regiões em que cabem; no corte alto, a faixa interna é indicada por uma chave. Três painéis grandes, sem legenda."""
    alturas = (0.50, 0.70, 0.90)
    fig, axs = plt.subplots(1, 3, figsize=(17.0 * CM, 6.6 * CM), gridspec_kw={"wspace": 0.04, "left": 0.005,
                                                                            "right": 0.995, "top": 0.93, "bottom": 0.01})
    ABST = "#ebebeb"
    for ax, m, rot in zip(axs, alturas, "abc"):
        vc, vct = m, 1 - m
        # abstenção do CAPet (|D_ct| >= 1 - m_e_adj)
        for sy in (-1, 1):
            ax.fill([-(1 - vct), 1 - vct, 0], [sy * vct, sy * vct, sy * 1.0], color=ABST, lw=0, zorder=1)
        for sy in (-1, 1):
            ax.text(0, sy * (vct + (1 - vct) * 0.33), _t("abstenção", "abstention"), ha="center", va="center",
                    fontsize=6, style="italic", color="#666666", zorder=4)
        # losango, fronteiras e diagonais
        ax.plot([-1, 0, 1, 0, -1], [0, 1, 0, -1, 0], color=TEXTO, lw=1.0, zorder=3)
        for x in (-vc, vc):
            ax.plot([x, x], [-(1 - abs(x)), 1 - abs(x)], color=TEXTO, lw=0.75, zorder=3)
        for y in (-vct, vct):
            ax.plot([-(1 - abs(y)), 1 - abs(y)], [y, y], color=TEXTO, lw=0.75, zorder=3)
        for sx in (-1, 1):
            for sy in (-1, 1):
                ax.plot([0, sx * vc], [0, sy * vct], color="#444444", lw=0.6, ls=(0, (2.4, 1.6)), zorder=3)
        # eixos com seta e vértices
        ar = dict(arrowstyle="-|>,head_width=0.12,head_length=0.25", color=TEXTO, lw=0.6, shrinkA=0, shrinkB=0)
        ax.annotate("", xy=(1.24, 0), xytext=(1.0, 0), arrowprops=ar, zorder=3)
        ax.annotate("", xy=(0, 1.22), xytext=(0, 1.0), arrowprops=ar, zorder=3)
        ax.text(1.27, 0, "$D_c$", ha="left", va="center", fontsize=7.5)
        ax.text(0.05, 1.21, "$D_{ct}$", ha="left", va="center", fontsize=7.5)
        # estados extremos nos vértices (fora do losango) e valores de controle nas fronteiras
        for s_, x, y, ha, va in (("t", 1.03, -0.07, "left", "top"), ("F", -1.03, -0.07, "right", "top"),
                                 ("⊤", -0.07, 1.02, "right", "bottom"), ("⊥", 0.07, -1.02, "left", "top")):
            ax.text(x, y, s_, ha=ha, va=va, fontsize=8, color=TEXTO, weight="bold", zorder=5)
        gui = dict(arrowstyle="-", color="#555555", lw=0.5, ls=(0, (1, 1.5)), shrinkA=0, shrinkB=1)
        ax.annotate("$+V_c$", xy=(vc, 1 - vc), xytext=(vc, 1 - vc + 0.22), fontsize=6.5, ha="center", va="bottom",
                    arrowprops=gui)
        ax.annotate("$+V_{ct}$", xy=(-(1 - vct), vct), xytext=(-(1 - vct) - 0.20, vct), fontsize=6.5, ha="right",
                    va="center", arrowprops=gui)
        # rótulos das regiões por extenso: t e F sempre; os oito estados Q só onde cabem (V_ct >= 0,3)
        if 1 - vc >= 0.2:   # nos cortes altos os triângulos t e F ficam pequenos: valem as letras dos vértices
            ax.text(vc + (1 - vc) * 0.45, 0.0, "t", ha="center", va="center", fontsize=7, color=TEXTO, zorder=6)
            ax.text(-(vc + (1 - vc) * 0.45), 0.0, "F", ha="center", va="center", fontsize=7, color=TEXTO, zorder=6)
        # cada estado Q ocupa um triângulo entre uma diagonal e um lado do retângulo: o rótulo vai perto do lado,
        # longe da diagonal (os de cima/baixo junto ao eixo D_ct; os laterais junto à fronteira ±V_c)
        # posições calculadas para um rótulo de ~0,30 x 0,07 unidades a 5 pt: (xl, yl) junto ao lado vertical,
        # (xt, yt) junto ao lado horizontal, ambos fora das diagonais y = ±(V_ct/V_c) x e das bordas
        xl, yl, xt, yt = (0.31, 0.09, 0.19, 0.42) if m < 0.6 else (0.48, 0.075, 0.25, 0.23)
        q = {"Qt→⊤": (xl, yl), "Q⊤→t": (xt, yt), "Qt→⊥": (xl, -yl), "Q⊥→t": (xt, -yt),
             "QF→⊤": (-xl, yl), "Q⊤→F": (-xt, yt), "QF→⊥": (-xl, -yl), "Q⊥→F": (-xt, -yt)}
        if vct >= 0.30:
            for nome, (x, y) in q.items():
                ax.text(x, y, nome, ha="center", va="center", fontsize=5.0, color=TEXTO, zorder=6)
        else:
            # faixa fina: nota fora do losango, com guia até a faixa
            ax.annotate(_t("os oito estados Q\nficam na faixa interna\n(disposição de a)", "the eight Q states\nlie in the inner band\n(layout as in a)"),
                        xy=(0.45 * vc, -vct), xytext=(0.62, -0.62), fontsize=5.8, color="#444444", ha="left", va="top",
                        linespacing=1.15, zorder=6,
                        arrowprops=dict(arrowstyle="-", lw=0.5, color="#777777", shrinkA=0, shrinkB=1,
                                        connectionstyle="angle3,angleA=0,angleB=90"))
        ax.set_aspect("equal")
        ax.set_xlim(-1.45, 1.45)
        ax.set_ylim(-1.32, 1.32)
        ax.axis("off")
        tit = f"({rot}) $m_{{e\\_adj}} = {m:.2f}$" + f"  ($V_c = {vc:.2f}$, $V_{{ct}} = {vct:.2f}$)"
        ax.set_title(tit if EN else tit.replace(".", "{,}"), pad=2, fontsize=7.6)
    salva(fig, "fig3_mapa_z")

def fig4():
    s = json.loads((RAIZ / "resultados" / "serie.json").read_text(encoding="utf-8"))
    t = np.array([x["t"] for x in s])
    fig, axs = plt.subplots(3, 1, figsize=(17.0 * CM, 10.2 * CM), sharex=True,
                            gridspec_kw={"height_ratios": [0.85, 1.7, 0.7], "hspace": 0.14})
    fases = [(0, 100, _t("normal (63 °C)", "normal (63 °C)")), (100, 160, _t("subida", "rise")), (160, 260, _t("patamar a 90 °C", "plateau at 90 °C")),
             (260, 320, _t("degrau\npara 96 °C", "step\nto 96 °C")), (320, 360, _t("B, falha\nabrupta", "B, abrupt\nfault")), (360, 420, _t("B, deriva", "B drifting")),
             (420, 450, _t("B, falha total", "B dead"))]
    for ax in axs:
        for i, f, nome in fases:
            if nome.startswith("B "):  # faixas cinza nas falhas de B (pt e en começam por "B ")
                ax.axvspan(i, f, color="#efefef", lw=0)
        ax.set_xlim(0, 450)
        ax.set_xticks([0, 100, 160, 260, 320, 360, 420, 450])
        ax.tick_params(length=2.5, pad=2)
    for i, f, nome in fases:
        axs[0].text((i + f) / 2, 1.04, nome, ha="center", va="bottom", fontsize=6.5, color=TEXTO,
                    transform=axs[0].get_xaxis_transform(), linespacing=1.0)
    # (a) leituras: a região inferior esquerda (T < 50 °C, t < 300) está vazia e recebe a legenda
    ax = axs[0]
    ax.plot(t, [x["tp"] for x in s], color=PRETO, lw=0.7, ls=TRACO, label=_t("processo", "process"))
    ax.plot(t, [x["ta"] for x in s], color=PRETO, lw=0.9, label=_t("sensor A (μ)", "sensor A (μ)"))
    ax.plot(t, [x["tb"] for x in s], color=CINZA, lw=1.1, label=_t("sensor B (λ = 1 − grau)", "sensor B (λ = 1 − degree)"))
    ax.set_ylim(-5, 105)
    ax.set_yticks([0, 60, 80, 100])
    ax.set_ylabel(_t("temperatura (°C)", "temperature (°C)"))
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=3, frameon=False, columnspacing=1.4)
    ax.text(-0.085, 1.0, "(a)", transform=ax.transAxes, fontsize=8, weight="bold")
    setas(ax, x=False)
    # (b) Z e o estado discreto na escala de Z; a faixa acima de 1 (sem dados) recebe a legenda
    ax = axs[1]
    for y in (-0.5, 0, 0.5):
        ax.axhline(y, color="#d0d0d0", lw=0.5, zorder=1)
    ax.step(t, [x["z_pa"] for x in s], where="post", color=CINZA, lw=1.0, label=_t("para-analisador (CAPet), $Z_{PA}$", "para-analyser (CAPet), $Z_{PA}$"))
    ax.plot(t, [x["dcr"] for x in s], color=PRETO, lw=0.7, ls=TRACOPONTO, label="$D_{cr} = 2\\mu_{ER} - 1$ (CAPet)")
    ax.plot(t, [x["z0"] for x in s], color=PRETO, lw=0.9, ls=PONTO, label=_t("$Z_0$ (Para-Fuzzy fixo)", "$Z_0$ (fixed Para-Fuzzy)"))
    ax.plot(t, [x["z"] for x in s], color=PRETO, lw=1.1, label="$Z$ (CAPet-PF)")
    ax.set_ylim(-1.05, 1.45)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel("$Z$")
    ax2 = ax.twinx()
    ax2.set_ylim(-1.05, 1.45)
    ax2.set_yticks([-1 + k / 6 for k in range(13)])
    ax2.set_yticklabels(CICLO, fontsize=6)
    ax2.tick_params(length=2, pad=1.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_linewidth(0.6)
    ax2.spines["right"].set_bounds(-1, 1)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=4, frameon=False, columnspacing=1.6, borderaxespad=0.2)
    ax.text(-0.085, 1.0, "(b)", transform=ax.transAxes, fontsize=8, weight="bold")
    # (c) m_e_adj e abstenções; a legenda fica no canto superior esquerdo, onde m_e_adj ainda vale 0,5
    ax = axs[2]
    ax.plot(t, [x["m_aj"] for x in s], color=PRETO, lw=1.0, label="$m_{e\\_adj}$")
    ab = [x["t"] for x in s if x["abst"]]
    ax.plot(ab, [0.47] * len(ab), "|", color=CINZA_E, ms=4, mew=0.7, ls="none", label=_t("amostra com abstenção", "sample with abstention"))
    ax.set_ylim(0.44, 0.86)
    ax.set_yticks([0.5, 0.6, 0.7, 0.8])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel("$m_{e\\_adj}$")
    ax.set_xlabel(_t("amostra", "sample"))
    ax.legend(loc="upper left", ncol=2, frameon=False, columnspacing=1.4, borderaxespad=0.2)
    ax.text(-0.085, 1.0, "(c)", transform=ax.transAxes, fontsize=8, weight="bold")
    setas(ax)
    salva(fig, "fig4_serie")

def fig5():
    """Ampliação do desvio súbito (amostras 312 a 360): D_c parado, m_e_adj em queda, PA, Z e Z_0."""
    s = json.loads((RAIZ / "resultados" / "serie.json").read_text(encoding="utf-8"))
    s = [x for x in s if 312 <= x["t"] < 360]
    t = np.array([x["t"] for x in s])
    fig, axs = plt.subplots(2, 1, figsize=(8.3 * CM, 7.0 * CM), sharex=True,
                            gridspec_kw={"height_ratios": [1.3, 1.0], "hspace": 0.12})
    for ax in axs:
        ax.axvspan(320, 360, color="#efefef", lw=0)
        ax.set_xlim(312, 359)
        ax.tick_params(length=2.5, pad=2)
    # (a): legenda acima do painel, fora dos dados
    ax = axs[0]
    for y in (1 / 6, 1 / 3, 0.5):
        ax.axhline(y, color="#d0d0d0", lw=0.5, zorder=1)
    ax.step(t, [x["z_pa"] for x in s], where="post", color=CINZA, lw=1.0, label=_t("para-analisador (CAPet), $Z_{PA}$", "para-analyser (CAPet), $Z_{PA}$"))
    ax.plot(t, [x["z0"] for x in s], color=PRETO, lw=0.9, ls=PONTO, label=_t("$Z_0$ (Para-Fuzzy fixo)", "$Z_0$ (fixed Para-Fuzzy)"))
    ax.plot(t, [x["z"] for x in s], color=PRETO, lw=1.1, label="$Z$ (CAPet-PF)")
    ax.set_ylim(0.1, 0.6)
    ax.set_yticks([1 / 6, 1 / 3, 0.5])
    ax.set_yticklabels(["Q⊤→t", "Qt→⊤", "t"], fontsize=6.5)
    ax.set_ylabel("$Z$")
    legenda_fora(ax, 2, y=1.03)
    ax.text(-0.2, 1.0, "(a)", transform=ax.transAxes, fontsize=8, weight="bold")
    setas(ax, x=False)
    # (b): a faixa acima de 0,85 está vazia e recebe a legenda
    ax = axs[1]
    ax.plot(t, [x["m_aj"] for x in s], color=PRETO, lw=1.1, label="$m_{e\\_adj}$ ($=V_c$)")
    ax.plot(t, [x["dc"] for x in s], color=PRETO, lw=0.8, ls=TRACO, label="$D_c$")
    ax.plot(t, [x["dct"] for x in s], color=PRETO, lw=0.8, ls=PONTO, label="$D_{ct}$")
    ax.plot(t, [x["dcr"] for x in s], color=CINZA_E, lw=0.8, ls=TRACOPONTO, label="$D_{cr}$")
    ax.set_ylim(-0.05, 1.3)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_xlabel(_t("amostra", "sample"))
    ax.legend(loc="upper left", ncol=4, frameon=False, columnspacing=1.2, borderaxespad=0.2)
    ax.text(-0.2, 1.0, "(b)", transform=ax.transAxes, fontsize=8, weight="bold")
    setas(ax)
    salva(fig, "fig5_subito")

def fig6():
    """Caso real (Intel Lab, motes 21 e 22): leituras, Z e linhas de base, m_e_adj e abstenções."""
    s = json.loads((RAIZ / "resultados" / "serie_real.json").read_text(encoding="utf-8"))
    r = json.loads((RAIZ / "resultados" / "caso_real.json").read_text(encoding="utf-8"))
    tr, ev = r["trechos"], r["eventos"]
    dias = np.array([x["bin"] for x in s]) / 288.0          # dias desde 18/03/2004 00:00
    def d(i):
        return s[min(i, len(s) - 1)]["bin"] / 288.0
    fig, axs = plt.subplots(3, 1, figsize=(17.0 * CM, 10.2 * CM), sharex=True,
                            gridspec_kw={"height_ratios": [0.85, 1.7, 0.7], "hspace": 0.14})
    fases = [("normal", d(0), d(tr["normal"]["fim"]), "normal"), ("aq", d(tr["aquecimento"]["inicio"]), d(tr["retorno"]["fim"]), _t("aquecimento\nda sala", "room\nwarming")),
             ("da", d(ev["deriva_a"]), d(ev["saturacao_a"]), _t("A com deriva", "A drifting")), ("sa", d(ev["saturacao_a"]), d(ev["deriva_b"]), _t("A saturado (122 °C)", "A saturated (122 °C)")),
             ("db", d(ev["deriva_b"]), d(len(s)), _t("B com deriva", "B drifting"))]
    for ax in axs:
        for k, i, f, nome in fases:
            if k in ("da", "sa", "db"):
                ax.axvspan(i, f, color="#f1f1f1" if k != "db" else "#e2e2e2", lw=0)
        ax.set_xlim(0, 7)
        ax.set_xticks(range(8))
        ax.set_xticklabels([f"{18 + k}/03" for k in range(8)])
        ax.tick_params(length=2.5, pad=2)
    for k, i, f, nome in fases:
        axs[0].text((i + f) / 2, 1.04, nome, ha="center", va="bottom", fontsize=6.5, color=TEXTO,
                    transform=axs[0].get_xaxis_transform(), linespacing=1.0)
    # (a) leituras; a legenda vai ao canto superior esquerdo, vazio até o aquecimento da sala
    ax = axs[0]
    ta = np.array([x["ta"] for x in s]); tb = np.array([x["tb"] for x in s])
    ax.plot(dias, np.minimum(ta, 36.5), color=PRETO, lw=0.8, label=_t("mote 21, sensor A (μ)", "mote 21, sensor A (μ)"))
    ax.plot(dias, np.minimum(tb, 36.5), color=CINZA, lw=1.0, label=_t("mote 22, sensor B (λ = 1 − grau)", "mote 22, sensor B (λ = 1 − degree)"))
    ax.axhline(30, color="#d0d0d0", lw=0.5, zorder=1); ax.axhline(18, color="#d0d0d0", lw=0.5, zorder=1)
    ax.set_ylim(14, 38)
    ax.set_yticks([18, 24, 30, 36])
    ax.set_ylabel(_t("temperatura (°C)", "temperature (°C)"))
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=1, frameon=False, borderaxespad=0.2)
    ax.text(-0.085, 1.0, "(a)", transform=ax.transAxes, fontsize=8, weight="bold")
    setas(ax, x=False)
    # (b) Z e linhas de base; a faixa acima de 1 recebe a legenda
    ax = axs[1]
    for y in (-0.5, 0, 0.5):
        ax.axhline(y, color="#d0d0d0", lw=0.5, zorder=1)
    ax.step(dias, [x["z_pa"] for x in s], where="post", color=CINZA, lw=0.9, label=_t("para-analisador (CAPet), $Z_{PA}$", "para-analyser (CAPet), $Z_{PA}$"))
    ax.plot(dias, [x["dcr"] for x in s], color=PRETO, lw=0.7, ls=TRACOPONTO, label="$D_{cr} = 2\\mu_{ER} - 1$ (CAPet)")
    ax.plot(dias, [x["z0"] for x in s], color=PRETO, lw=0.9, ls=PONTO, label=_t("$Z_0$ (Para-Fuzzy fixo)", "$Z_0$ (fixed Para-Fuzzy)"))
    ax.plot(dias, [x["z"] for x in s], color=PRETO, lw=1.0, label="$Z$ (CAPet-PF)")
    ax.set_ylim(-1.05, 1.45)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel("$Z$")
    ax2 = ax.twinx()
    ax2.set_ylim(-1.05, 1.45)
    ax2.set_yticks([-1 + k / 6 for k in range(13)])
    ax2.set_yticklabels(CICLO, fontsize=6)
    ax2.tick_params(length=2, pad=1.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_linewidth(0.6)
    ax2.spines["right"].set_bounds(-1, 1)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=4, frameon=False, columnspacing=1.6, borderaxespad=0.2)
    ax.text(-0.085, 1.0, "(b)", transform=ax.transAxes, fontsize=8, weight="bold")
    # (c) m_e_adj e abstenções
    ax = axs[2]
    ax.plot(dias, [x["m_aj"] for x in s], color=PRETO, lw=1.0, label="$m_{e\\_adj}$")
    ab = [x["bin"] / 288.0 for x in s if x["abst"]]
    ax.plot(ab, [0.46] * len(ab), "|", color=CINZA_E, ms=4, mew=0.6, ls="none", label=_t("bin com abstenção", "bin with abstention"))
    ax.set_ylim(0.43, 1.0)
    ax.set_yticks([0.5, 0.7, 0.9])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel("$m_{e\\_adj}$")
    ax.set_xlabel(_t("dia (março de 2004), medianas de 5 min", "day (March 2004), 5-min medians"))
    ax.legend(loc="upper left", ncol=2, frameon=False, columnspacing=1.4, borderaxespad=0.2)
    ax.text(-0.085, 1.0, "(c)", transform=ax.transAxes, fontsize=8, weight="bold")
    setas(ax)
    salva(fig, "fig6_real")

SEQ = LinearSegmentedColormap.from_list("rseq", ["#f4f4f4", "#b4b4b4", "#6a6a6a", "#1a1a1a"])   # sequencial em cinza


def _losango(ax, m, rotulos=True):
    """Contorno do reticulado, abstenção do CAPet e fronteiras do para-analisador, sem números."""
    vc, vct = m, 1 - m
    for sy in (-1, 1):
        ax.fill([-(1 - vct), 1 - vct, 0], [sy * vct, sy * vct, sy * 1.0], color="white", alpha=0.55, lw=0, zorder=2)
    k = dict(color=TEXTO, lw=0.55, zorder=3)
    for x in (-vc, vc):
        ax.plot([x, x], [-(1 - abs(x)), 1 - abs(x)], **k)
    for y in (-vct, vct):
        ax.plot([-(1 - abs(y)), 1 - abs(y)], [y, y], **k)
    ax.plot([-1, 0, 1, 0, -1], [0, 1, 0, -1, 0], color=TEXTO, lw=0.8, zorder=3)
    ax.set_aspect("equal")
    ax.set_xlim(-1.16, 1.16)
    ax.set_ylim(-1.16, 1.16)
    ax.set_xticks([-1, -0.5, 0, 0.5, 1])
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.xaxis.set_major_formatter(VIRG)
    ax.yaxis.set_major_formatter(VIRG)
    ax.tick_params(axis="x", length=2.5, pad=2)
    ax.tick_params(axis="y", length=0, pad=3)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_visible(False)
    if rotulos:
        for s_, x, y in (("t", 1.085, 0.0), ("F", -1.085, 0.0), ("⊤", 0.0, 1.075), ("⊥", 0.0, -1.085)):
            ax.text(x, y, s_, ha="center", va="center", fontsize=7.5, color=TEXTO, zorder=5, weight="bold")


def _campo(m, chave, passo=0.01):
    xs = np.arange(-1 + passo / 2, 1, passo)
    X, Y = np.meshgrid(xs, xs)
    V = np.full_like(X, np.nan)
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            a, b = float(X[i, j]), float(Y[i, j])
            if abs(a) + abs(b) <= 1.0:
                V[i, j] = para_fuzzy(a, b, m, 1 - m)[chave]
    return X, Y, V


def fig7():
    """Saída bidimensional. (a) Z linear e (b) Z_ct no reticulado (m_e_adj = 0,5), (c) R; (d) a travessia de
    D_c = 0 em D_ct = −0,3; (e) série espelhada (sensor com desvio é o favorável: contradição negativa), Z linear
    e Z circular com o estado do para-analisador; (f) trajetória de (Z_c, Z_ct) nessa série."""
    m = 0.5
    s = json.loads((RAIZ / "resultados" / "serie_espelhada.json").read_text(encoding="utf-8"))
    r2 = json.loads((RAIZ / "resultados" / "saida_2d.json").read_text(encoding="utf-8"))
    fig, axs2 = plt.subplots(2, 3, figsize=(17.0 * CM, 11.6 * CM), gridspec_kw={"wspace": 0.32, "hspace": 0.42})
    axs = list(axs2.flat)
    # (a), (b), (c): campos
    for ax, chave, cmap, vmin, vmax, rot, titulo in (
            (axs[0], "z", DIVERGE, -1, 1, "a", _t("$Z$ (escala linear)", "$Z$ (linear scale)")),
            (axs[1], "zct", DIVERGE, -1, 1, "b", _t("$Z_{ct}$ (componente da contradição)", "$Z_{ct}$ (contradiction component)")),
            (axs[2], "r", SEQ, 0.5, 1, "c", _t("$R$ (acordo entre os estados ativos)", "$R$ (agreement of the active states)"))):
        X, Y, V = _campo(m, chave)
        cf = ax.contourf(X, Y, V, levels=np.linspace(vmin, vmax, 41), cmap=cmap, vmin=vmin, vmax=vmax, zorder=1)
        for c in cf.collections if hasattr(cf, "collections") else []:
            c.set_edgecolor("face")
        _losango(ax, m)
        ax.set_title(f"({rot}) {titulo}", pad=3, fontsize=7.5)
        cb = fig.colorbar(cf, ax=ax, fraction=0.045, pad=0.02, ticks=np.linspace(vmin, vmax, 5 if chave != "r" else 3))
        cb.ax.tick_params(labelsize=6, length=2)
        cb.ax.yaxis.set_major_formatter(VIRG)
        cb.outline.set_linewidth(0.5)
    axs[0].set_ylabel("$D_{ct}$", labelpad=1)
    for ax in axs[:3]:
        ax.set_xlabel("$D_c$", labelpad=1)
    # (d) travessia de D_c = 0 em D_ct = −0,3
    ax = axs[3]
    tr = r2["costura"]["travessia_dct_m03"]
    x = [q["dc"] for q in tr]
    ax.axhline(0, color="#dddddd", lw=0.5)
    ax.plot(x, [q["z"] for q in tr], color=CINZA, lw=1.1, ls=(0, (4, 2)), label=_t("$Z$ (linear)", "$Z$ (linear)"))
    ax.plot(x, [q["z_circ"] for q in tr], color=AZUL, lw=1.1, label="$Z_{circ}$")
    ax.plot(x, [q["zct"] for q in tr], color=LARANJA, lw=1.1, label="$Z_{ct}$")
    ax.plot(x, [q["zc"] for q in tr], color=AQUA, lw=1.1, ls=(0, (1, 1.2)), label="$Z_c$")
    ax.set_xlabel(_t("$D_c$ (com $D_{ct} = -0{,}3$)", "$D_c$ (with $D_{ct} = -0.3$)"), labelpad=1)
    ax.set_ylim(-1.08, 1.08)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.xaxis.set_major_formatter(VIRG)
    ax.yaxis.set_major_formatter(VIRG)
    ax.tick_params(length=2.5, pad=2)
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.17), frameon=False, fontsize=6, ncol=1, handlelength=2.0, borderaxespad=0.2, labelspacing=0.25)
    ax.set_title(_t("(d) travessia de $D_c = 0$ no lado de $\\bot$", "(d) crossing $D_c = 0$ on the $\\bot$ side"), pad=3, fontsize=7.5)
    # (e) série espelhada: Z linear, Z circular e o estado do para-analisador (amostras 300 a 450)
    ax = axs[4]
    i0 = 300
    t = np.array([q["t"] for q in s[i0:]])
    for a, b in ((320, 360), (360, 420), (420, 450)):
        ax.axvspan(a, b, ymin=0.235, color="#f3f3f3" if a != 420 else "#e4e4e4", lw=0)
    ax.plot(t, [q["z_pa"] for q in s[i0:]], color=TEXTO, lw=0.9, drawstyle="steps-post", label=_t("estado do PA ($Z_k$)", "para-analyser state ($Z_k$)"))
    ax.plot(t, [q["z"] for q in s[i0:]], color=CINZA, lw=1.1, ls=(0, (4, 2)), label="$Z$ (linear)")
    ax.plot(t, [q["z_circ"] for q in s[i0:]], color=AZUL, lw=1.1, label="$Z_{circ}$")
    ax.plot(t, [q["zct"] for q in s[i0:]], color=LARANJA, lw=1.1, label="$Z_{ct}$")
    ax.set_xlim(i0, 450)
    ax.set_xticks([300, 320, 360, 420, 450])
    ax.set_ylim(-1.74, 1.08)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_xlabel(_t("amostra", "sample"), labelpad=1)
    ax.tick_params(length=2.5, pad=2)
    for a, b, nome in ((320, 360, _t("abrupta", "sudden")), (360, 420, _t("deriva", "drift")), (420, 450, _t("total", "dead"))):
        ax.text((a + b) / 2, 1.02, nome, ha="center", va="bottom", fontsize=6.2, color=TEXTO, transform=ax.get_xaxis_transform())
    ax.legend(loc="lower left", frameon=False, fontsize=6, ncol=2, handlelength=2.0, borderaxespad=0.1, labelspacing=0.25, columnspacing=1.0)
    ax.set_title(_t("(e) série espelhada ($D_{ct} < 0$)", "(e) mirrored series ($D_{ct} < 0$)"), pad=12, fontsize=7.5)
    # (f) trajetória de (Z_c, Z_ct) na série espelhada, sobre o círculo dos doze estados
    ax = axs[5]
    ang = np.linspace(0, 2 * np.pi, 361)
    ax.plot(np.cos(ang), np.sin(ang), color="#cccccc", lw=0.6, zorder=1)
    for e in ESTADOS:
        a = ANGULO[e]
        ax.plot([np.cos(a)], [np.sin(a)], marker="o", ms=2.6, color="#9a9a9a", mec="white", mew=0.4, zorder=3)
        if e not in ("t", "F", "⊤", "⊥"):
            ca, sa = np.cos(a), np.sin(a)
            ax.text(1.08 * ca, 1.08 * sa, e, ha="left" if ca > 0.05 else "right", va="bottom" if sa > 0.05 else "top",
                    fontsize=5.0, color="#555555", zorder=3)
    ax.plot([-1, 0, 1, 0, -1], [0, 1, 0, -1, 0], color=TEXTO, lw=0.6, zorder=2)
    seg = s[300:]
    zc = np.array([q["zc"] for q in seg]); zct = np.array([q["zct"] for q in seg]); tt = np.array([q["t"] for q in seg])
    sc = ax.scatter(zc, zct, c=tt, cmap=SEQ, s=5, lw=0, zorder=4, vmin=300, vmax=450)
    ax.plot(zc, zct, color="#b0b0b0", lw=0.4, zorder=3)
    cb = fig.colorbar(sc, ax=ax, fraction=0.045, pad=0.02, ticks=[300, 320, 360, 420, 450])
    cb.ax.tick_params(labelsize=6, length=2)
    cb.outline.set_linewidth(0.5)
    cb.set_label(_t("amostra", "sample"), fontsize=6.5, labelpad=2)
    for s_, x_, y_ in (("t", 1.1, 0.0), ("F", -1.1, 0.0), ("⊤", 0.0, 1.1), ("⊥", 0.0, -1.1)):
        ax.text(x_, y_, s_, ha="center", va="center", fontsize=7.5, color=TEXTO, zorder=5, weight="bold")
    ax.set_aspect("equal")
    ax.set_xlim(-1.55, 1.55)
    ax.set_ylim(-1.3, 1.3)
    ax.set_xticks([-1, 0, 1]); ax.set_yticks([-1, 0, 1])
    ax.xaxis.set_major_formatter(VIRG); ax.yaxis.set_major_formatter(VIRG)
    ax.tick_params(length=2.5, pad=2)
    ax.set_xlabel("$Z_c$", labelpad=1); ax.set_ylabel("$Z_{ct}$", labelpad=1)
    ax.set_title(_t("(f) trajetória de $(Z_c, Z_{ct})$", "(f) trajectory of $(Z_c, Z_{ct})$"), pad=3, fontsize=7.5)
    for ax, rot in zip(axs, "abcdef"):
        pass
    salva(fig, "fig7_saida_2d")


def fig8():
    """Rede de nós com três motes (21 = A, 22 = B, 23 = C): (a) leituras; (b) mu_ER dos três nós de par, que entram
    no nó-objetivo; (c) nó-objetivo (composição inconsistente): estado do CAPet na escala de Z e Z do CAPet-PF;
    (d) suspeição por sensor e bandeiras do diagnóstico."""
    s = json.loads((RAIZ / "resultados" / "serie_rede.json").read_text(encoding="utf-8"))
    r = json.loads((RAIZ / "resultados" / "rede_nos.json").read_text(encoding="utf-8"))
    ev = r["eventos"]
    dias = np.array([x["bin"] for x in s]) / 288.0
    def d(i):
        return s[min(i, len(s) - 1)]["bin"] / 288.0
    fig, axs = plt.subplots(4, 1, figsize=(17.0 * CM, 13.4 * CM), sharex=True,
                            gridspec_kw={"height_ratios": [0.9, 0.8, 1.6, 0.9], "hspace": 0.16})
    nomes = {"A": _t("A (mote 21)", "A (mote 21)"), "B": _t("B (mote 22)", "B (mote 22)"), "C": _t("C (mote 23)", "C (mote 23)")}
    # três sensores: preto cheio, cinza escuro tracejado, cinza pontilhado
    est = {"A": (PRETO, "-", 0.8), "B": (CINZA_E, TRACO, 0.9), "C": (CINZA, PONTO, 1.1)}
    fases = []
    ordem = sorted(ev, key=lambda x: ev[x]["deriva"])
    for k, x in enumerate(ordem):
        fim = ev[ordem[k + 1]]["deriva"] if k + 1 < len(ordem) else len(s)
        fases.append((d(ev[x]["deriva"]), d(ev[x]["saturacao"]), _t(f"{x} deriva", f"{x} drifts"), "#f1f1f1"))
        fases.append((d(ev[x]["saturacao"]), d(fim), _t(f"{x} saturado", f"{x} saturated"), "#e2e2e2"))
    for ax in axs:
        for i, f, nome, cor in fases:
            ax.axvspan(i, f, color=cor, lw=0)
        ax.set_xlim(0, 7)
        ax.set_xticks(range(8))
        ax.set_xticklabels([f"{18 + k}/03" for k in range(8)])
        ax.tick_params(length=2.5, pad=2)
    axs[0].text(d(0) + 1.4, 1.04, _t("3 íntegros", "3 healthy"), ha="center", va="bottom", fontsize=6.5, color=TEXTO,
                transform=axs[0].get_xaxis_transform())
    for i, f, nome, cor in fases:
        if f - i > 0.25:
            axs[0].text((i + f) / 2, 1.04, nome, ha="center", va="bottom", fontsize=6.5, color=TEXTO,
                        transform=axs[0].get_xaxis_transform())
    # (a) leituras; canto superior esquerdo vazio até a deriva de A
    ax = axs[0]
    for x in "ABC":
        cor, ls, lw = est[x]
        ax.plot(dias, np.minimum([l[f"t{x}"] for l in s], 36.5), color=cor, lw=lw, ls=ls, label=nomes[x])
    ax.axhline(30, color="#d0d0d0", lw=0.5, zorder=1); ax.axhline(18, color="#d0d0d0", lw=0.5, zorder=1)
    ax.set_ylim(14, 44)
    ax.set_yticks([18, 24, 30, 36])
    ax.set_ylabel(_t("temperatura (°C)", "temperature (°C)"))
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=3, frameon=False, columnspacing=1.4, borderaxespad=0.2)
    ax.text(-0.075, 1.0, "(a)", transform=ax.transAxes, fontsize=8, weight="bold")
    setas(ax, x=False)
    # (b) mu_ER dos pares; faixa acima de 1 recebe a legenda
    ax = axs[1]
    ax.axhline(0.5, color="#d0d0d0", lw=0.5, zorder=1)
    estp = {"AB": (PRETO, "-", 0.9), "AC": (CINZA_E, TRACO, 0.9), "BC": (CINZA, PONTO, 1.1)}
    for p_, (cor, ls, lw) in estp.items():
        ax.plot(dias, [l["pares"][p_]["mu_er"] for l in s], color=cor, lw=lw, ls=ls, label=f"$\\mu_{{ER}}$ {p_}")
    ax.set_ylim(-0.05, 1.5)
    ax.set_yticks([0, 0.5, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel(_t("nós de par", "pair nodes"))
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=3, frameon=False, columnspacing=1.4, borderaxespad=0.2)
    ax.text(-0.075, 1.0, "(b)", transform=ax.transAxes, fontsize=8, weight="bold")
    # (c) nó-objetivo; faixa acima de 1 recebe a legenda
    ax = axs[2]
    o = [l["obj"]["inconsistente"] for l in s]
    for y in (-0.5, 0, 0.5):
        ax.axhline(y, color="#d0d0d0", lw=0.5, zorder=1)
    ax.step(dias, [q["z_pa"] for q in o], where="post", color=CINZA, lw=1.0,
            label=_t("estado do CAPet na escala de $Z$, $Z_{PA}$", "CAPet state on the $Z$ scale, $Z_{PA}$"))
    ax.plot(dias, [q["z"] for q in o], color=PRETO, lw=1.0, label=_t("$Z$ (CAPet-PF)", "$Z$ (CAPet-PF)"))
    ab = [l["bin"] / 288.0 for l, q in zip(s, o) if q["abst"]]
    ax.plot(ab, [-0.9] * len(ab), "|", color=CINZA_E, ms=4, mew=0.6, ls="none",
            label=_t("abstenção do nó-objetivo", "objective-node abstention"))
    ax.set_ylim(-1.05, 1.45)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel(_t("nó-objetivo", "objective node"))
    ax2 = ax.twinx()
    ax2.set_ylim(-1.05, 1.45)
    ax2.set_yticks([-1 + k / 6 for k in range(13)])
    ax2.set_yticklabels(CICLO, fontsize=6)
    ax2.tick_params(length=2, pad=1.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_linewidth(0.6)
    ax2.spines["right"].set_bounds(-1, 1)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=3, frameon=False, columnspacing=1.6, borderaxespad=0.2)
    ax.text(-0.075, 1.0, "(c)", transform=ax.transAxes, fontsize=8, weight="bold")
    # (d) diagnóstico; faixa acima de 1 recebe a legenda (suspeições e bandeiras)
    ax = axs[3]
    ax.axhline(0, color="#d0d0d0", lw=0.5, zorder=1)
    ax.axhline(r["parametros"]["limiar_susp"], color="#9a9a9a", lw=0.6, ls=(0, (2, 2)), zorder=1)
    for x in "ABC":
        cor, ls, lw = est[x]
        ax.plot(dias, [l["susp"][x] for l in s], color=cor, lw=lw, ls=ls, label=_t(f"suspeição de {x}", f"suspicion of {x}"))
    for k, x in enumerate("ABC"):
        bd = [l["bin"] / 288.0 for l in s if l["bandeira"][x]]
        ax.plot(bd, [-0.62 - 0.17 * k] * len(bd), "|", color=est[x][0], ms=3.5, mew=0.7, ls="none",
                label=_t(f"bandeira {x}", f"flag {x}"))
    ax.set_ylim(-1.05, 1.75)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel(_t("diagnóstico", "diagnosis"))
    ax.set_xlabel(_t("dia (março de 2004), medianas de 5 min", "day (March 2004), 5-min medians"))
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=3, frameon=False, columnspacing=1.6, borderaxespad=0.2)
    ax.text(-0.075, 1.0, "(d)", transform=ax.transAxes, fontsize=8, weight="bold")
    setas(ax)
    salva(fig, "fig8_rede")

def roc(score, falha):
    ordem = np.argsort(-score, kind="stable")
    f = falha[ordem]
    tp = np.cumsum(f); fp = np.cumsum(~f)
    return np.concatenate([[0], fp / max(1, (~falha).sum())]), np.concatenate([[0], tp / max(1, falha.sum())])


def fig9():
    s = json.loads((RAIZ / "resultados" / "serie_gas.json").read_text(encoding="utf-8"))
    r = json.loads((RAIZ / "resultados" / "caso_gas.json").read_text(encoding="utf-8"))
    lotes = [r["lotes"][str(k)] for k in range(1, 11)]
    fig, axs = plt.subplots(1, 3, figsize=(17.0 * CM, 6.0 * CM), gridspec_kw={"wspace": 0.38, "width_ratios": [1.0, 1.35, 0.95]})
    # (a) EAM por lote; a faixa acima de 0,5 está vazia e recebe a legenda
    ax = axs[0]
    x = np.arange(1, 11)
    ax.bar(x, [L["fracao_abstencao"] for L in lotes], width=0.7, color=CINZA_C, lw=0, label=_t("abstenção", "abstention"), zorder=1)
    ax.plot(x, [L["eam_a"] for L in lotes], color=PRETO, lw=0.8, marker="o", ms=2.8, mfc="white", mew=0.7, label=_t("réplica A", "replica A"), zorder=3)
    ax.plot(x, [L["eam_b"] for L in lotes], color=PRETO, lw=0.8, marker="s", ms=2.6, mfc=PRETO, label=_t("réplica B", "replica B"), zorder=3)
    ax.plot(x, [L["eam_media"] for L in lotes], color=CINZA, lw=0.9, ls=TRACO, label=_t("média (A + B)/2", "mean (A + B)/2"), zorder=3)
    ax.plot(x, [L["eam_mu_er"] for L in lotes], color=PRETO, lw=1.4, label="$\\mu_{ER}$", zorder=4)
    ax.set_xticks(x)
    ax.set_xticklabels([L["meses"] for L in lotes], rotation=60, fontsize=5.8)
    ax.set_xlabel(_t("lote (meses)", "batch (months)"), labelpad=1)
    ax.set_ylabel(_t("erro absoluto médio; fração de abstenção", "mean absolute error; abstention fraction"), fontsize=6.5)
    ax.set_ylim(0, 0.78)
    ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4, 0.5])
    ax.yaxis.set_major_formatter(VIRG)
    ax.tick_params(length=2.5, pad=2)
    ax.legend(loc="upper left", ncol=2, columnspacing=1.0, frameon=False, fontsize=5.8, handlelength=2.0, borderaxespad=0.2)
    ax.set_title(_t("(a) erro por lote", "(a) error by batch"), pad=3, fontsize=7.5)
    setas(ax)
    # (b) D_ct ao longo da série; abstenções em círculos vazados; legenda no canto inferior esquerdo (vazio)
    ax = axs[1]
    t = np.arange(len(s)); dct = np.array([q["dct"] for q in s]); ab = np.array([q["abst"] for q in s])
    lim = [0] + [i for i in range(1, len(s)) if s[i]["lote"] != s[i - 1]["lote"]] + [len(s)]
    for k, (a, b) in enumerate(zip(lim, lim[1:])):
        if k % 2:
            ax.axvspan(a, b, color="#f1f1f1", lw=0)
        if b - a >= 60:                       # lotes pequenos (4, 5, 8, 9) ficam sem rótulo para não colidir
            ax.text((a + b) / 2, 1.02, str(k + 1), ha="center", va="bottom", fontsize=5.8, color=TEXTO, transform=ax.get_xaxis_transform())
    ax.plot(t, dct, color=PRETO, lw=0.5, zorder=2)
    ax.plot(t[ab], dct[ab], ls="none", marker="o", ms=2.0, mfc="white", mec=PRETO, mew=0.5, zorder=3,
            label=_t("abstenção do CAPet", "CAPet abstention"))
    ax.axhline(0, color="#d0d0d0", lw=0.5, zorder=1)
    ax.set_xlim(0, len(s))
    ax.set_ylim(-1.05, 1.05)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_xlabel(_t("medição (ordem dos lotes; lote no alto)", "measurement (batch order; batch number on top)"), labelpad=1)
    ax.set_ylabel("$D_{ct} = $ " + _t("grau", "degree") + "$_A - $" + _t("grau", "degree") + "$_B$", fontsize=6.5)
    ax.tick_params(length=2.5, pad=2)
    ax.legend(loc="lower left", frameon=False, fontsize=5.8, markerscale=1.8, borderaxespad=0.2)
    ax.set_title(_t("(b) contradição entre as réplicas", "(b) contradiction between the replicas"), pad=12, fontsize=7.5)
    setas(ax)
    # (c) ROC; legenda no canto inferior direito, abaixo da diagonal (vazio)
    ax = axs[2]
    tau = 0.2
    gv = np.array([q["grau_v"] for q in s]); ga = np.array([q["grau_a"] for q in s]); gb = np.array([q["grau_b"] for q in s])
    falha = (np.abs(ga - gv) > tau) | (np.abs(gb - gv) > tau)
    adct = np.abs(dct)
    ew = np.empty_like(adct); e = adct[0]
    for i, v in enumerate(adct):
        e = e + 0.2 * (v - e); ew[i] = e
    azct = np.abs(np.array([q["zct"] for q in s]))
    d = r["deteccao"]["0.2"]
    cs = np.empty_like(adct); c = 0.0
    for i, v in enumerate(adct):
        c = max(0.0, c + v - d["k_cusum"]); cs[i] = c
    for sc, cor, ls, lw, nome, chave in ((adct, CINZA_E, TRACO, 0.9, "$|D_{ct}|$", "dct_abs"), (ew, CINZA, PONTO, 1.1, "EWMA", "dct_abs_ewma"),
                                         (cs, PRETO, TRACOPONTO, 0.8, "CUSUM", "dct_cusum"), (azct, PRETO, "-", 1.2, "$|Z_{ct}|$", "zct_abs")):
        fpr, tpr = roc(sc, falha)
        ax.plot(fpr, tpr, color=cor, lw=lw, ls=ls, label=f"{nome} ({d['auc'][chave]:.2f})".replace(".", "," if not EN else "."))
    op = d["operacao"]["abstencao"]
    fpr_op = op["taxa_alarme"] * len(s) * (1 - op["precisao"]) / max(1, (~falha).sum())
    ax.plot([fpr_op], [op["revocacao"]], marker="o", ms=4.5, color=PRETO, mec="white", mew=0.6, ls="none", zorder=5,
            label=_t("abstenção", "abstention"))
    ax.plot([0, 1], [0, 1], color="#c8c8c8", lw=0.5, zorder=1)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1])
    ax.xaxis.set_major_formatter(VIRG); ax.yaxis.set_major_formatter(VIRG)
    ax.set_xlabel(_t("taxa de falsos alarmes", "false alarm rate"), labelpad=1)
    ax.set_ylabel(_t("revocação", "recall"), labelpad=1)
    ax.set_aspect("equal")
    ax.tick_params(length=2.5, pad=2)
    ax.legend(loc="lower right", frameon=False, fontsize=5.6, handlelength=1.6, handletextpad=0.5, borderaxespad=0.3)
    ax.set_title(_t("(c) detecção da deriva (τ = 0,2)", "(c) drift detection (τ = 0.2)"), pad=3, fontsize=7.5)
    setas(ax)
    salva(fig, "fig9_gas")

if __name__ == "__main__":
    quais = [a for a in sys.argv[1:] if a != "en"] or ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
    for q in quais:
        {"1": fig1, "2": fig2, "3": fig3, "4": fig4, "5": fig5, "6": fig6, "7": fig7, "8": fig8, "9": fig9}[q]()
    print("figuras gravadas em", FIG)
