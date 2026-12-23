"""Bloco Para-Fuzzy (Da Silva Filho, 2009) com valores de controle ajustáveis.

Recebe o ponto (D_c, D_ct) do reticulado da LPA2v e devolve as ativações dos doze estados lógicos e um valor
único Z em [-1, +1], no lugar do estado discreto que o para-analisador devolveria.

Fuzzificação (triângulos):
  eixo da certeza D_c, com valor de controle V_c:        picos em -1, -V_c, -V_c/2, +V_c/2, +V_c, +1
                                                           (F, QF, RCF, RCt, Qt, t)
  eixo da contradição D_ct, com valor de controle V_ct:  picos em -1, -V_ct, -V_ct/2, +V_ct/2, +V_ct, +1
                                                           (⊥, Q⊥, RC⊥, RC⊤, Q⊤, ⊤)
  pés: os extremos (t, F, ⊤, ⊥) são meios-triângulos com o pé no valor de controle; RC vai de -V/2 a V (ou de
  -V a V/2); Q vai da origem a 1 (ou de -1 à origem). Com V_c = V_ct = 0,5 os picos são os do Para-Fuzzy
  original (±1, ±1/2, ±1/4); o pé de Q na origem, como na implementação de Côrtes et al. (2022), garante que
  toda anotação fora da origem dispara ao menos uma regra (com o pé em V/2, o quadrado |D_c| < V_c/2,
  |D_ct| < V_ct/2 só ativaria combinações RC x RC, que a tabela deixa sem situação definida).
No CAPet-PF, V_c = m_e_adj e V_ct = 1 - m_e_adj, os mesmos limites do para-analisador do CAPet.
Regras: a tabela 6 x 6 do Para-Fuzzy (E = mínimo, OU = máximo).
Saída: doze triângulos de semilargura 1/6 na escala cíclica -1 (⊥), -1/2 (F), 0 (⊤), +1/2 (t), +1 (⊥);
defuzzificação pelo centro de gravidade das contribuições de cada regra (peso a(2 - a) para a ativação a,
área do triângulo cortado), ou pela forma com singletons (peso a).
Saída bidimensional (Z_c, Z_ct): a escala cíclica é um ângulo no reticulado (t em 0, ⊤ em π/2, F em π, ⊥ em
−π/2; estados vizinhos a π/6), e a média vetorial dos estados ativos, com os mesmos pesos, dá um ponto do
disco unitário cujo ângulo é o Z circular e cujo módulo R mede o acordo entre os estados ativos (R = 1 só com
um estado). Resolve o defeito da escala linear, que coloca ⊥ nas duas pontas: ao longo de D_c = 0, com
D_ct < 0, Z = 0 (o valor de ⊤) e, no vértice ⊥, Z salta de −1 a +1.
Só a biblioteca padrão.
"""
from math import atan2, cos, pi, sin, sqrt

TERMOS_C = ("t", "Qt", "RCt", "RCF", "QF", "F")                 # eixo da certeza, de +1 a -1
TERMOS_CT = ("⊥", "Q⊥", "RC⊥", "RC⊤", "Q⊤", "⊤")                 # eixo da contradição, de -1 a +1

# Linhas: termos de D_ct; colunas: termos de D_c (ordem de TERMOS_C). None: combinação sem situação definida.
REGRAS = {
    "⊥":   (None,  None,    "⊥",     "⊥",     None,    None),
    "Q⊥":  (None,  "Qt→⊥",  "Q⊥→t",  "Q⊥→F",  "QF→⊥",  None),
    "RC⊥": ("t",   "Qt→⊥",  None,    None,    "QF→⊥",  "F"),
    "RC⊤": ("t",   "Qt→⊤",  None,    None,    "QF→⊤",  "F"),
    "Q⊤":  (None,  "Qt→⊤",  "Q⊤→t",  "Q⊤→F",  "QF→⊤",  None),
    "⊤":   (None,  None,    "⊤",     "⊤",     None,    None),
}

# Escala cíclica de saída: o estado k tem centro em -1 + k/6. ⊥ ocupa as duas pontas (-1 e +1).
CICLO = ("⊥", "Q⊥→F", "QF→⊥", "F", "QF→⊤", "Q⊤→F", "⊤", "Q⊤→t", "Qt→⊤", "t", "Qt→⊥", "Q⊥→t", "⊥")
CENTRO = {e: -1.0 + k / 6.0 for k, e in enumerate(CICLO) if e != "⊥"}
ESTADOS = tuple(dict.fromkeys(CICLO))                             # os doze, na ordem do ciclo
# Ângulo de cada estado no reticulado: φ = π/2 − πZ_k; t em 0, ⊤ em π/2, F em π, ⊥ em −π/2; passo π/6.
ANGULO = {e: pi / 2.0 - pi * c for e, c in CENTRO.items()}
ANGULO["⊥"] = -pi / 2.0


def tri(x, a, b, c):
    """Triângulo com pés em a e c e vértice em b; a = b ou b = c dão meio-triângulo (patamar além do extremo)."""
    if x <= a or x >= c:
        if (x <= a and a == b) or (x >= c and b == c):
            return 1.0
        return 0.0
    if x <= b:
        return 1.0 if a == b else (x - a) / (b - a)
    return 1.0 if b == c else (c - x) / (c - b)


