"""Macros LaTeX com os números das Seções 3 (Background) e 4.1–4.3 (The CAPet-PF node) do manuscrito estendido.

Uso (na raiz): python3 codigo/numeros_metodo_tex.py  ->  manuscrito_q1/numeros_metodo.tex
Fonte: resultados/varredura.json (varredura.py) e resultados/estudo_caso.json (parâmetros n_a e s).
Cada macro é \\newcommand{\\nMetNome}{valor}; prefixo "Met" para não colidir com numeros.tex.
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
R = RAIZ / "resultados"
TAG = {"0.5": "Cinco", "0.7": "Sete", "0.9": "Nove"}


def pct(x, d=0):
    return f"{100 * x:.{d}f}\\%"


def f(x, d=2):
    v = round(x, d)
    t = f"{v + 0.0 if v != 0 else 0.0:.{d}f}"
    return t.replace("-", "\\ensuremath{-}", 1) if t.startswith("-") else t   # sinal de menos em texto e em matemática      # evita o "-0.00"


def exp10(x):
    """Ordem de grandeza em notação LaTeX: 3e-16 -> 3\\times 10^{-16}."""
    return f"{x:.0e}".replace("e-", "\\times 10^{-").replace("e+", "\\times 10^{") + "}"


def main():
    va = json.loads((R / "varredura.json").read_text(encoding="utf-8"))
    ec = json.loads((R / "estudo_caso.json").read_text(encoding="utf-8"))
    m = {}
    # parâmetros do nó (código publicado com o CAPet)
    m["MetNa"] = str(ec["parametros"]["n_a"])
    m["MetS"] = f(ec["parametros"]["s"], 1)
    m["MetPasso"] = f(va["passo"], 1)                       # malha grossa (propriedades 1, 2 e 4)
    m["MetPassoFino"] = f(0.01, 2)                          # malha fina de sem_regra() e sensibilidade_z() em varredura.py
    m["MetPTresPasso"] = f(0.001, 3)                        # passo em m_e_adj de p3() em varredura.py
    m["MetAlturas"] = ", ".join(f(float(a), 1) for a in va["alturas"])
    # lema de cobertura: fração sem regra com o pé de Q em V/2 (alfa = 1/2), medida e fórmula
    sr = va["sem_regra"]
    for a, tag in TAG.items():
        m[f"MetSemRegraMed{tag}"] = pct(sr[a]["0.5"]["medida"], 1)
        m[f"MetSemRegraForm{tag}"] = pct(sr[a]["0.5"]["formula"], 1)
        m[f"MetSemRegraDifZ{tag}"] = f(sr[a]["0.5"]["dif_z_fora_media"])
        m[f"MetSemRegraDifZMax{tag}"] = f(sr[a]["0.5"]["dif_z_fora_max"])
        m[f"MetSemRegraQuartoMed{tag}"] = pct(sr[a]["0.25"]["medida"], 1)
    # propriedade 1: diferença para o Para-Fuzzy fixo em m_e_adj = 0,5
    m["MetPUm"] = f(va["p1"], 1)
    # propriedade 2: maior desvio de antissimetria na malha
    m["MetPDoisMax"] = exp10(max(va["p2"].values()))
    # propriedade 3: percurso em m_e_adj com a anotação parada
    p3 = va["p3"]
    m["MetPTresPontos"] = str(len(p3))
    m["MetPTresDzMax"] = f(max(q["dz_max"] for q in p3), 3)
    m["MetPTresTrocas"] = str(max(q["trocas_pa"] for q in p3))
    lip = va["lipschitz"]
    for a, tag in TAG.items():
        m[f"MetLip{tag}"] = f(lip[a]["lipschitz"], 1)
    # propriedade 4: concordância com o para-analisador
    p4 = va["p4"]
    for a, tag in TAG.items():
        m[f"MetPQuatro{tag}"] = pct(p4[a]["concordam"])
        m[f"MetPQuatroPontos{tag}"] = str(p4[a]["pontos"])
        m[f"MetPQuatroExtremos{tag}"] = pct(p4[a]["concordam_extremos"])
        m[f"MetPQuatroEmpate{tag}"] = pct(p4[a]["mais_de_um_dominante"])
    # adaptativo contra fixo (apoio à Propriedade 1 fora de 0,5)
    af = va["adaptativo_vs_fixo"]
    for a, tag in TAG.items():
        m[f"MetAdapMedia{tag}"] = f(af[a]["media"], 3)
        m[f"MetAdapMax{tag}"] = f(af[a]["max"], 3)
        m[f"MetAdapDom{tag}"] = pct(af[a]["dominante_comum"])
    # centro de gravidade contra singletons
    cs = va["cog_vs_singleton"]
    for a, tag in TAG.items():
        if a in cs and isinstance(cs[a], dict):
            for k, v in cs[a].items():
                if isinstance(v, (int, float)):
                    m[f"MetCog{k.title().replace('_', '')}{tag}"] = f(v, 3)
    linhas = ["% gerado por codigo/numeros_metodo_tex.py; não editar à mão"]
    for k, v in m.items():
        assert k.isalpha(), k
        linhas.append(f"\\newcommand{{\\n{k}}}{{{v}}}")
    (RAIZ / "manuscrito_q1" / "numeros_metodo.tex").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(len(m), "macros")


if __name__ == "__main__":
    main()
