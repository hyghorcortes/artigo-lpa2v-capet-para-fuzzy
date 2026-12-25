"""Estudo de caso: dois sensores redundantes de temperatura num nó CAPet e num nó CAPet-PF.

Proposição: "a temperatura está alta". O sensor A dá a evidência favorável mu e o sensor B a desfavorável:
lambda = 1 - grau(T_B). Cada leitura T (°C) vira grau pela rampa linear de 60 °C (grau 0) a 100 °C (grau 1),
com saturação. Os dois nós recebem a mesma anotação (mu, 1 - lambda) e têm o mesmo filtro de evidência,
logo a mesma memória, o mesmo m_e_adj, a mesma abstenção e o mesmo mu_ER; diferem só na classificação:
estado discreto do para-analisador (CAPet) ou ativações e valor único Z do Para-Fuzzy (CAPet-PF).

Série de referência (450 amostras, Figura 4):
  0-99     processo a 63 °C, sensores sãos (a memória se enche: m_e_adj ≈ 0,73)
  100-159  subida linear de 63 °C a T_alta
  160-259  patamar em T_alta (90 °C): grau 0,75, D_c = 0,5, sobre o limite de certeza ±m_e_adj = 0,5
  260-319  degrau para 96 °C: grau 0,9, e = 0,8, a memória volta a se encher (m_e_adj ≈ 0,7)
  320-359  sensor B com desvio súbito de -6 °C (contradição D_ct ≈ 0,15 constante, com a memória cheia)
  360-419  sensor B com deriva adicional de -0,25 °C por amostra (contradição crescente)
  420-449  sensor B morto (leitura 0 -> grau 0 -> lambda = 1)
Cada sensor tem desvio de calibração fixo ~ N(0; 0,5 °C) e ruído ~ N(0; 0,3 °C) por amostra.

Linhas de base: CUSUM bilateral de D_cr (valor de referência k = 1/24, limiar h = 1/12, alvo = média das 10
amostras anteriores, reinício após o alarme; Page, 1954); o Para-Fuzzy com valores de controle fixos em 0,5 (PF0), calculado sobre o mesmo (D_c, D_ct),
cujo valor único é Z_0; o grau de evidência resultante do próprio CAPet reescalado a [-1, 1], D_cr = 2 mu_ER - 1,
que já é contínuo; e o para-analisador com histerese de k amostras (só troca de estado após k amostras
consecutivas no novo estado), k = 3 e 5. No desvio súbito, a anotação fica parada e só a memória muda: o para-analisador troca
de estado quando m_e_adj cai abaixo de D_c, e o CAPet-PF relaxa de forma contínua até o valor do PF0.

Métricas, por trecho: trocas de estado do para-analisador e do estado dominante do Para-Fuzzy, passo médio
|dZ|, |dZ_0|, |dD_cr| e |dZ_PA| (Z_PA = posição do estado discreto na escala de Z), abstenções. A sensibilidade
repete o patamar (amostras 160-259) para T_alta em {90, 93, 96} °C em 100 execuções; o Monte Carlo repete a série
inteira em 100 execuções (média e desvio-padrão por trecho; atrasos de detecção no desvio súbito).
Só a biblioteca padrão.  Uso (na raiz):  python3 -m codigo.experimentos.estudo_caso
Grava resultados/estudo_caso/ (métricas) e resultados/serie.json (série da figura).
"""
import json
import random
from pathlib import Path

from codigo.modelo.cpaet_pf import NoCPAetPF
from codigo.modelo.para_fuzzy import centro_discreto, para_fuzzy

