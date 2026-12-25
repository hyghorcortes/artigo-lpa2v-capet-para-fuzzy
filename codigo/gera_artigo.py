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
COAUTOR = "João Inácio da Silva Filho"
AUTORES = f"{AUTOR}, {COAUTOR}"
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
    "vergara2012": "VERGARA, A.; VEMBU, S.; AYHAN, T.; RYAN, M. A.; HOMER, M. L.; HUERTA, R. Chemical gas sensor drift "
                   "compensation using classifier ensembles. *Sensors and Actuators B: Chemical*, v. 166–167, "
                   "p. 320–329, 2012. DOI: https://doi.org/10.1016/j.snb.2012.01.074.",
    "rodriguezlujan2014": "RODRIGUEZ-LUJAN, I.; FONOLLOSA, J.; VERGARA, A.; HOMER, M.; HUERTA, R. On the calibration of "
                          "sensor arrays for pattern recognition using the minimal number of experiments. *Chemometrics "
                          "and Intelligent Laboratory Systems*, v. 130, p. 123–134, 2014. "
                          "DOI: https://doi.org/10.1016/j.chemolab.2013.10.012.",
    "page1954": "PAGE, E. S. Continuous inspection schemes. *Biometrika*, v. 41, n. 1–2, p. 100–115, 1954. "
                "DOI: https://doi.org/10.1093/biomet/41.1-2.100.",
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
    titulo = "CAPet Para-Fuzzy: Saída Contínua e Sensível\nà Contradição para Sensores Redundantes"
    titulo_en = "CPAet Para-Fuzzy: A Contradiction-Aware\nContinuous Readout for Redundant Sensors"
    A(p("TituloArtigo", titulo))
    A(p("Autores", f"{AUTOR}^{{1}}, {COAUTOR}^{{1}}"))
    A(p("Afiliacao", "^{1} UNISANTA – Grupo de Lógica Paraconsistente Aplicada (GLPA), Universidade Santa Cecília, "
                     "Rua Oswaldo Cruz, 277, Boqueirão, Santos/SP, CEP 11045-907."))
    A(p("Email", "**E-mail:** hyghorcortes@gmail.com (autor correspondente)[[ e ]]inacio@unisanta.br"))
    A(p("Recebido", "Received Dec, 2026"))

    resumo = (
        "O Cubo Analisador Paraconsistente com Filtro de Evidência e Análise Temporal (CAPet) é um nó da Lógica "
        "Paraconsistente Anotada com anotação de dois valores (LPA2v) que guarda uma memória da qualidade da "
        "evidência e desloca com ela os limites de controle do seu para-analisador, de modo que uma anotação perto "
        "de um limite muda de estado a cada ruído e pode mudar com a anotação parada. Este artigo troca o "
        "para-analisador do CAPet pelo bloco Para-Fuzzy, que fuzzifica os graus de certeza e de contradição, aplica "
        "uma base de regras e defuzzifica em um valor único *Z*, com os valores de controle das funções de "
        "pertinência [[vinculados]] à altura de corte do cubo, *m*_{e_adj}[[. O]] filtro de evidência, [[a]] abstenção e [[o]] grau de "
        "evidência resultante não [[se alteram]]. Demonstra-se que o nó reproduz o Para-Fuzzy em *m*_{e_adj} = 0,5, que *Z* é "
        "antissimétrico e contínuo fora da abstenção e que [[a extremidade interna do suporte das funções Q deve situar-se]] na origem para "
        "que toda anotação [[ative]] uma regra. Em uma série sintética de dois sensores redundantes, repetida "
        f"{MC['execucoes']} vezes, o para-analisador trocou de estado {md(mct['patamar']['trocas_pa'], 0)} vezes [[em um]] "
        f"patamar sobre o limite de certeza, enquanto *Z* variou {md(mct['patamar']['passo_medio_z'])} por "
        "amostra[[. Após uma falha abrupta]] de um sensor, [[o para-analisador]] trocou de estado [[apenas pelo decréscimo da altura de corte]], enquanto *Z* "
        "[[convergiu]] de forma contínua. Três referências delimitam o ganho[[. O]] Para-Fuzzy com valores de controle fixos "
        "só difere do nó [[quando a memória de qualidade está elevada, a]] histerese suprime as trocas, mas atrasa ou perde a resposta "
        "[[à falha abrupta, e o]] grau de evidência resultante, já contínuo, não distingue o sentido da contradição. Com "
        "dados reais de dois motes vizinhos do Intel Lab, uma deriva de sensor por bateria esgotada levou o "
        f"para-analisador de Q⊤→F a ⊤ [[em um único]] salto e *Z* de {f(rda['z_inicio'], 2)} a {f(rda['z_fim'], 2)} em "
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
        "the cutting height of the cube, *m*_{e_adj}[[. The]] evidence filter, abstention and resulting evidence degree are "
        "unchanged. It is proved that the node reproduces the Para-Fuzzy at *m*_{e_adj} = 0.5, that *Z* is "
        "antisymmetric and continuous outside the abstention, and that the [[inner end of the support]] of the Q functions must [[lie]] at "
        f"the origin for every annotation to fire a rule. In a synthetic series of two redundant sensors, repeated "
        f"{MC['execucoes']} times, the para-analyser changed state {md(mct['patamar']['trocas_pa'], 0).replace(',', '.')} "
        f"times on a plateau over the certainty limit, whereas *Z* varied {md(mct['patamar']['passo_medio_z']).replace(',', '.')} "
        "per sample[[. After an abrupt fault]] of one sensor [[the para-analyser]] changed state only because the [[cutting height decreased]], whereas "
        "*Z* settled continuously. Three references bound the gain: the Para-Fuzzy with fixed control values differs "
        "from the node only [[when the quality memory is high,]] hysteresis suppresses the changes but delays or misses the response "
        "to the [[abrupt fault,]] and the resulting evidence degree, already continuous, does not [[indicate]] the direction "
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
      "e, nesta revista, em filtros para sistemas de monitoramento [@medeiros2026, @carvalho2026][[. Uma]] revisão "
      "recente reúne os algoritmos e as aplicações [@revisao2024].")
    T("Dois desenvolvimentos do para-analisador interessam a este trabalho. O primeiro é o Cubo Analisador "
      "Paraconsistente com Filtro de Evidência e Análise Temporal (CAPet[[, ou]] CPAet, na sigla em inglês) [@cortes2023, "
      "@tese2023]. O CAPet acrescenta ao reticulado da LPA2v um terceiro eixo, a qualidade da evidência, [[mantém]] uma "
      "memória dessa qualidade e [[secciona]] o cubo [[em uma]] altura *m*_{e_adj} que define o reticulado ativo: os valores de "
      "controle do seu para-analisador passam a ser ±*m*_{e_adj} na certeza e ±(1 − *m*_{e_adj}) na contradição, "
      "e o nó se abstém quando a anotação não sustenta uma conclusão nesse reticulado. O segundo é a Lógica "
      "Para-Fuzzy [@parafuzzy2009], que [[substitui]] a etapa de decisão do para-analisador por um estágio fuzzy "
      "[@zadeh1965, @mamdani1975]: os graus de certeza e de contradição são fuzzificados por funções de pertinência "
      "triangulares, uma base de regras associa cada combinação de termos a um dos doze estados e a defuzzificação "
      "entrega um valor único, *Z*, que varia de forma contínua quando a anotação atravessa a fronteira entre dois "
      "estados. O método foi usado em diagnóstico de equipamentos de redes de dados [@eswa2022].")
    T("Os dois desenvolvimentos atuam em partes diferentes do nó. O CAPet muda *onde* ficam os limites de controle, "
      "e os move com a qualidade da evidência[[. O]] Para-Fuzzy muda *como* os limites são usados, [[substituindo]] a "
      "comparação por pertinências graduais. [[Entretanto, o]] para-analisador do CAPet continua a decidir por comparação: uma "
      "anotação que oscila em torno de um limite troca de estado a cada amostra, e, como o limite se move com a "
      "memória, a troca pode ocorrer mesmo com a anotação [[estacionária]]. Este artigo [[integra]] os dois desenvolvimentos: o "
      "para-analisador do CAPet é substituído pelo bloco Para-Fuzzy, e os valores de controle das funções de "
      "pertinência passam a ser os limites do cubo, *V*_{c} = *m*_{e_adj} e *V*_{ct} = 1 − *m*_{e_adj}. [[Os demais componentes do]] "
      "CAPet, o filtro de evidência, a abstenção e o grau de evidência resultante, não [[se alteram]].")
    T("As contribuições são seis: (i) o nó CAPet Para-Fuzzy (CAPet-PF), em pseudocódigo[[,]] (ii) quatro propriedades "
      "do nó, a redução ao Para-Fuzzy original em *m*_{e_adj} = 0,5, a antissimetria de *Z*, a continuidade em "
      "(*D*_{c}, *D*_{ct}) e em *m*_{e_adj} e a concordância com o estado do para-analisador, as três primeiras "
      "demonstradas e a quarta medida, [[além de]] um lema que fixa a posição [[da extremidade interna do suporte]] das funções Q[[,]] (iii) a varredura do "
      "reticulado para três alturas de corte[[,]] (iv) um estudo de caso sintético com dois sensores redundantes de "
      f"temperatura, com um patamar sobre o limite de certeza, [[uma falha abrupta e uma deriva]], em {MC['execucoes']} "
      "execuções e com análise de sensibilidade aos parâmetros[[,]] (v) a comparação com três referências[[, a saber,]] o Para-Fuzzy "
      "com valores de controle fixos, que separa o efeito da inferência fuzzy do efeito da adaptação[[,]] o "
      "para-analisador com histerese, a correção usual para trocas por ruído[[,]] e o grau de evidência resultante do "
      "próprio CAPet, já contínuo[[,]] e (vi) um caso com dados reais, dois motes vizinhos do Intel Lab com deriva e "
      "falha de sensor por bateria esgotada. A Seção 2 resume a LPA2v, o CAPet e o Para-Fuzzy, a Seção 3 descreve "
      "o CAPet-PF, a Seção 4 apresenta os resultados, a Seção 5 os discute e a Seção 6 conclui.")

    # ------------------------------------------------------------ 2. fundamentos
    A(secao("Fundamentos", 2))
    A(subsecao("2.1", "LPA2v e o para-analisador"))
    T("Na LPA2v, a anotação (μ, λ) é analisada por meio do grau de certeza e do grau de contradição "
      "[@livro2010, @jilsa2012],")
    A(equacao(r"D_{c}=\mu-\lambda,\quad D_{ct}=\mu+\lambda-1,", 1))
    T("ambos em [−1, 1]. O ponto (*D*_{c}, *D*_{ct}) [[pertence ao]] losango |*D*_{c}| + |*D*_{ct}| ≤ 1, cujos vértices "
      "são os quatro estados extremos: verdadeiro (t) em *D*_{c} = 1, falso (F) em *D*_{c} = −1, inconsistente "
      "(⊤) em *D*_{ct} = 1 e indeterminado (⊥) em *D*_{ct} = −1 [@belnap1977, @abe2015]. O para-analisador "
      "compara *D*_{c} com os valores de controle ±*V*_{c} e *D*_{ct} com ±*V*_{ct}: fora dos limites, o estado é "
      "um dos quatro extremos[[, e, dentro deles,]] é um dos oito estados não extremos, nomeados pela região e pela tendência "
      "(por exemplo, Qt→⊤: quase-verdadeiro tendendo a inconsistente), e a tendência é dada pela comparação de "
      "|*D*_{c}| com |*D*_{ct}| reescalado pelos limites. No para-analisador clássico, *V*_{c} = *V*_{ct} = 0,5.",
      recuo=False)

    A(subsecao("2.2", "Analisador cúbico CAPet"))
    T("O CAPet [@cortes2023, @tese2023] recebe a anotação (μ, λ) e calcula a qualidade da evidência,")
    A(equacao(r"e=\abs{\mu-\lambda}=\abs{D_{c}}.", 2))
    T("O nó [[armazena]] os últimos *n*_{a} valores de *e* [[em uma]] janela *W* iniciada com 0,5, e uma anotação só entra "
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
      "memória no estado inicial, o reticulado é o clássico[[. À]] medida que a memória [[se preenche]] de evidências de boa "
      "qualidade, a região dos estados de certeza [[se reduz]] e a da contradição cresce. Neste trabalho usam-se "
      "*n*_{a} = 10 e *s* = 0,1, os valores do código publicado com [@cortes2023].", recuo=False)

    A(subsecao("2.3", "Lógica Para-Fuzzy"))
    T("O Para-Fuzzy [@parafuzzy2009] parte do mesmo ponto (*D*_{c}, *D*_{ct}) e descarta a etapa de comparação "
      "do para-analisador. Cada eixo recebe seis funções de pertinência triangulares [@zadeh1965]: no eixo da "
      "certeza, F, QF (quase-falso), RCF e RCt (região comum tendendo a falso e a verdadeiro), Qt e t, com picos "
      "em −1, −1/2, −1/4, 1/4, 1/2 e 1[[. No]] eixo da contradição, [[os termos são]] ⊥, Q⊥, RC⊥, RC⊤, Q⊤ e ⊤, com os mesmos picos. Os "
      "picos ±1/2 são os valores de controle do para-analisador clássico. Uma base de regras SE–ENTÃO de dupla "
      "entrada [@mamdani1975], com E = mínimo e OU = máximo, associa cada combinação de termos a um dos doze "
      "estados (Tabela 1). Os doze estados são dispostos em ordem cíclica [[em uma]] escala de saída *Z* em [−1, 1], com "
      "⊥ nas duas pontas, F em −1/2, ⊤ em 0 e t em 1/2, e cada estado tem um triângulo de saída de semilargura "
      "1/6 centrado na sua posição. A defuzzificação pelo centro de gravidade das contribuições das regras "
      "[@mendel1995, @ross2010] [[fornece]] o valor único *Z*, que informa a proximidade das quatro situações extremas e varia de forma "
      "contínua pelo reticulado. O método foi aplicado no diagnóstico de equipamentos de redes de dados, com as "
      "evidências geradas por blocos fuzzy independentes [@eswa2022].")

    # ------------------------------------------------------------ 3. o nó
    A(secao("O nó CAPet Para-Fuzzy", 3))
    A(subsecao("3.1", "Estrutura"))
    T("O CAPet-PF mantém o filtro de evidência, a abstenção e o grau resultante do CAPet e [[substitui]] o seu "
      "para-analisador pelo bloco Para-Fuzzy (Figura 1). A ligação entre as duas partes está nos valores de "
      "controle: as funções de pertinência do eixo da certeza usam *V*_{c} = *m*_{e_adj} e as do eixo da "
      "contradição, *V*_{ct} = 1 − *m*_{e_adj}, exatamente os limites que o para-analisador do CAPet usaria. A "
      "saída do nó passa a ter duas partes: o grau de evidência resultante μ_{ER} com a indicação de abstenção, "
      "como no CAPet, e o valor único *Z* com as ativações dos doze estados, como no Para-Fuzzy.")
    d.largura_total_inicio()
    d.figura(FIG / "fig1_capet_pf.png", 1,
             "Cadeia do nó CAPet-PF: blocos do CAPet (acima) e bloco Para-Fuzzy (fundo cinza) no lugar do "
             "para-analisador original (tracejado). A altura de corte *m*_{e_adj} decide a abstenção e desloca os valores de "
             "controle, mostrados para *m*_{e_adj} = 0,5 e 0,8.", largura_total=True, largura_cm=15.5)
    d.largura_total_fim()

    A(subsecao("3.2", "Fuzzificação com valores de controle adaptativos"))
    T("Uma função triangular com [[suporte]] em [*a*, *c*] e vértice em *b* é")
    A(equacao(r"T\paren{x;a,b,c}=\max\paren{0,\;\min\paren{\frac{x-a}{b-a},\frac{c-x}{c-b}}},", 6))
    T("com meio-triângulo (patamar além do extremo) quando *a* = *b* ou *b* = *c*. Para um eixo com valor de "
      "controle *V*, os três termos do lado negativo são", recuo=False)
    A(equacao(r"\paren{-1,-1,-V},\quad\paren{-1,-V,0},\quad\paren{-V,-\frac{V}{2},\frac{V}{2}},", 7))
    T("e os três do lado positivo são os seus espelhos, (−*V*/2, *V*/2, *V*), (0, *V*, 1) e (*V*, 1, 1)[[. Os]] picos "
      "ficam em −1, −*V*, −*V*/2, *V*/2, *V* e 1. Com *V* = 0,5, os picos são os do Para-Fuzzy original. "
      "[[A extremidade interna do suporte]] dos termos Q [[situa-se]] na origem, como na implementação de [@eswa2022], e não em *V*/2, como no "
      "[[projeto]] original, pelo lema seguinte. **Lema (cobertura).** Se [[a extremidade interna do suporte]] de Q [[está]] em α*V*, com "
      "0 ≤ α ≤ 1/2, as anotações do retângulo |*D*_{c}| < α*V*_{c}, |*D*_{ct}| < α*V*_{ct} só ativam termos RC, "
      "cujas combinações a Tabela 1 deixa sem situação definida, e o bloco fica sem regra [[em uma]] fração "
      "2α^{2}*V*_{c}*V*_{ct} da área do losango[[. Fora]] desse retângulo, ao menos uma regra [[é ativada]]. Só α = 0 anula "
      f"a fração. Na malha fina, com α = 1/2, a fração medida foi {pc(sr['0.5']['0.5']['medida'], 1)} % para "
      f"*m*_{{e_adj}} = 0,5 e {pc(sr['0.9']['0.5']['medida'], 1)} % para 0,9, contra "
      f"{pc(sr['0.5']['0.5']['formula'], 1)} % e {pc(sr['0.9']['0.5']['formula'], 1)} % da fórmula[[. A]] escolha de α "
      "altera *Z* fora do retângulo em média "
      f"{f(sr['0.5']['0.5']['dif_z_fora_media'], 2)} (α = 1/2 contra α = 0, *m*_{{e_adj}} = 0,5). Os pictogramas da Figura 1 mostram os dois "
      "eixos para *m*_{e_adj} = 0,5 e 0,8: com a memória [[de qualidade elevada]], os termos de certeza se concentram perto de ±1 e "
      "os de contradição, perto da origem, de modo que uma contradição pequena já ativa Q⊤ ou ⊤, assim como "
      "no CAPet uma contradição pequena já [[está fora]] da região dos estados de certeza.", recuo=False)

    A(subsecao("3.3", "Regras, saída e algoritmo"))
    # Tabela 1: base de regras
    cab = ["*D*_{ct} \\ *D*_{c}"] + [f"**{t}**" for t in TERMOS_C]
    linhas = [cab]
    for lin_ in TERMOS_CT:
        linhas.append([f"**{lin_}**"] + [(e if e else "–") for e in REGRAS[lin_]])
    tab1 = (legenda("Tabela", 1, "Base de regras do Para-Fuzzy [@parafuzzy2009]: termos de *D*_{ct} nas linhas e de *D*_{c} nas "
                    "colunas[[. X→Y indica o]] estado X tendendo a Y[[, e o traço, a ausência de]] situação definida.", ultimo=False)
            + tabela(linhas, [760] + [657] * 6, alinhamento="lcccccc", tam=16)
            + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    A(C(tab1), p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))
    T("A base de regras é a do Para-Fuzzy, sem alteração (Tabela 1). A ativação de cada estado *k* é o máximo, "
      "entre as regras que concluem *k*, do mínimo entre as pertinências dos dois termos da regra,")
    A(equacao(r"a_{k}=\max_{(i,j)\to k}\;\min\paren{\mu_{i}\paren{D_{c}},\;\mu_{j}\paren{D_{ct}}},", 8))
    T("e o valor único é o centro de gravidade das contribuições, com o peso de cada estado igual à área do seu "
      "triângulo de saída cortado na altura *a*_{k} [@ross2010],", recuo=False)
    A(equacao(r"Z=\frac{\sum_{k}a_{k}\paren{2-a_{k}}Z_{k}}{\sum_{k}a_{k}\paren{2-a_{k}}},", 9))
    T("em que *Z*_{k} é a posição do estado na escala cíclica (Figura 3b, eixo da direita): ⊥ em ±1, F em −1/2, "
      "⊤ em 0, t em 1/2 e os estados não extremos a cada 1/6 entre eles. Como ⊥ ocupa as duas pontas, a sua "
      "contribuição entra na ponta do lado em que a anotação está, *Z*_{⊥} = sinal(*D*_{c}). Os estados de maior "
      "ativação são chamados dominantes[[, e os]] empates são informados [[em conjunto]], como em [@eswa2022]. O Quadro 1 reúne o "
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
                       ["**Entrada:** anotação (μ, λ)[[,]] janela *W* do nó, com *n*_{a} valores (0,5 no início)[[, e]] "
                        "sensibilidade *s*.",
                        "**Saída:** μ_{ER} e abstenção (como no CAPet)[[,]] ativações *a*_{k}, estados dominantes e "
                        "valor único *Z* (Para-Fuzzy)[[, e]] *W* atualizada."],
                       passos))
    A(p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))

    A(subsecao("3.4", "Propriedades"))
    p3 = VA["p3"]
    p3_max = max(q["dz_max"] for q in p3)
    p3_trocas = max(q["trocas_pa"] for q in p3)
    T("Quatro propriedades do nó foram conferidas numericamente, na malha de passo 0,1 do losango, deslocada de "
      "0,05 para não [[coincidir com]] os eixos[[. A]] segunda e a terceira têm demonstração curta.")
    T("**Propriedade 1 – Redução ao Para-Fuzzy.** Com a memória no estado inicial, *m*_{e_adj} = 0,5, "
      "*V*_{c} = *V*_{ct} = 0,5 e as funções da Equação (7) têm os picos do Para-Fuzzy original[[, de modo que]] o bloco é o "
      f"Para-Fuzzy. A diferença de *Z* entre o CAPet-PF com *m*_{{e_adj}} = 0,5 e o bloco com os valores de "
      f"controle fixos em 1/2 foi {f(VA['p1'], 1)} em todos os pontos da malha.")
    T("**Propriedade 2 – Antissimetria.** *Z*(−*D*_{c}, *D*_{ct}) = −*Z*(*D*_{c}, *D*_{ct}). "
      "*Demonstração.* Pela Equação (7), as funções do eixo da certeza são espelhadas duas a duas, "
      "μ_{t}(−*x*) = μ_{F}(*x*), μ_{Qt}(−*x*) = μ_{QF}(*x*) e μ_{RCt}(−*x*) = μ_{RCF}(*x*), e as do eixo da "
      "contradição não dependem de *D*_{c}. A Tabela 1 é invariante pela troca simultânea das colunas t↔F, "
      "Qt↔QF e RCt↔RCF e dos estados t↔F, Qt→⊤↔QF→⊤, Qt→⊥↔QF→⊥, Q⊤→t↔Q⊤→F e Q⊥→t↔Q⊥→F, com ⊤ e ⊥ fixos[[. Logo]], "
      "pela Equação (8), a ativação de cada estado em −*D*_{c} é a do seu par em *D*_{c}. Na escala "
      "cíclica, cada par tem centros opostos, ⊤ está em 0 e *Z*_{⊥} = sinal(*D*_{c}) troca de sinal[[. Como]] os "
      "pesos *a*_{k}(2 − *a*_{k}) são os mesmos, a Equação (9) troca de sinal. ∎ Na malha, o maior valor de "
      "|*Z*(−*D*_{c}, *D*_{ct}) + *Z*(*D*_{c}, *D*_{ct})|, para as três alturas de corte, foi "
      f"{max(VA['p2'].values()):.0e}".replace("e-", " × 10^{−").replace(".", ",") + "}, erro de arredondamento.")
    T("**Propriedade 3 – Continuidade.** Fora da abstenção e da origem, *Z* é contínuo em (*D*_{c}, *D*_{ct}) e "
      "em *m*_{e_adj}. *Demonstração.* Cada pertinência da Equação (7) é um triângulo cujos vértices, 0, ±*V*/2, "
      "±*V* e ±1, dependem continuamente de *V*[[. Logo, a pertinência]] é contínua em (*x*, *V*) para 0 < *V* < 1, e *V*_{c} e "
      "*V*_{ct} são funções contínuas de *m*_{e_adj}. Mínimo e máximo preservam a continuidade, de modo que as "
      "ativações *a*_{k} da Equação (8) e os pesos *a*_{k}(2 − *a*_{k}) são contínuos. Os centros *Z*_{k} são "
      "constantes, exceto *Z*_{⊥} = sinal(*D*_{c}). A Equação (9) é um quociente de funções contínuas, contínuo "
      "onde o denominador é positivo, isto é, onde alguma regra está ativa: como [[o suporte dos termos Q termina]] na origem, "
      "toda anotação com *D*_{c} ≠ 0 ativa Qt ou QF e toda anotação com *D*_{ct} ≠ 0 ativa Q⊤ ou Q⊥, e a "
      "Tabela 1 tem regra para Q × Q, Q × RC e RC × Q[[. Só]] a origem, em que apenas RC × RC está ativo, fica sem "
      "regra. Resta a descontinuidade de *Z*_{⊥}, que só entra em *Z* quando *a*_{⊥} > 0, isto é, quando "
      "|*D*_{ct}| > *V*_{ct} = 1 − *m*_{e_adj}, e aí 1 − |*D*_{ct}| < *m*_{e_adj}: é a região de abstenção. ∎ "
      "Em cinco pontos fixos do reticulado, com *m*_{e_adj} percorrendo de 0,5 a 0,9 em passos de 0,001, a maior "
      f"variação de *Z* por passo foi {f(p3_max)}, enquanto o estado do para-analisador trocou até {p3_trocas} "
      "vezes no mesmo percurso, com a anotação [[estacionária]]. A sensibilidade de *Z* à anotação é limitada: a maior razão "
      "|Δ*Z*|/|Δ(*D*_{c}, *D*_{ct})| na malha fina, fora da abstenção e a mais de 0,1 da origem, foi "
      f"{f(LIP['0.5']['lipschitz'], 1)}, {f(LIP['0.7']['lipschitz'], 1)} e {f(LIP['0.9']['lipschitz'], 1)} para "
      "*m*_{e_adj} = 0,5, 0,7 e 0,9, sempre junto ao centro do reticulado[[. O]] para-analisador, por ser descontínuo, "
      "não tem [[esse limite]].")
    T("**Propriedade 4 – Concordância com o para-analisador.** As fronteiras do para-analisador coincidem com os "
      "picos ±*V* das funções Q e com os pontos em que RC cruza Q, de modo que o estado discreto tende a ser o "
      "dominante do bloco. Nos pontos da malha fora da abstenção, o estado do para-analisador esteve entre os "
      f"dominantes em {pc(p4['0.5']['concordam'])} % dos pontos com *m*_{{e_adj}} = 0,5, "
      f"{pc(p4['0.7']['concordam'])} % com 0,7 e {pc(p4['0.9']['concordam'])} % com 0,9. As divergências "
      "ficam nos estados extremos t e F: a função t é um meio-triângulo que só supera Qt em *D*_{c} > "
      "(1 + *V*_{c})/2, de modo que o bloco declara t dominante mais tarde que o para-analisador, que [[o]] declara "
      "já em *D*_{c} ≥ *V*_{c}.")

    # ------------------------------------------------------------ 4. resultados
    A(secao("Resultados", 4))
    A(subsecao("4.1", "Varredura do reticulado"))
    T("A Figura 2 mostra os reticulados do CAPet para *m*_{e_adj} = 0,50, 0,70 e 0,90, com as fronteiras do "
      "para-analisador, as doze regiões rotuladas e a região de abstenção em cinza[[. É]] sobre essas malhas que o "
      "bloco Para-Fuzzy calcula *Z*. Na varredura, *Z* passa "
      "de −1/2 (F) a +1/2 (t) ao longo do eixo da certeza e tende a 0 (⊤) [[na parte superior]], sem degraus nas fronteiras[[. A]] "
      "transição entre os lados F e t é mais rápida perto do centro, onde todas as ativações são pequenas. Com a "
      "memória [[de qualidade elevada]], a faixa fora da abstenção se estreita e *Z* nela depende quase só de *D*_{c}.")
    n5, n9 = {q["nome"]: q for q in VA["notaveis"]["0.5"]}, {q["nome"]: q for q in VA["notaveis"]["0.9"]}
    T("Nos vértices t e F, os dois nós concordam e *Z* vale "
      f"±{f(n5['vértice t']['z'], 2)} com *m*_{{e_adj}} = 0,5 e ±{f(n9['vértice t']['z'], 2)} com 0,9, quando "
      "Qt divide a dominância com t[[. Nos]] vértices ⊤ e ⊥, os dois se abstêm. A diferença [[manifesta-se no cruzamento das "
      f"fronteiras]]: ao cruzar *D*_{{c}} = *V*_{{c}}, o para-analisador passa de Qt→⊤ a t e *Z* varia de "
      f"{f(n5['D_c = V_c − 0,02']['z'], 2)} para {f(n5['D_c = V_c + 0,02']['z'], 2)} (0,5) e de "
      f"{f(n9['D_c = V_c − 0,02']['z'], 2)} para {f(n9['D_c = V_c + 0,02']['z'], 2)} (0,9)[[. Ao]] cruzar "
      f"*D*_{{ct}} = *V*_{{ct}}, passa de Q⊤→t a ⊤ com abstenção e *Z* varia de "
      f"{f(n5['D_ct = V_ct − 0,02']['z'], 3)} para {f(n5['D_ct = V_ct + 0,02']['z'], 3)} (0,5).")
    L5, L9 = lin["0.5"]["dc"], lin["0.9"]["dc"]
    T("Numa varredura paralela ao eixo da certeza, em *D*_{ct} = 0,05 e com passo 0,01, o para-analisador "
      f"percorre {len(L5['estados_pa'])} estados com {L5['trocas_pa']} trocas, e a posição do estado discreto na "
      f"escala de *Z* salta {f(L5['salto_max_z_pa'], 2)} a cada troca[[. O]] maior passo de *Z* foi "
      f"{f(L5['salto_max_z'], 3)} com *m*_{{e_adj}} = 0,5 e {f(L9['salto_max_z'], 3)} com 0,9.")
    T("A adaptação dos valores de controle é o que distingue o CAPet-PF de um Para-Fuzzy com *V*_{c} = *V*_{ct} = "
      "1/2 aplicado à mesma anotação. Nos pontos da malha fora da abstenção, a diferença média entre os dois "
      f"valores únicos é {f(af['0.5']['media'], 3)} com *m*_{{e_adj}} = 0,5 (Propriedade 1), "
      f"{f(af['0.7']['media'], 3)} com 0,7 e {f(af['0.9']['media'], 3)} com 0,9, com máximo "
      f"{f(af['0.9']['max'], 3)}[[. O]] conjunto de estados dominantes coincide em {pc(af['0.5']['dominante_comum'])} %, "
      f"{pc(af['0.7']['dominante_comum'])} % e {pc(af['0.9']['dominante_comum'])} % dos pontos. Com a memória "
      "[[de qualidade elevada]], o CAPet-PF exige mais certeza para aproximar *Z* de ±1/2 e [[atribui a]] uma contradição pequena [[um valor maior do "
      "que o Para-Fuzzy fixo atribui]], o mesmo deslocamento que o CAPet impõe ao seu para-analisador.")

    # Figura 2 no fim da 4.1: o texto da subseção completa a página e a figura abre a seguinte sem vazio
    d.largura_total_inicio()
    d.figura(FIG / "fig3_mapa_z.png", 2,
             "Reticulados do CAPet para *m*_{e_adj} = 0,50 (a), 0,70 (b) e 0,90 (c). Linhas cheias: ±*V*_{c} e "
             "±*V*_{ct}[[. Linhas]] tracejadas: diagonais das tendências[[. Região]] cinza: abstenção (|*D*_{ct}| ≥ 1 − *m*_{e_adj}).",
             largura_total=True, largura_cm=16.0)
    d.largura_total_fim()
    A(subsecao("4.2", "Estudo de caso: dois sensores redundantes de temperatura"))
    T("Dois sensores medem a temperatura de um equipamento, e a proposição analisada é \u201ca temperatura está "
      f"alta\u201d. Cada leitura *T* [[é convertida em]] um grau pela rampa linear de {pr['t_min']:.0f} °C (grau 0) a "
      f"{pr['t_max']:.0f} °C (grau 1), com saturação[[. O]] sensor A [[fornece]] μ e o sensor B [[fornece]] λ = 1 − grau(*T*_{{B}}). "
      "Um nó CAPet e um nó CAPet-PF recebem a mesma anotação. Como o filtro de evidência é o mesmo, os dois têm a "
      "mesma memória, o mesmo *m*_{e_adj}, a mesma abstenção e o mesmo μ_{ER}[[. Só]] a classificação difere, e é "
      "ela que se compara. Cada sensor tem um desvio de calibração fixo, sorteado com desvio-padrão de "
      f"{f(pr['desvio_cal'], 1)} °C, e ruído de {f(pr['ruido'], 1)} °C por amostra.")
    T(f"A série tem {pr['amostras']} amostras em sete [[intervalos]] (Figura 3)[[, descritos a seguir. (1) Processo]] a {pr['t_normal']:.0f} °C "
      f"com sensores [[íntegros]] (amostras {tr['normal']['inicio']} a {tr['normal']['fim'] - 1})[[. (2) Subida]] linear até "
      f"{pr['t_alta']:.0f} °C ({sub['inicio']} a {sub['fim'] - 1})[[. (3) Patamar]] a {pr['t_alta']:.0f} °C "
      f"({pat['inicio']} a {pat['fim'] - 1}), em que o grau vale 0,75 e *D*_{{c}} fica em 0,5, sobre o limite de "
      f"certeza do reticulado clássico[[. (4) Degrau]] para {pr['t_degrau']:.0f} °C ({deg['inicio']} a {deg['fim'] - 1}), "
      "em que a qualidade 0,8 dos pares [[preenche]] a memória[[. (5) Falha abrupta, um desvio]] de "
      f"−{pr['desvio_subito']:.0f} °C na leitura do sensor B, com o processo [[estacionário]] ({sbt['inicio']} a "
      f"{sbt['fim'] - 1})[[. (6) Falha incipiente, uma deriva]] de −{f(pr['deriva'], 2)} °C por amostra somada [[à falha abrupta]] "
      f"({der['inicio']} a {der['fim'] - 1}), que faz a contradição crescer[[. (7) Falha total do]] sensor B, com leitura 0 e "
      f"λ = 1 ({mor['inicio']} a {mor['fim'] - 1})[[. Falha abrupta, falha incipiente]] e falha total são os modos de falha de "
      "sensor usuais no diagnóstico de falhas [@isermann2006]. Três referências acompanham os dois nós. Um bloco "
      "Para-Fuzzy com os valores de controle fixos em 1/2 recebe a mesma anotação[[, e o]] seu valor único, *Z*_{0}, "
      "separa o efeito da inferência fuzzy do efeito da adaptação dos valores de controle. O grau de evidência "
      "resultante do CAPet, reescalado a [−1, 1] como *D*_{cr} = 2μ_{ER} − 1, é a saída contínua que o CAPet já "
      "[[possui]] e [[indica]] o que *Z* acrescenta a ela. [[O]] para-analisador com histerese de *k* amostras, que só muda de "
      "estado depois de *k* amostras consecutivas no novo estado, com *k* = 3 e *k* = 5, é a correção usual para "
      "trocas de estado por ruído em classificadores com limiar. Para comparar as classificações na mesma "
      "escala, o estado do para-analisador é colocado na posição *Z*_{k} que ocupa na escala cíclica, chamada "
      f"aqui *Z*_{{PA}}. A Tabela 2 resume cada [[intervalo]] em {MC['execucoes']} execuções da série, com outros desvios "
      "de calibração e ruídos (média ± desvio-padrão): trocas de estado do para-analisador, sem e com histerese "
      "de 3 amostras, trocas do conjunto de estados dominantes do bloco, passo médio de *Z*_{PA}, de *Z*, de "
      "*Z*_{0} e de *D*_{cr} entre amostras consecutivas, diferença média entre *Z* e *Z*_{0} e abstenções. Os "
      "parágrafos seguintes [[analisam]] a execução da Figura 3.")
    nomes = {"normal": "Normal, 63 °C", "subida": "Subida", "patamar": "Patamar, 90 °C", "degrau": "Degrau, 96 °C",
             "subito": "B, falha abrupta", "deriva": "B, falha incipiente", "morto": "B, falha total"}
    linhas = [["[[Intervalo]]", "Trocas\nCAPet", "Trocas CAPet\nhisterese 3", "Trocas\nCAPet-PF", "Passo\n*Z*_{PA}",
               "Passo\n*Z*", "Passo\n*Z*_{0}", "Passo\n*D*_{cr}", "|*Z* − *Z*_{0}|\nmédio", "Absten-\nções"]]
    for k in ("normal", "subida", "patamar", "degrau", "subito", "deriva", "morto"):
        m = mct[k]
        linhas.append([nomes[k], md(m["trocas_pa"], 1), md(m["trocas_pa_h3"], 1), md(m["trocas_dominante"], 1),
                       md(m["passo_medio_z_pa"]), md(m["passo_medio_z"]), md(m["passo_medio_z0"]),
                       md(m["passo_medio_dcr"]), md(m["dif_z_z0_media"]), md(m["abstencoes"], 1)])
    tab3 = (legenda("Tabela", 2, f"[[Intervalos]] da série da Figura 3 em {MC['execucoes']} execuções (média ± desvio-padrão): trocas de "
                    "estado por [[intervalo]], passo médio |Δ(·)| entre amostras consecutivas e abstenções.", ultimo=False)
            + tabela(linhas, [1300, 880, 900, 880, 980, 980, 980, 980, 980, 836], alinhamento="lccccccccc", tam=16)
            + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    nor = tr["normal"]
    # Figura 3 e Tabela 2 logo após a descrição da série, onde são citadas pela primeira vez
    d.largura_total_inicio()
    d.figura(FIG / "fig4_serie.png", 3,
             "Estudo de caso. (a) Leituras dos sensores e temperatura do processo[[. Faixas]] cinza: falhas do "
             "sensor B. (b) Estado do para-analisador na escala de *Z* (eixo da direita), *D*_{cr}, *Z*_{0} e *Z*. "
             "(c) *m*_{e_adj} e amostras com abstenção.",
             largura_total=True, largura_cm=16.0)
    d.largura_total_fim()
    d.largura_total_inicio()
    A(tab3, p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    d.largura_total_fim()
    T(f"[[No intervalo de operação normal]], a memória [[foi preenchida por]] pares de qualidade [[próxima]] de 0,85 e *m*_{{e_adj}} subiu a "
      f"{f(nor['m_aj_medio'], 2)} (Figura 3c)[[. Os]] dois nós [[indicaram]] F, com *Z* em {f(nor['z_medio'], 2)}. Na "
      f"subida, os pares têm qualidade entre 0,5 e 0,6, *m*_{{e_adj}} caiu a 0,5 e o para-analisador trocou de "
      f"estado {sub['trocas_pa']} vezes em {sub['amostras']} amostras, passando por F, QF→⊥, QF→⊤, Qt→⊥ e "
      f"Qt→⊤ conforme o sinal de *D*_{{ct}}, próximo de zero, oscilava com o ruído[[, e]] *Z*_{{PA}} saltou até "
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
      "alternância não move *Z*: o valor único [[classifica]] a situação como verdadeira com contradição pequena de sinal "
      f"indefinido, sem oscilar. Como *m*_{{e_adj}} [[permaneceu]] em 0,5, *Z*_{{0}} e *Z* coincidiram (diferença média "
      f"{f(pat['dif_z_z0_media'])}): no patamar, o ganho sobre o CAPet [[decorre inteiramente]] da inferência fuzzy.")
    T(f"O degrau para {pr['t_degrau']:.0f} °C leva o grau a 0,9 e a qualidade dos pares a 0,8: a memória [[é preenchida]] "
      f"e *m*_{{e_adj}} sobe a {f(deg['m_aj_medio'], 2)} (Figura 3c). Os dois nós [[indicam]] t sem trocas e *Z* fica em "
      f"{f(deg['z_medio'], 2)}, a {f(deg['dif_z_z0_media'])} de *Z*_{{0}}, porque *D*_{{c}} ≈ 0,8 supera *V*_{{c}} "
      "nos dois casos. É [[na falha abrupta]] que a adaptação dos valores de controle [[se manifesta]] (Figura 4). Na amostra "
      f"{sbt['inicio']}, o sensor B passa a [[indicar]] {pr['desvio_subito']:.0f} °C a menos: *D*_{{c}} cai de "
      f"{f(SER[sbt['inicio'] - 1]['dc'], 2)} para {f(s320['dc'], 2)}, *D*_{{ct}} sobe de 0 para "
      f"{f(s320['dct'], 2)}, e a anotação [[permanece nesse ponto]]. O para-analisador do CAPet [[indica]] Qt→⊤ nas amostras "
      f"{sbt['inicio']} a {SB['t_troca_pa'] - 1}, porque *D*_{{c}} < *m*_{{e_adj}} = {f(s320['m_aj'], 2)}, e volta "
      f"a t na amostra {SB['t_troca_pa']}, quando *m*_{{e_adj}}, que [[decresce]] à medida que pares de qualidade 0,65 "
      f"entram na janela, cruza *D*_{{c}} em {f(SB['m_aj_na_troca'], 3)}: a troca de estado ocorre com a anotação "
      "[[estacionária]], [[apenas]] pelo movimento da memória, o terceiro caso previsto na Propriedade 3. No CAPet-PF, *Z* desce a "
      f"{f(s320['z'], 2)} na amostra {sbt['inicio']} e sobe de forma contínua, com passo máximo "
      f"{f(SB['passo_max_z'], 3)}, até {f(s329['z'], 2)} na amostra 329, quando *m*_{{e_adj}} se estabiliza em "
      f"{f(s329['m_aj'], 2)}, e [[nesse valor permanece]]. O Para-Fuzzy fixo [[passa imediatamente]] a "
      f"{f(SB['z0_inicio'], 2)} e [[nesse valor permanece]], porque os seus valores de controle não registram que a memória "
      f"estava [[preenchida. A]] diferença entre *Z* e *Z*_{{0}} chega a {f(dif_max_sbt, 2)} na falha e cai a "
      f"{f(abs(SB['z_fim'] - SB['z0_fim']), 2)} no fim do [[intervalo]], com a janela renovada. O CAPet-PF [[registra]] a "
      "mesma queda de qualidade que o CAPet [[registra]], mas sem o degrau de 1/6 do para-analisador e sem o salto de "
      "[[retorno]].")
    d.figura(FIG / "fig5_subito.png", 4,
             f"[[Falha abrupta]] do sensor B (amostras {sbt['inicio'] - 8} a {sbt['fim'] - 1}). (a) Estado do "
             "para-analisador na escala de *Z*, *Z*_{0} e *Z*. (b) *m*_{e_adj} (= *V*_{c}), *D*_{c}, *D*_{ct} "
             "e *D*_{cr}.", largura_cm=7.6)
    T(f"Com a [[deriva somada à falha abrupta]], a contradição cresce "
      f"{f(pr['deriva'] / (pr['t_max'] - pr['t_min']), 4)} por amostra e *m*_{{e_adj}} volta a 0,5. O "
      f"para-analisador foi de t a ⊤ em {der['trocas_pa']} trocas, por Qt→⊤ e Q⊤→t, com saltos de "
      f"{f(der['salto_max_z_pa'], 2)} em *Z*_{{PA}}[[, enquanto]] *Z* desceu de {f(z_der_ini, 2)} a {f(z_der_fim, 2)} de forma "
      f"gradual, com passo médio {f(der['passo_medio_z'])} e salto máximo {f(der['salto_max_z'], 3)}, e o nó se "
      f"absteve nas últimas {der['abstencoes']} amostras do [[intervalo]], quando *D*_{{ct}} chegou a "
      f"1 − *m*_{{e_adj}} = 0,5. Com [[a falha total do sensor B]], *D*_{{ct}} = μ ≈ 0,9 e os dois nós se abstiveram em todas "
      f"as {mor['amostras']} amostras[[. O]] para-analisador [[indicou]] ⊤ e *Z* ficou em {f(mor['z_medio'], 2)}, entre ⊤ e "
      "Q⊤→F, porque *D*_{c} é levemente negativo. Nesses dois [[intervalos]], *Z*_{0} e *Z* coincidem [[novamente]].")
    sb_mc, pa_mc, de_mc = mct["subida"], mct["patamar"], mct["deriva"]
    T("As duas outras referências da Tabela 2 delimitam o ganho. A histerese [[cumpre a sua função]]: com 3 "
      f"amostras, as trocas do para-analisador caem de {md(sb_mc['trocas_pa'], 1)} para "
      f"{md(sb_mc['trocas_pa_h3'], 1)} na subida e de {md(pa_mc['trocas_pa'], 1)} para "
      f"{md(pa_mc['trocas_pa_h3'], 1)} no patamar, e com 5 amostras para {md(sb_mc['trocas_pa_h5'], 1)} e "
      f"{md(pa_mc['trocas_pa_h5'], 1)}. O [[custo]] é o atraso e a [[insensibilidade]] a transitórios curtos: [[na falha abrupta]], o "
      f"para-analisador sem histerese, *Z* e *D*_{{cr}} responderam na própria amostra da falha em todas as "
      f"execuções[[. Com]] histerese de 3 amostras, o para-analisador registrou a passagem por Qt→⊤ em "
      f"{pc(atr['pa_h3']['fracao_com_resposta'])} % das execuções, {atr['pa_h3']['atraso_medio']:.0f} amostras "
      f"depois, e com 5 amostras não a registrou em nenhuma, porque a passagem durou menos de cinco amostras. "
      "A histerese [[também não altera o caráter discreto]] da saída: na deriva, o para-analisador com histerese ainda desce em "
      f"{md(de_mc['trocas_pa_h3'], 1)} degraus de 1/6. [[O grau]] *D*_{{cr}} já é contínuo, e o seu passo "
      f"médio, entre {f(min(m['passo_medio_dcr']['media'] for m in mct.values()))} e "
      f"{f(max(m['passo_medio_dcr']['media'] for m in mct.values()))}, é da ordem do de *Z*[[, de modo que]] a suavidade não é "
      "exclusiva de *Z*[[. Uma]] média móvel exponencial de *D*_{cr} com fator 0,2 reduz esse passo a "
      f"{f(mct['patamar']['passo_medio_dcr_ewma']['media'])} no patamar, mas responde [[à falha abrupta]] "
      f"{atr['dcr_ewma']['atraso_medio']:.0f} amostras depois. "
      "O que *Z* acrescenta é o sentido da contradição e o estado: *D*_{cr} = ±(1 − *d*) depende "
      "de *D*_{ct} ao quadrado e vale o mesmo para ⊤ e ⊥, para Qt→⊤ e Qt→⊥, enquanto *Z* e as ativações [[indicam]] de "
      "que lado está a contradição[[. Além disso,]] *D*_{cr} acompanha só a anotação, de modo que [[na falha abrupta]] caiu de "
      f"{f(SB['dcr_antes'], 2)} para {f(SB['dcr_inicio'], 2)} e [[nesse valor permaneceu]] ({f(SB['dcr_fim'], 2)} no fim do "
      "[[intervalo]]), enquanto *Z* registrou também a renovação da memória. *D*_{cr} e *Z* são complementares: um mede "
      "quanto a anotação se afasta da certeza, o outro [[indica]] em que direção e com que confiança a memória a [[classifica]].")
    nomes_par = {"base": "caso base", "n_a": "*n*_{a}", "s_": "*s*", "ruido": "ruído (°C)", "alfa": "α", "t_alta": "*T*_{alta} (°C)"}
    linhas = [["Parâmetro", "Trocas\nCAPet", "Passo\n*Z*", "|*Z* − *Z*_{0}|\n[[f. abrupta]]", "Hist. 3\nresponde", "Abst.\nderiva"]]
    for q in SP:
        nome = nomes_par[q["parametro"]] + ("" if q["valor"] is None else " = " + f"{q['valor']:g}".replace(".", ","))
        linhas.append([nome, md(q["patamar_trocas_pa"], 0), f(q["patamar_passo_z"]["media"]), f(q["subito_dif_z_z0"]["media"]),
                       f"{pc(q['atraso_pa_h3_fracao'])} %", f(q["deriva_abstencoes"]["media"], 1)])
    base = SP[0]
    tab4 = (legenda("Tabela", 3, "Sensibilidade a um parâmetro de cada vez, 100 execuções por linha. Caso base: *n*_{a} = 10, "
                    "*s* = 0,1, ruído 0,3 °C, α = 0, *T*_{alta} = 90 °C.", ultimo=False)
            + tabela(linhas, [1150, 900, 560, 700, 790, 606], alinhamento="lccccc", tam=16)
            + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    A(tab4, p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))
    sp = {(q["parametro"], q["valor"]): q for q in SP}
    T("A Tabela 3 varia um parâmetro de cada vez. As trocas do para-analisador no patamar dependem do ruído "
      f"({md(sp[('ruido', 0.15)]['patamar_trocas_pa'], 0)} com 0,15 °C, {md(sp[('ruido', 0.6)]['patamar_trocas_pa'], 0)} com "
      f"0,6 °C) e [[desaparecem]] quando *T*_{{alta}} afasta *D*_{{c}} do limite (93 e 96 °C)[[. O]] passo de *Z* cresce com o "
      f"ruído na mesma proporção ({f(sp[('ruido', 0.15)]['patamar_passo_z']['media'])} a "
      f"{f(sp[('ruido', 0.6)]['patamar_passo_z']['media'])}), mas sem saltos. A adaptação dos valores de controle "
      f"depende de *s* e de *n*_{{a}}: com *s* = 0,2 a memória quase não [[se eleva acima]] de 0,5 e |*Z* − *Z*_{{0}}| [[na "
      f"falha abrupta]] cai a {f(sp[('s_', 0.2)]['subito_dif_z_z0']['media'])}[[, enquanto]] com *s* = 0,05 sobe a "
      f"{f(sp[('s_', 0.05)]['subito_dif_z_z0']['media'])}, e com *n*_{{a}} = 20 a "
      f"{f(sp[('n_a', 20)]['subito_dif_z_z0']['media'])}, porque a janela [[leva mais tempo para se renovar]]. O mesmo "
      "parâmetro decide se a histerese [[detecta a falha abrupta]]: a passagem do para-analisador por Qt→⊤ dura mais do que "
      f"3 amostras em {pc(sp[('n_a', 20)]['atraso_pa_h3_fracao'])} % das execuções com *n*_{{a}} = 20 e em "
      f"{pc(sp[('n_a', 5)]['atraso_pa_h3_fracao'])} % com *n*_{{a}} = 5. [[A posição α da extremidade interna]] das funções Q não [[altera]] o "
      "para-analisador e, no patamar, reduz o passo de *Z* à metade, porque com α > 0 o ruído de *D*_{ct} deixa "
      "de ativar Q⊤ e Q⊥[[. A]] continuidade e as abstenções não dependem de α.")

    # ------------------------------------------------------------ 4.3 caso real
    A(subsecao("4.3", "Caso real: dois motes vizinhos do Intel Lab"))
    T(f"Para um teste com dados reais usaram-se as leituras de temperatura dos motes {rpr['mote_a']} e {rpr['mote_b']}, "
      "a 5,8 m um do outro, do Intel Berkeley Research Lab [@intel2004], um conjunto público de 54 motes com "
      "leituras a cada 31 s durante 36 dias de 2004. Quando a bateria de um mote se esgota, a sua leitura de "
      "temperatura deriva para cima até saturar em 122 °C: uma deriva real de sensor seguida de falha total. "
      f"Tomaram-se medianas de 5 min de {rpr['inicio'][8:10]} a {rpr['fim'][8:10]}/03 ({rpr['amostras']} bins com os dois "
      f"motes), a proposição \u201ca temperatura ambiente está alta\u201d com rampa de {rpr['t_min']:.0f} °C (grau 0) a "
      f"{rpr['t_max']:.0f} °C (grau 1), μ do mote {rpr['mote_a']} (sensor A) e λ = 1 − grau do mote {rpr['mote_b']} "
      "(sensor B), e os mesmos nós e referências da Seção 4.2. A janela [[contém]] (Figura 5a) dois dias de operação "
      "normal, com a sala entre 17 e 26 °C[[,]] um aquecimento real a 29 °C na tarde de 20/03, em que os dois motes "
      f"concordam[[,]] a deriva do sensor A a partir das {rt['deriva_a']['instante_inicio'][11:]} de 20/03, marcada pelo "
      f"primeiro bin a partir do qual *T*_{{A}} − *T*_{{B}} > {rpr['limiar_deriva']:.0f} °C por uma hora, com "
      f"saturação às {rt['saturado_a']['instante_inicio'][11:]} de 21/03[[,]] um dia e meio com A saturado e B [[íntegro]][[,]] e a "
      "deriva de B a partir de 23/03. A Tabela 4 resume os [[intervalos]].")
    nomes_r = {"normal": "Normal", "aquecimento": "Aquecimento", "retorno": "Retorno", "deriva_a": "A com deriva",
               "saturado_a": "A saturado", "deriva_b": "B com deriva"}
    linhas = [["[[Intervalo]]", "Bins", "Trocas\nCAPet", "Trocas\nhist. 3", "Passo\n*Z*_{PA}", "Passo\n*Z*", "Salto\nmáx. *Z*", "Absten-\nções"]]
    for k in ("normal", "aquecimento", "retorno", "deriva_a", "saturado_a", "deriva_b"):
        m = rt[k]
        linhas.append([nomes_r[k], str(m["amostras"]), str(m["trocas_pa"]), str(m["trocas_pa_h3"]), f(m["passo_medio_z_pa"]),
                       f(m["passo_medio_z"]), f(m["salto_max_z"], 2), str(m["abstencoes"])])
    tab5 = (legenda("Tabela", 4, "[[Intervalos]] do caso real (Figura 5), bins de 5 min: trocas do para-analisador, passo médio, "
                    "maior salto e abstenções.", ultimo=False)
            + tabela(linhas, [1000, 440, 620, 620, 520, 480, 520, 506], alinhamento="lccccccc", tam=16)
            + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    A(tab5, p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))
    rn, ra, rd, rs, rb = rt["normal"], rt["aquecimento"], rt["deriva_a"], rt["saturado_a"], rt["deriva_b"]
    T(f"Nos dois dias [[de operação normal]] a sala [[permaneceu]] sobre um limite: com *m*_{{e_adj}} ≈ {f(rn['m_aj_medio'], 2)}, *D*_{{c}} "
      f"oscilou em torno de −*V*_{{c}} e o para-analisador trocou de estado {rn['trocas_pa']} vezes "
      f"({rn['trocas_pa_h3']} com histerese), entre F ({pc(rn['estados']['F'])} % dos bins), QF→⊤ "
      f"({pc(rn['estados']['QF→⊤'])} %) e QF→⊥ ({pc(rn['estados']['QF→⊥'])} %). *Z* moveu-se por bin quase tanto "
      f"quanto *Z*_{{PA}} (passo médio {f(rn['passo_medio_z'])} contra {f(rn['passo_medio_z_pa'])}), porque a sala "
      "de fato variava, mas sem degraus: o maior salto de *Z*_{PA} no [[intervalo]] foi "
      f"{f(rn['salto_max_z_pa'], 2)}, [[em uma]] passagem rápida pelo centro do reticulado em 19/03, contra "
      f"{f(rn['salto_max_z'], 2)} de *Z* no mesmo ponto. No aquecimento, os dois motes concordaram, os nós [[indicaram]] t "
      f"em {pc(ra['estados']['t'])} % dos bins e *Z* ficou em {f(ra['z_medio'], 2)}. Na deriva de A, a contradição "
      f"já valia {f(rda['dct_inicio'], 2)} quando a divergência passou de {rpr['limiar_deriva']:.0f} °C, e cresceu até "
      f"{f(rda['dct_fim'], 2)} em {rda['bins_ate_abstencao']} bins ({rda['bins_ate_abstencao'] * 5 / 60:.0f} h), quando "
      f"*T*_{{A}} = {f(rda['ta_fim'], 1)} °C contra *T*_{{B}} = {f(rda['tb_fim'], 1)} °C e os dois nós passaram a "
      f"abster-se[[. Nesse]] intervalo o para-analisador [[mudou em um único salto]], de Q⊤→F a ⊤, e *Z* subiu de {f(rda['z_inicio'], 2)} a "
      f"{f(rda['z_fim'], 2)} com passo máximo {f(rda['passo_max_z'], 3)}. Com A saturado, a abstenção cobriu "
      f"{rs['abstencoes']} dos {rs['amostras']} bins[[. Nas]] tardes, quando B aqueceu e λ caiu, *D*_{{ct}} [[diminuiu]] e os nós "
      f"[[indicaram]] t em {pc(rs['estados']['t'])} % dos bins: um falso acordo breve entre um sensor [[saturado]] em 122 °C e um "
      "sensor [[íntegro]] aquecido. Com a deriva de B, μ = 1 e λ → 0: *D*_{c} → 1, *D*_{ct} → 0, *m*_{e_adj} subiu a "
      f"{f(rb['m_aj_medio'], 2)} e os dois nós [[indicaram]] t em todos os bins, sem abstenção. A falha dupla produz um "
      "acordo que nenhum nó de duas fontes detecta[[, o que motiva]] uma rede de nós com um terceiro mote, tratada no "
      "Apêndice A.4. A rampa de conversão, único parâmetro escolhido aqui, [[determina]] o quanto a operação normal "
      f"fica sobre um limite: com {rampas[(16.0, 28.0)]['t_min']:.0f}–{rampas[(16.0, 28.0)]['t_max']:.0f} °C o para-analisador "
      f"trocou {rampas[(16.0, 28.0)]['normal_trocas_pa']} vezes nos dias normais e com 20–32 °C, "
      f"{rampas[(20.0, 32.0)]['normal_trocas_pa']}[[. O]] tempo até a abstenção na deriva ficou entre "
      f"{min(q['bins_ate_abstencao'] for q in rampas.values())} e {max(q['bins_ate_abstencao'] for q in rampas.values())} "
      "bins em todas, porque depende só de *D*_{ct} e de *m*_{e_adj}.")

    # ------------------------------------------------------------ 5. discussão
    # Figura 5 no fim da 4.3: o texto da subseção completa a página e a figura abre a seguinte sem vazio
    d.largura_total_inicio()
    d.figura(FIG / "fig6_real.png", 5,
             f"Caso real: motes {rpr['mote_a']} (A) e {rpr['mote_b']} (B) do Intel Lab, medianas de 5 min. (a) Leituras (grau 0 em 18 °C e 1 em "
             "30 °C[[, acima]] de 36 °C cortadas)[[. Faixas]] cinza: deriva e saturação de A, deriva de B. (b) Estado do para-analisador na escala de *Z*, "
             "*D*_{cr}, *Z*_{0} e *Z*. (c) *m*_{e_adj} e bins com abstenção.",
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
    T("A comparação com o Para-Fuzzy de valores de controle fixos [[indica]] quando a adaptação [[é relevante]]. *Z* e *Z*_{0} "
      "coincidem sempre que *m*_{e_adj} = 0,5 (Propriedade 1), o que ocorreu no patamar a 90 °C, [[na deriva]] "
      "e [[na falha total do sensor]]: nesses [[intervalos]], o ganho do CAPet-PF sobre o CAPet é o da inferência fuzzy, e um "
      "Para-Fuzzy fixo [[produziria o mesmo resultado]]. A adaptação atua quando a memória [[de qualidade está elevada]], isto é, após uma sequência de "
      f"pares de boa qualidade: na malha, a diferença média entre os dois valores únicos é {f(af['0.7']['media'], 2)} "
      f"com *m*_{{e_adj}} = 0,7 e {f(af['0.9']['media'], 2)} com 0,9[[. Na]] série, ela [[manifestou-se]] no degrau e [[na falha "
      "abrupta]]. Como a memória do CAPet acompanha a perda de qualidade dos pares, a diferença é transitória e dura "
      "o tempo de renovação da janela, *n*_{a} amostras[[. Entretanto,]] é exatamente nesse transitório que o para-analisador "
      "do CAPet troca de estado sem que a anotação se mova, e é nele que o CAPet-PF [[produz uma transição]] "
      "contínua no lugar de um degrau e de um salto de [[retorno. Para que]] o nó reaja [[por]] mais tempo a uma queda "
      "[[abrupta]] de qualidade[[, pode-se]] aumentar *n*_{a} ou *s*[[. A]] propriedade de continuidade não depende desses "
      "parâmetros.")
    T("O valor único tem limitações próprias, herdadas da escala cíclica do Para-Fuzzy [@parafuzzy2009]. "
      "Primeiro, *Z* é ambíguo: *Z* = 0,5 pode ser t ou uma mistura em partes iguais de Qt→⊤ e Qt→⊥, e, por "
      "isso, o bloco devolve também as ativações dos doze estados, que desfazem a ambiguidade. Segundo, a "
      "escala tem uma costura em ⊥, que ocupa as duas pontas: pela antissimetria e pela continuidade "
      "(Propriedades 2 e 3), *Z*(0, *D*_{ct}) = 0, o valor de ⊤, para todo *D*_{ct} fora da abstenção, de modo "
      "que, no lado ⊥ do reticulado (*D*_{ct} < 0), o valor único [[classifica]] como ⊤ anotações cujos estados dominantes "
      "são Q⊥→F e Q⊥→t[[. Nessa região]] *Z* continua contínuo, mas não representa o estado. Todas as séries deste artigo "
      "ficam no lado ⊤, com o sensor em falha [[indicando valores menores. Em]] séries com contradição negativa é preciso [[utilizar]] as "
      "ativações, ou uma saída em dois eixos que trate os estados como ângulos, o que fica para a versão "
      "estendida deste trabalho. Terceiro, perto do centro do "
      "reticulado todas as ativações são pequenas e *Z* passa rapidamente de um lado ao outro[[. Nessa região]], porém, μ_{ER} "
      "vale aproximadamente 0,5 e a anotação não sustenta conclusão alguma. Quarto, a dominância de t e F "
      "começa em (1 + *V*_{c})/2, mais tarde que no para-analisador[[. Quando o]] estado extremo [[é necessário]] no mesmo "
      "ponto[[, pode-se utilizar]] a ativação de t diretamente, que é positiva a partir de *D*_{c} = *V*_{c}.")
    T("A geometria das funções de pertinência é um parâmetro de projeto. Adotaram-se os picos do Para-Fuzzy "
      "original, com os valores de controle no lugar de 1/2, e [[a extremidade interna do suporte]] dos termos Q na origem, como na "
      "implementação de [@eswa2022], para que toda anotação [[ative]] ao menos uma regra. O COG com áreas da "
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
      "operação normal sobre um limite, a deriva lenta até a abstenção e a saturação[[, e]] mostrou um quarto, a falha "
      "dupla com falso acordo, que um nó de duas fontes não [[detecta]]. O Apêndice A reúne comprovações adicionais com dados: "
      "a sensibilidade aos parâmetros, as linhas de base EWMA e CUSUM [@page1954], um segundo conjunto real com "
      "dois sensores de gás réplica ao longo de 36 meses [@vergara2012, @rodriguezlujan2014] e uma rede de três "
      "nós CAPet-PF com os motes 21, 22 e 23. Ficam para trabalhos futuros a saída em dois eixos (certeza e "
      "contradição) que desfaz a ambiguidade da escala cíclica e outras geometrias de funções de pertinência.")

    # ------------------------------------------------------------ 6. conclusão
    A(secao("Conclusão", 6))
    T("Este artigo apresentou o CAPet-PF, o analisador cúbico CAPet com o para-analisador trocado pelo bloco "
      "Para-Fuzzy, cujas funções de pertinência têm os valores de controle *V*_{c} = *m*_{e_adj} e "
      "*V*_{ct} = 1 − *m*_{e_adj}, deslocados pela memória da qualidade da evidência. O filtro de evidência, a "
      "abstenção e o grau de evidência resultante do CAPet não [[se alteram, e a]] classificação passa a ser um valor único "
      "*Z* com as ativações dos doze estados.")
    T("Em *m*_{e_adj} = 0,5 o nó reproduz o Para-Fuzzy original[[. O valor]] *Z* é antissimétrico e, fora da abstenção, "
      f"contínuo em (*D*_{{c}}, *D*_{{ct}}) e em *m*_{{e_adj}}[[, e]] o estado do para-analisador está entre os "
      f"estados dominantes em {pc(p4['0.5']['concordam'])} % a {pc(p4['0.9']['concordam'])} % dos pontos do "
      "reticulado, com as divergências nos estados extremos.")
    T("No estudo de caso, o para-analisador trocou de estado dezenas de vezes [[em um]] patamar sobre o limite de "
      "certeza, trocou com a anotação [[estacionária]] após [[uma falha abrupta]], [[apenas]] porque a memória [[decresceu]], e desceu em "
      "degraus durante [[uma deriva]], enquanto *Z* [[permaneceu]] estável no patamar, [[convergiu]] de forma contínua "
      "após [[a falha abrupta]] e desceu de forma gradual [[na deriva]], até a abstenção comum aos dois nós. A "
      "comparação com um Para-Fuzzy de valores de controle fixos mostrou que a adaptação só atua com a memória "
      "[[de qualidade elevada]] e durante a renovação da janela, e que é nesse transitório que ela [[tem efeito. A]] histerese no "
      "para-analisador suprime as trocas no patamar, mas atrasa ou perde a resposta [[à falha abrupta, e]] o grau de "
      "evidência resultante, já contínuo, não [[indica]] o sentido da contradição, que *Z* [[indica]]. Com dados reais de dois "
      "motes vizinhos, a operação normal sobre um limite, a deriva de um sensor até a abstenção e a saturação "
      "repetiram o quadro do caso sintético. O CAPet-PF é, "
      "assim, indicado quando a saída do nó alimenta um sinal contínuo ou um operador que acompanha tendências[[. A]] "
      "decisão de abster-se, que é binária por natureza, continua a cargo do filtro de evidência do CAPet.")

    A(secao("Disponibilidade de código"))
    T("O código em Python do nó CAPet-PF, da varredura do reticulado, da simulação, do caso real e das figuras, com "
      "os arquivos de resultados que geram as tabelas e os valores citados no texto e com as medianas de 5 min dos "
      "motes do Intel Lab, só usa a biblioteca padrão nos cálculos e será publicado em repositório público no GitHub "
      f"após a aceitação do artigo[[. Até]] lá, pode ser obtido com os autores. As sementes ({MC['execucoes']} execuções, "
      "sementes 1000 em diante[[, e]] série de referência, semente 7) estão fixadas no código.")

    A(secao("Uso de IA generativa"))
    T("O Claude Code (Anthropic, San Francisco, CA, EUA), com o modelo Claude Fable 5.1, foi usado para escrever o "
      "código em Python do nó, da varredura, da simulação e das figuras, para redigir a primeira versão do texto e "
      "para conferir as referências, sob a direção dos autores, que são responsáveis pelo conteúdo.")

    A(secao("Referências"))
    assert set(citadas) <= set(REFS)
    faltam = set(REFS) - set(citadas)
    assert not faltam, f"referências não citadas: {faltam}"
    for k, ch in enumerate(citadas, 1):
        A(referencia(k, REFS[ch]))

    apendice(d, A, T, C, EC, MC, SP, atr, mct)

    destino = RAIZ / "manuscrito" / "CAPet_ParaFuzzy_Unisanta.docx"
    d.salva(destino, "Côrtes & Da Silva Filho", "Vol.XX NoX", ANO, titulo=titulo.replace("\n", " "), autor=AUTORES,
            logo=LOGO if LOGO.exists() else None)
    print("gravado", destino, "|", len(citadas), "referências")



def apendice(d, A, T, C, EC, MC, SP, atr, mct):
    """Apêndice A: comprovações adicionais com dados (sensibilidade, linhas de base, sensores de gás, rede de nós).
    Tabelas 5 a 9 e Figuras 6 e 7, nos mesmos padrões do corpo."""
    GAS = json.loads((RAIZ / "resultados" / "caso_gas.json").read_text(encoding="utf-8"))
    RN = json.loads((RAIZ / "resultados" / "rede_nos.json").read_text(encoding="utf-8"))
    sep = p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>')

    A(secao("Apêndice A – Comprovações adicionais com dados"))
    T("Este apêndice reúne quatro comprovações que não cabem no corpo do artigo e que foram produzidas com o mesmo "
      "código e os mesmos nós das Seções 3 e 4: a sensibilidade do estudo de caso aos parâmetros do nó e da série "
      "(A.1)[[,]] duas linhas de base clássicas de detecção de mudança, EWMA e CUSUM, e a resposta de cada leitura [[à "
      "falha abrupta]] (A.2)[[,]] um segundo conjunto de dados reais, dois sensores de gás réplica com deriva ao longo de "
      "36 meses (A.3)[[,]] e uma rede de três nós CAPet-PF com os motes 21, 22 e 23 do Intel Lab, que expõe a falha "
      "dupla com falso acordo da Seção 4.3 (A.4).")

    # ---------------------------------------------------------------- A.1 sensibilidade
    A(subsecao("A.1", "Sensibilidade aos parâmetros"))
    nome_par = {"base": ("Base", "—"), "n_a": ("Janela *n*_{a}", None), "s_": ("Sensibilidade *s*", None),
                "ruido": ("Ruído (°C)", None), "alfa": ("[[Extremidade de Q]] (α*V*)", None), "t_alta": ("Patamar (°C)", None)}
    linhas = [["Parâmetro", "Valor", "Trocas do PA\nno patamar", "Passo de *Z*\nno patamar", "|*Z* − *Z*_{0}|\n[[na f. abrupta]]",
               "Abstenções\nna deriva", "PA hist. 3\nresponde", "*Z*\nresponde"]]
    fios = []
    for k, x in enumerate(SP, 1):
        rot, val = nome_par[x["parametro"]]
        if val is None:
            v = x["valor"]
            val = f"{v:g}".replace(".", ",")
        if k > 1 and SP[k - 1]["parametro"] != SP[k - 2]["parametro"]:
            fios.append(k)
        linhas.append([rot, val, f"{f(x['patamar_trocas_pa']['media'], 1)} ± {f(x['patamar_trocas_pa']['ic95'], 1)}",
                       f(x["patamar_passo_z"]["media"]), f(x["subito_dif_z_z0"]["media"]), f(x["deriva_abstencoes"]["media"], 1),
                       f"{pc(x['atraso_pa_h3_fracao'])} %", f"{pc(x['atraso_z_fracao'])} %"])
    tab = (legenda("Tabela", 5, "Sensibilidade do estudo de caso (Seção 4.2) a um parâmetro de cada vez, 100 execuções "
                   "por linha[[, com]] trocas [[acompanhadas]] da semilargura do IC de 95 %. Base: *n*_{a} = 10, *s* = 0,1, ruído 0,3 °C, "
                   "[[extremidade de Q]] na origem, patamar 90 °C.", ultimo=False)
           + tabela(linhas, [1700, 700, 1250, 1050, 1050, 1000, 1000, 850], alinhamento="lccccccc", tam=16, fios_extra=fios)
           + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    d.largura_total_inicio()
    A(tab, sep)
    d.largura_total_fim()
    base, ru_lo, ru_hi = SP[0], SP[5], SP[6]
    s_hi = SP[4]
    T(f"As trocas do para-analisador no patamar crescem com o ruído ({f(ru_lo['patamar_trocas_pa']['media'], 1)} com "
      f"0,15 °C, {f(ru_hi['patamar_trocas_pa']['media'], 1)} com 0,6 °C) e desaparecem quando o patamar sai do limite de "
      "certeza (93 °C e 96 °C), enquanto o passo de *Z* fica abaixo de 0,02 em todas as linhas: a estabilidade do valor "
      "único não depende de ajuste fino. A janela *n*_{a} e a sensibilidade *s* alteram só a diferença entre *Z* e "
      f"*Z*_{{0}} [[na falha abrupta]], que vai de {f(s_hi['subito_dif_z_z0']['media'])} com *s* = 0,2 a "
      f"{f(SP[3]['subito_dif_z_z0']['media'])} com *s* = 0,05, porque [[determinam]] quanto a memória sobe antes da falha[[. Com]] "
      f"*s* = 0,2 a memória quase não [[se eleva]], *Z* responde [[à falha abrupta]] em {pc(s_hi['atraso_z_fracao'])} % das execuções e o "
      "para-analisador com histerese em nenhuma. [[A extremidade interna]] dos termos Q em α*V* só [[altera]] o passo de *Z* no patamar.")

    # ---------------------------------------------------------------- A.2 linhas de base
    A(subsecao("A.2", "Linhas de base e [[falha abrupta]]"))
    T("Além das três referências da Seção 4.2, duas linhas de base clássicas de detecção de mudança foram aplicadas a "
      "*D*_{cr}: a média móvel exponencial (EWMA, fator 0,2) e o CUSUM bilateral [@page1954] com valor de referência "
      "1/24, limiar 1/12 e alvo igual à média das dez amostras anteriores, reiniciado após cada alarme. A Tabela 6 "
      f"[[apresenta]], nas {MC['execucoes']} execuções, a fração em que cada leitura respondeu [[à falha abrupta]] dentro do [[intervalo]] "
      "(uma leitura contínua responde quando se afasta mais de 1/12 do valor anterior à falha[[,]] o CUSUM, quando "
      "alarma[[, e]] uma leitura discreta, quando troca de estado) e o atraso em amostras.")
    nome_l = (("pa", "Para-analisador (PA)"), ("pa_h3", "PA com histerese 3"), ("pa_h5", "PA com histerese 5"),
              ("z", "*Z* (CAPet-PF)"), ("dcr", "*D*_{cr}"), ("dcr_ewma", "EWMA de *D*_{cr}"), ("cusum", "CUSUM de *D*_{cr}"))
    linhas = [["Leitura", "Respondeu", "Atraso médio", "Atraso máximo"]]
    for k, nome in nome_l:
        a = atr[k]
        linhas.append([nome, f"{pc(a['fracao_com_resposta'])} %", f(a["atraso_medio"], 1),
                       str(a["atraso_max"]) if a["atraso_max"] is not None else "—"])
    tab = (legenda("Tabela", 6, f"Resposta [[à falha abrupta]] do sensor B em {MC['execucoes']} execuções[[, com]] atraso em amostras "
                   "após a falha.", ultimo=False)
           + tabela(linhas, [1900, 900, 950, 956], alinhamento="lccc", tam=16)
           + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    A(tab, sep)
    T(f"PA, *Z*, *D*_{{cr}} e CUSUM respondem na própria amostra da falha em todas as execuções[[. A]] histerese de 3 "
      f"responde em {pc(atr['pa_h3']['fracao_com_resposta'])} % delas, {f(atr['pa_h3']['atraso_medio'], 1)} amostras depois, "
      "e a de 5 [[em nenhuma]], porque a passagem por Qt→⊤ dura menos de cinco amostras[[. A]] EWMA responde "
      f"{f(atr['dcr_ewma']['atraso_medio'], 1)} amostras depois. O [[custo]] do CUSUM está nos alarmes fora da falha: "
      f"{f(mct['subida']['alarmes_cusum']['media'], 1)} por execução na subida, em que [[não há falha]] e *D*_{{cr}} se move "
      f"porque o processo se move, contra {f(mct['subito']['alarmes_cusum']['media'], 1)} [[na falha abrupta]] e "
      f"{f(mct['deriva']['alarmes_cusum']['media'], 1)} na deriva. Um detector de mudança [[em um]] escalar não distingue uma "
      "falha de sensor de uma mudança do processo[[, enquanto]] *Z* e *D*_{ct} distinguem, porque carregam o sinal da contradição.")

    # ---------------------------------------------------------------- A.3 sensores de gás
    A(subsecao("A.3", "Segundo caso real: sensores de gás réplica com deriva de 36 meses"))
    gp, gl, gdet = GAS["parametros"], GAS["lotes"], GAS["deteccao"]
    l1, l7, l10 = gl["1"], gl["7"], gl["10"]
    d20 = gdet["0.2"]
    T("O conjunto público *Gas Sensor Array Drift at Different Concentrations* [@vergara2012, @rodriguezlujan2014] "
      "registra 13 910 exposições de um arranjo de 16 sensores de óxido metálico a seis gases, em dez lotes que cobrem "
      f"36 meses. Tomaram-se as {gp['amostras']} exposições a etanol e dois sensores do mesmo modelo, S1 e S2, como "
      "réplicas de um mesmo medidor. Cada sensor foi calibrado por mínimos quadrados no lote 1 (log da resposta → log "
      f"da concentração, RMSE {f(gp['calibracao']['a']['rmse_calibracao'], 2)} e {f(gp['calibracao']['b']['rmse_calibracao'], 2)} "
      f"em log10 ppm) e a calibração foi [[mantida fixa, como em um comissionamento. A]] proposição é \u201ca concentração "
      f"está alta\u201d, com rampa log10 de {gp['ppm_min']:.0f} ppm (grau 0) a {gp['ppm_max']:.0f} ppm (grau 1), μ do "
      "sensor S1 e λ = 1 − grau do sensor S2. Como a concentração verdadeira é conhecida, o erro de cada réplica é "
      "medido por lote (Tabela 7 e Figura 6a), e uma exposição é considerada em falha quando uma réplica erra mais que "
      "τ no grau de verdade.")
    linhas = [["Lote", "Meses", "*n*", "EAM S1", "EAM S2", "EAM μ_{ER}", "Abstenção", "*D*_{ct} médio", "|*D*_{ct}| médio"]]
    for k in map(str, range(1, 11)):
        m = gl[k]
        linhas.append([k, m["meses"], str(m["amostras"]), f(m["eam_a"]), f(m["eam_b"]), f(m["eam_mu_er"]),
                       f"{pc(m['fracao_abstencao'])} %", f(m["dct_medio"], 3), f(m["dct_abs_medio"], 3)])
    tab = (legenda("Tabela", 7, "Sensores de gás por lote: erro absoluto médio (EAM, em grau de verdade) das réplicas e de "
                   "μ_{ER}, exposições com abstenção e contradição.", ultimo=False)
           + tabela(linhas, [800, 1100, 900, 1050, 1050, 1150, 1150, 1250, 1246], alinhamento="ccccccccc", tam=16)
           + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    d.largura_total_inicio()
    A(tab, sep)
    d.largura_total_fim()
    T(f"No lote 1 as réplicas concordam (EAM {f(l1['eam_a'])} e {f(l1['eam_b'])}, |*D*_{{ct}}| médio "
      f"{f(l1['dct_abs_medio'], 3)}, sem abstenção). Nos lotes 6 a 10, dois a três anos depois, o erro médio sobe a "
      f"{f(GAS['resumo']['lotes_6_10']['eam_media'])} e o nó abstém-se em {pc(GAS['resumo']['lotes_6_10']['fracao_abstencao'])} % "
      f"das exposições. Dois regimes aparecem na Figura 6b. No lote 7 (mês 21) a réplica S1 erra {f(l7['eam_a'])} e a S2 "
      f"{f(l7['eam_b'])}: a contradição média cai a {f(l7['dct_medio'])}, o nó abstém-se em {pc(l7['fracao_abstencao'])} % "
      f"das exposições e μ_{{ER}} erra {f(l7['eam_mu_er'])}, menos que a média simples das réplicas ({f(l7['eam_media'])}), "
      "porque a abstenção descarta as exposições em que as fontes se contradizem. Nos lotes 4 e 10 as duas réplicas "
      f"erram juntas (EAM {f(gl['4']['eam_a'])} e {f(gl['4']['eam_b'])} no lote 4): a contradição fica perto de zero, não há "
      "abstenção e nenhuma comparação entre réplicas, deste nó ou de outro, [[detecta]] a falha. [[Esse é o limite do método]]: ele "
      "detecta a deriva diferencial, não a de modo comum.")
    T("A Tabela 8 compara quatro escores contínuos pela área sob a curva ROC (AUC) como classificadores das "
      "exposições em falha: |*D*_{ct}|, sua EWMA, seu CUSUM unilateral com referência 0,05 e |*Z*_{ct}|, a componente "
      "de contradição da saída bidimensional do bloco Para-Fuzzy. A abstenção é o ponto de operação do CAPet, sem "
      "rótulo nem limiar escolhido[[, e o]] oráculo é o melhor *F*_{1} de um limiar fixo em |*D*_{ct}| escolhido com os rótulos.")
    linhas = [["τ", "Exposições\nem falha", "AUC\n|*D*_{ct}|", "AUC\nEWMA", "AUC\nCUSUM", "AUC\n|*Z*_{ct}|",
               "Abstenção:\nprecisão", "Abstenção:\nrevocação", "Abstenção:\nalarmes", "Oráculo\n*F*_{1}"]]
    for k in ("0.15", "0.2", "0.3"):
        q = gdet[k]; ab = q["operacao"]["abstencao"]
        linhas.append([f"{q['tau']:.2f}".replace(".", ","), f"{pc(q['fracao_falha'])} %", f(q["auc"]["dct_abs"]), f(q["auc"]["dct_abs_ewma"]),
                       f(q["auc"]["dct_cusum"]), f(q["auc"]["zct_abs"]), f(ab["precisao"]), f(ab["revocacao"]),
                       f"{pc(ab['taxa_alarme'])} %", f(q["operacao"]["dct_oraculo"]["f1"])])
    tab = (legenda("Tabela", 8, "Detecção de deriva nos sensores de gás para três tolerâncias τ: AUC dos escores contínuos, "
                   "ponto de operação da abstenção e oráculo.",
                   ultimo=False)
           + tabela(linhas, [500, 950, 800, 800, 800, 850, 950, 950, 950, 850], alinhamento="cccccccccc", tam=16)
           + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    pares = GAS["sensibilidade_pares"]
    melhor = sum(1 for q in pares if q["auc_zct"] >= q["auc_dct"])
    T(f"Com τ = 0,2, {pc(d20['fracao_falha'])} % das exposições estão em falha. A abstenção do CAPet, que não usa rótulo "
      f"nem limiar escolhido, tem precisão {f(d20['operacao']['abstencao']['precisao'])} e revocação "
      f"{f(d20['operacao']['abstencao']['revocacao'])}, com alarme em {pc(d20['operacao']['abstencao']['taxa_alarme'])} % das "
      "exposições: quando o nó se abstém, há falha[[, e a]] revocação baixa [[reflete]] a deriva de modo comum, invisível por "
      f"construção. Como escore contínuo, |*Z*_{{ct}}| ordena as exposições em falha com AUC {f(d20['auc']['zct_abs'])}, "
      f"acima de |*D*_{{ct}}| ({f(d20['auc']['dct_abs'])}), da sua EWMA ({f(d20['auc']['dct_abs_ewma'])}) e do CUSUM "
      f"({f(d20['auc']['dct_cusum'])})[[, e a]] ordem se mantém nas três tolerâncias (Tabela 8). Repetindo a análise para os "
      f"{len(pares)} pares de sensores do arranjo (seis pares do grupo de S1 e S2, um par de cada outro grupo e quatro "
      f"pares heterogêneos), a AUC de |*Z*_{{ct}}| foi igual ou maior que a de |*D*_{{ct}}| em {melhor} deles "
      f"(|*D*_{{ct}}| entre {f(min(q['auc_dct'] for q in pares))} e {f(max(q['auc_dct'] for q in pares))}[[, e]] |*Z*_{{ct}}| entre "
      f"{f(min(q['auc_zct'] for q in pares))} e {f(max(q['auc_zct'] for q in pares))}).")

    d.largura_total_inicio()
    d.figura(FIG / "fig9_gas.png", 6,
             "Sensores de gás réplica (etanol, 36 meses). (a) Erro absoluto médio por lote[[. Barras]] cinza: fração "
             "de exposições com abstenção. (b) *D*_{ct} por exposição, lotes [[na parte superior. Círculos]]: abstenção. "
             "(c) Curvas ROC dos escores de deriva para τ = 0,2 e ponto de operação da abstenção.",
             largura_total=True, largura_cm=16.0)
    A(tab, sep)
    d.largura_total_fim()
    # ---------------------------------------------------------------- A.4 rede de nós
    A(subsecao("A.4", "Rede de três nós CAPet-PF: falha dupla com falso acordo"))
    rp, rf, ro, rpares, rdiag, rat, rfa = (RN["parametros"], RN["fases"], RN["obj"]["inconsistente"], RN["pares"],
                                            RN["diagnostico"], RN["atrasos"]["inconsistente"], RN["falso_acordo"])
    T(f"Um nó CAPet-PF compara duas fontes. Com os motes {rp['motes']['A']} (A), {rp['motes']['B']} (B) e {rp['motes']['C']} (C) "
      "do Intel Lab, os três pares AB, AC e BC alimentam três nós CAPet-PF e os seus graus de evidência resultante "
      "são compostos [[em um]] nó objetivo pelas regras da rede CAPet [@cortes2023]: μ_{obj} = max_{k} μ_{ER,k} e "
      "λ_{obj} = 1 − min_{k} μ_{ER,k}, de modo que a discordância entre os pares chega ao nó objetivo como "
      "inconsistência (lado ⊤ do reticulado). Uma regra de leitura sobre os pares aponta o sensor suspeito: *X* é "
      "suspeito quando os dois pares que o contêm se contradizem e o terceiro não, e é sinalizado quando os dois "
      f"pares com *X* estão em abstenção e o terceiro não, por {rp['persistencia']} bins seguidos (1 h). A janela vai de "
      f"{rp['inicio'][8:10]} a {rp['fim'][8:10]}/03 ({rp['amostras']} bins de 5 min) e contém, em sequência, a deriva e a "
      "saturação de A, a deriva e a saturação de C e a deriva de B: três falhas em cascata (Figura 7, Tabela 9).")
    nome_f = {"3 sãos": "[[Três íntegros]]", "A deriva": "A em deriva", "A saturado": "A saturado", "C deriva": "C em deriva",
              "C saturado": "C saturado", "B deriva": "B em deriva", "todos saturados": "Todos saturados"}
    linhas = [["Fase", "Bins", "Abst. AB", "Abst. AC", "Abst. BC", "Nó objetivo:\nestado dominante", "Nó obj.:\nμ_{ER}",
               "Nó obj.:\nabstenção", "Sensor\nsinalizado"]]
    for fase in rpares:
        m, pr_, dg = ro[fase], rpares[fase], rdiag[fase]
        dom = max(m["estados"], key=m["estados"].get)
        sinal = [x for x, v in dg.items() if v["fracao_bandeira"] >= 0.05]
        linhas.append([nome_f[fase], str(m["amostras"]), f"{pc(pr_['AB']['abstencoes'])} %", f"{pc(pr_['AC']['abstencoes'])} %",
                       f"{pc(pr_['BC']['abstencoes'])} %", f"{dom} ({pc(m['estados'][dom])} %)", f(m["mu_er_medio"]),
                       f"{pc(m['abstencoes'] / m['amostras'])} %",
                       ", ".join(f"{x} ({pc(dg[x]['fracao_bandeira'])} %)" for x in sinal) or "—"])
    tab = (legenda("Tabela", 9, "Rede de três nós por fase (bins de 5 min): abstenção dos pares, estado dominante, μ_{ER} e "
                   "abstenção do nó objetivo e sensor sinalizado pela regra de leitura.", ultimo=False)
           + tabela(linhas, [1250, 600, 800, 800, 800, 1500, 800, 900, 1500], alinhamento="lcccccccc", tam=16)
           + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'))
    a_, c_ = rat["A"], rat["C"]
    T(f"Com os três [[sensores íntegros]] ({ro['3 sãos']['amostras']} bins, incluído o aquecimento real da sala), nenhum par se absteve e o nó "
      f"objetivo seguiu a temperatura, com estado dominante {max(ro['3 sãos']['estados'], key=ro['3 sãos']['estados'].get)} "
      f"e {ro['3 sãos']['trocas_pa']} trocas de estado do para-analisador contra passo médio de *Z* de "
      f"{f(ro['3 sãos']['passo_medio_z'])}. Na deriva de A, os pares AB e AC entraram em abstenção "
      f"({pc(rpares['A deriva']['AB']['abstencoes'])} % e {pc(rpares['A deriva']['AC']['abstencoes'])} % dos bins) e o par BC "
      f"não ({pc(rpares['A deriva']['BC']['abstencoes'])} %): a regra sinalizou A em {pc(a_['bandeira_correta'])} % dos bins da "
      f"fase, {a_['bins_ate_bandeira']} bins ({a_['bins_ate_bandeira'] * 5 / 60:.1f} h) depois do início da deriva, e B, "
      f"[[incorretamente]], em {pc(a_['bandeira_errada'])} %. Na deriva de C, com A já saturado em 122 °C, os pares AB e BC se "
      f"abstiveram ({pc(rpares['C deriva']['AB']['abstencoes'])} %) e o par AC, formado pelos dois sensores em falha, não "
      f"({pc(rpares['C deriva']['AC']['abstencoes'])} %, μ_{{ER}} = {f(rpares['C deriva']['AC']['mu_er_medio'])}): a regra "
      f"apontou B, o único sensor [[íntegro]], em {pc(c_['bandeira_errada'])} % dos bins. É a falha dupla com falso acordo da "
      f"Seção 4.3 vista pela rede: nos {rfa['amostras']} bins em que A e C estão saturados e B ainda [[íntegro]], o par AC [[indica]] t em "
      f"{pc(rfa['par_falhos_t'])} % dos bins, e só a inconsistência no nó objetivo (abstenção em "
      f"{pc(rfa['obj_inconsistente_abst'])} % dos bins, *D*_{{ct}} = {f(rfa['obj_inconsistente_dct'])}) [[indica a existência de uma falha]], "
      "[[sem identificar o sensor]]. Com os três saturados, os pares concordam em t, o nó objetivo [[indica]] t com μ_{ER} = 1 e "
      "a rede [[deixa de detectar a falha]], como qualquer esquema de votação quando a maioria falha do mesmo modo. A rede de nós "
      "CAPet-PF herda, portanto, as regras de composição do CAPet e acrescenta a elas a leitura contínua em cada par[[. A]] "
      "localização da falha depende de haver uma maioria [[íntegra]], e a detecção da falha dupla depende da contradição no "
      "nó objetivo.")
    d.largura_total_inicio()
    A(tab, sep)
    d.figura(FIG / "fig8_rede.png", 7,
             f"Rede de três nós com os motes {rp['motes']['A']}, {rp['motes']['B']} e {rp['motes']['C']}. (a) Leituras, com as "
             "fases [[na parte superior]] (grau 0 em 18 °C e 1 em 30 °C[[, acima]] de 36 °C cortadas). (b) μ_{ER} dos pares[[. Faixas]]: abstenção. (c) Nó objetivo: estado do para-analisador na "
             "escala de *Z*, *Z* e abstenção. (d) [[Indicador de suspeição]] de cada sensor e bins sinalizados.",
             largura_total=True, largura_cm=13.0)
    d.largura_total_fim()


if __name__ == "__main__":
    monta()
