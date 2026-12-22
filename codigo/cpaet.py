"""Nó CPAet: cubo paraconsistente com filtro de evidência e análise temporal (Côrtes, Santos e
Da Silva Filho, Expert Systems with Applications 230, 120536, 2023).

Segue o pseudocódigo do Capítulo 3 do livro (Algoritmos "CPAet detalhado", partes I e II):
  e = |mu - lambda|                       qualidade da evidência (lambda já complementado)
  a janela de n_a amostras só desliza quando e > 0,5; m_e é a média da janela (início: 0,5)
  m_e,adj = max(m_e - s, 0,5)              altura do corte do cubo
  abstenção (mu_ER = 0,5) se phi_E = 1 - |Dct| <= m_e,adj ou d > 1; estado T se Dct >= 0, senão ⊥
  limites do para-analisador: certeza ±m_e,adj, contradição ±(1 - m_e,adj)
Conferido com capet_python/core.py por codigo/verifica_cpaet.py do repositório ~/artigo-lpa2v-rotas-roteamento,
de onde este arquivo foi copiado sem alteração do algoritmo.
"""
from dataclasses import dataclass
from math import sqrt

# Estados lógicos: extremos e não extremos (Q = quase; a seta indica a tendência).
ESTADOS = ("t", "F", "⊤", "⊥", "Qt→⊤", "Q⊤→t", "Qt→⊥", "Q⊥→t", "QF→⊤", "Q⊤→F", "QF→⊥", "Q⊥→F")


@dataclass
class Saida:
    mu_er: float
    estado: str
    abstencao: bool
    e: float
    m_e: float
    m_aj: float
    dc: float
    dct: float


class NoCPAet:
    # Altura do corte do cubo. "pseudocodigo": abstém se phi_E <= m_e,adj, como no pseudocódigo do livro e no código
    # MATLAB publicado com o artigo de 2023 (cápsula do Code Ocean, pan_cpa_et_m_cod.m, com n_a = 10 e s = 0,1): o
    # corte sobe com a qualidade acumulada e a abstenção fica mais frequente. "invertido": abstém se
    # phi_E <= 1 - m_e,adj; não é o método publicado, só uma ablação da análise de sensibilidade do artigo de rotas.
    corte = "pseudocodigo"

    def __init__(self, n_a=10, s=0.1):
        self.n_a, self.s = n_a, s
        self.memoria = [0.5] * n_a

    def avalia(self, mu, mu2):
        """mu: evidência favorável; mu2: segunda entrada, que entra complementada (lambda = 1 - mu2)."""
        lam = 1.0 - mu2
        e = abs(mu - lam)
        if e > 0.5:
            self.memoria = self.memoria[1:] + [e]
        m_e = sum(self.memoria) / self.n_a
        m_aj = max(m_e - self.s, 0.5)

        dc, dct = mu - lam, mu + lam - 1.0
        phi = 1.0 - abs(dct)
        d = sqrt((1.0 - abs(dc)) ** 2 + dct ** 2)
        if phi <= (m_aj if self.corte == "pseudocodigo" else 1.0 - m_aj) or d > 1.0:
            return Saida(0.5, "⊤" if dct >= 0 else "⊥", True, e, m_e, m_aj, dc, dct)

        dcr = 1.0 - d if dc > 0 else (d - 1.0 if dc < 0 else 0.0)
        return Saida((dcr + 1.0) / 2.0, estado(dc, dct, m_aj), False, e, m_e, m_aj, dc, dct)


def estado(dc, dct, m_aj):
    """Para-analisador do CPAet (passo 7 do pseudocódigo)."""
    vmaxc, vminc = m_aj, -m_aj
    vmaxu, vminu = 1.0 - m_aj, m_aj - 1.0
    dct_r = (vmaxc / vmaxu) * dct if vmaxu else float("inf")
    if dc >= vmaxc:
        return "t"
    if dc <= vminc:
        return "F"
    if dct >= vmaxu:
        return "⊤"
    if dct <= vminu:
        return "⊥"
    certeza = abs(dc) >= abs(dct_r)
    if 0 <= dc < vmaxc and 0 <= dct < vmaxu:
        return "Qt→⊤" if certeza else "Q⊤→t"
    if 0 <= dc < vmaxc and vminu < dct < 0:
        return "Qt→⊥" if certeza else "Q⊥→t"
    if vminc < dc < 0 and 0 <= dct < vmaxu:
        return "QF→⊤" if certeza else "Q⊤→F"
    if vminc < dc < 0 and vminu < dct < 0:
        return "QF→⊥" if certeza else "Q⊥→F"
    return "intermediário"
