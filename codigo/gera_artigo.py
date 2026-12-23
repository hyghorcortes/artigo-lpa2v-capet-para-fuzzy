"""Texto do artigo para a Unisanta Science and Technology; gera manuscrito/CAPet_ParaFuzzy_Unisanta.docx.

Corpo em português, título e resumo também em inglês, como nos artigos publicados na revista. Todos os números
saem de resultados/*.json (rode antes varredura.py, estudo_caso.py e figuras.py).
Uso (na raiz do repositório):  python3 codigo/gera_artigo.py
Se editar o .docx à mão, não rode o gerador de novo por cima.
"""
import json
import re
from pathlib import Path

from docx_unisanta import (LARG_COL, LARG_TEXTO, Documento, caixa, equacao, legenda, p, quadro_algoritmo,
                           referencia, secao, subsecao, tabela, texto)
from para_fuzzy import REGRAS, TERMOS_C, TERMOS_CT

RAIZ = Path(__file__).resolve().parent.parent
FIG = RAIZ / "manuscrito" / "figuras"
LOGO = RAIZ / "referencias" / "origem" / "unisanta" / "logo_unisanta.png"     # só na cópia local
VA = json.loads((RAIZ / "resultados" / "varredura.json").read_text(encoding="utf-8"))
EC = json.loads((RAIZ / "resultados" / "estudo_caso.json").read_text(encoding="utf-8"))
SER = json.loads((RAIZ / "resultados" / "serie.json").read_text(encoding="utf-8"))
AUTOR = "Hyghor Miranda Côrtes"
ANO = 2027

REFS = {
    "dacosta1974": "DA COSTA, N. C. A. On the theory of inconsistent formal systems. *Notre Dame Journal of Formal "
                   "Logic*, v. 15, n. 4, p. 497–510, 1974. DOI: https://doi.org/10.1305/ndjfl/1093891487.",
    "belnap1977": "BELNAP, N. D. A useful four-valued logic. In: DUNN, J. M.; EPSTEIN, G. (ed.). *Modern uses of "
                  "multiple-valued logic*. Dordrecht: Reidel, 1977. p. 5–37. "
                  "DOI: https://doi.org/10.1007/978-94-010-1161-7_2.",
    "abe2015": "ABE, J. M.; AKAMA, S.; NAKAMATSU, K. *Introduction to annotated logics*: foundations for "
               "paracomplete and paraconsistent reasoning. Cham: Springer, 2015. "
               "DOI: https://doi.org/10.1007/978-3-319-17912-4.",
    "livro2010": "DA SILVA FILHO, J. I.; LAMBERT-TORRES, G.; ABE, J. M. *Uncertainty treatment using paraconsistent "
                 "logic*: introducing paraconsistent artificial neural networks. Amsterdam: IOS Press, 2010.",
    "jilsa2012": "DA SILVA FILHO, J. I. Treatment of uncertainties with algorithms of the paraconsistent annotated "
                 "logic. *Journal of Intelligent Learning Systems and Applications*, v. 4, n. 2, p. 144–153, 2012. "
                 "DOI: https://doi.org/10.4236/jilsa.2012.42014.",
    "revisao2024": "DE CARVALHO JUNIOR, A.; JUSTO, J. F.; DE OLIVEIRA, A. M.; DA SILVA FILHO, J. I. A comprehensive "
                   "review on paraconsistent annotated evidential logic: algorithms, applications, and perspectives. "
                   "*Engineering Applications of Artificial Intelligence*, v. 127, 107342, 2024. "
                   "DOI: https://doi.org/10.1016/j.engappai.2023.107342.",
    "cep2019": "COELHO, M. S.; DA SILVA FILHO, J. I.; CÔRTES, H. M.; DE CARVALHO JR., A.; BLOS, M. F.; MARIO, M. C.; "
               "ROCCO, A. Hybrid PI controller constructed with paraconsistent annotated logic. *Control Engineering "
               "Practice*, v. 84, p. 112–124, 2019. DOI: https://doi.org/10.1016/j.conengprac.2018.11.007.",
    "sensors2021": "DA SILVA FILHO, J. I. *et al.* Paraconsistent annotated logic algorithms applied in management "
                   "and control of communication network routes. *Sensors*, v. 21, n. 12, 4219, 2021. "
                   "DOI: https://doi.org/10.3390/s21124219.",
    "medeiros2026": "MEDEIROS, M. C.; DE CARVALHO JUNIOR, A.; DE OLIVEIRA, A. M.; DA SILVA FILHO, J. I. Sistema IoT "
                    "de monitoramento de elementos do clima para condições de trabalho com filtro LPA2v. *Unisanta "
                    "Science and Technology*, v. 15, n. 1, p. 12–18, 2026.",
    "carvalho2026": "CARVALHO, A.; DE CARVALHO JUNIOR, A.; DA SILVA FILHO, J. I. Monitoramento de redes industriais "
                    "com LPA2v: comparação contextual com triggers de limiar inspirados na plataforma de monitoramento "
                    "Zabbix. *Unisanta Science and Technology*, v. 15, n. 1, p. 19–24, 2026.",
    "cortes2023": "CÔRTES, H. M.; SANTOS, P. E.; DA SILVA FILHO, J. I. Cubic paraconsistent analysers with evidence "
                  "filter and temporal analysis. *Expert Systems with Applications*, v. 230, 120536, 2023. "
                  "DOI: https://doi.org/10.1016/j.eswa.2023.120536.",
    "tese2023": "CÔRTES, H. M. *Cubo analisador paraconsistente com filtro de evidências e análise temporal*. 2023. "
                "Tese (Doutorado) – Centro Universitário FEI, São Bernardo do Campo, 2023.",
    "zadeh1965": "ZADEH, L. A. Fuzzy sets. *Information and Control*, v. 8, n. 3, p. 338–353, 1965. "
                 "DOI: https://doi.org/10.1016/S0019-9958(65)90241-X.",
    "mamdani1975": "MAMDANI, E. H.; ASSILIAN, S. An experiment in linguistic synthesis with a fuzzy logic "
                   "controller. *International Journal of Man-Machine Studies*, v. 7, n. 1, p. 1–13, 1975. "
                   "DOI: https://doi.org/10.1016/S0020-7373(75)80002-2.",
    "ross2010": "ROSS, T. J. *Fuzzy logic with engineering applications*. 3. ed. Chichester: Wiley, 2010. "
                "DOI: https://doi.org/10.1002/9781119994374.",
    "parafuzzy2009": "DA SILVA FILHO, J. I. *Lógica Para-Fuzzy*: um método de aplicação da lógica paraconsistente e "
                     "fuzzy em sistemas de controle híbridos. Santos: Paralogike, 2009.",
    "dacosta1991": "DA COSTA, N. C. A.; ABE, J. M.; SUBRAHMANIAN, V. S. Remarks on annotated logic. *Zeitschrift für "
                   "mathematische Logik und Grundlagen der Mathematik*, v. 37, p. 561–570, 1991. "
                   "DOI: https://doi.org/10.1002/j.1521-3870.1991.tb00001.x.",
    "mendel1995": "MENDEL, J. M. Fuzzy logic systems for engineering: a tutorial. *Proceedings of the IEEE*, v. 83, "
                  "n. 3, p. 345–377, 1995. DOI: https://doi.org/10.1109/5.364485.",
    "takagi1985": "TAKAGI, T.; SUGENO, M. Fuzzy identification of systems and its applications to modeling and "
                  "control. *IEEE Transactions on Systems, Man, and Cybernetics*, v. SMC-15, n. 1, p. 116–132, 1985. "
                  "DOI: https://doi.org/10.1109/TSMC.1985.6313399.",
    "intel2004": "MADDEN, S. *Intel Lab Data*: 54 Mica2Dot sensors, Intel Berkeley Research Lab, 28 Feb.–5 Apr. 2004. "
                 "Disponível em: http://db.csail.mit.edu/labdata/labdata.html. Acesso em: 22 dez. 2026.",
    "isermann2006": "ISERMANN, R. *Fault-diagnosis systems*: an introduction from fault detection to fault tolerance. "
                    "Berlin: Springer, 2006. DOI: https://doi.org/10.1007/3-540-30368-5.",
    "eswa2022": "CÔRTES, H. M.; SANTOS, P. E.; DA SILVA FILHO, J. I. Monitoring electrical systems data-network "
                "equipment by means of fuzzy and paraconsistent annotated logic. *Expert Systems with Applications*, "
                "v. 187, 115865, 2022. DOI: https://doi.org/10.1016/j.eswa.2021.115865.",
}


def f(x, n=3):
    """Número com vírgula decimal."""
    return f"{x:.{n}f}".replace(".", ",").replace("-", "−")


def pc(x, n=0):
    return f"{100 * x:.{n}f}".replace(".", ",")


def md(d, n=3):
    """Média ± desvio-padrão de uma entrada do Monte Carlo."""
    return f"{f(d['media'], n)} ± {f(d['dp'], n)}"


def est(lista):
    return " / ".join(lista) if lista else "—"


