"""Varredura do reticulado: o para-analisador do CAPet e o bloco Para-Fuzzy do CAPet-PF lado a lado.

Para cada altura de corte m_e_adj em {0,5; 0,7; 0,9} (V_c = m_e_adj, V_ct = 1 - m_e_adj):
  malha      pontos (D_c, D_ct) de -0,95 a 0,95 com passo 0,1, dentro do losango |D_c| + |D_ct| <= 1
             (estado discreto, Z, estados dominantes), para a Figura 3;
  linha      varredura paralela ao eixo da certeza em D_ct = 0,05 e outra paralela ao da contradição em
             D_c = 0,05, com passo 0,01: número de trocas de estado do para-analisador e do estado dominante,
             maior salto de Z e da posição do estado discreto na escala de Z, entre pontos vizinhos;
  notáveis   pontos escolhidos (vértices e travessias dos limites de controle), para a Tabela 2;
  propriedades
     P1  m_e_adj = 0,5 reproduz o Para-Fuzzy com os valores de controle fixos em 1/2 (conferência direta);
     P2  antissimetria Z(-D_c, D_ct) = -Z(D_c, D_ct) (maior desvio na malha);
     P3  continuidade em m_e_adj: para pontos fixos, maior |dZ| quando m_e_adj varia de 0,001 e número de
         trocas do estado discreto no mesmo percurso;
     P4  concordância: fração dos pontos da malha (fora da abstenção) em que o estado discreto do
         para-analisador está entre os dominantes do Para-Fuzzy.
Só a biblioteca padrão.  Uso (na raiz):  python3 -m codigo.experimentos.varredura  ->  resultados/varredura/
"""
import json
from pathlib import Path

from codigo.modelo.cpaet import estado as estado_pa
import codigo.modelo.para_fuzzy as PF
from codigo.modelo.para_fuzzy import centro_discreto, para_fuzzy

RAIZ = Path(__file__).resolve().parents[2]
ALTURAS = (0.5, 0.7, 0.9)
PASSO = 0.1


def grade():
    n = int(round(2 / PASSO))
    return [round(-1 + PASSO / 2 + k * PASSO, 4) for k in range(n)]


def ponto(dc, dct, m):
    vc, vct = m, 1.0 - m
    pf = para_fuzzy(dc, dct, vc, vct)
    e = estado_pa(dc, dct, m)
    abst = (1.0 - abs(dct)) <= m
    return {"dc": dc, "dct": dct, "estado": e, "z_pa": centro_discreto(e, dc), "z": pf["z"],
            "dominantes": pf["dominantes"], "abstencao": abst,
            "ativacoes": {k: round(v, 4) for k, v in pf["ativacoes"].items()}}


def malha(m):
    return [ponto(dc, dct, m) for dct in grade() for dc in grade() if abs(dc) + abs(dct) <= 1.0 + 1e-9]


def trocas(seq):
    return sum(1 for a, b in zip(seq, seq[1:]) if a != b)


def linha(m, eixo, fixo=0.05, passo=0.01):
    xs = [round(-1 + k * passo, 6) for k in range(int(round(2 / passo)) + 1)]
    pts = []
    for x in xs:
        dc, dct = (x, fixo) if eixo == "dc" else (fixo, x)
        if abs(dc) + abs(dct) <= 1.0 + 1e-9:
            pts.append(ponto(dc, dct, m))
    est = [q["estado"] for q in pts]
    dom = [tuple(q["dominantes"]) for q in pts]
    dz = [abs(b["z"] - a["z"]) for a, b in zip(pts, pts[1:])]
    dzpa = [abs(b["z_pa"] - a["z_pa"]) for a, b in zip(pts, pts[1:])]
    return {"eixo": eixo, "fixo": fixo, "passo": passo, "pontos": len(pts),
            "trocas_pa": trocas(est), "trocas_dominante": trocas(dom),
            "salto_max_z": max(dz), "salto_max_z_pa": max(dzpa), "salto_medio_z": sum(dz) / len(dz),
            "estados_pa": list(dict.fromkeys(est)),
            "serie": [{"x": (q["dc"] if eixo == "dc" else q["dct"]), "z": q["z"], "z_pa": q["z_pa"],
                       "estado": q["estado"], "dominantes": q["dominantes"]} for q in pts]}


