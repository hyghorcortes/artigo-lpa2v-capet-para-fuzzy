"""Caso real: dois motes vizinhos do Intel Lab (21 e 22, a 5,8 m um do outro) num nó CAPet e num nó CAPet-PF.

Proposição: "a temperatura ambiente está alta". Grau pela rampa linear de 18 °C (0) a 30 °C (1), com saturação;
mote A = 21 dá mu, mote B = 22 dá lambda = 1 − grau(T_B). Medianas de 5 min (dados/intel_lab/intel_motes.csv, gerado por
dados_intel.py), só os bins em que os dois motes reportaram. Entre 18 e 25/03/2004 o mote 21 deriva para cima
até saturar em 122 °C (bateria esgotada) enquanto o 22 segue são por mais dois dias; depois o 22 faz o mesmo.
Mesmas linhas de base do estudo sintético (estudo_caso.processa): Z_0, D_cr, EWMA, histerese.
Uso (na raiz): python3 codigo/caso_real.py  ->  resultados/caso_real.json e resultados/serie_real.json
"""
import csv
import json
from pathlib import Path

from estudo_caso import metricas, processa, HISTERESES

RAIZ = Path(__file__).resolve().parent.parent
MOTE_A, MOTE_B = 21, 22
T_MIN, T_MAX = 18.0, 30.0
LIMIAR_DERIVA, PERSISTENCIA = 2.0, 12        # |T_A − T_B| > 2 °C por 12 bins (1 h) marca o início da deriva
SATURACAO = 120.0


def grau(t):
    return min(1.0, max(0.0, (t - T_MIN) / (T_MAX - T_MIN)))


