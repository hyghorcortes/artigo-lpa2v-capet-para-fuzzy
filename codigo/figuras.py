"""Figuras do artigo, a partir de resultados/*.json e do próprio bloco Para-Fuzzy.

Uso (na raiz):  uv run --no-project --with numpy --with matplotlib --with pymupdf python codigo/figuras.py
A Figura 1 é TikZ (codigo/fig1_capet_pf.tex) e precisa do xelatex.
Grava em manuscrito/figuras/ cada figura em PNG (600 dpi, reserva), PDF (vetorial) e SVG (embutido no Word):
  fig1_capet_pf     cadeia do nó CAPet-PF (TikZ)
  fig2_pertinencia  funções de pertinência dos eixos D_c e D_ct para dois valores de m_e_adj
  fig3_mapa_z       valor único Z no reticulado para três alturas de corte, com as regiões do para-analisador
  fig4_serie        série do estudo de caso
  fig5_subito       ampliação do desvio súbito: a anotação parada e a memória em movimento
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
CM = 1 / 2.54
sys.path.insert(0, str(RAIZ / "codigo"))
from para_fuzzy import CICLO, funcoes, para_fuzzy   # noqa: E402
from cpaet import estado as estado_pa               # noqa: E402

for f in ("times.ttf", "timesbd.ttf", "timesi.ttf", "timesbi.ttf"):
    p = Path("/mnt/c/Windows/Fonts") / f
    if p.exists():
        font_manager.fontManager.addfont(str(p))
plt.rcParams.update({
    "font.family": ["Times New Roman", "DejaVu Serif"], "mathtext.fontset": "stix", "font.size": 8, "axes.titlesize": 8,
    "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "axes.edgecolor": "#444444",
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 600, "pdf.fonttype": 42,
})
# paleta categórica validada (espaços 1 a 3), cinza neutro e par divergente azul-vermelho com meio cinza
AZUL, LARANJA, AQUA, CINZA, TEXTO = "#257de0", "#f47230", "#00b894", "#8a8a8a", "#191919"
DIVERGE = LinearSegmentedColormap.from_list("zdiv", ["#0f4a96", "#6aabf1", "#efefef", "#f09a9a", "#a51d1d"])
VIRG = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")
                                       .replace("-", "−"))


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
    fonte = RAIZ / "codigo" / "fig1_capet_pf.tex"
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={tmp}",
                            str(fonte)], capture_output=True, text=True)
        pdf = Path(tmp) / "fig1_capet_pf.pdf"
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
    eixos = (("$D_c$ (certeza)", ("F", "QF", "RCF", "RCt", "Qt", "t"), lambda m: m),
             ("$D_{ct}$ (contradição)", ("⊥", "Q⊥", "RC⊥", "RC⊤", "Q⊤", "⊤"), lambda m: 1 - m))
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
        ax.set_ylabel("pertinência")
        ax.tick_params(length=2.5, pad=2)
    axs[0].text(-0.17, 1.06, "(a)", transform=axs[0].transAxes, fontsize=8, weight="bold", ha="left", va="bottom")
    axs[1].text(-0.17, 1.06, "(b)", transform=axs[1].transAxes, fontsize=8, weight="bold", ha="left", va="bottom")
    from matplotlib.lines import Line2D
    itens = [Line2D([], [], color=AZUL, lw=1.1, label="$m_{e\\_adj}=0{,}5$ ($V_c=V_{ct}=0{,}5$)"),
             Line2D([], [], color=LARANJA, lw=1.0, ls=(0, (4, 2)), label="$m_{e\\_adj}=0{,}8$ ($V_c=0{,}8$; $V_{ct}=0{,}2$)")]
    axs[0].legend(handles=itens, loc="upper center", bbox_to_anchor=(0.5, 1.72), ncol=1, frameon=False,
                  handlelength=2.2, borderaxespad=0.0)
    salva(fig, "fig2_pertinencia")


def fig3():
    """Reticulados do CAPet-PF para cinco alturas de corte, no estilo do grupo: as doze regiões do para-analisador
    numeradas em círculos (1 = ⊥, 2 = Q⊥→F, ..., 12 = Q⊥→t, na ordem do ciclo), legenda no sexto painel.

    O campo de cor é Z (vetorial, contourf com 100 níveis, para o Word não reamostrar); linhas brancas marcam os
    níveis de Z a meio caminho entre centros de estados vizinhos e mostram que não há degrau nas fronteiras."""
    alturas = (0.5, 0.6, 0.7, 0.8, 0.9)
    n = 281
    g = np.linspace(-1, 1, n)
    dc, dct = np.meshgrid(g, g)
    dentro = np.abs(dc) + np.abs(dct) <= 1.0 + 1e-9
    fig, axs2 = plt.subplots(2, 3, figsize=(17.0 * CM, 12.4 * CM), gridspec_kw={"wspace": 0.10, "hspace": 0.34})
    axs = list(axs2.flat)
    niveis = np.linspace(-1, 1, 101)
    num = {nome: k + 1 for k, nome in enumerate(CICLO[:12])}   # 1 ⊥, 2 Q⊥→F, ..., 12 Q⊥→t
    cf = None
    for ax, m, rot in zip(axs, alturas, "abcde"):
        vc, vct = m, 1 - m
        z = np.full(dc.shape, np.nan)
        for i in range(n):
            for j in range(n):
                if dentro[i, j]:
                    z[i, j] = para_fuzzy(float(dc[i, j]), float(dct[i, j]), vc, vct)["z"]
        zc = np.clip(z, -1 + 1e-6, 1 - 1e-6)
        cf = ax.contourf(g, g, zc, levels=niveis, cmap=DIVERGE, vmin=-1, vmax=1, antialiased=False)
        cf.set_edgecolor("face")          # fecha as frestas entre os polígonos de nível no PDF/SVG
        cf.set_linewidth(0.15)
        # curvas de nível de Z a meio caminho entre centros de estados vizinhos, só fora da abstenção
        zl = np.where(np.abs(dct) < vct - 1e-9, z, np.nan)
        ax.contour(g, g, zl, levels=[-5 / 12, -0.25, -1 / 12, 1 / 12, 0.25, 5 / 12], colors="#ffffff",
                   linewidths=0.45, alpha=0.95, zorder=1.5)
        # abstenção do CAPet (|D_ct| >= 1 - m_e_adj): véu branco translúcido sobre os dois triângulos
        for sy in (-1, 1):
            ax.fill([-(1 - vct), 1 - vct, 0], [sy * vct, sy * vct, sy * 1.0], color="white", alpha=0.66, lw=0,
                    zorder=2)
            ax.text(0, sy * (vct + (1 - vct) * 0.20), "abstenção", ha="center", va="center", fontsize=5.6,
                    style="italic", color="#444444", zorder=4)
        # fronteiras do para-analisador
        k = dict(color=TEXTO, lw=0.7, zorder=3)
        for x in (-vc, vc):
            ax.plot([x, x], [-(1 - abs(x)), 1 - abs(x)], **k)
        for y in (-vct, vct):
            ax.plot([-(1 - abs(y)), 1 - abs(y)], [y, y], **k)
        # diagonais do quadrado interno: D_ct_r = (V_c/V_ct) D_ct = ±D_c
        for sx in (-1, 1):
            for sy in (-1, 1):
                ax.plot([0, sx * vc], [0, sy * vct], color=TEXTO, lw=0.55, ls=(0, (2, 1.5)), zorder=3)
        ax.plot([-1, 0, 1, 0, -1], [0, 1, 0, -1, 0], color=TEXTO, lw=0.8, zorder=3)
        # números das doze regiões, em círculos, nos baricentros (regiões Q: triângulos do retângulo interno)
        e_ = 0.09 if vct <= 0.12 else 0.0   # desloca os pares ±D_ct quando o retângulo interno fica muito baixo
        pos = {"⊥": (0, -(vct + (1 - vct) * 0.52)), "⊤": (0, vct + (1 - vct) * 0.52),
               "t": (vc + (1 - vc) * 0.42, 0), "F": (-(vc + (1 - vc) * 0.42), 0),
               "Qt→⊤": ((2 / 3 + e_) * vc, vct / 3), "Q⊤→t": ((1 / 3 + e_) * vc, 2 * vct / 3),
               "Qt→⊥": ((2 / 3 - e_) * vc, -vct / 3), "Q⊥→t": ((1 / 3 - e_) * vc, -2 * vct / 3),
               "QF→⊤": (-(2 / 3 + e_) * vc, vct / 3), "Q⊤→F": (-(1 / 3 + e_) * vc, 2 * vct / 3),
               "QF→⊥": (-(2 / 3 - e_) * vc, -vct / 3), "Q⊥→F": (-(1 / 3 - e_) * vc, -2 * vct / 3)}
        fs = 6.0 if m <= 0.7 else (5.2 if m <= 0.8 else 4.4)
        for nome, (x, y) in pos.items():
            ax.text(x, y, str(num[nome]), ha="center", va="center", fontsize=fs, color=TEXTO, zorder=6,
                    bbox=dict(boxstyle="circle,pad=0.22", fc="white", ec=TEXTO, lw=0.45))   # sem alfa: o Word rasteriza
        ax.set_aspect("equal")
        ax.set_xlim(-1.16, 1.16)
        ax.set_ylim(-1.16, 1.16)
        ax.set_xticks([-1, -0.5, 0, 0.5, 1])
        ax.set_yticks([-1, -0.5, 0, 0.5, 1])
        ax.xaxis.set_major_formatter(VIRG)
        ax.yaxis.set_major_formatter(VIRG)
        ax.tick_params(axis="x", length=2.5, pad=2)
        ax.tick_params(axis="y", length=0, pad=3)   # sem traços à esquerda, que se confundiam com o rótulo F
        ax.set_title(f"({rot}) $m_{{e\\_adj}} = {m:.1f}$".replace(".", "{,}") + "\n"
                     + f"$V_c = {vc:.1f}$; $V_{{ct}} = {vct:.1f}$".replace(".", "{,}"), pad=3, fontsize=7.5,
                     linespacing=1.15)
        # vértices nomeados fora do losango, para não cobrir as regiões t e F quando elas encolhem
        for s_, x, y in (("t", 1.085, 0.0), ("F", -1.085, 0.0), ("⊤", 0.0, 1.075), ("⊥", 0.0, -1.085)):
            ax.text(x, y, s_, ha="center", va="center", fontsize=7.5, color=TEXTO, zorder=5, weight="bold")
        for sp in ("left", "bottom"):
            ax.spines[sp].set_visible(False)
    for ax in (axs[0], axs[3]):
        ax.set_ylabel("$D_{ct}$", labelpad=1)
    for ax in (axs[1], axs[2], axs[4]):
        ax.set_yticklabels([])
    for ax in (axs[2], axs[3], axs[4]):
        ax.set_xlabel("$D_c$", labelpad=1)
    for ax in (axs[0], axs[1]):
        ax.set_xticklabels([])
    # sexto painel: legenda número -> estado -> Z no centro do estado
    ax = axs[5]
    ax.axis("off")
    ax.set_title("(f) estados: número, nome\ne valor de $Z$ no centro", pad=3, fontsize=7.5, linespacing=1.15)
    zs = ("±1", "−5/6", "−2/3", "−1/2", "−1/3", "−1/6", "0", "1/6", "1/3", "1/2", "2/3", "5/6")
    for k_, nome in enumerate(CICLO[:12]):
        col, lin = divmod(k_, 6)
        x0 = 0.04 + 0.52 * col
        y0 = 0.90 - 0.15 * lin
        ax.text(x0, y0, str(k_ + 1), ha="center", va="center", fontsize=6.0, color=TEXTO, transform=ax.transAxes,
                bbox=dict(boxstyle="circle,pad=0.22", fc="white", ec=TEXTO, lw=0.45))
        zt = zs[k_]
        ax.text(x0 + 0.08, y0, f"{nome}", ha="left", va="center", fontsize=7, color=TEXTO, transform=ax.transAxes)
        ax.text(x0 + 0.30, y0, zt, ha="left", va="center", fontsize=6.5, color="#555555", transform=ax.transAxes)
    ax.text(0.5, -0.02, "faixa clareada: abstenção do CAPet ($|D_{ct}| \\geq 1 - m_{e\\_adj}$)", ha="center",
            va="bottom", fontsize=6.3, color="#444444", transform=ax.transAxes, style="italic")
    cb = fig.colorbar(cf, ax=axs2, orientation="vertical", fraction=0.022, pad=0.02, ticks=[-1, -0.5, 0, 0.5, 1])
    cb.ax.set_yticklabels(["−1 (⊥)", "−0,5 (F)", "0 (⊤)", "+0,5 (t)", "+1 (⊥)"])
    cb.ax.yaxis.set_minor_locator(matplotlib.ticker.FixedLocator([-1 + k / 6 for k in range(13)]))
    cb.ax.tick_params(length=2.5, labelsize=7)
    cb.ax.tick_params(which="minor", length=1.5)
    cb.set_label("$Z$", labelpad=2)
    cb.outline.set_linewidth(0.5)
    salva(fig, "fig3_mapa_z")


def fig4():
    s = json.loads((RAIZ / "resultados" / "serie.json").read_text(encoding="utf-8"))
    t = np.array([x["t"] for x in s])
    fig, axs = plt.subplots(3, 1, figsize=(17.0 * CM, 9.6 * CM), sharex=True,
                            gridspec_kw={"height_ratios": [0.85, 1.5, 0.7], "hspace": 0.12})
    fases = [(0, 100, "normal (63 °C)"), (100, 160, "subida"), (160, 260, "patamar a 90 °C"),
             (260, 320, "degrau\npara 96 °C"), (320, 360, "B com\ndesvio súbito"), (360, 420, "B com deriva"),
             (420, 450, "B morto")]
    for ax in axs:
        for i, f, nome in fases:
            if nome.startswith("B "):
                ax.axvspan(i, f, color="#f3f3f3", lw=0)
        ax.set_xlim(0, 450)
        ax.set_xticks([0, 100, 160, 260, 320, 360, 420, 450])
        ax.tick_params(length=2.5, pad=2)
    for i, f, nome in fases:
        axs[0].text((i + f) / 2, 1.04, nome, ha="center", va="bottom", fontsize=6.8, color=TEXTO,
                    transform=axs[0].get_xaxis_transform(), linespacing=1.0)
    # (a) leituras
    ax = axs[0]
    ax.plot(t, [x["tp"] for x in s], color=CINZA, lw=0.8, ls=(0, (4, 2)), label="processo")
    ax.plot(t, [x["ta"] for x in s], color=AZUL, lw=0.8, label="sensor A (μ)")
    ax.plot(t, [x["tb"] for x in s], color=LARANJA, lw=0.8, label="sensor B (λ = 1 − grau)")
    ax.set_ylim(-5, 105)
    ax.set_yticks([0, 60, 80, 100])
    ax.set_ylabel("temperatura (°C)")
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 0.02), ncol=3, frameon=False, handlelength=2.2, columnspacing=1.2)
    ax.text(-0.09, 1.0, "(a)", transform=ax.transAxes, fontsize=8, weight="bold")
    # (b) Z e o estado discreto na escala de Z
    ax = axs[1]
    for y in (-0.5, 0, 0.5):
        ax.axhline(y, color="#cccccc", lw=0.5)
    ax.step(t, [x["z_pa"] for x in s], where="post", color=LARANJA, lw=0.9, label="para-analisador (CAPet), $Z_{PA}$")
    ax.plot(t, [x["dcr"] for x in s], color=CINZA, lw=0.9, ls=(0, (4, 1.5, 1, 1.5)), label="$D_{cr} = 2\\mu_{ER} - 1$ (CAPet)")
    ax.plot(t, [x["z0"] for x in s], color=AQUA, lw=1.0, ls=(0, (1, 1.2)), label="$Z_0$ (Para-Fuzzy fixo)")
    ax.plot(t, [x["z"] for x in s], color=AZUL, lw=1.1, label="$Z$ (CAPet-PF)")
    ax.set_ylim(-1.05, 1.05)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel("$Z$")
    ax2 = ax.twinx()
    ax2.set_ylim(-1.05, 1.05)
    ax2.set_yticks([-1 + k / 6 for k in range(13)])
    ax2.set_yticklabels(CICLO, fontsize=6.5)
    ax2.tick_params(length=2, pad=1.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_linewidth(0.6)
    ax2.spines["right"].set_color("#444444")
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.0), ncol=2, frameon=False, handlelength=2.2, columnspacing=1.4,
              borderaxespad=0.3)
    ax.text(-0.09, 1.0, "(b)", transform=ax.transAxes, fontsize=8, weight="bold")
    # (c) m_e_adj e abstenções
    ax = axs[2]
    ax.plot(t, [x["m_aj"] for x in s], color=AZUL, lw=1.0)
    ab = [x["t"] for x in s if x["abst"]]
    ax.plot(ab, [0.47] * len(ab), "|", color=TEXTO, ms=4, mew=0.6)
    ax.text(418, 0.49, "amostras com abstenção", fontsize=6.5, va="bottom", ha="right", color=TEXTO)
    ax.set_ylim(0.44, 0.82)
    ax.set_yticks([0.5, 0.6, 0.7, 0.8])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel("$m_{e\\_adj}$")
    ax.set_xlabel("amostra")
    ax.text(-0.09, 1.0, "(c)", transform=ax.transAxes, fontsize=8, weight="bold")
    salva(fig, "fig4_serie")


def fig5():
    """Ampliação do desvio súbito (amostras 312 a 360): D_c parado, m_e_adj em queda, PA, Z e Z_0."""
    s = json.loads((RAIZ / "resultados" / "serie.json").read_text(encoding="utf-8"))
    s = [x for x in s if 312 <= x["t"] < 360]
    t = np.array([x["t"] for x in s])
    fig, axs = plt.subplots(2, 1, figsize=(8.3 * CM, 6.4 * CM), sharex=True,
                            gridspec_kw={"height_ratios": [1.3, 1.0], "hspace": 0.1})
    for ax in axs:
        ax.axvspan(320, 360, color="#f3f3f3", lw=0)
        ax.set_xlim(312, 359)
        ax.tick_params(length=2.5, pad=2)
    ax = axs[0]
    for y in (1 / 6, 1 / 3, 0.5):
        ax.axhline(y, color="#cccccc", lw=0.5)
    ax.step(t, [x["z_pa"] for x in s], where="post", color=LARANJA, lw=0.9, label="para-analisador (CAPet)")
    ax.plot(t, [x["z0"] for x in s], color=AQUA, lw=1.0, ls=(0, (1, 1.2)), label="$Z_0$ (Para-Fuzzy fixo)")
    ax.plot(t, [x["z"] for x in s], color=AZUL, lw=1.1, label="$Z$ (CAPet-PF)")
    ax.set_ylim(0.1, 0.6)
    ax.set_yticks([1 / 6, 1 / 3, 0.5])
    ax.set_yticklabels(["Q⊤→t", "Qt→⊤", "t"], fontsize=7)
    ax.set_ylabel("$Z$")
    ax.legend(loc="lower right", frameon=False, handlelength=2.2, fontsize=6.5, borderaxespad=0.3)
    ax.text(-0.17, 1.0, "(a)", transform=ax.transAxes, fontsize=8, weight="bold")
    ax = axs[1]
    ax.plot(t, [x["m_aj"] for x in s], color=AZUL, lw=1.0, label="$m_{e\\_adj}$ ($=V_c$)")
    ax.plot(t, [x["dc"] for x in s], color=CINZA, lw=0.9, ls=(0, (4, 2)), label="$D_c$")
    ax.plot(t, [x["dct"] for x in s], color=CINZA, lw=0.9, ls=(0, (1, 1.2)), label="$D_{ct}$")
    ax.plot(t, [x["dcr"] for x in s], color=CINZA, lw=0.9, ls=(0, (4, 1.5, 1, 1.5)), label="$D_{cr}$")
    ax.set_ylim(-0.05, 1.22)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_xlabel("amostra")
    ax.legend(loc="upper right", frameon=False, handlelength=2.2, fontsize=6.5, ncol=2, borderaxespad=0.2, columnspacing=1.0)
    ax.text(-0.17, 1.0, "(b)", transform=ax.transAxes, fontsize=8, weight="bold")
    salva(fig, "fig5_subito")


def fig6():
    """Caso real (Intel Lab, motes 21 e 22): leituras, Z e linhas de base, m_e_adj e abstenções."""
    s = json.loads((RAIZ / "resultados" / "serie_real.json").read_text(encoding="utf-8"))
    r = json.loads((RAIZ / "resultados" / "caso_real.json").read_text(encoding="utf-8"))
    tr, ev = r["trechos"], r["eventos"]
    dias = np.array([x["bin"] for x in s]) / 288.0          # dias desde 18/03/2004 00:00
    def d(i):
        return s[min(i, len(s) - 1)]["bin"] / 288.0
    fig, axs = plt.subplots(3, 1, figsize=(17.0 * CM, 9.6 * CM), sharex=True,
                            gridspec_kw={"height_ratios": [0.85, 1.5, 0.7], "hspace": 0.12})
    fases = [("normal", d(0), d(tr["normal"]["fim"]), "normal"), ("aq", d(tr["aquecimento"]["inicio"]), d(tr["retorno"]["fim"]), "aquecimento\nda sala"),
             ("da", d(ev["deriva_a"]), d(ev["saturacao_a"]), "A com deriva"), ("sa", d(ev["saturacao_a"]), d(ev["deriva_b"]), "A saturado (122 °C)"),
             ("db", d(ev["deriva_b"]), d(len(s)), "B com deriva")]
    for ax in axs:
        for k, i, f, nome in fases:
            if k in ("da", "sa", "db"):
                ax.axvspan(i, f, color="#f3f3f3" if k != "db" else "#e4e4e4", lw=0)
        ax.set_xlim(0, 7)
        ax.set_xticks(range(8))
        ax.set_xticklabels([f"{18 + k}/03" for k in range(8)])
        ax.tick_params(length=2.5, pad=2)
    for k, i, f, nome in fases:
        axs[0].text((i + f) / 2, 1.04, nome, ha="center", va="bottom", fontsize=6.8, color=TEXTO,
                    transform=axs[0].get_xaxis_transform(), linespacing=1.0)
    ax = axs[0]
    ta = np.array([x["ta"] for x in s]); tb = np.array([x["tb"] for x in s])
    ax.plot(dias, np.minimum(ta, 36.5), color=AZUL, lw=0.8, label="mote 21, sensor A (μ)")
    ax.plot(dias, np.minimum(tb, 36.5), color=LARANJA, lw=0.8, label="mote 22, sensor B (λ = 1 − grau)")
    ax.axhline(30, color="#cccccc", lw=0.5); ax.axhline(18, color="#cccccc", lw=0.5)
    ax.set_ylim(14, 38)
    ax.set_yticks([18, 24, 30, 36])
    ax.set_ylabel("temperatura (°C)")
    ax.text(0.02, 0.93, "rampa do grau: 18 °C (0) a 30 °C (1); leituras acima de 36 °C cortadas", transform=ax.transAxes,
            fontsize=6.3, color=TEXTO, va="top")
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.02), ncol=1, frameon=False, handlelength=2.2, columnspacing=1.2)
    ax.text(-0.09, 1.0, "(a)", transform=ax.transAxes, fontsize=8, weight="bold")
    ax = axs[1]
    for y in (-0.5, 0, 0.5):
        ax.axhline(y, color="#cccccc", lw=0.5)
    ax.step(dias, [x["z_pa"] for x in s], where="post", color=LARANJA, lw=0.8, label="para-analisador (CAPet), $Z_{PA}$")
    ax.plot(dias, [x["dcr"] for x in s], color=CINZA, lw=0.8, ls=(0, (4, 1.5, 1, 1.5)), label="$D_{cr} = 2\\mu_{ER} - 1$ (CAPet)")
    ax.plot(dias, [x["z0"] for x in s], color=AQUA, lw=0.9, ls=(0, (1, 1.2)), label="$Z_0$ (Para-Fuzzy fixo)")
    ax.plot(dias, [x["z"] for x in s], color=AZUL, lw=1.0, label="$Z$ (CAPet-PF)")
    ax.set_ylim(-1.05, 1.05)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel("$Z$")
    ax2 = ax.twinx()
    ax2.set_ylim(-1.05, 1.05)
    ax2.set_yticks([-1 + k / 6 for k in range(13)])
    ax2.set_yticklabels(CICLO, fontsize=6.5)
    ax2.tick_params(length=2, pad=1.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_linewidth(0.6)
    ax2.spines["right"].set_color("#444444")
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.0), ncol=2, frameon=False, handlelength=2.2, columnspacing=1.4,
              borderaxespad=0.3)
    ax.text(-0.09, 1.0, "(b)", transform=ax.transAxes, fontsize=8, weight="bold")
    ax = axs[2]
    ax.plot(dias, [x["m_aj"] for x in s], color=AZUL, lw=1.0)
    ab = [x["bin"] / 288.0 for x in s if x["abst"]]
    ax.plot(ab, [0.46] * len(ab), "|", color=TEXTO, ms=4, mew=0.5)
    ax.text(4.0, 0.56, "amostras com abstenção", fontsize=6.5, va="bottom", ha="center", color=TEXTO)
    ax.set_ylim(0.43, 0.95)
    ax.set_yticks([0.5, 0.7, 0.9])
    ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel("$m_{e\\_adj}$")
    ax.set_xlabel("dia (março de 2004), medianas de 5 min")
    ax.text(-0.09, 1.0, "(c)", transform=ax.transAxes, fontsize=8, weight="bold")
    salva(fig, "fig6_real")


if __name__ == "__main__":
    quais = sys.argv[1:] or ["1", "2", "3", "4", "5", "6"]
    for q in quais:
        {"1": fig1, "2": fig2, "3": fig3, "4": fig4, "5": fig5, "6": fig6}[q]()
    print("figuras gravadas em", FIG)