def notaveis(m):
    """Vértices, centro e pontos a cada lado dos limites de controle ±V_c e ±V_ct."""
    vc, vct, d = m, 1.0 - m, 0.02
    pts = [("vértice t", 0.95, 0.05), ("vértice F", -0.95, 0.05), ("vértice ⊤", 0.05, 0.95),
           ("vértice ⊥", 0.05, -0.95), ("centro", 0.05, 0.05),
           ("D_c = V_c − 0,02", vc - d, 0.05), ("D_c = V_c + 0,02", vc + d, 0.05),
           ("D_ct = V_ct − 0,02", 0.05, vct - d), ("D_ct = V_ct + 0,02", 0.05, vct + d),
           ("diagonal", 0.3, 0.3)]
    out = []
    for nome, dc, dct in pts:
        if abs(dc) + abs(dct) <= 1.0 + 1e-9:
            q = ponto(round(dc, 4), round(dct, 4), m)
            q["nome"] = nome
            out.append(q)
    return out


def p1():
    """Com m_e_adj = 0,5, o bloco é o Para-Fuzzy com V_c = V_ct = 1/2: maior diferença de Z na malha."""
    return max(abs(para_fuzzy(q["dc"], q["dct"], 0.5, 0.5)["z"] - para_fuzzy(q["dc"], q["dct"])["z"])
               for q in malha(0.5))


def p2(m):
    pts = {(q["dc"], q["dct"]): q["z"] for q in malha(m)}
    return max(abs(pts[(dc, dct)] + pts[(round(-dc, 4), dct)]) for (dc, dct) in pts)


def p3(pontos=((0.6, 0.1), (0.8, 0.05), (0.3, 0.2), (0.45, 0.35), (0.2, 0.45)), passo=0.001):
    out = []
    ms = [round(0.5 + k * passo, 6) for k in range(int(round(0.4 / passo)) + 1)]
    for dc, dct in pontos:
        zs = [para_fuzzy(dc, dct, m, 1 - m)["z"] for m in ms]
        est = [estado_pa(dc, dct, m) for m in ms]
        abst = [(1 - abs(dct)) <= m for m in ms]
        out.append({"dc": dc, "dct": dct, "dz_max": max(abs(b - a) for a, b in zip(zs, zs[1:])),
                    "z_inicio": zs[0], "z_fim": zs[-1], "trocas_pa": trocas(est),
                    "estados_pa": list(dict.fromkeys(est)),
                    "m_abstencao": next((m for m, a in zip(ms, abst) if a), None)})
    return out


def p4(m):
    pts = [q for q in malha(m) if not q["abstencao"]]
    ok = sum(1 for q in pts if q["estado"] in q["dominantes"])
    ext = [q for q in pts if q["estado"] in ("t", "F", "⊤", "⊥")]
    ok_ext = sum(1 for q in ext if q["estado"] in q["dominantes"])
    multi = sum(1 for q in pts if len(q["dominantes"]) > 1)
    return {"pontos": len(pts), "concordam": ok / len(pts), "extremos": len(ext),
            "concordam_extremos": ok_ext / len(ext) if ext else None, "mais_de_um_dominante": multi / len(pts)}


ALFAS = (0.0, 0.25, 0.5)


def sem_regra(m, passo=0.01):
    """Lema de cobertura: fração da área do losango sem regra para o pé interno de Q em alfa*V, medida na malha
    fina (pontos fora dos eixos) e prevista pela fórmula 2 alfa^2 V_c V_ct (área do retângulo sem regra sobre a
    área 2 do losango); e efeito de alfa sobre Z fora do retângulo, em relação a alfa = 0."""
    vc, vct = m, 1.0 - m
    xs = [round(-1 + passo / 2 + k * passo, 6) for k in range(int(round(2 / passo)))]
    pts = [(a, b) for a in xs for b in xs if abs(a) + abs(b) <= 1.0]
    z0 = {q: para_fuzzy(q[0], q[1], vc, vct)["z"] for q in pts}
    out = {}
    for alfa in ALFAS:
        pf = {q: para_fuzzy(q[0], q[1], vc, vct, alfa=alfa) for q in pts}
        fora = [q for q in pts if not (abs(q[0]) < alfa * vc and abs(q[1]) < alfa * vct)]
        dif = [abs(pf[q]["z"] - z0[q]) for q in fora]
        out[str(alfa)] = {"medida": sum(1 for q in pts if not pf[q]["ativacoes"]) / len(pts),
                          "formula": 2.0 * alfa ** 2 * vc * vct,
                          "dif_z_fora_media": sum(dif) / len(dif), "dif_z_fora_max": max(dif)}
    return out