def carrega():
    linhas = []
    with (RAIZ / "dados" / "intel_lab" / "intel_motes.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            a, b = r[f"t{MOTE_A}"], r[f"t{MOTE_B}"]
            if a and b:
                linhas.append({"bin": int(r["bin"]), "instante": r["instante"], "ta": float(a), "tb": float(b),
                               "va": float(r[f"v{MOTE_A}"]), "vb": float(r[f"v{MOTE_B}"])})
    return linhas


def inicio_persistente(serie, cond, a=0, b=None):
    """Primeiro índice i em [a, b) tal que cond vale em i, i+1, ..., i+PERSISTENCIA−1."""
    b = len(serie) if b is None else b
    for i in range(a, b - PERSISTENCIA):
        if all(cond(x) for x in serie[i:i + PERSISTENCIA]):
            return i
    return None


def eventos(serie):
    on_a = inicio_persistente(serie, lambda x: x["ta"] - x["tb"] > LIMIAR_DERIVA)
    sat_a = next(i for i, x in enumerate(serie) if x["ta"] >= SATURACAO)
    base_b = sorted(x["tb"] for x in serie[sat_a:sat_a + 288])[144]      # mediana do dia seguinte à saturação
    on_b = inicio_persistente(serie, lambda x: x["tb"] - base_b > 5.0, sat_a)
    aq = [i for i, x in enumerate(serie[:on_a]) if x["tb"] > 26.0]       # aquecimento real, os dois concordam
    return {"deriva_a": on_a, "saturacao_a": sat_a, "deriva_b": on_b, "aquecimento": (aq[0], aq[-1] + 1) if aq else None,
            "base_b": base_b}


def main():
    bruto = carrega()
    pares = [(grau(x["ta"]), grau(x["tb"])) for x in bruto]
    serie = processa(pares, extras=bruto)
    ev = eventos(serie)
    aq0, aq1 = ev["aquecimento"]
    trechos = [("normal", 0, aq0), ("aquecimento", aq0, aq1), ("retorno", aq1, ev["deriva_a"]),
               ("deriva_a", ev["deriva_a"], ev["saturacao_a"]), ("saturado_a", ev["saturacao_a"], ev["deriva_b"]),
               ("deriva_b", ev["deriva_b"], len(serie))]
    res = {"parametros": {"mote_a": MOTE_A, "mote_b": MOTE_B, "t_min": T_MIN, "t_max": T_MAX, "bin_min": 5,
                          "limiar_deriva": LIMIAR_DERIVA, "persistencia": PERSISTENCIA, "amostras": len(serie),
                          "inicio": serie[0]["instante"], "fim": serie[-1]["instante"]},
           "eventos": {k: v for k, v in ev.items()}, "trechos": {}}
    for nome, i, f in trechos:
        m = metricas(serie[i:f])
        m.update({"inicio": i, "fim": f, "instante_inicio": serie[i]["instante"], "instante_fim": serie[f - 1]["instante"],
                  "ta_medio": sum(x["ta"] for x in serie[i:f]) / (f - i), "tb_medio": sum(x["tb"] for x in serie[i:f]) / (f - i)})
        res["trechos"][nome] = m
    # a deriva do mote A, da primeira divergência até a primeira abstenção
    i = ev["deriva_a"]
    abst = next((x["t"] for x in serie[i:] if x["abst"]), None)
    tramo = serie[i:abst + 1]
    visitados = []
    for x in tramo:
        if not visitados or visitados[-1][0] != x["estado"]:
            visitados.append((x["estado"], x["t"]))
    res["deriva_a"] = {"inicio": i, "primeira_abstencao": abst, "bins_ate_abstencao": abst - i,
                       "estados_pa": visitados, "trocas_pa": sum(1 for a, b in zip(tramo, tramo[1:]) if a["estado"] != b["estado"]),
                       "trocas_pa_h3": sum(1 for a, b in zip(tramo, tramo[1:]) if a["estado_h3"] != b["estado_h3"]),
                       "z_inicio": tramo[0]["z"], "z_fim": tramo[-1]["z"], "passo_max_z": max(abs(b["z"] - a["z"]) for a, b in zip(tramo, tramo[1:])),
                       "salto_max_z_pa": max(abs(b["z_pa"] - a["z_pa"]) for a, b in zip(tramo, tramo[1:])),
                       "dct_inicio": tramo[0]["dct"], "dct_fim": tramo[-1]["dct"], "ta_fim": tramo[-1]["ta"], "tb_fim": tramo[-1]["tb"],
                       "m_aj_medio": sum(x["m_aj"] for x in tramo) / len(tramo)}
    res["total"] = metricas(serie)
    # sensibilidade à rampa de conversão (o único parâmetro escolhido aqui): mesma largura, deslocada
    res["sensibilidade_rampa"] = []
    for tmin, tmax in ((16.0, 28.0), (18.0, 30.0), (20.0, 32.0), (18.0, 34.0)):
        def g(t):
            return min(1.0, max(0.0, (t - tmin) / (tmax - tmin)))
        sr = processa([(g(x["ta"]), g(x["tb"])) for x in bruto], extras=bruto)
        mn = metricas(sr[:aq0])
        md = metricas(sr[ev["deriva_a"]:ev["saturacao_a"]])
        ab = next((x["t"] for x in sr[ev["deriva_a"]:] if x["abst"]), None)
        res["sensibilidade_rampa"].append({"t_min": tmin, "t_max": tmax, "normal_trocas_pa": mn["trocas_pa"],
                                           "normal_trocas_pa_h3": mn["trocas_pa_h3"], "normal_passo_z": mn["passo_medio_z"],
                                           "normal_passo_z_pa": mn["passo_medio_z_pa"], "normal_salto_max_z": mn["salto_max_z"],
                                           "normal_m_aj": mn["m_aj_medio"], "deriva_trocas_pa": md["trocas_pa"],
                                           "deriva_abstencoes": md["abstencoes"], "bins_ate_abstencao": None if ab is None else ab - ev["deriva_a"]})
    (RAIZ / "resultados" / "caso_real").mkdir(parents=True, exist_ok=True)
    (RAIZ / "resultados" / "caso_real" / "caso_real.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (RAIZ / "resultados" / "caso_real" / "serie_real.json").write_text(json.dumps(serie, ensure_ascii=False), encoding="utf-8")
    print("eventos", ev)
    for nome, m in res["trechos"].items():
        print(f"{nome:12s} {m['inicio']:4d}-{m['fim']:4d} {m['instante_inicio']}..{m['instante_fim']} n={m['amostras']:4d} "
              f"PA {m['trocas_pa']:3d} h3 {m['trocas_pa_h3']:3d} dom {m['trocas_dominante']:3d} | passo Zpa {m['passo_medio_z_pa']:.3f} "
              f"Z {m['passo_medio_z']:.3f} Z0 {m['passo_medio_z0']:.3f} Dcr {m['passo_medio_dcr']:.3f} | abst {m['abstencoes']:4d} "
              f"m_aj {m['m_aj_medio']:.2f} Z {m['z_medio']:+.2f} |Z-Z0| {m['dif_z_z0_media']:.3f} T {m['ta_medio']:.1f}/{m['tb_medio']:.1f}",
              {k: round(v, 2) for k, v in m["estados"].items()})
    print("deriva A", res["deriva_a"])
    for q in res["sensibilidade_rampa"]:
        print("rampa", q)
    for nome, m in res["trechos"].items():
        print(f"saltos {nome:12s} Zpa {m['salto_max_z_pa']:.3f} Z {m['salto_max_z']:.3f} Z0 {m['salto_max_z0']:.3f} Dcr {m['salto_max_dcr']:.3f}")


if __name__ == "__main__":
    main()
