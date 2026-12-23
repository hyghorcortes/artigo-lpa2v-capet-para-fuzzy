"""Macros LaTeX com os números do manuscrito estendido, a partir de resultados/*.json.

Uso (na raiz): python3 codigo/numeros_tex.py  ->  manuscrito_q1/numeros.tex
Cada macro é \\newcommand{\\nNome}{valor}; o texto do manuscrito nunca traz número digitado à mão.
Por enquanto cobre saida_2d.json (seção da saída bidimensional); as demais seções entram quando forem escritas.
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
R = RAIZ / "resultados"


def pct(x, d=0):
    return f"{100 * x:.{d}f}\\%"


def f(x, d=2):
    v = round(x, d)
    return f"{v + 0.0 if v != 0 else 0.0:.{d}f}"      # evita o "-0,00"


def main():
    s2 = json.loads((R / "saida_2d.json").read_text(encoding="utf-8"))
    mac = {}
    for m in ("0.5", "0.7", "0.9"):
        tag = {"0.5": "Cinco", "0.7": "Sete", "0.9": "Nove"}[m]
        a = s2["malha"][m]
        mac[f"DeslocInf{tag}"] = pct(a["inferior"]["fracao_z_desloca_meio_estado"])
        mac[f"DeslocInfUm{tag}"] = pct(a["inferior"]["fracao_z_desloca_um_estado"])
        mac[f"DeslocSup{tag}"] = pct(a["superior"]["fracao_z_desloca_meio_estado"])
        mac[f"DistPAZInf{tag}"] = f(a["inferior"]["dist_pa_z"], 3)
        mac[f"DistPAZcircInf{tag}"] = f(a["inferior"]["dist_pa_z_circ"], 3)
        mac[f"DistPAZSup{tag}"] = f(a["superior"]["dist_pa_z"], 3)
        mac[f"DistPAZcircSup{tag}"] = f(a["superior"]["dist_pa_z_circ"], 3)
        mac[f"LipVetor{tag}"] = f(a["lipschitz"]["vetor"], 1)
        mac[f"LipZ{tag}"] = f(a["lipschitz"]["z"], 1)
        mac[f"RMin{tag}"] = f(a["inferior"]["r_min"] if a["inferior"]["r_min"] < a["superior"]["r_min"] else a["superior"]["r_min"], 2)
        mac[f"RMax{tag}"] = f(a["r"]["max"], 3)
        mac[f"SimMax{tag}"] = f"{max(a['simetrias_desvio_max'].values()):.0e}".replace("e-", "\\times 10^{-").replace("e+", "\\times 10^{") + "}"
    lo = min(s2["malha"][m]["inferior"]["fracao_z_desloca_meio_estado"] for m in ("0.5", "0.7", "0.9"))
    hi = max(s2["malha"][m]["inferior"]["fracao_z_desloca_meio_estado"] for m in ("0.5", "0.7", "0.9"))
    mac["DeslocInfFaixa"] = f"{100 * lo:.0f}\\% to {100 * hi:.0f}\\%"
    c = s2["costura"]
    mac["ZctEixoBot"] = f(c["eixo_dc_zero"][0]["zct"], 3)
    tr = c["travessia_dct_m03"]
    mac["TravZExtremo"] = f(tr[-1]["z"], 2)
    mac["TravZctMin"] = f(min(q["zct"] for q in tr), 2)
    mac["TravZctMax"] = f(max(q["zct"] for q in tr), 2)
    for nome, chave in (("sintetico", "Sint"), ("espelhado", "Esp"), ("intel", "Intel")):
        for t, d in s2["series"][nome].items():
            tt = t.replace("_", "").capitalize()
            mac[f"Desl{chave}{tt}"] = pct(d["fracao_z_desloca_meio_estado"], 1)
            mac[f"R{chave}{tt}"] = f(d["r_medio"], 2)
            mac[f"Zct{chave}{tt}"] = f(d["zct_medio"], 2)
            mac[f"Z{chave}{tt}"] = f(d["z_medio"], 2)
            mac[f"SaltoZ{chave}{tt}"] = f(d["salto_max_z_linear"], 2)
            mac[f"SaltoV{chave}{tt}"] = f(d["salto_max_vetor"], 2)
    mc = s2["monte_carlo"]
    mac["MCExec"] = str(mc["sintetico"]["execucoes"])
    for nome, chave in (("sintetico", "Sint"), ("espelhado", "Esp")):
        for t, d in mc[nome]["trechos"].items():
            tt = t.capitalize()
            mac[f"MCDesl{chave}{tt}"] = pct(d["fracao_z_desloca_meio_estado"]["media"], 1)
            mac[f"MCDeslDp{chave}{tt}"] = pct(d["fracao_z_desloca_meio_estado"]["dp"], 1)
            mac[f"MCR{chave}{tt}"] = f(d["r_medio"]["media"], 3)
            mac[f"MCRDp{chave}{tt}"] = f(d["r_medio"]["dp"], 3)
            mac[f"MCZct{chave}{tt}"] = f(d["zct_medio"]["media"], 2)
            mac[f"MCZctDp{chave}{tt}"] = f(d["zct_medio"]["dp"], 2)
    linhas = ["% gerado por codigo/numeros_tex.py; não editar à mão"]
    for k, v in mac.items():
        assert k.isalpha(), k
        linhas.append(f"\\newcommand{{\\n{k}}}{{{v}}}")
    (RAIZ / "manuscrito_q1" / "numeros.tex").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(len(mac), "macros")


if __name__ == "__main__":
    main()