def sensibilidade_z(m, passo=0.01):
    """Maior |dZ|/|d(D_c, D_ct)| entre pontos vizinhos da malha fina fora da abstenção e longe da origem
    (|D_c| + |D_ct| > 0,1): constante de Lipschitz numérica de Z, e onde ocorre."""
    vc, vct = m, 1.0 - m
    xs = [round(-1 + passo / 2 + k * passo, 6) for k in range(int(round(2 / passo)))]
    z = {}
    for a in xs:
        for b in xs:
            if abs(a) + abs(b) <= 1.0 and abs(b) < vct - 1e-9 and abs(a) + abs(b) > 0.1:
                z[(a, b)] = para_fuzzy(a, b, vc, vct)["z"]
    pior, onde = 0.0, None
    for (a, b), v in z.items():
        for viz in ((round(a + passo, 6), b), (a, round(b + passo, 6))):
            if viz in z:
                g = abs(z[viz] - v) / passo
                if g > pior:
                    pior, onde = g, (a, b)
    return {"lipschitz": pior, "em": onde}


def cog_vs_singleton(m):
    pts = malha(m)
    difs = [abs(para_fuzzy(q["dc"], q["dct"], m, 1 - m, "cog")["z"]
                - para_fuzzy(q["dc"], q["dct"], m, 1 - m, "singleton")["z"]) for q in pts if not q["abstencao"]]
    return {"max": max(difs), "media": sum(difs) / len(difs)}


def adaptativo_vs_fixo(m):
    """Diferença entre Z com os valores de controle do cubo e Z do Para-Fuzzy fixo (V = 0,5), fora da abstenção."""
    pts = [q for q in malha(m) if not q["abstencao"]]
    difs = [abs(q["z"] - para_fuzzy(q["dc"], q["dct"])["z"]) for q in pts]
    dom = sum(1 for q in pts if set(q["dominantes"]) & set(para_fuzzy(q["dc"], q["dct"])["dominantes"])) / len(pts)
    return {"max": max(difs), "media": sum(difs) / len(difs), "dominante_comum": dom}


def main():
    res = {"alturas": list(ALTURAS), "passo": PASSO,
           "sem_regra": {str(m): sem_regra(m) for m in ALTURAS},
           "lipschitz": {str(m): sensibilidade_z(m) for m in ALTURAS},
           "cog_vs_singleton": {str(m): cog_vs_singleton(m) for m in ALTURAS},
           "adaptativo_vs_fixo": {str(m): adaptativo_vs_fixo(m) for m in ALTURAS},
           "malha": {str(m): malha(m) for m in ALTURAS},
           "linhas": {str(m): {"dc": linha(m, "dc"), "dct": linha(m, "dct")} for m in ALTURAS},
           "notaveis": {str(m): notaveis(m) for m in ALTURAS},
           "p1": p1(), "p2": {str(m): p2(m) for m in ALTURAS}, "p3": p3(),
           "p4": {str(m): p4(m) for m in ALTURAS}}
    (RAIZ / "resultados" / "varredura").mkdir(parents=True, exist_ok=True)
    (RAIZ / "resultados" / "varredura" / "varredura.json").write_text(json.dumps(res, indent=1, ensure_ascii=False),
                                                        encoding="utf-8")
    print("sem regra:", res["sem_regra"])
    print("COG x singleton:", res["cog_vs_singleton"])
    print("adaptativo x fixo:", res["adaptativo_vs_fixo"])
    print("P1 (dif. máx. em m=0,5):", res["p1"])
    print("P2 antissimetria:", res["p2"])
    for q in res["p3"]:
        print("P3", q)
    for m in ALTURAS:
        print("P4", m, res["p4"][str(m)])
        for eixo in ("dc", "dct"):
            L = res["linhas"][str(m)][eixo]
            print(f"  linha {eixo} m={m}: trocas PA {L['trocas_pa']} dominante {L['trocas_dominante']} "
                  f"salto Z {L['salto_max_z']:.3f} salto Z_PA {L['salto_max_z_pa']:.3f} estados {L['estados_pa']}")
        for q in res["notaveis"][str(m)]:
            print(f"  {q['nome']:20s} ({q['dc']:+.2f};{q['dct']:+.2f}) PA {q['estado']:6s} Z {q['z']:+.3f} "
                  f"dom {'/'.join(q['dominantes'])} {'abst' if q['abstencao'] else ''}")


if __name__ == "__main__":
    main()