RAIZ = Path(__file__).resolve().parents[2]
T_MIN, T_MAX = 60.0, 100.0
T_NORMAL, T_ALTA = 63.0, 90.0
T_DEGRAU = 96.0
DESVIO_CAL, RUIDO, DERIVA, DESVIO_SUBITO = 0.5, 0.3, 0.25, 6.0
N_A, S = 10, 0.1
HISTERESES = (3, 5)          # k do para-analisador com histerese
EWMA = 0.2                   # fator da média móvel exponencial sobre D_cr (linha de base com filtro)
CUSUM_K, CUSUM_H, CUSUM_JANELA = 1.0 / 24.0, 1.0 / 12.0, 10   # CUSUM de D_cr: referência, limiar e janela do alvo
LIMIAR = 1.0 / 12.0          # meio passo da escala de Z: variação que conta como "resposta" de Z e de D_cr
TRECHOS = (("normal", 0, 100), ("subida", 100, 160), ("patamar", 160, 260), ("degrau", 260, 320),
           ("subito", 320, 360), ("deriva", 360, 420), ("morto", 420, 450))


def grau(t):
    return min(1.0, max(0.0, (t - T_MIN) / (T_MAX - T_MIN)))


def processo(t, t_alta=T_ALTA):
    if t < 100:
        return T_NORMAL
    if t < 160:
        return T_NORMAL + (t_alta - T_NORMAL) * (t - 100) / 60
    if t < 260:
        return t_alta
    return T_DEGRAU


def leituras(rnd, t, tp, cal, ruido=RUIDO):
    a = tp + cal[0] + rnd.gauss(0.0, ruido)
    b = tp + cal[1] + rnd.gauss(0.0, ruido)
    if 320 <= t < 360:
        b -= DESVIO_SUBITO
    elif 360 <= t < 420:
        b -= DESVIO_SUBITO + DERIVA * (t - 360 + 1)
    elif t >= 420:
        b = 0.0
    return a, b


def processa(pares, n_a=N_A, s_=S, alfa=0.0, extras=None):
    """Passa uma sequência de anotações (mu, mu2) pelo nó CAPet-PF (que também devolve as saídas do CAPet) e
    pelas linhas de base: Para-Fuzzy fixo (Z_0), D_cr = 2 mu_ER − 1, EWMA de D_cr e para-analisador com
    histerese. `extras`: lista de dicionários, um por amostra, copiados na saída (leituras, tempo etc.)."""
    no = NoCPAetPF(n_a, s_, alfa=alfa)
    hist = {k: {"estado": None, "cand": None, "conta": 0} for k in HISTERESES}
    out, ew = [], None
    cs_p = cs_n = 0.0
    janela = []
    for t, (mu, mu2) in enumerate(pares):
        s = no.avalia(mu, mu2)
        pf0 = para_fuzzy(s.dc, s.dct, alfa=alfa)   # linha de base: Para-Fuzzy com V_c = V_ct = 0,5
        dcr = 2.0 * s.mu_er - 1.0
        ew = dcr if ew is None else ew + EWMA * (dcr - ew)
        alvo = sum(janela) / len(janela) if janela else dcr      # CUSUM bilateral em torno da média recente
        cs_p = max(0.0, cs_p + (dcr - alvo) - CUSUM_K)
        cs_n = max(0.0, cs_n + (alvo - dcr) - CUSUM_K)
        alarme = cs_p > CUSUM_H or cs_n > CUSUM_H
        if alarme:
            cs_p = cs_n = 0.0
        janela = (janela + [dcr])[-CUSUM_JANELA:]
        linha = {"t": t, "mu": mu, "lam": 1.0 - mu2, "dc": s.dc, "dct": s.dct,
                 "e": s.e, "m_aj": s.m_aj, "abst": s.abstencao, "mu_er": s.mu_er, "dcr": dcr, "dcr_ewma": ew,
                 "estado": s.estado, "z_pa": s.z_pa, "z": s.z, "dominantes": s.dominantes, "alarme_cusum": alarme,
                 "z0": pf0["z"], "dominantes0": pf0["dominantes"],
                 "ativacoes": {k: round(v, 4) for k, v in s.ativacoes.items()}}
        if extras:
            linha.update(extras[t])
        for k, h in hist.items():             # para-analisador com histerese: troca após k amostras no novo estado
            if h["estado"] is None:
                h["estado"] = s.estado
            if s.estado == h["estado"]:
                h["cand"], h["conta"] = None, 0
            elif s.estado == h["cand"]:
                h["conta"] += 1
                if h["conta"] >= k:
                    h["estado"], h["cand"], h["conta"] = s.estado, None, 0
            else:
                h["cand"], h["conta"] = s.estado, 1
            linha[f"estado_h{k}"] = h["estado"]
            linha[f"z_pa_h{k}"] = centro_discreto(h["estado"], s.dc)
        out.append(linha)
    return out


