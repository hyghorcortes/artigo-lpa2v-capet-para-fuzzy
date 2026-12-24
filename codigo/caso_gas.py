"""Segundo caso real: duas réplicas do mesmo modelo de sensor de gás seguidas por 36 meses (UCI Gas Sensor Array
Drift at Different Concentrations; dados/gas_drift.csv, gerado por dados_gas.py).

Proposição: "a concentração de etanol está alta". Verdade: grau_v = rampa em log10(ppm) de 10 ppm (0) a 250 ppm
(1), com saturação. Cada réplica é calibrada no lote 1 (meses 1–2) por mínimos quadrados de grau_v sobre
log|ΔR|, como numa instalação; a calibração fica congelada e os sensores derivam. Réplica A dá mu = grau_A e
réplica B dá lambda = 1 − grau_B. As medições entram na ordem dos lotes (meses) e, dentro do lote, na ordem do
arquivo (a cronologia interna não é publicada). Mesmo nó e mesmas linhas de base do estudo sintético
(estudo_caso.processa) e saída bidimensional (saida_2d.completa).

Por lote: erro absoluto médio (EAM) em relação a grau_v de grau_A, grau_B, da média (A + B)/2 e de mu_ER; fração
de abstenção; contradição média D_ct e |D_ct|; trocas de estado por 100 amostras (PA, PA com histerese, estado
dominante); passo médio de Z, Z_PA e D_cr; Z_ct médio e R. Caso principal: réplicas s1 e s2 (grupo 1); sensibilidade:
os outros cinco pares do grupo 1 e um par de cada outro grupo, e a rampa da verdade deslocada.
Uso (na raiz): python3 codigo/caso_gas.py  ->  resultados/caso_gas.json e resultados/serie_gas.json
"""
import csv
import json
from math import log10
from pathlib import Path

from estudo_caso import HISTERESES, metricas, processa
from saida_2d import completa, metricas_2d

RAIZ = Path(__file__).resolve().parent.parent
GAS = 1                       # etanol
PPM_MIN, PPM_MAX = 10.0, 250.0
PAR = ("s1", "s2")            # réplicas A e B (grupo {s1, s2, s9, s10})
GRUPOS = {1: ("s1", "s2", "s9", "s10"), 2: ("s3", "s4", "s11", "s12"), 3: ("s5", "s6", "s13", "s14"), 4: ("s7", "s8", "s15", "s16")}
MESES = {1: "1–2", 2: "3–10", 3: "11–13", 4: "14–15", 5: "16", 6: "17–20", 7: "21", 8: "22–23", 9: "24–30", 10: "36"}


def grau_verdade(ppm, pmin=PPM_MIN, pmax=PPM_MAX):
    return min(1.0, max(0.0, (log10(ppm) - log10(pmin)) / (log10(pmax) - log10(pmin))))


