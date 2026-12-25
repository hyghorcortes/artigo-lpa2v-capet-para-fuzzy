"""Nó CAPet-PF: o CAPet com o para-analisador trocado pelo bloco Para-Fuzzy.

O filtro de evidência (e, janela, m_e, m_e_adj), a abstenção e o grau resultante mu_ER são os do CAPet
(cpaet.py, sem alteração). Só o passo 7 do algoritmo, o para-analisador que classifica (D_c, D_ct) num dos
doze estados com os limites ±m_e_adj (certeza) e ±(1 - m_e_adj) (contradição), é substituído pelo bloco
Para-Fuzzy (para_fuzzy.py) com os mesmos valores de controle: V_c = m_e_adj e V_ct = 1 - m_e_adj. As
funções de pertinência deslizam, portanto, com a memória da qualidade da evidência, e em m_e_adj = 0,5 o
bloco é o Para-Fuzzy original.

Saída: tudo o que o CAPet devolve (mu_er, estado discreto, abstenção, e, m_e, m_e_adj, D_c, D_ct) mais o
valor único Z, as ativações dos doze estados, os estados dominantes e a saída bidimensional (Z_c, Z_ct), com o
módulo R e o Z circular. Só a biblioteca padrão.
"""
from dataclasses import dataclass

from codigo.modelo.cpaet import NoCPAet, Saida
from codigo.modelo.para_fuzzy import centro_discreto, para_fuzzy


@dataclass
class SaidaPF(Saida):
    z: float = 0.0
    ativacoes: dict = None
    dominantes: list = None
    z_pa: float = 0.0            # o estado discreto do para-analisador na escala de Z, para comparação
    zc: float = 0.0              # saída bidimensional: componente no eixo da certeza
    zct: float = 0.0             # e no eixo da contradição
    r: float = 0.0               # módulo da resultante (acordo entre os estados ativos)
    z_circ: float = 0.0          # ângulo da resultante na escala cíclica
    vc: float = 0.5
    vct: float = 0.5


class NoCPAetPF(NoCPAet):
    def __init__(self, n_a=10, s=0.1, metodo="cog", alfa=0.0):
        super().__init__(n_a, s)
        self.metodo = metodo
        self.alfa = alfa                    # pé interno dos termos Q, em fração de V (0: origem)

    def avalia(self, mu, mu2):
        s = super().avalia(mu, mu2)
        vc, vct = s.m_aj, 1.0 - s.m_aj
        pf = para_fuzzy(s.dc, s.dct, vc, vct, self.metodo, self.alfa)
        return SaidaPF(s.mu_er, s.estado, s.abstencao, s.e, s.m_e, s.m_aj, s.dc, s.dct,
                       z=pf["z"], ativacoes=pf["ativacoes"], dominantes=pf["dominantes"],
                       z_pa=centro_discreto(s.estado, s.dc), vc=vc, vct=vct,
                       zc=pf["zc"], zct=pf["zct"], r=pf["r"], z_circ=pf["z_circ"])