def execucao(semente, t_alta=T_ALTA, n=450, n_a=N_A, s_=S, ruido=RUIDO, alfa=0.0):
    """Uma execução da série sintética; os parâmetros nomeados servem à análise de sensibilidade."""
    rnd = random.Random(semente)
    cal = [rnd.gauss(0.0, DESVIO_CAL) for _ in range(2)]
    pares, extras = [], []
    for t in range(n):
        tp = processo(t, t_alta)
        ta, tb = leituras(rnd, t, tp, cal, ruido)
        pares.append((grau(ta), grau(tb)))    # o nó complementa a segunda entrada: lambda = 1 - mu2
        extras.append({"tp": tp, "ta": ta, "tb": tb})
    return processa(pares, n_a, s_, alfa, extras)


def metricas(linhas):
    est = [x["estado"] for x in linhas]
    dom = [tuple(x["dominantes"]) for x in linhas]
    dz = [abs(b["z"] - a["z"]) for a, b in zip(linhas, linhas[1:])]
    dz0 = [abs(b["z0"] - a["z0"]) for a, b in zip(linhas, linhas[1:])]
    dzpa = [abs(b["z_pa"] - a["z_pa"]) for a, b in zip(linhas, linhas[1:])]
    ddcr = [abs(b["dcr"] - a["dcr"]) for a, b in zip(linhas, linhas[1:])]
    dew = [abs(b["dcr_ewma"] - a["dcr_ewma"]) for a, b in zip(linhas, linhas[1:])]
    hist = {}
    for k in HISTERESES:
        eh = [x[f"estado_h{k}"] for x in linhas]
        dzh = [abs(b[f"z_pa_h{k}"] - a[f"z_pa_h{k}"]) for a, b in zip(linhas, linhas[1:])]
        hist[f"trocas_pa_h{k}"] = sum(1 for a, b in zip(eh, eh[1:]) if a != b)
        hist[f"passo_medio_z_pa_h{k}"] = sum(dzh) / len(dzh)
    dist = {}
    for e in est:
        dist[e] = dist.get(e, 0) + 1
    return {"amostras": len(linhas),
            "alarmes_cusum": sum(1 for x in linhas if x["alarme_cusum"]),
            "trocas_pa": sum(1 for a, b in zip(est, est[1:]) if a != b),
            "trocas_dominante": sum(1 for a, b in zip(dom, dom[1:]) if a != b),
            "passo_medio_z": sum(dz) / len(dz), "passo_medio_z0": sum(dz0) / len(dz0),
            "passo_medio_z_pa": sum(dzpa) / len(dzpa), "passo_medio_dcr": sum(ddcr) / len(ddcr),
            "passo_medio_dcr_ewma": sum(dew) / len(dew), "salto_max_dcr_ewma": max(dew),
            "salto_max_z": max(dz), "salto_max_z0": max(dz0), "salto_max_z_pa": max(dzpa), "salto_max_dcr": max(ddcr),
            **hist,
            "abstencoes": sum(1 for x in linhas if x["abst"]),
            "m_aj_medio": sum(x["m_aj"] for x in linhas) / len(linhas),
            "mu_er_medio": sum(x["mu_er"] for x in linhas) / len(linhas),
            "dcr_medio": sum(x["dcr"] for x in linhas) / len(linhas),
            "z_medio": sum(x["z"] for x in linhas) / len(linhas),
            "z0_medio": sum(x["z0"] for x in linhas) / len(linhas),
            "dif_z_z0_media": sum(abs(x["z"] - x["z0"]) for x in linhas) / len(linhas),
            "estados": {k: v / len(linhas) for k, v in sorted(dist.items(), key=lambda kv: -kv[1])}}


