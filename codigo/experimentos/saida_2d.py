"""Saída bidimensional (Z_c, Z_ct) do CAPet-PF: a escala cíclica como ângulo no reticulado.

A escala de Z do Para-Fuzzy (⊥ −1, F −1/2, ⊤ 0, t +1/2, ⊥ +1) é o perímetro do reticulado percorrido:
o estado k fica no ângulo φ_k = π/2 − πZ_k (t em 0, ⊤ em π/2, F em π, ⊥ em −π/2), estados vizinhos a π/6.
A média linear dos centros (Z) tem o defeito de toda média de ângulos: ao longo de D_c = 0, com D_ct < 0,
os estados Q⊥→F (−5/6) e Q⊥→t (+5/6) se anulam e Z = 0, o valor de ⊤; no vértice ⊥, Z salta de −1 a +1.
A média vetorial (Z_c, Z_ct) = Σ w_k (cos φ_k, sin φ_k) / Σ w_k, com os mesmos pesos w_k = a_k(2 − a_k), não
tem costura: o ângulo da resultante é o Z circular e o módulo R ∈ [0, 1] mede o acordo entre os estados ativos.

Este script mede:
  malha        em m_e_adj ∈ {0,5; 0,7; 0,9}, fora da abstenção: fração dos pontos de cada metade (D_ct > 0 e
               D_ct < 0) em que Z e Z_circ diferem de mais de meio estado (1/12) na escala cíclica; distância
               cíclica média de Z e de Z_circ ao estado do para-analisador; simetrias de (Z_c, Z_ct); R;
               continuidade (maior passo) e constante de Lipschitz numérica do vetor, para comparar com a de Z;
  costura      Z, Z_circ e Z_ct ao longo de D_c = 0 e ao atravessar D_c = 0 em D_ct = −0,3 (m = 0,5);
  séries       estudo de caso sintético (sensor B abaixo: contradição positiva), o mesmo espelhado (A e B
               trocados: contradição negativa, lado de ⊥, onde a costura está) e o caso real do Intel Lab:
               por trecho, maior passo de Z, de Z_circ e do vetor, fração de amostras com |Z − Z_circ| > 1/12,
               R médio e Z_ct médio; Monte Carlo (200 execuções) das duas orientações sintéticas.
Só a biblioteca padrão.  Uso (na raiz):  python3 -m codigo.experimentos.saida_2d [rapido]  ->  resultados/saida_2d/
"""
import json
import random
import sys
from math import sqrt
from pathlib import Path

from codigo.modelo.cpaet import estado as estado_pa
from codigo.modelo.para_fuzzy import centro_discreto, distancia_ciclica, para_fuzzy
import codigo.experimentos.estudo_caso as EC
import codigo.experimentos.caso_real as CR

RAIZ = Path(__file__).resolve().parents[2]
ALTURAS = (0.5, 0.7, 0.9)
MEIO_ESTADO = 1.0 / 12.0


def ponto(dc, dct, m):
    pf = para_fuzzy(dc, dct, m, 1.0 - m)
    e = estado_pa(dc, dct, m)
    return {"dc": dc, "dct": dct, "estado": e, "z_pa": centro_discreto(e, dc), **{k: pf[k] for k in ("z", "zc", "zct", "r", "z_circ")},
            "n_ativos": len(pf["ativacoes"]), "abstencao": (1.0 - abs(dct)) <= m}


def malha_fina(m, passo=0.01):
    xs = [round(-1 + passo / 2 + k * passo, 6) for k in range(int(round(2 / passo)))]
    return {(a, b): ponto(a, b, m) for a in xs for b in xs if abs(a) + abs(b) <= 1.0 and abs(b) < 1.0 - m - 1e-9}