def monta():
    citadas = []

    def cita(m):
        nums = []
        for ch in m.group(1).split(", "):
            ch = ch[1:]
            assert ch in REFS, ch
            if ch not in citadas:
                citadas.append(ch)
            nums.append(citadas.index(ch) + 1)
        nums.sort()
        return "[" + "], [".join(str(n) for n in nums) + "]"

    def C(txt):
        return re.sub(r"\[(@\w+(?:, @\w+)*)\]", cita, txt)

    d = Documento()
    A = d.add
    T = lambda s, recuo=True: A(texto(C(s), recuo))          # noqa: E731

    pr = EC["parametros"]
    tr = EC["trechos"]
    pat, sub, deg, sbt, der, mor = (tr["patamar"], tr["subida"], tr["degrau"], tr["subito"], tr["deriva"],
                                    tr["morto"])
    SB, custo = EC["subito"], EC["custo_us"]
    sens = EC["sensibilidade"]
    p4, lin, sr, cs, af = VA["p4"], VA["linhas"], VA["sem_regra"], VA["cog_vs_singleton"], VA["adaptativo_vs_fixo"]
    razao_pat = pat["passo_medio_z_pa"] / pat["passo_medio_z"]
    s320, s323, s329 = SER[320], SER[SB["t_troca_pa"]], SER[329]
    n_apos = SB["t_troca_pa"] - sbt["inicio"]            # amostras entre a falha e a troca do para-analisador
    dif_max_sbt = max(abs(x["z"] - x["z0"]) for x in SER[sbt["inicio"]:sbt["fim"]])
    z_der_ini = sum(x["z"] for x in SER[der["inicio"]:der["inicio"] + 5]) / 5
    z_der_fim = sum(x["z"] for x in SER[der["fim"] - der["abstencoes"] - 5:der["fim"] - der["abstencoes"]]) / 5
    MC = EC["monte_carlo"]
    mct, atr = MC["trechos"], MC["atrasos_subito"]
    SP = EC["sensibilidade_parametros"]
    CR = json.loads((RAIZ / "resultados" / "caso_real.json").read_text(encoding="utf-8"))
    rt, rev, rda, rpr = CR["trechos"], CR["eventos"], CR["deriva_a"], CR["parametros"]
    rampas = {(q["t_min"], q["t_max"]): q for q in CR["sensibilidade_rampa"]}
    LIP = VA["lipschitz"]

    # ------------------------------------------------------------ primeira parte (uma coluna)
    titulo = "CAPet Para-Fuzzy: Inferência Fuzzy Adaptativa no\nPara-Analisador do Cubo Analisador Paraconsistente"
    titulo_en = "CPAet Para-Fuzzy: Adaptive Fuzzy Inference in the\nPara-Analyser of the Cubic Paraconsistent Analyser"
    A(p("TituloArtigo", titulo))
    A(p("Autores", f"{AUTOR}^{{1}}"))
    A(p("Afiliacao", "^{1} UNISANTA – Grupo de Lógica Paraconsistente Aplicada (GLPA), Universidade Santa Cecília, "
                     "Rua Oswaldo Cruz, 277, Boqueirão, Santos/SP, CEP 11045-907."))
    A(p("Email", "**E-mail:** hyghorcortes@gmail.com"))
    A(p("Recebido", "Received Dec, 2026"))

    resumo = (
        "O Cubo Analisador Paraconsistente com Filtro de Evidência e Análise Temporal (CAPet) é um nó da Lógica "
        "Paraconsistente Anotada com anotação de dois valores (LPA2v) que guarda uma memória da qualidade da "
        "evidência e desloca com ela os limites de controle do seu para-analisador, de modo que uma anotação perto "
        "de um limite muda de estado a cada ruído e pode mudar com a anotação parada. Este artigo troca o "
        "para-analisador do CAPet pelo bloco Para-Fuzzy, que fuzzifica os graus de certeza e de contradição, aplica "
        "uma base de regras e defuzzifica em um valor único *Z*, com os valores de controle das funções de "
        "pertinência presos à altura de corte do cubo, *m*_{e_adj}; filtro de evidência, abstenção e grau de "
        "evidência resultante não mudam. Demonstra-se que o nó reproduz o Para-Fuzzy em *m*_{e_adj} = 0,5, que *Z* é "
        "antissimétrico e contínuo fora da abstenção e que o pé interno das funções Q precisa ficar na origem para "
        "que toda anotação dispare uma regra. Em uma série sintética de dois sensores redundantes, repetida "
        f"{MC['execucoes']} vezes, o para-analisador trocou de estado {md(mct['patamar']['trocas_pa'], 0)} vezes num "
        f"patamar sobre o limite de certeza, enquanto *Z* variou {md(mct['patamar']['passo_medio_z'])} por "
        "amostra; após um desvio súbito de um sensor, trocou de estado só pelo recuo da memória, enquanto *Z* se "
        "acomodou de forma contínua. Três referências delimitam o ganho: o Para-Fuzzy com valores de controle fixos "
        "só difere do nó com a memória cheia; a histerese suprime as trocas, mas atrasa ou perde a resposta ao "
        "desvio súbito; e o grau de evidência resultante, já contínuo, não distingue o sentido da contradição. Com "
        "dados reais de dois motes vizinhos do Intel Lab, uma deriva de sensor por bateria esgotada levou o "
        f"para-analisador de Q⊤→F a ⊤ num salto e *Z* de {f(rda['z_inicio'], 2)} a {f(rda['z_fim'], 2)} em "
        f"{rda['bins_ate_abstencao'] * 5 // 60} h, até a abstenção comum aos dois nós.")
    A(p("Resumo", "**Resumo:** " + resumo, tam=20).replace("<w:r><w:rPr><w:b/><w:sz w:val=\"20\"/>",
                                                           "<w:r><w:rPr><w:b/><w:sz w:val=\"22\"/>", 1))
    A(p("PalavrasChave", "**Palavras-chave:** Lógica Paraconsistente Anotada, LPA2v, CAPet, Para-Fuzzy, "
                         "Lógica Fuzzy, Sensores Redundantes").replace(
        "<w:r><w:rPr><w:b/></w:rPr>", "<w:r><w:rPr><w:b/><w:sz w:val=\"22\"/><w:szCs w:val=\"22\"/></w:rPr>", 1))
    A(p("TituloArtigo", titulo_en, '<w:spacing w:before="200"/>'))
    abstract = (
        "The Cubic Paraconsistent Analyser with Evidence Filter and Temporal Analysis (CPAet) is a node of the "
        "Paraconsistent Annotated Logic with two-valued annotation (PAL2v) that keeps a memory of the evidence "
        "quality and shifts with it the control limits of its para-analyser, so that an annotation near a limit "
        "changes state with every noise and may change while at rest. This paper replaces the para-analyser of the "
        "CPAet with the Para-Fuzzy block, which fuzzifies the degrees of certainty and contradiction, applies a rule "
        "base and defuzzifies into a single value *Z*, with the control values of the membership functions tied to "
        "the cutting height of the cube, *m*_{e_adj}; evidence filter, abstention and resulting evidence degree are "
        "unchanged. It is proved that the node reproduces the Para-Fuzzy at *m*_{e_adj} = 0.5, that *Z* is "
        "antisymmetric and continuous outside the abstention, and that the inner foot of the Q functions must sit at "
        f"the origin for every annotation to fire a rule. In a synthetic series of two redundant sensors, repeated "
        f"{MC['execucoes']} times, the para-analyser changed state {md(mct['patamar']['trocas_pa'], 0).replace(',', '.')} "
        f"times on a plateau over the certainty limit, whereas *Z* varied {md(mct['patamar']['passo_medio_z']).replace(',', '.')} "
        "per sample; after a sudden deviation of one sensor it changed state only because the memory receded, whereas "
        "*Z* settled continuously. Three references bound the gain: the Para-Fuzzy with fixed control values differs "
        "from the node only with the memory full; hysteresis suppresses the changes but delays or misses the response "
        "to the sudden deviation; and the resulting evidence degree, already continuous, does not tell the direction "
        "of the contradiction. With real data from two neighbouring motes of the Intel Lab, a sensor drift caused by "
        f"battery depletion took the para-analyser from Q⊤→F to ⊤ in one jump and *Z* from {rda['z_inicio']:.2f} to "
        f"{rda['z_fim']:.2f} over {rda['bins_ate_abstencao'] * 5 // 60} h, until the abstention common to both nodes.")
    A(p("Resumo", "**Abstract:** " + abstract))
    A(p("PalavrasChave", "**Keywords:** Paraconsistent Annotated Logic, PAL2v, CPAet, Para-Fuzzy, Fuzzy Logic, "
                         "Redundant Sensors"))
    d.inicia_colunas()

    # ------------------------------------------------------------ 1. introdução
    A(secao("Introdução", 1))
    T("A Lógica Paraconsistente Anotada com anotação de dois valores (LPA2v) analisa uma proposição a partir de "
      "um grau de evidência favorável, μ, e de um grau de evidência desfavorável, λ, independentes entre si e "
      "ambos em [0, 1] [@dacosta1974, @dacosta1991, @abe2015, @livro2010]. Da anotação (μ, λ) saem um grau de certeza e um grau de "
      "contradição, e o algoritmo para-analisador compara esses graus com valores de controle para classificar a "
      "anotação em um de doze estados lógicos [@livro2010, @jilsa2012]. Os algoritmos da LPA2v já foram usados em "
      "controle [@cep2019], em gestão de rotas de redes [@sensors2021], em monitoramento de equipamentos [@eswa2022] "
      "e, nesta revista, em filtros para sistemas de monitoramento [@medeiros2026, @carvalho2026]; uma revisão "
      "recente reúne os algoritmos e as aplicações [@revisao2024].")
    T("Dois desenvolvimentos do para-analisador interessam a este trabalho. O primeiro é o Cubo Analisador "
      "Paraconsistente com Filtro de Evidência e Análise Temporal (CAPet; CPAet, na sigla em inglês) [@cortes2023, "
      "@tese2023]. O CAPet acrescenta ao reticulado da LPA2v um terceiro eixo, a qualidade da evidência, guarda uma "
      "memória dessa qualidade e corta o cubo numa altura *m*_{e_adj} que define o reticulado ativo: os valores de "
      "controle do seu para-analisador passam a ser ±*m*_{e_adj} na certeza e ±(1 − *m*_{e_adj}) na contradição, "
      "e o nó se abstém quando a anotação não sustenta uma conclusão nesse reticulado. O segundo é a Lógica "
      "Para-Fuzzy [@parafuzzy2009], que troca a etapa de decisão do para-analisador por um estágio fuzzy "
      "[@zadeh1965, @mamdani1975]: os graus de certeza e de contradição são fuzzificados por funções de pertinência "
      "triangulares, uma base de regras associa cada combinação de termos a um dos doze estados e a defuzzificação "
      "entrega um valor único, *Z*, que varia de forma contínua quando a anotação atravessa a fronteira entre dois "
      "estados. O método foi usado em diagnóstico de equipamentos de redes de dados [@eswa2022].")
    T("Os dois desenvolvimentos atuam em partes diferentes do nó. O CAPet muda *onde* ficam os limites de controle, "
      "e os move com a qualidade da evidência; o Para-Fuzzy muda *como* os limites são usados, trocando a "
      "comparação por pertinências graduais. Mas o para-analisador do CAPet continua a decidir por comparação: uma "
      "anotação que oscila em torno de um limite troca de estado a cada amostra, e, como o limite se move com a "
      "memória, a troca pode ocorrer mesmo com a anotação parada. Este artigo junta os dois desenvolvimentos: o "
      "para-analisador do CAPet é substituído pelo bloco Para-Fuzzy, e os valores de controle das funções de "
      "pertinência passam a ser os limites do cubo, *V*_{c} = *m*_{e_adj} e *V*_{ct} = 1 − *m*_{e_adj}. O resto do "
      "CAPet, o filtro de evidência, a abstenção e o grau de evidência resultante, não muda.")
    T("As contribuições são seis: (i) o nó CAPet Para-Fuzzy (CAPet-PF), em pseudocódigo; (ii) quatro propriedades "
      "do nó, a redução ao Para-Fuzzy original em *m*_{e_adj} = 0,5, a antissimetria de *Z*, a continuidade em "
      "(*D*_{c}, *D*_{ct}) e em *m*_{e_adj} e a concordância com o estado do para-analisador, as três primeiras "
      "demonstradas e a quarta medida, mais um lema que fixa a posição do pé das funções Q; (iii) a varredura do "
      "reticulado para três alturas de corte; (iv) um estudo de caso sintético com dois sensores redundantes de "
      f"temperatura, com um patamar sobre o limite de certeza, um desvio súbito e um desvio lento, em {MC['execucoes']} "
      "execuções e com análise de sensibilidade aos parâmetros; (v) a comparação com três referências: o Para-Fuzzy "
      "com valores de controle fixos, que separa o efeito da inferência fuzzy do efeito da adaptação; o "
      "para-analisador com histerese, a correção usual para trocas por ruído; e o grau de evidência resultante do "
      "próprio CAPet, já contínuo; e (vi) um caso com dados reais, dois motes vizinhos do Intel Lab com deriva e "
      "falha de sensor por bateria esgotada. A Seção 2 resume a LPA2v, o CAPet e o Para-Fuzzy, a Seção 3 descreve "
      "o CAPet-PF, a Seção 4 apresenta os resultados, a Seção 5 os discute e a Seção 6 conclui.")

    # ------------------------------------------------------------ 2. fundamentos
    A(secao("Fundamentos", 2))
    A(subsecao("2.1", "LPA2v e o para-analisador"))
    T("Na LPA2v, a anotação (μ, λ) é analisada por meio do grau de certeza e do grau de contradição "
      "[@livro2010, @jilsa2012],")
    A(equacao(r"D_{c}=\mu-\lambda,\quad D_{ct}=\mu+\lambda-1,", 1))
    T("ambos em [−1, 1]. O ponto (*D*_{c}, *D*_{ct}) cai no losango |*D*_{c}| + |*D*_{ct}| ≤ 1, cujos vértices "
      "são os quatro estados extremos: verdadeiro (t) em *D*_{c} = 1, falso (F) em *D*_{c} = −1, inconsistente "
      "(⊤) em *D*_{ct} = 1 e indeterminado (⊥) em *D*_{ct} = −1 [@belnap1977, @abe2015]. O para-analisador "
      "compara *D*_{c} com os valores de controle ±*V*_{c} e *D*_{ct} com ±*V*_{ct}: fora dos limites, o estado é "
      "um dos quatro extremos; dentro, é um dos oito estados não extremos, nomeados pela região e pela tendência "
      "(por exemplo, Qt→⊤: quase-verdadeiro tendendo a inconsistente), e a tendência é dada pela comparação de "
      "|*D*_{c}| com |*D*_{ct}| reescalado pelos limites. No para-analisador clássico, *V*_{c} = *V*_{ct} = 0,5.",
      recuo=False)

    A(subsecao("2.2", "Analisador cúbico CAPet"))
    T("O CAPet [@cortes2023, @tese2023] recebe a anotação (μ, λ) e calcula a qualidade da evidência,")
    A(equacao(r"e=\abs{\mu-\lambda}=\abs{D_{c}}.", 2))
    T("O nó guarda os últimos *n*_{a} valores de *e* numa janela *W* iniciada com 0,5, e uma anotação só entra "
      "na janela quando *e* > 0,5. A média da janela, *m*_{e}, recebe um ajuste conservador dado pela "
      "sensibilidade *s*,", recuo=False)
    A(equacao(r"m_{e\_adj}=\max\paren{m_{e}-s,\;0,5},", 3))
    T("e *m*_{e_adj}, entre 0,5 e 1 − *s*, é a altura em que o cubo é cortado. Com a distância ao estado de "
      "certeza mais próximo e o intervalo de evidência,", recuo=False)
    A(equacao(r"d=\sqrt{\paren{1-\abs{D_{c}}}^{2}+D_{ct}^{2}},\quad\varphi_{E}=1-\abs{D_{ct}},", 4))
    T("a saída do nó é", recuo=False)
    A(equacao(r"\mu_{ER}=\cases{0,5,&\varphi_{E}\leq m_{e\_adj}\text{ ou }d>1\\\frac{D_{cr}+1}{2},"
              r"&\text{nos demais casos}}", 5))
    T("com *D*_{cr} = 1 − *d* se *D*_{c} > 0, *d* − 1 se *D*_{c} < 0 e 0 se *D*_{c} = 0. O primeiro caso é a "
      "abstenção: a anotação não sustenta uma conclusão no reticulado ativo. Fora da abstenção, a anotação é "
      "classificada por um para-analisador com *V*_{c} = *m*_{e_adj} e *V*_{ct} = 1 − *m*_{e_adj}: com a "
      "memória no estado inicial, o reticulado é o clássico; à medida que a memória se enche de evidências de boa "
      "qualidade, a região dos estados de certeza encolhe e a da contradição cresce. Neste trabalho usam-se "
      "*n*_{a} = 10 e *s* = 0,1, os valores do código publicado com [@cortes2023].", recuo=False)

    A(subsecao("2.3", "Lógica Para-Fuzzy"))
    T("O Para-Fuzzy [@parafuzzy2009] parte do mesmo ponto (*D*_{c}, *D*_{ct}) e descarta a etapa de comparação "
      "do para-analisador. Cada eixo recebe seis funções de pertinência triangulares [@zadeh1965]: no eixo da "
      "certeza, F, QF (quase-falso), RCF e RCt (região comum tendendo a falso e a verdadeiro), Qt e t, com picos "
      "em −1, −1/2, −1/4, 1/4, 1/2 e 1; no eixo da contradição, ⊥, Q⊥, RC⊥, RC⊤, Q⊤ e ⊤, com os mesmos picos. Os "
      "picos ±1/2 são os valores de controle do para-analisador clássico. Uma base de regras SE–ENTÃO de dupla "
      "entrada [@mamdani1975], com E = mínimo e OU = máximo, associa cada combinação de termos a um dos doze "
      "estados (Tabela 1). Os doze estados são dispostos em ordem cíclica numa escala de saída *Z* em [−1, 1], com "
      "⊥ nas duas pontas, F em −1/2, ⊤ em 0 e t em 1/2, e cada estado tem um triângulo de saída de semilargura "
      "1/6 centrado na sua posição. A defuzzificação pelo centro de gravidade das contribuições das regras "
      "[@mendel1995, @ross2010] dá o valor único *Z*, que informa a proximidade das quatro situações extremas e varia de forma "
      "contínua pelo reticulado. O método foi aplicado no diagnóstico de equipamentos de redes de dados, com as "
      "evidências geradas por blocos fuzzy independentes [@eswa2022].")

    # ------------------------------------------------------------ 3. o nó
    A(secao("O nó CAPet Para-Fuzzy", 3))
    A(subsecao("3.1", "Estrutura"))
    T("O CAPet-PF mantém o filtro de evidência, a abstenção e o grau resultante do CAPet e troca o seu "
      "para-analisador pelo bloco Para-Fuzzy (Figura 1). A ligação entre as duas partes está nos valores de "
      "controle: as funções de pertinência do eixo da certeza usam *V*_{c} = *m*_{e_adj} e as do eixo da "
      "contradição, *V*_{ct} = 1 − *m*_{e_adj}, exatamente os limites que o para-analisador do CAPet usaria. A "
      "saída do nó passa a ter duas partes: o grau de evidência resultante μ_{ER} com a indicação de abstenção, "
      "como no CAPet, e o valor único *Z* com as ativações dos doze estados, como no Para-Fuzzy.")
    d.largura_total_inicio()
    d.figura(FIG / "fig1_capet_pf.png", 1,
             "Cadeia do nó CAPet-PF. Em cima, os blocos do CAPet (azul), que não mudam; embaixo, o bloco Para-Fuzzy "
             "(laranja), aberto nas suas três etapas, no lugar do para-analisador original (cinza, tracejado). A "
             "altura de corte *m*_{e_adj}, vinda do filtro de evidência, decide a abstenção e desloca os valores de "
             "controle das funções de pertinência, mostradas para *m*_{e_adj} = 0,5 (azul) e 0,8 (laranja).", largura_total=True, largura_cm=15.5)
    d.largura_total_fim()

    A(subsecao("3.2", "Fuzzificação com valores de controle adaptativos"))
    T("Uma função triangular com pés em *a* e *c* e vértice em *b* é")
    A(equacao(r"T\paren{x;a,b,c}=\max\paren{0,\;\min\paren{\frac{x-a}{b-a},\frac{c-x}{c-b}}},", 6))
    T("com meio-triângulo (patamar além do extremo) quando *a* = *b* ou *b* = *c*. Para um eixo com valor de "
      "controle *V*, os três termos do lado negativo são", recuo=False)
    A(equacao(r"\paren{-1,-1,-V},\quad\paren{-1,-V,0},\quad\paren{-V,-\frac{V}{2},\frac{V}{2}},", 7))
    T("e os três do lado positivo são os seus espelhos, (−*V*/2, *V*/2, *V*), (0, *V*, 1) e (*V*, 1, 1); os picos "
      "ficam em −1, −*V*, −*V*/2, *V*/2, *V* e 1. Com *V* = 0,5, os picos são os do Para-Fuzzy original. "
      "O pé interno dos termos Q fica na origem, como na implementação de [@eswa2022], e não em *V*/2, como no "
      "desenho original, pelo lema seguinte. **Lema (cobertura).** Se o pé interno de Q fica em α*V*, com "
      "0 ≤ α ≤ 1/2, as anotações do retângulo |*D*_{c}| < α*V*_{c}, |*D*_{ct}| < α*V*_{ct} só ativam termos RC, "
      "cujas combinações a Tabela 1 deixa sem situação definida, e o bloco fica sem regra numa fração "
      "2α^{2}*V*_{c}*V*_{ct} da área do losango; fora desse retângulo, ao menos uma regra dispara. Só α = 0 anula "
      f"a fração. Na malha fina, com α = 1/2, a fração medida foi {pc(sr['0.5']['0.5']['medida'], 1)} % para "
      f"*m*_{{e_adj}} = 0,5 e {pc(sr['0.9']['0.5']['medida'], 1)} % para 0,9, contra "
      f"{pc(sr['0.5']['0.5']['formula'], 1)} % e {pc(sr['0.9']['0.5']['formula'], 1)} % da fórmula; a escolha de α "
      "altera *Z* fora do retângulo em média "
      f"{f(sr['0.5']['0.5']['dif_z_fora_media'], 2)} (α = 1/2 contra α = 0, *m*_{{e_adj}} = 0,5). Os pictogramas da Figura 1 mostram os dois "
      "eixos para *m*_{e_adj} = 0,5 e 0,8: com a memória cheia, os termos de certeza se concentram perto de ±1 e "
      "os de contradição, perto da origem, de modo que uma contradição pequena já ativa Q⊤ ou ⊤, assim como "
      "no CAPet uma contradição pequena já sai da região dos estados de certeza.", recuo=False)

    A(subsecao("3.3", "Regras, saída e algoritmo"))
    # Tabela 1: base de regras
    cab = ["*D*_{ct} \\ *D*_{c}"] + [f"**{t}**" for t in TERMOS_C]
    linhas = [cab]
    for lin_ in TERMOS_CT:
        linhas.append([f"**{lin_}**"] + [(e if e else "–") for e in REGRAS[lin_]])
    tab1 = (legenda("Tabela", 1, "Base de regras do Para-Fuzzy [@parafuzzy2009]: linhas, termos de *D*_{ct}; "
                    "colunas, termos de *D*_{c}; célula, estado concluído (X→Y: estado X tendendo a Y). "
                    "– : combinação sem situação definida.", ultimo=False)
            + tabela(linhas, [760] + [657] * 6, alinhamento="lcccccc", tam=16)
            + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    A(caixa(C(tab1), LARG_COL), p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))
    T("A base de regras é a do Para-Fuzzy, sem alteração (Tabela 1). A ativação de cada estado *k* é o máximo, "
      "entre as regras que concluem *k*, do mínimo entre as pertinências dos dois termos da regra,")
    A(equacao(r"a_{k}=\max_{(i,j)\to k}\;\min\paren{\mu_{i}\paren{D_{c}},\;\mu_{j}\paren{D_{ct}}},", 8))
    T("e o valor único é o centro de gravidade das contribuições, com o peso de cada estado igual à área do seu "
      "triângulo de saída cortado na altura *a*_{k} [@ross2010],", recuo=False)
    A(equacao(r"Z=\frac{\sum_{k}a_{k}\paren{2-a_{k}}Z_{k}}{\sum_{k}a_{k}\paren{2-a_{k}}},", 9))
    T("em que *Z*_{k} é a posição do estado na escala cíclica (Figura 3b, eixo da direita): ⊥ em ±1, F em −1/2, "
      "⊤ em 0, t em 1/2 e os estados não extremos a cada 1/6 entre eles. Como ⊥ ocupa as duas pontas, a sua "
      "contribuição entra na ponta do lado em que a anotação está, *Z*_{⊥} = sinal(*D*_{c}). Os estados de maior "
      "ativação são chamados dominantes; empates são informados juntos, como em [@eswa2022]. O Quadro 1 reúne o "
      "procedimento para uma anotação.", recuo=False)
    passos = [
        (0, "*e* ← |μ − λ|;  **se** *e* > 0,5 **então** descartar o valor mais antigo de *W* e acrescentar *e*"),
        (0, "*m*_{e_adj} ← max(média(*W*) − *s*; 0,5)"),
        (0, "*D*_{c} ← μ − λ;  *D*_{ct} ← μ + λ − 1;  *d* e φ_{E} pela Equação (4)"),
        (0, "**se** φ_{E} ≤ *m*_{e_adj} **ou** *d* > 1 **então** abstenção, μ_{ER} ← 0,5 **senão** μ_{ER} pela Equação (5)"),
        (0, "*V*_{c} ← *m*_{e_adj};  *V*_{ct} ← 1 − *m*_{e_adj}"),
        (0, "pertinências de *D*_{c} nos seis termos da Equação (7) com *V*_{c}; de *D*_{ct}, com *V*_{ct}"),
        (0, "**para cada** célula (*i*, *j*) → *k* da Tabela 1: *a*_{k} ← max(*a*_{k}; min(μ_{i}(*D*_{c}); μ_{j}(*D*_{ct})))"),
        (0, "*Z* pela Equação (9), com *Z*_{⊥} = sinal(*D*_{c});  dominantes ← estados com *a*_{k} máximo"),
        (0, "**devolver** μ_{ER}, abstenção, {*a*_{k}}, dominantes, *Z* e *W*"),
    ]
    A(quadro_algoritmo("**Quadro 1.** CAPet-PF para uma anotação.",
                       ["**Entrada:** anotação (μ, λ); janela *W* do nó, com *n*_{a} valores (0,5 no início); "
                        "sensibilidade *s*.",
                        "**Saída:** μ_{ER} e abstenção (como no CAPet); ativações *a*_{k}, estados dominantes e "
                        "valor único *Z* (Para-Fuzzy); *W* atualizada."],
                       passos))
    A(p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))

    A(subsecao("3.4", "Propriedades"))
    p3 = VA["p3"]
    p3_max = max(q["dz_max"] for q in p3)
    p3_trocas = max(q["trocas_pa"] for q in p3)
    T("Quatro propriedades do nó foram conferidas numericamente, na malha de passo 0,1 do losango, deslocada de "
      "0,05 para não cair sobre os eixos; a segunda e a terceira têm demonstração curta.")
    T("**Propriedade 1 – Redução ao Para-Fuzzy.** Com a memória no estado inicial, *m*_{e_adj} = 0,5, "
      "*V*_{c} = *V*_{ct} = 0,5 e as funções da Equação (7) têm os picos do Para-Fuzzy original; o bloco é o "
      f"Para-Fuzzy. A diferença de *Z* entre o CAPet-PF com *m*_{{e_adj}} = 0,5 e o bloco com os valores de "
      f"controle fixos em 1/2 foi {f(VA['p1'], 1)} em todos os pontos da malha.")
    T("**Propriedade 2 – Antissimetria.** *Z*(−*D*_{c}, *D*_{ct}) = −*Z*(*D*_{c}, *D*_{ct}). "
      "*Demonstração.* Pela Equação (7), as funções do eixo da certeza são espelhadas duas a duas, "
      "μ_{t}(−*x*) = μ_{F}(*x*), μ_{Qt}(−*x*) = μ_{QF}(*x*) e μ_{RCt}(−*x*) = μ_{RCF}(*x*), e as do eixo da "
      "contradição não dependem de *D*_{c}. A Tabela 1 é invariante pela troca simultânea das colunas t↔F, "
      "Qt↔QF e RCt↔RCF e dos estados t↔F, Qt→⊤↔QF→⊤, Qt→⊥↔QF→⊥, Q⊤→t↔Q⊤→F e Q⊥→t↔Q⊥→F, com ⊤ e ⊥ fixos; "
      "logo, pela Equação (8), a ativação de cada estado em −*D*_{c} é a do seu par em *D*_{c}. Na escala "
      "cíclica, cada par tem centros opostos, ⊤ está em 0 e *Z*_{⊥} = sinal(*D*_{c}) troca de sinal; como os "
      "pesos *a*_{k}(2 − *a*_{k}) são os mesmos, a Equação (9) troca de sinal. ∎ Na malha, o maior valor de "
      "|*Z*(−*D*_{c}, *D*_{ct}) + *Z*(*D*_{c}, *D*_{ct})|, para as três alturas de corte, foi "
      f"{max(VA['p2'].values()):.0e}".replace("e-", " × 10^{−").replace(".", ",") + "}, erro de arredondamento.")
    T("**Propriedade 3 – Continuidade.** Fora da abstenção e da origem, *Z* é contínuo em (*D*_{c}, *D*_{ct}) e "
      "em *m*_{e_adj}. *Demonstração.* Cada pertinência da Equação (7) é um triângulo cujos vértices, 0, ±*V*/2, "
      "±*V* e ±1, dependem continuamente de *V*; logo é contínua em (*x*, *V*) para 0 < *V* < 1, e *V*_{c} e "
      "*V*_{ct} são funções contínuas de *m*_{e_adj}. Mínimo e máximo preservam a continuidade, de modo que as "
      "ativações *a*_{k} da Equação (8) e os pesos *a*_{k}(2 − *a*_{k}) são contínuos. Os centros *Z*_{k} são "
      "constantes, exceto *Z*_{⊥} = sinal(*D*_{c}). A Equação (9) é um quociente de funções contínuas, contínuo "
      "onde o denominador é positivo, isto é, onde alguma regra está ativa: como os termos Q têm o pé na origem, "
      "toda anotação com *D*_{c} ≠ 0 ativa Qt ou QF e toda anotação com *D*_{ct} ≠ 0 ativa Q⊤ ou Q⊥, e a "
      "Tabela 1 tem regra para Q × Q, Q × RC e RC × Q; só a origem, em que apenas RC × RC está ativo, fica sem "
      "regra. Resta a descontinuidade de *Z*_{⊥}, que só entra em *Z* quando *a*_{⊥} > 0, isto é, quando "
      "|*D*_{ct}| > *V*_{ct} = 1 − *m*_{e_adj}, e aí 1 − |*D*_{ct}| < *m*_{e_adj}: é a região de abstenção. ∎ "
      "Em cinco pontos fixos do reticulado, com *m*_{e_adj} percorrendo de 0,5 a 0,9 em passos de 0,001, a maior "
      f"variação de *Z* por passo foi {f(p3_max)}, enquanto o estado do para-analisador trocou até {p3_trocas} "
      "vezes no mesmo percurso, com a anotação parada. A sensibilidade de *Z* à anotação é limitada: a maior razão "
      "|Δ*Z*|/|Δ(*D*_{c}, *D*_{ct})| na malha fina, fora da abstenção e a mais de 0,1 da origem, foi "
      f"{f(LIP['0.5']['lipschitz'], 1)}, {f(LIP['0.7']['lipschitz'], 1)} e {f(LIP['0.9']['lipschitz'], 1)} para "
      "*m*_{e_adj} = 0,5, 0,7 e 0,9, sempre junto ao centro do reticulado; o para-analisador, por ser descontínuo, "
      "não tem limite.")
    T("**Propriedade 4 – Concordância com o para-analisador.** As fronteiras do para-analisador coincidem com os "
      "picos ±*V* das funções Q e com os pontos em que RC cruza Q, de modo que o estado discreto tende a ser o "
      "dominante do bloco. Nos pontos da malha fora da abstenção, o estado do para-analisador esteve entre os "
      f"dominantes em {pc(p4['0.5']['concordam'])} % dos pontos com *m*_{{e_adj}} = 0,5, "
      f"{pc(p4['0.7']['concordam'])} % com 0,7 e {pc(p4['0.9']['concordam'])} % com 0,9. As divergências "
      "ficam nos estados extremos t e F: a função t é um meio-triângulo que só supera Qt em *D*_{c} > "
      "(1 + *V*_{c})/2, de modo que o bloco declara t dominante mais tarde que o para-analisador, que declara t "
      "já em *D*_{c} ≥ *V*_{c}.")

    # ------------------------------------------------------------ 4. resultados
    A(secao("Resultados", 4))
    A(subsecao("4.1", "Varredura do reticulado"))
    T("A Figura 2 mostra *Z* em todo o losango para *m*_{e_adj} de 0,5 a 0,9, em passos de 0,1, com as "
      "fronteiras do para-analisador do CAPet sobrepostas, as doze regiões numeradas na ordem do ciclo (1 = ⊥, "
      "2 = Q⊥→F, …, 12 = Q⊥→t; painel f) e a região de abstenção clareada. Nas cinco, *Z* passa de −1/2 (F) "
      "a +1/2 (t) ao longo do eixo da certeza e tende a 0 (⊤) no alto, sem degraus nas fronteiras; a transição "
      "entre os lados F e t é mais rápida perto do centro, onde todas as ativações são pequenas, como mostram as "
      "linhas de nível, que se adensam ali e cruzam as fronteiras do para-analisador sem se quebrar. Com a memória "
      "cheia, a faixa fora da abstenção se estreita e *Z* nela depende quase só de *D*_{c}.")
    n5, n9 = {q["nome"]: q for q in VA["notaveis"]["0.5"]}, {q["nome"]: q for q in VA["notaveis"]["0.9"]}
    T("Nos vértices t e F, os dois nós concordam e *Z* vale "
      f"±{f(n5['vértice t']['z'], 2)} com *m*_{{e_adj}} = 0,5 e ±{f(n9['vértice t']['z'], 2)} com 0,9, quando "
      "Qt divide a dominância com t; nos vértices ⊤ e ⊥, os dois se abstêm. A diferença aparece nas "
      f"travessias: ao cruzar *D*_{{c}} = *V*_{{c}}, o para-analisador passa de Qt→⊤ a t e *Z* varia de "
      f"{f(n5['D_c = V_c − 0,02']['z'], 2)} para {f(n5['D_c = V_c + 0,02']['z'], 2)} (0,5) e de "
      f"{f(n9['D_c = V_c − 0,02']['z'], 2)} para {f(n9['D_c = V_c + 0,02']['z'], 2)} (0,9); ao cruzar "
      f"*D*_{{ct}} = *V*_{{ct}}, passa de Q⊤→t a ⊤ com abstenção e *Z* varia de "
      f"{f(n5['D_ct = V_ct − 0,02']['z'], 3)} para {f(n5['D_ct = V_ct + 0,02']['z'], 3)} (0,5).")
    L5, L9 = lin["0.5"]["dc"], lin["0.9"]["dc"]
    T("Numa varredura paralela ao eixo da certeza, em *D*_{ct} = 0,05 e com passo 0,01, o para-analisador "
      f"percorre {len(L5['estados_pa'])} estados com {L5['trocas_pa']} trocas, e a posição do estado discreto na "
      f"escala de *Z* salta {f(L5['salto_max_z_pa'], 2)} a cada troca; o maior passo de *Z* foi "
      f"{f(L5['salto_max_z'], 3)} com *m*_{{e_adj}} = 0,5 e {f(L9['salto_max_z'], 3)} com 0,9.")
    T("A adaptação dos valores de controle é o que distingue o CAPet-PF de um Para-Fuzzy com *V*_{c} = *V*_{ct} = "
      "1/2 aplicado à mesma anotação. Nos pontos da malha fora da abstenção, a diferença média entre os dois "
      f"valores únicos é {f(af['0.5']['media'], 3)} com *m*_{{e_adj}} = 0,5 (Propriedade 1), "
      f"{f(af['0.7']['media'], 3)} com 0,7 e {f(af['0.9']['media'], 3)} com 0,9, com máximo "
      f"{f(af['0.9']['max'], 3)}; o conjunto de estados dominantes coincide em {pc(af['0.5']['dominante_comum'])} %, "
      f"{pc(af['0.7']['dominante_comum'])} % e {pc(af['0.9']['dominante_comum'])} % dos pontos. Com a memória "
      "cheia, o CAPet-PF exige mais certeza para aproximar *Z* de ±1/2 e lê uma contradição pequena como maior do "
      "que o Para-Fuzzy fixo lê, o mesmo deslocamento que o CAPet impõe ao seu para-analisador.")

    # Figura 2 no fim da 4.1: o texto da subseção completa a página e a figura abre a seguinte sem vazio
    d.largura_total_inicio()
    d.figura(FIG / "fig3_mapa_z.png", 2,
             "Reticulados do CAPet-PF para cinco alturas de corte (a–e), com as doze regiões do para-analisador "
             "numeradas em círculos na ordem do ciclo e o campo de cor do valor único *Z*; o painel (f) liga cada "
             "número ao estado e ao valor de *Z* no centro da região. Linhas cheias: fronteiras do para-analisador "
             "do CAPet (±*V*_{c} e ±*V*_{ct}); tracejadas: diagonais que separam as tendências; região clareada: "
             "abstenção do nó (|*D*_{ct}| ≥ 1 − *m*_{e_adj}); linhas brancas: níveis de *Z* a meio caminho entre "
             "centros de estados vizinhos (±1/12, ±1/4, ±5/12), que cruzam as fronteiras sem degrau.",
             largura_total=True, largura_cm=16.0)
    d.largura_total_fim()
    A(subsecao("4.2", "Estudo de caso: dois sensores redundantes de temperatura"))
    T("Dois sensores medem a temperatura de um equipamento, e a proposição analisada é \u201ca temperatura está "
      f"alta\u201d. Cada leitura *T* vira um grau pela rampa linear de {pr['t_min']:.0f} °C (grau 0) a "
      f"{pr['t_max']:.0f} °C (grau 1), com saturação; o sensor A dá μ e o sensor B dá λ = 1 − grau(*T*_{{B}}). "
      "Um nó CAPet e um nó CAPet-PF recebem a mesma anotação. Como o filtro de evidência é o mesmo, os dois têm a "
      "mesma memória, o mesmo *m*_{e_adj}, a mesma abstenção e o mesmo μ_{ER}; só a classificação difere, e é "
      "ela que se compara. Cada sensor tem um desvio de calibração fixo, sorteado com desvio-padrão de "
      f"{f(pr['desvio_cal'], 1)} °C, e ruído de {f(pr['ruido'], 1)} °C por amostra.")
    T(f"A série tem {pr['amostras']} amostras em sete trechos (Figura 3): processo a {pr['t_normal']:.0f} °C "
      f"com sensores sãos (amostras {tr['normal']['inicio']} a {tr['normal']['fim'] - 1}); subida linear até "
      f"{pr['t_alta']:.0f} °C ({sub['inicio']} a {sub['fim'] - 1}); patamar a {pr['t_alta']:.0f} °C "
      f"({pat['inicio']} a {pat['fim'] - 1}), em que o grau vale 0,75 e *D*_{{c}} fica em 0,5, sobre o limite de "
      f"certeza do reticulado clássico; degrau para {pr['t_degrau']:.0f} °C ({deg['inicio']} a {deg['fim'] - 1}), "
      "em que a qualidade 0,8 dos pares enche a memória; desvio súbito de "
      f"−{pr['desvio_subito']:.0f} °C na leitura do sensor B, com o processo parado ({sbt['inicio']} a "
      f"{sbt['fim'] - 1}); desvio crescente de −{f(pr['deriva'], 2)} °C por amostra somado ao súbito "
      f"({der['inicio']} a {der['fim'] - 1}), que faz a contradição crescer; e sensor B morto, com leitura 0 e "
      f"λ = 1 ({mor['inicio']} a {mor['fim'] - 1}); desvio fixo, deriva e falha total são os modos de falha de "
      "sensor usuais no diagnóstico de falhas [@isermann2006]. Três referências acompanham os dois nós. Um bloco "
      "Para-Fuzzy com os valores de controle fixos em 1/2 recebe a mesma anotação; o seu valor único, *Z*_{0}, "
      "separa o efeito da inferência fuzzy do efeito da adaptação dos valores de controle. O grau de evidência "
      "resultante do CAPet, reescalado a [−1, 1] como *D*_{cr} = 2μ_{ER} − 1, é a saída contínua que o CAPet já "
      "tem e diz o que *Z* acrescenta a ela. E o para-analisador com histerese de *k* amostras, que só muda de "
      "estado depois de *k* amostras consecutivas no novo estado, com *k* = 3 e *k* = 5, é a correção usual para "
      "trocas de estado por ruído em classificadores com limiar. Para comparar as classificações na mesma "
      "escala, o estado do para-analisador é colocado na posição *Z*_{k} que ocupa na escala cíclica, chamada "
      f"aqui *Z*_{{PA}}. A Tabela 2 resume cada trecho em {MC['execucoes']} execuções da série, com outros desvios "
      "de calibração e ruídos (média ± desvio-padrão): trocas de estado do para-analisador, sem e com histerese "
      "de 3 amostras, trocas do conjunto de estados dominantes do bloco, passo médio de *Z*_{PA}, de *Z*, de "
      "*Z*_{0} e de *D*_{cr} entre amostras consecutivas, diferença média entre *Z* e *Z*_{0} e abstenções. Os "
      "parágrafos seguintes comentam a execução da Figura 3.")
    nomes = {"normal": "Normal, 63 °C", "subida": "Subida", "patamar": "Patamar, 90 °C", "degrau": "Degrau, 96 °C",
             "subito": "B, desvio súbito", "deriva": "B, deriva", "morto": "B morto"}
    linhas = [["Trecho", "Trocas\nCAPet", "Trocas CAPet\nhisterese 3", "Trocas\nCAPet-PF", "Passo\n*Z*_{PA}",
               "Passo\n*Z*", "Passo\n*Z*_{0}", "Passo\n*D*_{cr}", "|*Z* − *Z*_{0}|\nmédio", "Absten-\nções"]]
    for k in ("normal", "subida", "patamar", "degrau", "subito", "deriva", "morto"):
        m = mct[k]
        linhas.append([nomes[k], md(m["trocas_pa"], 1), md(m["trocas_pa_h3"], 1), md(m["trocas_dominante"], 1),
                       md(m["passo_medio_z_pa"]), md(m["passo_medio_z"]), md(m["passo_medio_z0"]),
                       md(m["passo_medio_dcr"]), md(m["dif_z_z0_media"]), md(m["abstencoes"], 1)])
    tab3 = (legenda("Tabela", 2, f"Trechos da série da Figura 3 em {MC['execucoes']} execuções com outros desvios "
                    "de calibração e ruídos (média ± desvio-padrão). Trocas: mudanças do estado do para-analisador "
                    "(CAPet), sem histerese e com histerese de 3 amostras, e do conjunto de estados dominantes "
                    "(CAPet-PF) entre amostras consecutivas. Passo: média de |Δ*Z*_{PA}|, |Δ*Z*|, |Δ*Z*_{0}| e "
                    "|Δ*D*_{cr}| entre amostras consecutivas. *Z*_{PA} é a posição do estado discreto na escala de "
                    "*Z*; *Z*_{0} é o valor único do Para-Fuzzy com valores de controle fixos; "
                    "*D*_{cr} = 2μ_{ER} − 1 é o grau de evidência resultante do CAPet, comum aos dois nós, assim "
                    "como as abstenções.", ultimo=False)
            + tabela(linhas, [1300, 880, 900, 880, 980, 980, 980, 980, 980, 836], alinhamento="lccccccccc", tam=16)
            + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    nor = tr["normal"]
    # Figura 3 e Tabela 2 logo após a descrição da série, onde são citadas pela primeira vez
    d.largura_total_inicio()
    d.figura(FIG / "fig4_serie.png", 3,
             "Estudo de caso. (a) Leituras dos dois sensores e temperatura do processo; os trechos estão "
             "nomeados no alto e as faixas cinza marcam as falhas do sensor B. (b) Estado do para-analisador do "
             "CAPet, na posição que ocupa na escala cíclica de *Z* (eixo da direita), grau de evidência resultante "
             "reescalado *D*_{cr} = 2μ_{ER} − 1, valor único *Z*_{0} do Para-Fuzzy com valores de controle fixos e "
             "valor único *Z* do CAPet-PF. (c) Altura de corte "
             "*m*_{e_adj}, comum aos dois nós, e amostras com abstenção.",
             largura_total=True, largura_cm=16.0)
    d.largura_total_fim()
    d.largura_total_inicio()
    A(caixa(tab3, LARG_TEXTO), p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    d.largura_total_fim()
    T(f"No trecho normal, a memória encheu-se de pares de qualidade perto de 0,85 e *m*_{{e_adj}} subiu a "
      f"{f(nor['m_aj_medio'], 2)} (Figura 3c); os dois nós deram F, com *Z* em {f(nor['z_medio'], 2)}. Na "
      f"subida, os pares têm qualidade entre 0,5 e 0,6, *m*_{{e_adj}} caiu a 0,5 e o para-analisador trocou de "
      f"estado {sub['trocas_pa']} vezes em {sub['amostras']} amostras, passando por F, QF→⊥, QF→⊤, Qt→⊥ e "
      f"Qt→⊤ conforme o sinal de *D*_{{ct}}, próximo de zero, oscilava com o ruído; *Z*_{{PA}} saltou até "
      f"{f(sub['salto_max_z_pa'], 2)}. *Z* atravessou de −0,5 a +0,5 em poucas amostras, com salto máximo de "
      f"{f(sub['salto_max_z'], 2)} na passagem pelo centro do reticulado, onde a Seção 4.1 já mostrou que a "
      "transição é mais rápida.")
    T(f"O patamar a {pr['t_alta']:.0f} °C é o caso de fronteira. Com *D*_{{c}} ≈ 0,5 = *V*_{{c}} e *D*_{{ct}} ≈ 0, "
      f"o para-analisador alternou entre t, Qt→⊥ e Qt→⊤ ({pc(pat['estados']['t'])} %, "
      f"{pc(pat['estados']['Qt→⊥'])} % e {pc(pat['estados']['Qt→⊤'])} % das amostras), com {pat['trocas_pa']} "
      f"trocas em {pat['amostras']} amostras e passo médio de *Z*_{{PA}} igual a {f(pat['passo_medio_z_pa'])} "
      f"({md(mct['patamar']['trocas_pa'], 1)} trocas nas {MC['execucoes']} execuções, Tabela 2). "
      f"*Z* ficou em {f(pat['z_medio'], 2)} com passo médio {f(pat['passo_medio_z'])}, {razao_pat:.0f} vezes "
      "menor, e salto máximo "
      f"{f(pat['salto_max_z'], 3)}. A posição da anotação sobre o pico de Qt faz Qt→⊤ e Qt→⊥ se alternarem como "
      f"dominantes ({pat['trocas_dominante']} trocas), mas, como os dois ficam a 1/6 de t, um de cada lado, a "
      "alternância não move *Z*: o valor único lê a situação como verdadeira com contradição pequena de sinal "
      f"indefinido, sem oscilar. Como *m*_{{e_adj}} ficou em 0,5, *Z*_{{0}} e *Z* coincidiram (diferença média "
      f"{f(pat['dif_z_z0_media'])}): no patamar, o ganho sobre o CAPet vem todo da inferência fuzzy.")
    T(f"O degrau para {pr['t_degrau']:.0f} °C leva o grau a 0,9 e a qualidade dos pares a 0,8: a memória se enche "
      f"e *m*_{{e_adj}} sobe a {f(deg['m_aj_medio'], 2)} (Figura 3c). Os dois nós dão t sem trocas e *Z* fica em "
      f"{f(deg['z_medio'], 2)}, a {f(deg['dif_z_z0_media'])} de *Z*_{{0}}, porque *D*_{{c}} ≈ 0,8 supera *V*_{{c}} "
      "nos dois casos. É no desvio súbito que a adaptação dos valores de controle aparece (Figura 4). Na amostra "
      f"{sbt['inicio']}, o sensor B passa a ler {pr['desvio_subito']:.0f} °C a menos: *D*_{{c}} cai de "
      f"{f(SER[sbt['inicio'] - 1]['dc'], 2)} para {f(s320['dc'], 2)}, *D*_{{ct}} sobe de 0 para "
      f"{f(s320['dct'], 2)}, e a anotação para aí. O para-analisador do CAPet lê Qt→⊤ nas amostras "
      f"{sbt['inicio']} a {SB['t_troca_pa'] - 1}, porque *D*_{{c}} < *m*_{{e_adj}} = {f(s320['m_aj'], 2)}, e volta "
      f"a t na amostra {SB['t_troca_pa']}, quando *m*_{{e_adj}}, que recua à medida que pares de qualidade 0,65 "
      f"entram na janela, cruza *D*_{{c}} em {f(SB['m_aj_na_troca'], 3)}: a troca de estado ocorre com a anotação "
      "parada, só pelo movimento da memória, o terceiro caso previsto na Propriedade 3. No CAPet-PF, *Z* desce a "
      f"{f(s320['z'], 2)} na amostra {sbt['inicio']} e sobe de forma contínua, com passo máximo "
      f"{f(SB['passo_max_z'], 3)}, até {f(s329['z'], 2)} na amostra 329, quando *m*_{{e_adj}} se estabiliza em "
      f"{f(s329['m_aj'], 2)}, e ali permanece. O Para-Fuzzy fixo vai direto a "
      f"{f(SB['z0_inicio'], 2)} e ali permanece, porque os seus valores de controle não registram que a memória "
      f"estava cheia; a diferença entre *Z* e *Z*_{{0}} chega a {f(dif_max_sbt, 2)} na falha e cai a "
      f"{f(abs(SB['z_fim'] - SB['z0_fim']), 2)} no fim do trecho, com a janela renovada. O CAPet-PF lê a "
      "mesma queda de qualidade que o CAPet lê, mas sem o degrau de 1/6 do para-analisador e sem o salto de "
      "volta.")
    d.figura(FIG / "fig5_subito.png", 4,
             f"Desvio súbito do sensor B (amostras {sbt['inicio'] - 8} a {sbt['fim'] - 1}). (a) Estado do "
             "para-analisador do CAPet na escala de *Z*, *Z*_{0} do Para-Fuzzy com valores de controle fixos e "
             "*Z* do CAPet-PF. (b) Altura de corte *m*_{e_adj}, que é o valor de controle *V*_{c}, graus "
             "*D*_{c} e *D*_{ct} da anotação e grau de evidência resultante reescalado *D*_{cr}.", largura_cm=7.6)
    T(f"Com o desvio crescente somado ao súbito, a contradição cresce "
      f"{f(pr['deriva'] / (pr['t_max'] - pr['t_min']), 4)} por amostra e *m*_{{e_adj}} volta a 0,5. O "
      f"para-analisador foi de t a ⊤ em {der['trocas_pa']} trocas, por Qt→⊤ e Q⊤→t, com saltos de "
      f"{f(der['salto_max_z_pa'], 2)} em *Z*_{{PA}}; *Z* desceu de {f(z_der_ini, 2)} a {f(z_der_fim, 2)} de forma "
      f"gradual, com passo médio {f(der['passo_medio_z'])} e salto máximo {f(der['salto_max_z'], 3)}, e o nó se "
      f"absteve nas últimas {der['abstencoes']} amostras do trecho, quando *D*_{{ct}} chegou a "
      f"1 − *m*_{{e_adj}} = 0,5. Com o sensor B morto, *D*_{{ct}} = μ ≈ 0,9 e os dois nós se abstiveram em todas "
      f"as {mor['amostras']} amostras; o para-analisador deu ⊤ e *Z* ficou em {f(mor['z_medio'], 2)}, entre ⊤ e "
      "Q⊤→F, porque *D*_{c} é levemente negativo. Nesses dois trechos, *Z*_{0} e *Z* coincidem de novo.")
    sb_mc, pa_mc, de_mc = mct["subida"], mct["patamar"], mct["deriva"]
    T("As duas outras referências da Tabela 2 delimitam o ganho. A histerese faz o que se espera dela: com 3 "
      f"amostras, as trocas do para-analisador caem de {md(sb_mc['trocas_pa'], 1)} para "
      f"{md(sb_mc['trocas_pa_h3'], 1)} na subida e de {md(pa_mc['trocas_pa'], 1)} para "
      f"{md(pa_mc['trocas_pa_h3'], 1)} no patamar, e com 5 amostras para {md(sb_mc['trocas_pa_h5'], 1)} e "
      f"{md(pa_mc['trocas_pa_h5'], 1)}. O preço é o atraso e a cegueira a transitórios curtos: no desvio súbito, o "
      f"para-analisador sem histerese, *Z* e *D*_{{cr}} responderam na própria amostra da falha em todas as "
      f"execuções; com histerese de 3 amostras, o para-analisador registrou a passagem por Qt→⊤ em "
      f"{pc(atr['pa_h3']['fracao_com_resposta'])} % das execuções, {atr['pa_h3']['atraso_medio']:.0f} amostras "
      f"depois, e com 5 amostras não a registrou em nenhuma, porque a passagem durou menos de cinco amostras. "
      "A histerese tampouco muda a natureza da saída: na deriva, o para-analisador com histerese ainda desce em "
      f"{md(de_mc['trocas_pa_h3'], 1)} degraus de 1/6. Quanto a *D*_{{cr}}, ele já é contínuo, e o seu passo "
      f"médio, entre {f(min(m['passo_medio_dcr']['media'] for m in mct.values()))} e "
      f"{f(max(m['passo_medio_dcr']['media'] for m in mct.values()))}, é da ordem do de *Z*: a suavidade não é "
      "exclusiva de *Z*; uma média móvel exponencial de *D*_{cr} com fator 0,2 reduz esse passo a "
      f"{f(mct['patamar']['passo_medio_dcr_ewma']['media'])} no patamar, mas responde ao desvio súbito "
      f"{atr['dcr_ewma']['atraso_medio']:.0f} amostras depois. "
      "O que *Z* acrescenta é o sentido da contradição e o estado: *D*_{cr} = ±(1 − *d*) depende "
      "de *D*_{ct} ao quadrado e vale o mesmo para ⊤ e ⊥, para Qt→⊤ e Qt→⊥, enquanto *Z* e as ativações dizem de "
      "que lado está a contradição; e *D*_{cr} acompanha só a anotação, de modo que no desvio súbito caiu de "
      f"{f(SB['dcr_antes'], 2)} para {f(SB['dcr_inicio'], 2)} e ali ficou ({f(SB['dcr_fim'], 2)} no fim do "
      "trecho), enquanto *Z* registrou também a renovação da memória. *D*_{cr} e *Z* são complementares: um mede "
      "quanto a anotação se afasta da certeza, o outro diz em que direção e com que confiança a memória a lê.")
    nomes_par = {"base": "caso base", "n_a": "*n*_{a}", "s_": "*s*", "ruido": "ruído (°C)", "alfa": "α", "t_alta": "*T*_{alta} (°C)"}
    linhas = [["Parâmetro", "Trocas\nCAPet", "Passo\n*Z*", "|*Z* − *Z*_{0}|\nsúbito", "Hist. 3\nresponde", "Abst.\nderiva"]]
    for q in SP:
        nome = nomes_par[q["parametro"]] + ("" if q["valor"] is None else " = " + f"{q['valor']:g}".replace(".", ","))
        linhas.append([nome, md(q["patamar_trocas_pa"], 0), f(q["patamar_passo_z"]["media"]), f(q["subito_dif_z_z0"]["media"]),
                       f"{pc(q['atraso_pa_h3_fracao'])} %", f(q["deriva_abstencoes"]["media"], 1)])
    base = SP[0]
    tab4 = (legenda("Tabela", 3, "Sensibilidade aos parâmetros, um de cada vez a partir do caso base (*n*_{a} = 10, "
                    "*s* = 0,1, ruído 0,3 °C, α = 0, *T*_{alta} = 90 °C), em 100 execuções da série: trocas do "
                    "para-analisador e passo médio de *Z* no patamar, |*Z* − *Z*_{0}| médio no desvio súbito, fração "
                    "das execuções em que o para-analisador com histerese de 3 amostras registrou o desvio súbito e "
                    "abstenções na deriva.", ultimo=False)
            + tabela(linhas, [1250, 950, 560, 700, 640, 606], alinhamento="lccccc", tam=16)
            + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    sp = {(q["parametro"], q["valor"]): q for q in SP}
    T("A Tabela 3 varia um parâmetro de cada vez. As trocas do para-analisador no patamar dependem do ruído "
      f"({md(sp[('ruido', 0.15)]['patamar_trocas_pa'], 0)} com 0,15 °C, {md(sp[('ruido', 0.6)]['patamar_trocas_pa'], 0)} com "
      f"0,6 °C) e somem quando *T*_{{alta}} afasta *D*_{{c}} do limite (93 e 96 °C); o passo de *Z* cresce com o "
      f"ruído na mesma proporção ({f(sp[('ruido', 0.15)]['patamar_passo_z']['media'])} a "
      f"{f(sp[('ruido', 0.6)]['patamar_passo_z']['media'])}), mas sem saltos. A adaptação dos valores de controle "
      f"depende de *s* e de *n*_{{a}}: com *s* = 0,2 a memória quase não sobe de 0,5 e |*Z* − *Z*_{{0}}| no "
      f"desvio súbito cai a {f(sp[('s_', 0.2)]['subito_dif_z_z0']['media'])}; com *s* = 0,05 sobe a "
      f"{f(sp[('s_', 0.05)]['subito_dif_z_z0']['media'])}, e com *n*_{{a}} = 20 a "
      f"{f(sp[('n_a', 20)]['subito_dif_z_z0']['media'])}, porque a janela demora mais a renovar-se. O mesmo "
      "parâmetro decide se a histerese vê o desvio súbito: a passagem do para-analisador por Qt→⊤ dura mais do que "
      f"3 amostras em {pc(sp[('n_a', 20)]['atraso_pa_h3_fracao'])} % das execuções com *n*_{{a}} = 20 e em "
      f"{pc(sp[('n_a', 5)]['atraso_pa_h3_fracao'])} % com *n*_{{a}} = 5. O pé α das funções Q não muda o "
      "para-analisador e, no patamar, reduz o passo de *Z* à metade, porque com α > 0 o ruído de *D*_{ct} deixa "
      "de ativar Q⊤ e Q⊥; a continuidade e as abstenções não dependem de α.")
    A(caixa(tab4, LARG_COL), p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))

    # ------------------------------------------------------------ 4.3 caso real
    A(subsecao("4.3", "Caso real: dois motes vizinhos do Intel Lab"))
    T(f"Para um teste com dados reais usaram-se as leituras de temperatura dos motes {rpr['mote_a']} e {rpr['mote_b']}, "
      "a 5,8 m um do outro, do Intel Berkeley Research Lab [@intel2004], um conjunto público de 54 motes com "
      "leituras a cada 31 s durante 36 dias de 2004. Quando a bateria de um mote se esgota, a sua leitura de "
      "temperatura deriva para cima até saturar em 122 °C: uma deriva real de sensor seguida de falha total. "
      f"Tomaram-se medianas de 5 min de {rpr['inicio'][8:10]} a {rpr['fim'][8:10]}/03 ({rpr['amostras']} bins com os dois "
      f"motes), a proposição \u201ca temperatura ambiente está alta\u201d com rampa de {rpr['t_min']:.0f} °C (grau 0) a "
      f"{rpr['t_max']:.0f} °C (grau 1), μ do mote {rpr['mote_a']} (sensor A) e λ = 1 − grau do mote {rpr['mote_b']} "
      "(sensor B), e os mesmos nós e referências da Seção 4.2. A janela tem (Figura 5a) dois dias de operação "
      "normal, com a sala entre 17 e 26 °C; um aquecimento real a 29 °C na tarde de 20/03, em que os dois motes "
      f"concordam; a deriva do sensor A a partir das {rt['deriva_a']['instante_inicio'][11:]} de 20/03, marcada pelo "
      f"primeiro bin a partir do qual *T*_{{A}} − *T*_{{B}} > {rpr['limiar_deriva']:.0f} °C por uma hora, com "
      f"saturação às {rt['saturado_a']['instante_inicio'][11:]} de 21/03; um dia e meio com A saturado e B são; e a "
      "deriva de B a partir de 23/03. A Tabela 4 resume os trechos.")
    nomes_r = {"normal": "Normal", "aquecimento": "Aquecimento", "retorno": "Retorno", "deriva_a": "A com deriva",
               "saturado_a": "A saturado", "deriva_b": "B com deriva"}
    linhas = [["Trecho", "Bins", "Trocas\nCAPet", "Trocas\nhist. 3", "Passo\n*Z*_{PA}", "Passo\n*Z*", "Salto\nmáx. *Z*", "Absten-\nções"]]
    for k in ("normal", "aquecimento", "retorno", "deriva_a", "saturado_a", "deriva_b"):
        m = rt[k]
        linhas.append([nomes_r[k], str(m["amostras"]), str(m["trocas_pa"]), str(m["trocas_pa_h3"]), f(m["passo_medio_z_pa"]),
                       f(m["passo_medio_z"]), f(m["salto_max_z"], 2), str(m["abstencoes"])])
    tab5 = (legenda("Tabela", 4, "Trechos do caso real (Figura 5), bins de 5 min: trocas do para-analisador sem e "
                    "com histerese de 3 bins, passo médio de *Z*_{PA} e de *Z*, maior |Δ*Z*| e abstenções (comuns "
                    "aos dois nós). O maior salto de *Z*_{PA} foi 1/6 ou mais em todos os trechos com troca.", ultimo=False)
            + tabela(linhas, [1000, 440, 620, 620, 520, 480, 520, 506], alinhamento="lccccccc", tam=16)
            + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    A(caixa(tab5, LARG_COL), p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))
    rn, ra, rd, rs, rb = rt["normal"], rt["aquecimento"], rt["deriva_a"], rt["saturado_a"], rt["deriva_b"]
    T(f"Nos dois dias normais a sala ficou sobre um limite: com *m*_{{e_adj}} ≈ {f(rn['m_aj_medio'], 2)}, *D*_{{c}} "
      f"oscilou em torno de −*V*_{{c}} e o para-analisador trocou de estado {rn['trocas_pa']} vezes "
      f"({rn['trocas_pa_h3']} com histerese), entre F ({pc(rn['estados']['F'])} % dos bins), QF→⊤ "
      f"({pc(rn['estados']['QF→⊤'])} %) e QF→⊥ ({pc(rn['estados']['QF→⊥'])} %). *Z* moveu-se por bin quase tanto "
      f"quanto *Z*_{{PA}} (passo médio {f(rn['passo_medio_z'])} contra {f(rn['passo_medio_z_pa'])}), porque a sala "
      "de fato variava, mas sem degraus: o maior salto de *Z*_{PA} no trecho foi "
      f"{f(rn['salto_max_z_pa'], 2)}, numa passagem rápida pelo centro do reticulado em 19/03, contra "
      f"{f(rn['salto_max_z'], 2)} de *Z* no mesmo ponto. No aquecimento, os dois motes concordaram, os nós deram t "
      f"em {pc(ra['estados']['t'])} % dos bins e *Z* ficou em {f(ra['z_medio'], 2)}. Na deriva de A, a contradição "
      f"já valia {f(rda['dct_inicio'], 2)} quando a divergência passou de {rpr['limiar_deriva']:.0f} °C, e cresceu até "
      f"{f(rda['dct_fim'], 2)} em {rda['bins_ate_abstencao']} bins ({rda['bins_ate_abstencao'] * 5 / 60:.0f} h), quando "
      f"*T*_{{A}} = {f(rda['ta_fim'], 1)} °C contra *T*_{{B}} = {f(rda['tb_fim'], 1)} °C e os dois nós passaram a "
      f"abster-se; nesse intervalo o para-analisador deu um salto, de Q⊤→F a ⊤, e *Z* subiu de {f(rda['z_inicio'], 2)} a "
      f"{f(rda['z_fim'], 2)} com passo máximo {f(rda['passo_max_z'], 3)}. Com A saturado, a abstenção cobriu "
      f"{rs['abstencoes']} dos {rs['amostras']} bins; nas tardes, quando B aqueceu e λ caiu, *D*_{{ct}} recuou e os nós "
      f"deram t em {pc(rs['estados']['t'])} % dos bins: um falso acordo breve entre um sensor morto em 122 °C e um "
      "sensor são aquecido. Com a deriva de B, μ = 1 e λ → 0: *D*_{c} → 1, *D*_{ct} → 0, *m*_{e_adj} subiu a "
      f"{f(rb['m_aj_medio'], 2)} e os dois nós deram t em todos os bins, sem abstenção. A falha dupla produz um "
      "acordo que nenhum nó de duas fontes detecta; é o caso para uma rede de nós com um terceiro mote, fora do "
      "escopo deste artigo. A rampa de conversão, único parâmetro escolhido aqui, muda o quanto a operação normal "
      f"fica sobre um limite: com {rampas[(16.0, 28.0)]['t_min']:.0f}–{rampas[(16.0, 28.0)]['t_max']:.0f} °C o para-analisador "
      f"trocou {rampas[(16.0, 28.0)]['normal_trocas_pa']} vezes nos dias normais e com 20–32 °C, "
      f"{rampas[(20.0, 32.0)]['normal_trocas_pa']}; o tempo até a abstenção na deriva ficou entre "
      f"{min(q['bins_ate_abstencao'] for q in rampas.values())} e {max(q['bins_ate_abstencao'] for q in rampas.values())} "
      "bins em todas, porque depende só de *D*_{ct} e de *m*_{e_adj}.")

    # ------------------------------------------------------------ 5. discussão
    # Figura 5 no fim da 4.3: o texto da subseção completa a página e a figura abre a seguinte sem vazio
    d.largura_total_inicio()
    d.figura(FIG / "fig6_real.png", 5,
             f"Caso real: motes {rpr['mote_a']} (A) e {rpr['mote_b']} (B) do Intel Lab, medianas de 5 min. (a) Leituras; "
             "as faixas cinza marcam a deriva e a saturação de A e a deriva de B. (b) Estado do para-analisador do CAPet "
             "na escala de *Z*, *D*_{cr}, *Z*_{0} e *Z*. (c) Altura de corte *m*_{e_adj} e bins com abstenção.",
             largura_total=True, largura_cm=16.0)
    d.largura_total_fim()
    A(secao("Discussão", 5))
    T("O CAPet-PF separa as duas decisões que o CAPet tomava com o mesmo limiar. A abstenção continua discreta e "
      "com o limiar *m*_{e_adj}: o nó ou devolve um grau ou se abstém, e esse comportamento, que é o que torna o "
      "CAPet útil como detector de contradição entre fontes, não muda. A classificação da anotação fora da "
      "abstenção, por sua vez, deixa de ser uma comparação com o limiar e passa a ser uma inferência fuzzy cujos "
      "valores de controle são o próprio limiar. Assim, as fronteiras do para-analisador não desaparecem: elas "
      "viram os picos das funções Q e os cruzamentos entre RC e Q, e por isso o estado discreto está entre os "
      "dominantes na maior parte do reticulado (Propriedade 4). O que desaparece é o salto na saída quando a "
      "anotação as atravessa.")
    T("A comparação com o Para-Fuzzy de valores de controle fixos diz quando a adaptação importa. *Z* e *Z*_{0} "
      "coincidem sempre que *m*_{e_adj} = 0,5 (Propriedade 1), o que ocorreu no patamar a 90 °C, no desvio lento "
      "e com o sensor morto: nesses trechos, o ganho do CAPet-PF sobre o CAPet é o da inferência fuzzy, e um "
      "Para-Fuzzy fixo daria o mesmo. A adaptação atua quando a memória está cheia, isto é, após uma sequência de "
      f"pares de boa qualidade: na malha, a diferença média entre os dois valores únicos é {f(af['0.7']['media'], 2)} "
      f"com *m*_{{e_adj}} = 0,7 e {f(af['0.9']['media'], 2)} com 0,9; na série, ela apareceu no degrau e no desvio "
      "súbito. Como a memória do CAPet acompanha a perda de qualidade dos pares, a diferença é transitória e dura "
      "o tempo de renovação da janela, *n*_{a} amostras; mas é exatamente nesse transitório que o para-analisador "
      "do CAPet troca de estado sem que a anotação se mova, e é nele que o CAPet-PF entrega uma acomodação "
      "contínua no lugar de um degrau e de um salto de volta. Quem quiser que o nó reaja mais tempo a uma queda "
      "súbita de qualidade pode aumentar *n*_{a} ou *s*; a propriedade de continuidade não depende desses "
      "parâmetros.")
    T("O valor único tem limitações próprias, herdadas da escala cíclica do Para-Fuzzy [@parafuzzy2009]. "
      "Primeiro, *Z* é ambíguo: *Z* = 0,5 pode ser t ou uma mistura em partes iguais de Qt→⊤ e Qt→⊥, e, por "
      "isso, o bloco devolve também as ativações dos doze estados, que desfazem a ambiguidade. Segundo, a "
      "escala tem um corte em ⊥, que ocupa as duas pontas: *Z* muda de sinal quando *D*_{c} troca de sinal com ⊥ "
      "ativo, mas essa região é de abstenção no CAPet, e fora dela *Z* é contínuo. Terceiro, perto do centro do "
      "reticulado todas as ativações são pequenas e *Z* passa rapidamente de um lado ao outro; ali, porém, μ_{ER} "
      "vale aproximadamente 0,5 e a anotação não sustenta conclusão alguma. Quarto, a dominância de t e F "
      "começa em (1 + *V*_{c})/2, mais tarde que no para-analisador; quem precisar do estado extremo no mesmo "
      "ponto pode ler a ativação de t diretamente, que é positiva a partir de *D*_{c} = *V*_{c}.")
    T("A geometria das funções de pertinência é um parâmetro de projeto. Adotaram-se os picos do Para-Fuzzy "
      "original, com os valores de controle no lugar de 1/2, e o pé interno dos termos Q na origem, como na "
      "implementação de [@eswa2022], para que toda anotação dispare ao menos uma regra. O COG com áreas da "
      "Equação (9) pode ser trocado pela forma com singletons, de peso *a*_{k}, próxima da saída dos sistemas de "
      "Takagi–Sugeno [@takagi1985], sem perda de continuidade "
      f"[@ross2010]: na malha, as duas formas diferem em no máximo {f(max(q['max'] for q in cs.values()), 3)} e em "
      f"média {f(max(q['media'] for q in cs.values()), 3)}. O custo do bloco é pequeno: doze pertinências lineares, "
      "no máximo vinte regras e uma média ponderada por anotação. Na implementação em Python puro usada aqui, uma "
      f"anotação custa cerca de {f(custo['capet'], 1)} μs no CAPet e {f(custo['capet_pf'], 1)} μs no CAPet-PF, "
      "o que permite usar o CAPet-PF no lugar do CAPet em redes de nós [@cortes2023] e em algoritmos que "
      "encadeiam nós, como os extratores de efeitos da contradição [@sensors2021].")
    T(f"Os desvios-padrão da Tabela 2, em {MC['execucoes']} execuções, mostram que as trocas do para-analisador "
      "variam muito de uma execução a outra, mas o passo de *Z* e a diferença entre *Z* e *Z*_{0} quase não variam. "
      "O caso real confirmou, com ruído e ciclo diário verdadeiros, os três comportamentos do caso sintético: a "
      "operação normal sobre um limite, a deriva lenta até a abstenção e a saturação; e mostrou um quarto, a falha "
      "dupla com falso acordo, que um nó de duas fontes não vê. Ficam para trabalhos futuros a rede de nós CAPet-PF "
      "com três ou mais fontes, a saída em dois eixos (certeza e contradição) que desfaz a ambiguidade da escala "
      "cíclica, e outras geometrias de funções de pertinência.")

    # ------------------------------------------------------------ 6. conclusão
    A(secao("Conclusão", 6))
    T("Este artigo apresentou o CAPet-PF, o analisador cúbico CAPet com o para-analisador trocado pelo bloco "
      "Para-Fuzzy, cujas funções de pertinência têm os valores de controle *V*_{c} = *m*_{e_adj} e "
      "*V*_{ct} = 1 − *m*_{e_adj}, deslocados pela memória da qualidade da evidência. O filtro de evidência, a "
      "abstenção e o grau de evidência resultante do CAPet não mudam; a classificação passa a ser um valor único "
      "*Z* com as ativações dos doze estados.")
    T("Em *m*_{e_adj} = 0,5 o nó reproduz o Para-Fuzzy original; *Z* é antissimétrico e, fora da abstenção, "
      f"contínuo em (*D*_{{c}}, *D*_{{ct}}) e em *m*_{{e_adj}}; e o estado do para-analisador está entre os "
      f"estados dominantes em {pc(p4['0.5']['concordam'])} % a {pc(p4['0.9']['concordam'])} % dos pontos do "
      "reticulado, com as divergências nos estados extremos.")
    T("No estudo de caso, o para-analisador trocou de estado dezenas de vezes num patamar sobre o limite de "
      "certeza, trocou com a anotação parada após um desvio súbito, só porque a memória recuou, e desceu em "
      "degraus durante um desvio lento, enquanto *Z* ficou estável no patamar, acomodou-se de forma contínua "
      "após o desvio súbito e desceu de forma gradual no desvio lento, até a abstenção comum aos dois nós. A "
      "comparação com um Para-Fuzzy de valores de controle fixos mostrou que a adaptação só atua com a memória "
      "cheia e durante a renovação da janela, e que é nesse transitório que ela faz diferença; a histerese no "
      "para-analisador suprime as trocas no patamar, mas atrasa ou perde a resposta ao desvio súbito; e o grau de "
      "evidência resultante, já contínuo, não diz o sentido da contradição, que *Z* diz. Com dados reais de dois "
      "motes vizinhos, a operação normal sobre um limite, a deriva de um sensor até a abstenção e a saturação "
      "repetiram o quadro do caso sintético. O CAPet-PF é, "
      "assim, indicado quando a saída do nó alimenta um sinal contínuo ou um operador que acompanha tendências; "
      "a decisão de abster-se, que é binária por natureza, continua a cargo do filtro de evidência do CAPet.")

    A(secao("Disponibilidade de código"))
    T("O código em Python do nó CAPet-PF, da varredura do reticulado, da simulação, do caso real e das figuras, com "
      "os arquivos de resultados que geram as tabelas e os valores citados no texto e com as medianas de 5 min dos "
      "motes do Intel Lab, só usa a biblioteca padrão nos cálculos e será publicado em repositório público no GitHub "
      f"após a aceitação do artigo; até lá, pode ser obtido com o autor. As sementes ({MC['execucoes']} execuções, "
      "sementes 1000 em diante; série de referência, semente 7) estão fixadas no código.")

    A(secao("Uso de IA generativa"))
    T("O Claude Code (Anthropic, San Francisco, CA, EUA), com o modelo Claude Fable 5.1, foi usado para escrever o "
      "código em Python do nó, da varredura, da simulação e das figuras, para redigir a primeira versão do texto e "
      "para conferir as referências, sob a direção do autor, que é responsável pelo conteúdo.")

    A(secao("Referências"))
    assert set(citadas) <= set(REFS)
    faltam = set(REFS) - set(citadas)
    assert not faltam, f"referências não citadas: {faltam}"
    for k, ch in enumerate(citadas, 1):
        A(referencia(k, REFS[ch]))

    destino = RAIZ / "manuscrito" / "CAPet_ParaFuzzy_Unisanta.docx"
    d.salva(destino, "Côrtes", "Vol.XX NoX", ANO, titulo=titulo.replace("\n", " "), autor=AUTOR,
            logo=LOGO if LOGO.exists() else None)
    print("gravado", destino, "|", len(citadas), "referências")


if __name__ == "__main__":
    monta()
