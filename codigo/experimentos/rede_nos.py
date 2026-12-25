"""Rede de nós CAPet-PF com três motes vizinhos do Intel Lab (21, 22 e 23): redundância tripla com falha em cascata.

Topologia (regras de composição do ESWA 2023, seção 4.2): três nós de par recebem as anotações diretas,
N_AB: (mu = grau(T_A), lambda = 1 − grau(T_B)), N_AC e N_BC do mesmo modo, para a proposição "a temperatura ambiente
está alta"; o nó-objetivo recebe só os mu_ER dos pares, combinados por disjunção e conjunção paraconsistentes:
    composição "inconsistente":  mu_obj = max_k mu_ER,k ;  lambda_obj = 1 − min_k mu_ER,k   (D_ct,obj >= 0)
    composição "indeterminada":  mu_obj = min_k mu_ER,k ;  lambda_obj = 1 − max_k mu_ER,k   (D_ct,obj <= 0)
Na primeira, pares em desacordo aparecem como inconsistência (⊤); na segunda, como indeterminação (⊥), que é o lado
da costura de Z (saida_2d.py), onde se lê (Z_c, Z_ct). Cada nó tem a própria memória m_e_adj. Os nós de par e o
objetivo são CAPet-PF; como o nó devolve também o estado e o mu_ER do CAPet, a rede CAPet sai da mesma passagem.

Diagnóstico (regra de leitura sobre os nós de par, não um nó): o sensor X é "suspeito" quando os dois pares que o
contêm contradizem e o terceiro par não: suspeicao_X = min(|D_ct,XY|, |D_ct,XZ|) − |D_ct,YZ|; a bandeira discreta
exige os dois pares com X em abstenção e o terceiro fora dela, por PERSISTENCIA bins.

Período 18–25/03/2004, medianas de 5 min, só os bins em que os três motes reportaram. Mote 21 (A) deriva em 20/03
e satura em 122 °C em 21/03; o 23 (C) faz o mesmo em 22/03; o 22 (B) em 23–24/03. Quando os três saturam, a rede
vê acordo total em "alta" (falso acordo triplo), limite de qualquer redundância com sensores iguais.
Uso (na raiz): python3 -m codigo.experimentos.rede_nos  ->  resultados/rede_nos/
"""
import csv
import json
from pathlib import Path

from codigo.experimentos.caso_real import LIMIAR_DERIVA, PERSISTENCIA, SATURACAO, grau, inicio_persistente
from codigo.modelo.cpaet_pf import NoCPAetPF
from codigo.experimentos.estudo_caso import N_A, S

RAIZ = Path(__file__).resolve().parents[2]
MOTES = {"A": 21, "B": 22, "C": 23}
PARES = (("A", "B"), ("A", "C"), ("B", "C"))
COMPOSICOES = ("inconsistente", "indeterminada")
LIMIAR_SUSP = 0.25           # suspeição acima disto, por PERSISTENCIA bins, marca o sensor