def analise_malha(m, passo=0.01):
    pts = malha_fina(m, passo)
    out = {"pontos": len(pts)}
    for nome, cond in (("superior", lambda q: q["dct"] > 0), ("inferior", lambda q: q["dct"] < 0)):
        sel = [q for q in pts.values() if cond(q)]
        dif = [distancia_ciclica(q["z"], q["z_circ"]) for q in sel]
        out[nome] = {"pontos": len(sel),
                     "fracao_z_desloca_meio_estado": sum(1 for d in dif if d > MEIO_ESTADO) / len(sel),
                     "fracao_z_desloca_um_estado": sum(1 for d in dif if d > 2 * MEIO_ESTADO) / len(sel),
                     "dif_max": max(dif), "dif_media": sum(dif) / len(dif),
                     "dist_pa_z": sum(distancia_ciclica(q["z"], q["z_pa"]) for q in sel) / len(sel),
                     "dist_pa_z_circ": sum(distancia_ciclica(q["z_circ"], q["z_pa"]) for q in sel) / len(sel),
                     "r_medio": sum(q["r"] for q in sel) / len(sel), "r_min": min(q["r"] for q in sel)}
    # simetrias: Z_c ímpar em D_c e par em D_ct; Z_ct par em D_c e ímpar em D_ct
    sim = {"zc_impar_dc": 0.0, "zct_par_dc": 0.0, "zc_par_dct": 0.0, "zct_impar_dct": 0.0}
    for (a, b), q in pts.items():
        esp = pts.get((round(-a, 6), b))
        if esp:
            sim["zc_impar_dc"] = max(sim["zc_impar_dc"], abs(q["zc"] + esp["zc"]))
            sim["zct_par_dc"] = max(sim["zct_par_dc"], abs(q["zct"] - esp["zct"]))
        esp = pts.get((a, round(-b, 6)))
        if esp:
            sim["zc_par_dct"] = max(sim["zc_par_dct"], abs(q["zc"] - esp["zc"]))
            sim["zct_impar_dct"] = max(sim["zct_impar_dct"], abs(q["zct"] + esp["zct"]))
    out["simetrias_desvio_max"] = sim
    # R = 1 se e só se um estado ativo (na malha)
    um = [q for q in pts.values() if q["n_ativos"] == 1]
    varios = [q for q in pts.values() if q["n_ativos"] > 1]
    out["r"] = {"max": max(q["r"] for q in pts.values()), "min_um_estado": min(q["r"] for q in um) if um else None,
                "max_varios_estados": max(q["r"] for q in varios) if varios else None,
                "fracao_um_estado": len(um) / len(pts)}
    # continuidade e Lipschitz do vetor e de Z (fora da origem, |D_c| + |D_ct| > 0,1), entre vizinhos da malha
    lip_v = lip_z = passo_v = passo_z = 0.0
    onde_v = None
    for (a, b), q in pts.items():
        if abs(a) + abs(b) <= 0.1:
            continue
        for viz in ((round(a + passo, 6), b), (a, round(b + passo, 6))):
            p2 = pts.get(viz)
            if p2 is None or abs(viz[0]) + abs(viz[1]) <= 0.1:
                continue
            dv = sqrt((p2["zc"] - q["zc"]) ** 2 + (p2["zct"] - q["zct"]) ** 2)
            dz = distancia_ciclica(p2["z"], q["z"])
            passo_v, passo_z = max(passo_v, dv), max(passo_z, dz)
            if dv / passo > lip_v:
                lip_v, onde_v = dv / passo, (a, b)
            lip_z = max(lip_z, dz / passo)
    out["lipschitz"] = {"vetor": lip_v, "vetor_em": onde_v, "z": lip_z, "passo_max_vetor": passo_v, "passo_max_z": passo_z}
    return out


def costura(m=0.5, passo=0.02):
    """Z, Z_circ, Z_c, Z_ct e R ao longo de D_c = 0 (lado de ⊥) e atravessando D_c = 0 em D_ct = −0,3."""
    vct = 1.0 - m
    eixo = []
    for k in range(1, int(round(vct / passo))):
        dct = round(-k * passo, 6)
        q = ponto(0.0, dct, m)
        eixo.append({k_: q[k_] for k_ in ("dct", "z", "z_circ", "zc", "zct", "r", "estado")})
    trav = []
    for k in range(-10, 11):
        dc = round(k * passo, 6)
        q = ponto(dc, -0.3, m)
        trav.append({k_: q[k_] for k_ in ("dc", "z", "z_circ", "zc", "zct", "r", "estado")})
    # vértice ⊥: o lado esquerdo e o direito, fora da abstenção só se m < 0,5 + ...; usa-se m = 0,5 e D_ct = −0,45
    v = [ponto(round(dc, 6), -0.45, m) for dc in (-0.04, -0.02, 0.0, 0.02, 0.04)]
    return {"m": m, "eixo_dc_zero": eixo, "travessia_dct_m03": trav,
            "perto_de_bot": [{k_: q[k_] for k_ in ("dc", "z", "z_circ", "zct", "r")} for q in v]}