def subito(serie, i=320, f=360):
    """O trecho do desvio súbito: a anotação fica parada e só a memória muda."""
    tr = serie[i:f]
    est = [x["estado"] for x in tr]
    t_troca = next((x["t"] for a, x in zip(tr, tr[1:]) if x["estado"] != a["estado"]), None)
    m_troca = next((x["m_aj"] for x in tr if x["t"] == t_troca), None) if t_troca is not None else None
    k = 5
    antes = serie[i - 1]
    atrasos = {"pa": next((x["t"] - i for x in tr if x["estado"] != antes["estado"]), None),
               "z": next((x["t"] - i for x in tr if abs(x["z"] - antes["z"]) > LIMIAR), None),
               "dcr": next((x["t"] - i for x in tr if abs(x["dcr"] - antes["dcr"]) > LIMIAR), None),
               "dcr_ewma": next((x["t"] - i for x in tr if abs(x["dcr_ewma"] - antes["dcr_ewma"]) > LIMIAR), None),
               "cusum": next((x["t"] - i for x in tr if x["alarme_cusum"]), None)}
    for kh in HISTERESES:
        atrasos[f"pa_h{kh}"] = next((x["t"] - i for x in tr if x[f"estado_h{kh}"] != antes[f"estado_h{kh}"]), None)
    return {"inicio": i, "fim": f, "estados_pa": list(dict.fromkeys(est)), "t_troca_pa": t_troca,
            "atrasos": atrasos, "limiar": LIMIAR,
            "dcr_inicio": sum(x["dcr"] for x in tr[:k]) / k, "dcr_fim": sum(x["dcr"] for x in tr[-k:]) / k,
            "dcr_antes": antes["dcr"], "z_antes": antes["z"],
            "m_aj_na_troca": m_troca, "m_aj_inicio": tr[0]["m_aj"], "m_aj_fim": tr[-1]["m_aj"],
            "dc_medio": sum(x["dc"] for x in tr) / len(tr), "dct_medio": sum(x["dct"] for x in tr) / len(tr),
            "z_inicio": sum(x["z"] for x in tr[:k]) / k, "z0_inicio": sum(x["z0"] for x in tr[:k]) / k,
            "z_fim": sum(x["z"] for x in tr[-k:]) / k, "z0_fim": sum(x["z0"] for x in tr[-k:]) / k,
            "z_pa_inicio": tr[0]["z_pa"], "z_pa_fim": tr[-1]["z_pa"],
            "passo_max_z": max(abs(b["z"] - a["z"]) for a, b in zip(tr, tr[1:]))}


def custo(n=20000):
    """Tempo médio por anotação do nó CAPet-PF e do nó CAPet, em microssegundos (CPython)."""
    import time
    from codigo.modelo.cpaet import NoCPAet
    rnd = random.Random(1)
    pares = [(rnd.random(), rnd.random()) for _ in range(n)]
    out = {}
    for nome, classe in (("capet", NoCPAet), ("capet_pf", NoCPAetPF)):
        tempos = []
        for _ in range(3):                      # o menor de três, para descontar interferência do sistema
            no = classe(N_A, S)
            t0 = time.perf_counter()
            for mu, mu2 in pares:
                no.avalia(mu, mu2)
            tempos.append((time.perf_counter() - t0) / n * 1e6)
        out[nome] = min(tempos)
    return out