def carrega(gas=GAS):
    linhas = []
    with (RAIZ / "dados" / "gas_drift.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["gas"]) == gas:
                linhas.append({"lote": int(r["lote"]), "ordem": int(r["ordem"]), "ppm": float(r["ppm"]),
                               **{k: float(r[k]) for k in r if k.startswith("s")}})
    linhas.sort(key=lambda x: (x["lote"], x["ordem"]))
    return linhas


def calibra(linhas, sensor, pmin=PPM_MIN, pmax=PPM_MAX, lote=1):
    """Mínimos quadrados de grau_v sobre log|ΔR| no lote de calibração: grau = a + b log|ΔR|, saturado em [0, 1]."""
    xs = [log10(abs(x[sensor]) + 1e-9) for x in linhas if x["lote"] == lote]
    ys = [grau_verdade(x["ppm"], pmin, pmax) for x in linhas if x["lote"] == lote]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((a - mx) ** 2 for a in xs)
    b = sum((a - mx) * (c - my) for a, c in zip(xs, ys)) / sxx
    a = my - b * mx
    res = (sum((a + b * u - v) ** 2 for u, v in zip(xs, ys)) / n) ** 0.5
    return {"a": a, "b": b, "n": n, "rmse_calibracao": res}


def grau_sensor(x, sensor, cal):
    return min(1.0, max(0.0, cal["a"] + cal["b"] * log10(abs(x[sensor]) + 1e-9)))


def serie_par(linhas, par=PAR, pmin=PPM_MIN, pmax=PPM_MAX):
    ca, cb = calibra(linhas, par[0], pmin, pmax), calibra(linhas, par[1], pmin, pmax)
    extras = [{"lote": x["lote"], "ppm": x["ppm"], "grau_v": grau_verdade(x["ppm"], pmin, pmax),
               "grau_a": grau_sensor(x, par[0], ca), "grau_b": grau_sensor(x, par[1], cb)} for x in linhas]
    pares = [(e["grau_a"], e["grau_b"]) for e in extras]
    return completa(processa(pares, extras=extras)), {"a": ca, "b": cb}


def eam(linhas, chave):
    return sum(abs(x[chave] - x["grau_v"]) for x in linhas) / len(linhas)


def por_lote(serie):
    out = {}
    for lote in sorted({x["lote"] for x in serie}):
        tr = [x for x in serie if x["lote"] == lote]
        m, m2 = metricas(tr), metricas_2d(tr)
        n = len(tr)
        out[str(lote)] = {"lote": lote, "meses": MESES[lote], "amostras": n,
                          "ppm_mediana": sorted(x["ppm"] for x in tr)[n // 2],
                          "eam_a": eam(tr, "grau_a"), "eam_b": eam(tr, "grau_b"),
                          "eam_media": sum(abs((x["grau_a"] + x["grau_b"]) / 2 - x["grau_v"]) for x in tr) / n,
                          "eam_mu_er": eam(tr, "mu_er"),
                          "eam_mu_er_sem_abstencao": (sum(abs(x["mu_er"] - x["grau_v"]) for x in tr if not x["abst"])
                                                      / max(1, sum(1 for x in tr if not x["abst"]))),
                          "fracao_abstencao": m["abstencoes"] / n,
                          "dct_medio": sum(x["dct"] for x in tr) / n, "dct_abs_medio": sum(abs(x["dct"]) for x in tr) / n,
                          "dc_medio": sum(x["dc"] for x in tr) / n, "m_aj_medio": m["m_aj_medio"],
                          "trocas_pa_100": 100 * m["trocas_pa"] / n,
                          **{f"trocas_pa_h{k}_100": 100 * m[f"trocas_pa_h{k}"] / n for k in HISTERESES},
                          "trocas_dominante_100": 100 * m["trocas_dominante"] / n,
                          "passo_medio_z": m["passo_medio_z"], "passo_medio_z_pa": m["passo_medio_z_pa"],
                          "passo_medio_dcr": m["passo_medio_dcr"], "passo_medio_z0": m["passo_medio_z0"],
                          "z_medio": m["z_medio"], "zct_medio": m2["zct_medio"], "r_medio": m2["r_medio"],
                          "fracao_z_desloca": m2["fracao_z_desloca_meio_estado"],
                          "estados": m["estados"]}
    return out


def resumo(serie):
    """Números de uma linha: lote 1 contra lotes 6–10 (meses 17–36) e o total."""
    inicio = [x for x in serie if x["lote"] == 1]
    fim = [x for x in serie if x["lote"] >= 6]
    def bloco(tr):
        n = len(tr)
        return {"amostras": n, "eam_a": eam(tr, "grau_a"), "eam_b": eam(tr, "grau_b"),
                "eam_media": sum(abs((x["grau_a"] + x["grau_b"]) / 2 - x["grau_v"]) for x in tr) / n,
                "eam_mu_er": eam(tr, "mu_er"), "fracao_abstencao": sum(1 for x in tr if x["abst"]) / n,
                "dct_abs_medio": sum(abs(x["dct"]) for x in tr) / n}
    tot = metricas(serie)
    return {"lote_1": bloco(inicio), "lotes_6_10": bloco(fim),
            "total": {"amostras": len(serie), "trocas_pa": tot["trocas_pa"], "trocas_pa_h3": tot["trocas_pa_h3"],
                      "trocas_dominante": tot["trocas_dominante"], "passo_medio_z": tot["passo_medio_z"],
                      "passo_medio_z_pa": tot["passo_medio_z_pa"], "passo_medio_dcr": tot["passo_medio_dcr"],
                      "abstencoes": tot["abstencoes"]}}


def main():
    linhas = carrega()
    serie, cal = serie_par(linhas)
    res = {"parametros": {"gas": GAS, "ppm_min": PPM_MIN, "ppm_max": PPM_MAX, "par": PAR, "amostras": len(serie),
                          "n_a": 10, "s": 0.1, "calibracao": cal},
           "lotes": por_lote(serie), "resumo": resumo(serie)}
    # sensibilidade: outros pares do grupo 1, um par de cada grupo, e a rampa da verdade deslocada
    res["sensibilidade_pares"] = []
    pares = [(a, b) for g in GRUPOS.values() for i, a in enumerate(g) for b in g[i + 1:] if g is GRUPOS[1]]
    pares += [(GRUPOS[g][0], GRUPOS[g][1]) for g in (2, 3, 4)]
    for par in pares:
        s2, _ = serie_par(linhas, par)
        r2 = resumo(s2)
        res["sensibilidade_pares"].append({"par": par, "grupo": next(g for g, v in GRUPOS.items() if par[0] in v),
                                           "eam_media_fim": r2["lotes_6_10"]["eam_media"], "eam_mu_er_fim": r2["lotes_6_10"]["eam_mu_er"],
                                           "eam_media_inicio": r2["lote_1"]["eam_media"],
                                           "abstencao_inicio": r2["lote_1"]["fracao_abstencao"], "abstencao_fim": r2["lotes_6_10"]["fracao_abstencao"],
                                           "dct_abs_inicio": r2["lote_1"]["dct_abs_medio"], "dct_abs_fim": r2["lotes_6_10"]["dct_abs_medio"],
                                           "trocas_pa": r2["total"]["trocas_pa"], "trocas_dominante": r2["total"]["trocas_dominante"],
                                           "passo_z": r2["total"]["passo_medio_z"], "passo_z_pa": r2["total"]["passo_medio_z_pa"]})
    res["sensibilidade_rampa"] = []
    for pmin, pmax in ((5.0, 125.0), (10.0, 250.0), (20.0, 500.0), (10.0, 600.0)):
        s2, _ = serie_par(linhas, PAR, pmin, pmax)
        r2 = resumo(s2)
        res["sensibilidade_rampa"].append({"ppm_min": pmin, "ppm_max": pmax, "eam_media_fim": r2["lotes_6_10"]["eam_media"],
                                           "eam_mu_er_fim": r2["lotes_6_10"]["eam_mu_er"], "abstencao_fim": r2["lotes_6_10"]["fracao_abstencao"],
                                           "dct_abs_fim": r2["lotes_6_10"]["dct_abs_medio"], "trocas_pa": r2["total"]["trocas_pa"],
                                           "trocas_dominante": r2["total"]["trocas_dominante"]})
    (RAIZ / "resultados" / "caso_gas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    chaves = ("t", "lote", "ppm", "grau_v", "grau_a", "grau_b", "dc", "dct", "m_aj", "abst", "estado", "mu_er", "dcr",
              "z", "z_pa", "z0", "zc", "zct", "r", "z_circ", "estado_h3", "z_pa_h3")
    (RAIZ / "resultados" / "serie_gas.json").write_text(json.dumps([{k: x[k] for k in chaves} for x in serie], ensure_ascii=False), encoding="utf-8")
    print("calibração", cal)
    for L in res["lotes"].values():
        print(f"lote {L['lote']:2d} meses {L['meses']:5s} n={L['amostras']:4d} ppm~{L['ppm_mediana']:5.0f} | EAM A {L['eam_a']:.3f} B {L['eam_b']:.3f} "
              f"média {L['eam_media']:.3f} muER {L['eam_mu_er']:.3f} | abst {L['fracao_abstencao']:.2f} |Dct| {L['dct_abs_medio']:.3f} Dct {L['dct_medio']:+.3f} "
              f"m_aj {L['m_aj_medio']:.2f} | trocas/100 PA {L['trocas_pa_100']:.1f} h3 {L['trocas_pa_h3_100']:.1f} dom {L['trocas_dominante_100']:.1f} "
              f"| passo Z {L['passo_medio_z']:.3f} Zpa {L['passo_medio_z_pa']:.3f} Dcr {L['passo_medio_dcr']:.3f} | Zct {L['zct_medio']:+.2f} R {L['r_medio']:.2f}")
    print("resumo", json.dumps(res["resumo"], indent=0)[:900])
    for q in res["sensibilidade_pares"]:
        print("par", q["par"], {k: round(v, 3) for k, v in q.items() if isinstance(v, float)})
    for q in res["sensibilidade_rampa"]:
        print("rampa", q)


if __name__ == "__main__":
    main()