def metricas_2d(linhas):
    n = len(linhas)
    dz = [distancia_ciclica(b["z"], a["z"]) for a, b in zip(linhas, linhas[1:])]
    dzl = [abs(b["z"] - a["z"]) for a, b in zip(linhas, linhas[1:])]
    dzc = [distancia_ciclica(b["z_circ"], a["z_circ"]) for a, b in zip(linhas, linhas[1:])]
    dv = [sqrt((b["zc"] - a["zc"]) ** 2 + (b["zct"] - a["zct"]) ** 2) for a, b in zip(linhas, linhas[1:])]
    dif = [distancia_ciclica(x["z"], x["z_circ"]) for x in linhas]
    return {"amostras": n,
            "salto_max_z_linear": max(dzl) if dzl else 0.0, "salto_max_z_ciclico": max(dz) if dz else 0.0,
            "salto_max_z_circ": max(dzc) if dzc else 0.0, "salto_max_vetor": max(dv) if dv else 0.0,
            "passo_medio_z_linear": sum(dzl) / max(1, len(dzl)), "passo_medio_vetor": sum(dv) / max(1, len(dv)),
            "fracao_z_desloca_meio_estado": sum(1 for d in dif if d > MEIO_ESTADO) / n,
            "dif_z_zcirc_max": max(dif), "r_medio": sum(x["r"] for x in linhas) / n, "r_min": min(x["r"] for x in linhas),
            "zc_medio": sum(x["zc"] for x in linhas) / n, "zct_medio": sum(x["zct"] for x in linhas) / n,
            "z_medio": sum(x["z"] for x in linhas) / n, "dct_medio": sum(x["dct"] for x in linhas) / n,
            "abstencoes": sum(1 for x in linhas if x["abst"])}


def completa(linhas):
    """Acrescenta Z_c, Z_ct, R e Z_circ a linhas de estudo_caso.processa (que guarda D_c, D_ct e m_e_adj)."""
    for x in linhas:
        pf = para_fuzzy(x["dc"], x["dct"], x["m_aj"], 1.0 - x["m_aj"])
        x.update({k: pf[k] for k in ("zc", "zct", "r", "z_circ")})
    return linhas


def execucao(semente, espelhada=False):
    """A série sintética de estudo_caso; espelhada: sensor A dá λ e B dá μ, o que troca o sinal de D_ct
    (o sensor com desvio para baixo passa a ser o favorável: contradição negativa, lado de ⊥)."""
    rnd = random.Random(semente)
    cal = [rnd.gauss(0.0, EC.DESVIO_CAL) for _ in range(2)]
    pares, extras = [], []
    for t in range(450):
        tp = EC.processo(t)
        ta, tb = EC.leituras(rnd, t, tp, cal)
        ga, gb = EC.grau(ta), EC.grau(tb)
        pares.append((gb, ga) if espelhada else (ga, gb))
        extras.append({"tp": tp, "ta": ta, "tb": tb})
    return completa(EC.processa(pares, extras=extras))


def por_trecho(serie, trechos):
    return {nome: {"inicio": i, "fim": f, **metricas_2d(serie[i:f])} for nome, i, f in trechos}


CHAVES_MC = ("salto_max_z_linear", "salto_max_z_ciclico", "salto_max_z_circ", "salto_max_vetor",
             "fracao_z_desloca_meio_estado", "r_medio", "zct_medio")


def _mc_uma(args):
    sem, esp = args
    s = execucao(1000 + sem, esp)
    return {nome: {k: v for k, v in metricas_2d(s[i:f]).items() if k in CHAVES_MC} for nome, i, f in EC.TRECHOS}