def funcoes(v, alfa=0.0):
    """(pé, vértice, pé) dos seis triângulos de um eixo com valor de controle v, do negativo ao positivo.

    alfa: posição do pé interno dos termos Q, em fração de v (0: na origem, adotado; 0,5: no desenho original,
    que deixa sem regra o retângulo |D_c| < alfa V_c, |D_ct| < alfa V_ct)."""
    h, q = v / 2.0, alfa * v
    return ((-1.0, -1.0, -v), (-1.0, -v, -q), (-v, -h, h), (-h, h, v), (q, v, 1.0), (v, 1.0, 1.0))


def pertinencias(x, v, termos, alfa=0.0):
    """Pertinência de x em cada termo do eixo; `termos` na ordem do negativo ao positivo."""
    return {t: tri(x, *f) for t, f in zip(termos, funcoes(v, alfa))}


def ativacoes(dc, dct, vc=0.5, vct=0.5, alfa=0.0):
    """Grau de ativação de cada estado (máximo das regras que concluem nele) e as regras disparadas."""
    pc = pertinencias(dc, vc, tuple(reversed(TERMOS_C)), alfa)    # F ... t
    pct = pertinencias(dct, vct, TERMOS_CT, alfa)
    ativ, regras = {}, []
    for lin in TERMOS_CT:
        for col, estado in zip(TERMOS_C, REGRAS[lin]):
            if estado is None:
                continue
            a = min(pct[lin], pc[col])
            if a > 0.0:
                ativ[estado] = max(ativ.get(estado, 0.0), a)
                regras.append((lin, col, estado, a))
    return ativ, regras, pc, pct


def centro(estado, dc):
    """Centro do estado na escala cíclica; ⊥ fica na ponta do lado em que o ponto está."""
    if estado != "⊥":
        return CENTRO[estado]
    return 1.0 if dc > 0 else (-1.0 if dc < 0 else 0.0)


def defuzzifica(ativ, dc, metodo="cog"):
    """Centro de gravidade das contribuições: peso a(2 - a) (áreas) ou a (singletons). Sem regra, Z = 0."""
    num = den = 0.0
    for e, a in ativ.items():
        w = a * (2.0 - a) if metodo == "cog" else a
        num += w * centro(e, dc)
        den += w
    return num / den if den > 0 else 0.0


def vetor(ativ, metodo="cog"):
    """Saída bidimensional: média vetorial (circular) dos estados ativos, com os pesos da defuzzificação.

    Devolve (Z_c, Z_ct, R, Z_circ): Z_c e Z_ct são as componentes no reticulado (eixo da certeza e da
    contradição), R = sqrt(Z_c² + Z_ct²) em [0, 1] é o comprimento médio resultante (1 só com um estado ativo;
    0 com estados opostos em partes iguais), e Z_circ em (−1, 1] é o ângulo da resultante levado de volta à
    escala cíclica, Z_circ = 1/2 − φ/π (⊥ em +1). Sem regra: (0, 0, 0, 0)."""
    sx = sy = den = 0.0
    for e, a in ativ.items():
        w = a * (2.0 - a) if metodo == "cog" else a
        sx += w * cos(ANGULO[e])
        sy += w * sin(ANGULO[e])
        den += w
    if den <= 0.0:
        return 0.0, 0.0, 0.0, 0.0
    zc, zct = sx / den, sy / den
    r = sqrt(zc * zc + zct * zct)
    if r < 1e-12:
        return zc, zct, 0.0, 0.0
    z_circ = 0.5 - atan2(zct, zc) / pi
    if z_circ > 1.0:
        z_circ -= 2.0
    return zc, zct, r, z_circ


def distancia_ciclica(z1, z2):
    """Distância entre dois valores da escala cíclica de Z (perímetro 2)."""
    d = abs(z1 - z2) % 2.0
    return min(d, 2.0 - d)


def dominantes(ativ, tol=1e-9):
    """Estados de maior ativação (empates juntos), na ordem do ciclo."""
    if not ativ:
        return []
    m = max(ativ.values())
    return [e for e in ESTADOS if e in ativ and ativ[e] >= m - tol]


def para_fuzzy(dc, dct, vc=0.5, vct=0.5, metodo="cog", alfa=0.0):
    """Bloco completo: (D_c, D_ct) -> ativações, estados dominantes e valor único Z."""
    ativ, regras, pc, pct = ativacoes(dc, dct, vc, vct, alfa)
    zc, zct, r, z_circ = vetor(ativ, metodo)
    return {"z": defuzzifica(ativ, dc, metodo), "ativacoes": ativ, "dominantes": dominantes(ativ),
            "zc": zc, "zct": zct, "r": r, "z_circ": z_circ,
            "regras": regras, "pert_c": pc, "pert_ct": pct}


def centro_discreto(estado, dc):
    """Posição do estado discreto do para-analisador na mesma escala cíclica, para comparação com Z."""
    return centro(estado, dc)