def sensibilidade(execucoes=100):
    out = []
    for t_alta in (90.0, 93.0, 96.0):
        acc = {"trocas_pa": 0, "trocas_dominante": 0, "passo_medio_z": 0.0, "passo_medio_z0": 0.0,
               "passo_medio_z_pa": 0.0, "abstencoes": 0, "m_aj_medio": 0.0, "dif_z_z0_media": 0.0}
        for sem in range(execucoes):
            m = metricas(execucao(100 + sem, t_alta)[160:260])
            for k in acc:
                acc[k] += m[k]
        out.append({"t_alta": t_alta, "grau": grau(t_alta), **{k: v / execucoes for k, v in acc.items()}})
    return out


CHAVES_MC = ("trocas_pa", "trocas_pa_h3", "trocas_pa_h5", "trocas_dominante", "alarmes_cusum", "passo_medio_z_pa", "passo_medio_z",
             "passo_medio_z0", "passo_medio_dcr", "passo_medio_dcr_ewma", "dif_z_z0_media", "abstencoes")


def _media_dp(valores):
    n = len(valores)
    m = sum(valores) / n
    dp = (sum((v - m) ** 2 for v in valores) / (n - 1)) ** 0.5 if n > 1 else 0.0
    return {"media": m, "dp": dp, "ic95": 1.96 * dp / n ** 0.5}        # ic95: semilargura do intervalo de 95 % da média


def _mc_uma(args):
    """Uma execução do Monte Carlo (função de módulo para o multiprocessing): métricas por trecho e atrasos."""
    sem, kw = args
    serie = execucao(1000 + sem, **kw)
    por_trecho = {}
    for nome, i, f in TRECHOS:
        m = metricas(serie[i:f])
        por_trecho[nome] = {k: m[k] for k in CHAVES_MC}
    return por_trecho, subito(serie)["atrasos"]


def monte_carlo(execucoes=500, **kw):
    """A série inteira repetida com outros desvios e ruídos (sementes 1000 a 1000 + execuções − 1): média e
    desvio-padrão por trecho e atrasos de detecção no desvio súbito. kw: parâmetros de `execucao`."""
    from multiprocessing import Pool
    por_trecho = {nome: {k: [] for k in CHAVES_MC} for nome, _, _ in TRECHOS}
    atrasos = {}
    with Pool() as pool:
        resultados = pool.map(_mc_uma, [(sem, kw) for sem in range(execucoes)], chunksize=8)
    for pt, at in resultados:
        for nome in pt:
            for k in CHAVES_MC:
                por_trecho[nome][k].append(pt[nome][k])
        for k, v in at.items():
            atrasos.setdefault(k, []).append(v)
    out = {"execucoes": execucoes, "parametros": kw,
           "trechos": {nome: {k: _media_dp(v) for k, v in d.items()} for nome, d in por_trecho.items()},
           "atrasos_subito": {k: {"fracao_com_resposta": sum(1 for x in v if x is not None) / len(v),
                                  "atraso_medio": (sum(x for x in v if x is not None) / max(1, sum(1 for x in v if x is not None))),
                                  "atraso_max": max((x for x in v if x is not None), default=None)}
                              for k, v in atrasos.items()}}
    return out


VARIACOES = (("n_a", 5), ("n_a", 20), ("s_", 0.05), ("s_", 0.2), ("ruido", 0.15), ("ruido", 0.6),
             ("alfa", 0.25), ("alfa", 0.5), ("t_alta", 93.0), ("t_alta", 96.0))