def monte_carlo(execucoes, espelhada):
    from multiprocessing import Pool
    with Pool() as pool:
        res = pool.map(_mc_uma, [(sem, espelhada) for sem in range(execucoes)], chunksize=8)
    out = {}
    for nome, _, _ in EC.TRECHOS:
        out[nome] = {}
        for k in CHAVES_MC:
            vals = [r[nome][k] for r in res]
            out[nome][k] = EC._media_dp(vals)
            if k.startswith("salto_max"):
                out[nome][k]["fracao_acima_de_1"] = sum(1 for v in vals if v > 1.0) / len(vals)
    return {"execucoes": execucoes, "trechos": out}


def main():
    rapido = "rapido" in sys.argv[1:]
    res = {"meio_estado": MEIO_ESTADO, "alturas": list(ALTURAS),
           "malha": {str(m): analise_malha(m) for m in ALTURAS}, "costura": costura()}
    # séries sintéticas (semente 7, a mesma da Figura 3 do artigo) nas duas orientações
    series = {"sintetico": execucao(7), "espelhado": execucao(7, True)}
    res["series"] = {k: por_trecho(v, EC.TRECHOS) for k, v in series.items()}
    # caso real
    bruto = CR.carrega()
    real = completa(EC.processa([(CR.grau(x["ta"]), CR.grau(x["tb"])) for x in bruto], extras=bruto))
    cr = json.loads((RAIZ / "resultados" / "caso_real" / "caso_real.json").read_text(encoding="utf-8"))
    trechos_real = [(k, v["inicio"], v["fim"]) for k, v in cr["trechos"].items()]
    res["series"]["intel"] = por_trecho(real, trechos_real)
    res["monte_carlo"] = {k: monte_carlo(20 if rapido else 200, esp) for k, esp in (("sintetico", False), ("espelhado", True))}
    (RAIZ / "resultados" / "saida_2d").mkdir(parents=True, exist_ok=True)
    (RAIZ / "resultados" / "saida_2d" / "saida_2d.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    chaves = ("t", "dc", "dct", "m_aj", "abst", "estado", "z", "z_pa", "z0", "dcr", "zc", "zct", "r", "z_circ", "ta", "tb", "tp")
    (RAIZ / "resultados" / "saida_2d" / "serie_espelhada.json").write_text(
        json.dumps([{k: x[k] for k in chaves if k in x} for x in series["espelhado"]], ensure_ascii=False), encoding="utf-8")
    for m in ALTURAS:
        a = res["malha"][str(m)]
        print(f"malha m={m}: sup {a['superior']['fracao_z_desloca_meio_estado']:.3f} inf {a['inferior']['fracao_z_desloca_meio_estado']:.3f} "
              f"(>1 estado inf {a['inferior']['fracao_z_desloca_um_estado']:.3f}) dist PA: Z {a['inferior']['dist_pa_z']:.3f} Zcirc {a['inferior']['dist_pa_z_circ']:.3f} "
              f"| sim {a['simetrias_desvio_max']} | R {a['r']} | lip {a['lipschitz']}")
    for nome, tr in res["series"].items():
        for t, mm in tr.items():
            print(f"{nome:10s} {t:12s} salto Z {mm['salto_max_z_linear']:.3f} cic {mm['salto_max_z_ciclico']:.3f} Zcirc {mm['salto_max_z_circ']:.3f} "
                  f"vetor {mm['salto_max_vetor']:.3f} | desloca {mm['fracao_z_desloca_meio_estado']:.3f} | R {mm['r_medio']:.3f} "
                  f"Zct {mm['zct_medio']:+.3f} Dct {mm['dct_medio']:+.3f} abst {mm['abstencoes']}")
    for nome, mc in res["monte_carlo"].items():
        for t, d in mc["trechos"].items():
            print(f"MC {nome:10s} {t:8s}", {k: f"{v['media']:.3f}±{v['dp']:.3f}" + (f" (>1: {v['fracao_acima_de_1']:.2f})" if "fracao_acima_de_1" in v else "") for k, v in d.items()})


if __name__ == "__main__":
    main()