def carrega():
    linhas = []
    with (RAIZ / "dados" / "intel_lab" / "intel_motes.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ts = {k: r[f"t{m}"] for k, m in MOTES.items()}
            if all(ts.values()):
                linhas.append({"bin": int(r["bin"]), "instante": r["instante"],
                               **{f"t{k}": float(v) for k, v in ts.items()}})
    return linhas


def mediana(v):
    v = sorted(v)
    return v[len(v) // 2]


def eventos(bruto):
    """Início da deriva e saturação de cada mote, na ordem em que falham. Com três motes sãos, X deriva quando se
    afasta persistentemente de mais de LIMIAR_DERIVA °C de cada um dos outros dois (os outros dois seguem juntos).
    Com dois ou um são, a divergência entre pares não aponta culpado: X deriva quando sobe mais de 5 °C acima da
    própria linha de base, a mediana das 24 h anteriores à saturação do mote que falhou antes (critério do caso
    de dois motes)."""
    ev, saos, desde = {}, set(MOTES), 0
    while saos:
        cand = {}
        for x in saos:
            outros = [o for o in saos if o != x]
            if len(outros) >= 2:
                cond = lambda r, x=x, o=outros: all(abs(r[f"t{x}"] - r[f"t{k}"]) > LIMIAR_DERIVA for k in o)
            else:
                base = mediana([r[f"t{x}"] for r in bruto[max(0, desde - 288):desde]])
                cond = lambda r, x=x, b=base: r[f"t{x}"] - b > 5.0
            i = inicio_persistente(bruto, cond, desde)
            if i is not None:
                cand[x] = i
        if not cand:
            break
        x = min(cand, key=cand.get)
        sat = next((i for i, r in enumerate(bruto) if r[f"t{x}"] >= SATURACAO and i >= cand[x]), None)
        ev[x] = {"deriva": cand[x], "saturacao": sat}
        saos.remove(x)
        desde = sat if sat is not None else cand[x]
    return ev


def fases(ev, n):
    """Fases pela ordem dos eventos: 3 sãos, X deriva, X saturado (até a próxima deriva), ..., todos saturados."""
    marcas = [(0, "3 sãos")]
    for x, e in sorted(ev.items(), key=lambda kv: kv[1]["deriva"]):
        marcas.append((e["deriva"], f"{x} deriva"))
        if e["saturacao"] is not None:
            marcas.append((e["saturacao"], f"{x} saturado"))
    marcas.sort()
    if len(ev) == len(MOTES) and all(e["saturacao"] is not None for e in ev.values()):
        marcas[-1] = (marcas[-1][0], "todos saturados")
    out = []
    for (i, nome), (f, _) in zip(marcas, marcas[1:] + [(n, "")]):
        if f > i:
            out.append((nome, i, f))
    return out


def roda(bruto, n_a=N_A, s_=S):
    nos = {p: NoCPAetPF(n_a, s_) for p in PARES}
    obj = {c: NoCPAetPF(n_a, s_) for c in COMPOSICOES}
    serie = []
    for t, r in enumerate(bruto):
        g = {k: grau(r[f"t{k}"]) for k in MOTES}
        lin = {"t": t, "bin": r["bin"], "instante": r["instante"], **{f"t{k}": r[f"t{k}"] for k in MOTES},
               **{f"g{k}": g[k] for k in MOTES}, "pares": {}}
        for p in PARES:
            s = nos[p].avalia(g[p[0]], g[p[1]])      # o nó complementa a segunda entrada
            lin["pares"]["".join(p)] = {"mu_er": s.mu_er, "estado": s.estado, "abst": s.abstencao, "dc": s.dc,
                                        "dct": s.dct, "m_aj": s.m_aj, "z": s.z, "z_pa": s.z_pa, "r": s.r,
                                        "zc": s.zc, "zct": s.zct}
        mus = [lin["pares"]["".join(p)]["mu_er"] for p in PARES]
        lin["obj"] = {}
        for c in COMPOSICOES:
            mu, mu2 = (max(mus), min(mus)) if c == "inconsistente" else (min(mus), max(mus))
            s = obj[c].avalia(mu, mu2)              # lambda_obj = 1 − mu2
            lin["obj"][c] = {"mu": mu, "lam": 1.0 - mu2, "mu_er": s.mu_er, "estado": s.estado, "abst": s.abstencao,
                             "dc": s.dc, "dct": s.dct, "m_aj": s.m_aj, "z": s.z, "z_pa": s.z_pa, "zc": s.zc,
                             "zct": s.zct, "r": s.r, "z_circ": s.z_circ, "dominantes": s.dominantes}
        # diagnóstico por sensor
        lin["susp"], lin["bandeira"] = {}, {}
        for x in MOTES:
            com = ["".join(p) for p in PARES if x in p]
            sem = next("".join(p) for p in PARES if x not in p)
            dcts = {k: abs(lin["pares"][k]["dct"]) for k in com + [sem]}
            lin["susp"][x] = min(dcts[com[0]], dcts[com[1]]) - dcts[sem]
            lin["bandeira"][x] = all(lin["pares"][k]["abst"] for k in com) and not lin["pares"][sem]["abst"]
        serie.append(lin)
    return serie


def metricas_obj(tr, c):
    o = [x["obj"][c] for x in tr]
    est = [s["estado"] for s in o]
    dz = [abs(b["z"] - a["z"]) for a, b in zip(o, o[1:])] or [0.0]
    dzpa = [abs(b["z_pa"] - a["z_pa"]) for a, b in zip(o, o[1:])] or [0.0]
    dv = [((b["zc"] - a["zc"]) ** 2 + (b["zct"] - a["zct"]) ** 2) ** 0.5 for a, b in zip(o, o[1:])] or [0.0]
    dist = {}
    for e in est:
        dist[e] = dist.get(e, 0) + 1
    return {"amostras": len(tr), "trocas_pa": sum(1 for a, b in zip(est, est[1:]) if a != b),
            "passo_medio_z_pa": sum(dzpa) / len(dzpa), "passo_medio_z": sum(dz) / len(dz),
            "passo_medio_vetor": sum(dv) / len(dv), "salto_max_z_pa": max(dzpa), "salto_max_z": max(dz),
            "salto_max_vetor": max(dv), "abstencoes": sum(1 for s in o if s["abst"]),
            "mu_er_medio": sum(s["mu_er"] for s in o) / len(o), "z_medio": sum(s["z"] for s in o) / len(o),
            "r_medio": sum(s["r"] for s in o) / len(o), "dct_medio": sum(s["dct"] for s in o) / len(o),
            "m_aj_medio": sum(s["m_aj"] for s in o) / len(o),
            "estados": {k: v / len(o) for k, v in sorted(dist.items(), key=lambda kv: -kv[1])}}


def metricas_pares(tr):
    out = {}
    for p in PARES:
        k = "".join(p)
        s = [x["pares"][k] for x in tr]
        est = [a["estado"] for a in s]
        out[k] = {"abstencoes": sum(1 for a in s if a["abst"]) / len(s),
                  "trocas_pa": sum(1 for a, b in zip(est, est[1:]) if a != b),
                  "mu_er_medio": sum(a["mu_er"] for a in s) / len(s), "z_medio": sum(a["z"] for a in s) / len(s),
                  "dct_medio": sum(a["dct"] for a in s) / len(s),
                  "t_fracao": sum(1 for a in s if a["estado"] == "t") / len(s)}
    return out


def metricas_diag(tr):
    return {x: {"fracao_bandeira": sum(1 for l in tr if l["bandeira"][x]) / len(tr),
                "susp_media": sum(l["susp"][x] for l in tr) / len(tr)} for x in MOTES}


def atrasos(serie, ev, c="inconsistente"):
    """Para cada sensor que falha: bins da deriva até (i) a bandeira persistente do diagnóstico, (ii) a suspeição
    persistente acima do limiar, (iii) a primeira abstenção do nó-objetivo e (iv) o primeiro par com X em abstenção;
    e o que o par "cego" (os dois sensores restantes) diz nesse meio-tempo."""
    out = {}
    for x, e in ev.items():
        i0 = e["deriva"]
        fim = e["saturacao"] or len(serie)
        ib = inicio_persistente(serie, lambda l, x=x: l["bandeira"][x], i0)
        isu = inicio_persistente(serie, lambda l, x=x: l["susp"][x] > LIMIAR_SUSP, i0)
        iob = next((l["t"] for l in serie[i0:] if l["obj"][c]["abst"]), None)
        com = ["".join(p) for p in PARES if x in p]
        ipar = next((l["t"] for l in serie[i0:] if any(l["pares"][k]["abst"] for k in com)), None)
        # quantos bins, entre a deriva e a saturação, a bandeira apontou X, outro sensor, ou ninguém
        tramo = serie[i0:fim]
        out[x] = {"deriva": i0, "saturacao": e["saturacao"], "instante_deriva": serie[i0]["instante"],
                  "bins_ate_bandeira": None if ib is None else ib - i0,
                  "bins_ate_suspeicao": None if isu is None else isu - i0,
                  "bins_ate_abst_obj": None if iob is None else iob - i0,
                  "bins_ate_abst_par": None if ipar is None else ipar - i0,
                  "bandeira_correta": sum(1 for l in tramo if l["bandeira"][x]) / max(1, len(tramo)),
                  "bandeira_errada": sum(1 for l in tramo if any(l["bandeira"][y] for y in MOTES if y != x))
                  / max(1, len(tramo)),
                  "sensor_mais_suspeito": max(MOTES, key=lambda y: sum(l["susp"][y] for l in tramo))}
    return out


def falso_acordo(serie, ev):
    """O trecho em que só um par ainda tem um sensor são: o par dos dois falhos diz "t" (alta) com confiança, e o
    nó de dois motes da versão Unisanta (par AB) não tem como saber; a rede, sim, enquanto houver um são."""
    ordem = sorted(ev, key=lambda x: ev[x]["deriva"])
    if len(ordem) < 3:
        return None
    x1, x2, x3 = ordem                               # ordem de falha; x3 é o último são
    i = ev[x2]["saturacao"] or ev[x2]["deriva"]
    f = ev[x3]["deriva"]
    if f <= i:
        return None
    tr = serie[i:f]
    par_falhos = next("".join(p) for p in PARES if x3 not in p)
    out = {"inicio": i, "fim": f, "instante_inicio": tr[0]["instante"], "amostras": len(tr),
           "par_dos_falhos": par_falhos, "ultimo_sao": x3,
           "par_falhos_t": sum(1 for l in tr if l["pares"][par_falhos]["estado"] == "t") / len(tr),
           "par_falhos_abst": sum(1 for l in tr if l["pares"][par_falhos]["abst"]) / len(tr),
           "par_falhos_mu_er": sum(l["pares"][par_falhos]["mu_er"] for l in tr) / len(tr)}
    for c in COMPOSICOES:
        o = [l["obj"][c] for l in tr]
        out[f"obj_{c}_abst"] = sum(1 for s in o if s["abst"]) / len(o)
        out[f"obj_{c}_mu_er"] = sum(s["mu_er"] for s in o) / len(o)
        out[f"obj_{c}_dct"] = sum(s["dct"] for s in o) / len(o)
        out[f"obj_{c}_t"] = sum(1 for s in o if s["estado"] == "t") / len(o)
    out["bandeira_ultimo_sao"] = sum(1 for l in tr if l["bandeira"][x3]) / len(tr)
    out["bandeira_falhos"] = sum(1 for l in tr if any(l["bandeira"][y] for y in (x1, x2))) / len(tr)
    # depois: todos saturados
    i3 = ev[x3]["saturacao"]
    if i3 is not None and i3 < len(serie):
        tr3 = serie[i3:]
        out["todos_saturados"] = {"inicio": i3, "amostras": len(tr3),
                                  **{f"obj_{c}_t": sum(1 for l in tr3 if l["obj"][c]["estado"] == "t") / len(tr3)
                                     for c in COMPOSICOES},
                                  "pares_t": sum(1 for l in tr3 for p in PARES if l["pares"]["".join(p)]["estado"] == "t")
                                  / (3 * len(tr3))}
    return out


def main():
    bruto = carrega()
    ev = eventos(bruto)
    serie = roda(bruto)
    fs = fases(ev, len(serie))
    res = {"parametros": {"motes": MOTES, "pares": ["".join(p) for p in PARES], "n_a": N_A, "s": S,
                          "limiar_deriva": LIMIAR_DERIVA, "persistencia": PERSISTENCIA, "limiar_susp": LIMIAR_SUSP,
                          "amostras": len(serie), "inicio": serie[0]["instante"], "fim": serie[-1]["instante"]},
           "eventos": {x: {**e, "instante_deriva": serie[e["deriva"]]["instante"],
                           "instante_saturacao": None if e["saturacao"] is None else serie[e["saturacao"]]["instante"]}
                       for x, e in ev.items()},
           "fases": [{"nome": n, "inicio": i, "fim": f} for n, i, f in fs],
           "obj": {c: {n: metricas_obj(serie[i:f], c) for n, i, f in fs} for c in COMPOSICOES},
           "obj_total": {c: metricas_obj(serie, c) for c in COMPOSICOES},
           "pares": {n: metricas_pares(serie[i:f]) for n, i, f in fs},
           "diagnostico": {n: metricas_diag(serie[i:f]) for n, i, f in fs},
           "atrasos": {c: atrasos(serie, ev, c) for c in COMPOSICOES},
           "falso_acordo": falso_acordo(serie, ev)}
    (RAIZ / "resultados" / "rede_nos").mkdir(parents=True, exist_ok=True)
    (RAIZ / "resultados" / "rede_nos" / "rede_nos.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    leve = [{k: v for k, v in l.items()} for l in serie]
    (RAIZ / "resultados" / "rede_nos" / "serie_rede.json").write_text(json.dumps(leve, ensure_ascii=False), encoding="utf-8")
    print("eventos", res["eventos"])
    print("fases", [(n, i, f) for n, i, f in fs])
    for c in COMPOSICOES:
        print(c, "total", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["obj_total"][c].items() if k != "estados"})
        print("  atrasos", res["atrasos"][c])
    print("falso acordo", res["falso_acordo"])


if __name__ == "__main__":
    main()