def sensibilidade_parametros(execucoes=100):
    """Um parâmetro de cada vez, a partir do caso base (n_a = 10, s = 0,1, ruído 0,3 °C, alfa = 0, T_alta = 90 °C):
    o que muda nos resultados principais, em `execucoes` execuções da série inteira."""
    out = []
    for par, val in (("base", None),) + VARIACOES:
        kw = {} if par == "base" else {par: val}
        mc = monte_carlo(execucoes, **kw)
        t = mc["trechos"]
        out.append({"parametro": par, "valor": val,
                    "patamar_trocas_pa": t["patamar"]["trocas_pa"], "patamar_trocas_pa_h3": t["patamar"]["trocas_pa_h3"],
                    "patamar_passo_z": t["patamar"]["passo_medio_z"], "patamar_passo_z_pa": t["patamar"]["passo_medio_z_pa"],
                    "subito_dif_z_z0": t["subito"]["dif_z_z0_media"], "subito_trocas_pa": t["subito"]["trocas_pa"],
                    "deriva_trocas_pa": t["deriva"]["trocas_pa"], "deriva_passo_z": t["deriva"]["passo_medio_z"],
                    "deriva_abstencoes": t["deriva"]["abstencoes"],
                    "atraso_pa_h3_fracao": mc["atrasos_subito"]["pa_h3"]["fracao_com_resposta"],
                    "atraso_z_fracao": mc["atrasos_subito"]["z"]["fracao_com_resposta"]})
    return out


def main():
    import sys
    rapido = "rapido" in sys.argv[1:]
    serie = execucao(7)
    res = {"parametros": {"t_min": T_MIN, "t_max": T_MAX, "t_normal": T_NORMAL, "t_alta": T_ALTA, "t_degrau": T_DEGRAU, "desvio_subito": DESVIO_SUBITO,
                          "desvio_cal": DESVIO_CAL, "ruido": RUIDO, "deriva": DERIVA, "n_a": N_A, "s": S,
                          "amostras": len(serie)},
           "trechos": {nome: {"inicio": i, "fim": f, **metricas(serie[i:f])} for nome, i, f in TRECHOS},
           "total": metricas(serie),
           "sensibilidade": sensibilidade()}
    res["subito"] = subito(serie)
    res["monte_carlo"] = monte_carlo(50 if rapido else 500)
    res["sensibilidade_parametros"] = sensibilidade_parametros(20 if rapido else 100)
    res["custo_us"] = custo()
    (RAIZ / "resultados" / "estudo_caso").mkdir(parents=True, exist_ok=True)
    (RAIZ / "resultados" / "estudo_caso" / "estudo_caso.json").write_text(json.dumps(res, indent=1, ensure_ascii=False),
                                                          encoding="utf-8")
    (RAIZ / "resultados" / "estudo_caso" / "serie.json").write_text(json.dumps(serie, ensure_ascii=False), encoding="utf-8")
    print("súbito", res["subito"])
    print("atrasos no súbito (Monte Carlo)", res["monte_carlo"]["atrasos_subito"])
    for nome, d in res["monte_carlo"]["trechos"].items():
        print(f"MC {nome:8s}", {k: f"{v['media']:.3f}±{v['dp']:.3f}" for k, v in d.items()})
    for q in res["sensibilidade_parametros"]:
        print(f"sens {q['parametro']:6s} {str(q['valor']):5s}", {k: (f"{v['media']:.3f}±{v['dp']:.3f}" if isinstance(v, dict) else round(v, 3))
                                                              for k, v in q.items() if k not in ("parametro", "valor")})
    print("custo (us/anotação)", res["custo_us"])
    for nome, m in res["trechos"].items():
        print(f"{nome:8s} PA trocas {m['trocas_pa']:3d} dom {m['trocas_dominante']:3d} | passo Z {m['passo_medio_z']:.3f} "
              f"Z0 {m['passo_medio_z0']:.3f} Z_PA {m['passo_medio_z_pa']:.3f} | salto Z {m['salto_max_z']:.3f} "
              f"Z_PA {m['salto_max_z_pa']:.3f} | |Z-Z0| {m['dif_z_z0_media']:.3f} Z0 {m['z0_medio']:+.2f} | "
              f"abst {m['abstencoes']:3d} m_aj {m['m_aj_medio']:.2f} Z {m['z_medio']:+.2f} {m['estados']}")
    print("total", {k: v for k, v in res["total"].items() if k != "estados"})
    for s in res["sensibilidade"]:
        print("sens", s)


if __name__ == "__main__":
    main()
