# Related work — notas por referência e tabela comparativa

Arquivo companheiro de `relacionados.bib` (30 entradas novas, nenhuma repetida em relação ao `REFS` de
`codigo/gera_artigo.py`). Todos os DOIs foram resolvidos na API do Crossref em 23 dez. 2026 (título, autores,
veículo, volume e páginas conferidos); a única entrada sem DOI é a norma ISA‑18.2, que não possui DOI.

Convenção dos grupos: **G1** fuzzy intuicionista · **G2** neutrosófico · **G3** fuzzy tipo‑2 · **G4** Dempster–Shafer ·
**G5** detecção de falha em sensores / redundância · **G6** detectores clássicos e gestão de alarmes ·
**G7** lógica paraconsistente anotada aplicada por outros grupos e hibridações paraconsistente+fuzzy ·
**G8** Intel Lab · **G9** estatística circular.

---

## G1 — Conjuntos fuzzy intuicionistas (3)

- **`atanassov1986`** — Atanassov, *Fuzzy Sets and Systems* 20(1):87–96, 1986. Introduz o par (pertinência μ, não‑pertinência ν) com μ+ν ≤ 1 e o grau de hesitação π = 1−μ−ν. É o parente mais próximo do par (μ, λ) da LPA2v fora da tradição paraconsistente; entra para mostrar que a restrição μ+ν ≤ 1 **proíbe** justamente a contradição que a LPA2v mede.
- **`jia2020`** — Jia, Hu & Zhang, *IEEE Access* 8:4551–4567, 2020. Modelo de detecção de falha que combina conjuntos fuzzy intuicionistas intervalares, base de regras de crença e raciocínio evidencial, aplicado a um sistema de dados de ar (FADS). Aplicação recente de IFS em detecção de falha; serve de comparação direta por tratar sensores com evidência bilateral.
- **`bustince2016`** — Bustince *et al.*, *IEEE Trans. Fuzzy Systems* 24(1):179–194, 2016. Panorama histórico dos tipos de conjuntos fuzzy (tipo‑2, intervalar, intuicionista, neutrosófico, etc.) e das relações formais entre eles. Permite situar num único mapa as famílias G1–G3 e justificar por que a LPA2v não se reduz a nenhuma delas.

## G2 — Conjuntos neutrosóficos (2)

- **`smarandache2006`** — Smarandache, *IEEE Int. Conf. on Granular Computing*, p. 38–42, 2006. Formulação de referência do conjunto neutrosófico com verdade, indeterminação e falsidade independentes em ]⁻0, 1⁺[, generalizando o IFS. É a família não paraconsistente mais próxima da LPA2v: admite T+F > 1 (contradição) e tem componente explícita de indeterminação. Trabalho de congresso (IEEE), escolhido por ter DOI; a versão de periódico (Int. J. Pure Appl. Math. 24(3), 2005) não tem DOI.
- **`gou2019`** — Gou & Zhong, *IEEE Access* 7:117740–117748, 2019. Diagnóstico de falha com conjuntos neutrosóficos de valor único, pesos de atributos e desneutrosoficação para um escore. Mostra o uso recente da tríade (T, I, F) em diagnóstico e o passo de redução a um escalar — análogo à defuzzificação de Z no CAPet‑PF.

## G3 — Fuzzy tipo‑2 (2)

- **`mendel2002`** — Mendel & John, *IEEE Trans. Fuzzy Systems* 10(2):117–127, 2002. Texto de referência que torna tratáveis os conjuntos fuzzy tipo‑2 (footprint of uncertainty, redução de tipo). Entra porque o tipo‑2 é a resposta padrão da comunidade fuzzy à incerteza *sobre* a função de pertinência — incerteza de segunda ordem, e não evidência contrária.
- **`rocha2020`** — Rocha *et al.*, *Applied Soft Computing* 93:106373, 2020. Metodologia de detecção de falha com fuzzy tipo‑2 intervalar para minimizar falsos alarmes em monitoramento de motores de indução; reporta ganho sobre o tipo‑1. Caso recente e próximo do nosso problema (falso alarme em monitoramento), em periódico Q1.

## G4 — Teoria da evidência de Dempster–Shafer (3)

- **`dempster1967`** — Dempster, *Ann. Math. Statist.* 38(2):325–339, 1967. Probabilidades superior e inferior induzidas por mapeamento multivalorado; origem da regra de combinação. Fundamento obrigatório da família.
- **`shafer1976`** — Shafer, *A Mathematical Theory of Evidence*, Princeton UP, 1976 (DOI da edição eletrônica de 2021). Funções de crença/plausibilidade e massa no quadro de discernimento, incluindo massa em Θ (ignorância). É a referência para "abstenção explícita" fora da LPA2v e para o coeficiente de conflito K.
- **`xiao2019`** — Xiao, *Information Fusion* 46:23–32, 2019. Fusão multissensor que pondera as evidências por divergência de crença e entropia antes de combinar, mitigando o conflito de Dempster quando um sensor falha. É o representante 2018–2025 de "fusão de sensores redundantes com conflito"; útil para contrastar com o filtro de evidência (m_e_adj) do CAPet.

## G5 — Detecção de falha em sensores / redundância (5)

- **`venkatasubramanian2003`** — Venkatasubramanian *et al.*, *Computers & Chemical Engineering* 27(3):293–311, 2003. Parte I da revisão clássica de FDD (métodos quantitativos baseados em modelo); fixa o vocabulário de detecção, isolamento e redundância analítica.
- **`frank1990`** — Frank, *Automatica* 26(3):459–474, 1990. Survey seminal da redundância analítica (geração e avaliação de resíduos) e da redundância baseada em conhecimento. Dá o contraponto "resíduo escalar vs. par (μ, λ)": na redundância analítica a inconsistência vive no resíduo, sem distinguir falta de informação de conflito.
- **`ni2009`** — Ni *et al.*, *ACM Trans. Sensor Networks* 5(3), art. 25, 2009. Taxonomia de falhas de dados em redes de sensores: outlier/pico, *stuck‑at* (sensor morto), ruído, deriva (*drift*), calibração. É a fonte para nomear os três modos de falha simulados no artigo (desvio súbito, deriva, sensor morto).
- **`gaddam2020`** — Gaddam *et al.*, *Electronics* 9(3):511, 2020. Survey de detecção de falhas, anomalias e outliers em sensores IoT, com classificação de técnicas por tipo de falha. Representa a literatura recente de IoT/WSN (2019–2025) e confirma que deriva e *stuck‑at* continuam sendo os modos canônicos.
- **`jan2021`** — Jan, Lee & Koo, *Information Sciences* 547:777–796, 2021. Framework distribuído de detecção e diagnóstico de falha de sensor com aprendizado de máquina (nós vizinhos/redundância espacial), avaliado com falhas de bias, deriva, *stuck‑at* e ruído. Linha de base moderna de "redundância + ML" para contrastar com uma solução leve e interpretável.

## G6 — Detectores clássicos e gestão de alarmes (5)

- **`page1954`** — Page, *Biometrika* 41(1–2):100–115, 1954. Origem do CUSUM (soma cumulativa). Linha de base de detecção de mudança abrupta; entra na tabela como detector escalar sem noção de contradição.
- **`roberts1959`** — Roberts, *Technometrics* 1(3):239–250, 1959. Origem do gráfico de média móvel geométrica, hoje EWMA — uma das três linhas de base do artigo. (O Crossref registra o DOI Taylor & Francis; alguns catálogos listam também o DOI JSTOR 10.2307/1266443 — mesmo artigo.)
- **`adnan2011`** — Adnan, Izadi & Chen, *J. Process Control* 21(9):1318–1331, 2011. Atraso esperado de detecção em alarmes com banda morta (histerese) e temporizadores de atraso; quantifica o compromisso falso alarme × atraso. É a base teórica da linha "para‑analisador com histerese".
- **`naghoosi2011`** — Naghoosi, Izadi & Chen, *J. Process Control* 21(9):1243–1249, 2011. Define e estima *alarm chattering* (alarme que alterna repetidamente). Justifica a métrica de "trocas de estado" usada para penalizar o para‑analisador discreto.
- **`isa2016`** — ANSI/ISA‑18.2‑2016, *Management of Alarm Systems for the Process Industries*. Norma industrial que define alarme *chattering*/*fleeting* e prescreve banda morta e atrasos on/off como remédios. **Sem DOI (norma).** Entra como referência normativa para o problema de oscilação de estado.

## G7 — Lógica paraconsistente anotada aplicada (outros grupos) e hibridações (7)

- **`alotaibi2025`** — Alotaibi, *Statistics, Optimization & Information Computing* 14(4):1821–1840, 2025. Algoritmo de votação majoritária com PAL2v (MV‑PAL2V) para tolerância e detecção de falhas em WSN, comparando decisões de nós vizinhos com as esperadas. Grupo independente (Arábia Saudita); é o trabalho mais próximo do nosso em tema (falha de sensor em WSN com LPA2v) — deve ser discutido explicitamente.
- **`favieiro2025`** — Favieiro, Tosin & Balbinot, *Computers in Biology and Medicine* 195:110596, 2025. "Paraconsistent random forest": PAL2v integrada a florestas aleatórias para reconhecimento de gestos por sEMG robusto a dados contaminados. Grupo da UFRGS, independente dos autores; mostra a LPA2v como camada de robustez a evidência corrompida.
- **`araujo2027`** — Araújo *et al.*, *Electric Power Systems Research* 265:114130 (on‑line 2026; volume datado 2027). Seleção de fase faltosa em linhas de transmissão com lógica paraconsistente anotada. Grupo de engenharia elétrica independente; aplicação em proteção de sistemas de potência, onde falso alarme e indecisão têm custo alto.
- **`bonilla2019`** — Bonilla *et al.*, *Ecological Modelling* 393:98–106, 2019. Lógica paraconsistente tri‑anotada aplicada a contabilidade de emergia e decisão (grupo UNIP). Entra como aplicação em periódico Q1 fora da engenharia de controle e como exemplo de extensão da anotação a três valores.
- **`carvalho2018`** — de Carvalho & Abe, *A Paraconsistent Decision‑Making Method*, Springer SIST 87, 2018. Monografia do método de decisão paraconsistente (Eτ) com o para‑analisador e regras de decisão; grupo de Abe (UNIP), distinto do grupo dos autores. Referência para a vertente "decisão" da LPA2v.
- **`ertola2015`** — Ertola, Esteva, Flaminio, Godo & Noguera, *Soft Computing* 19(3):531–546, 2015. Estuda quais lógicas fuzzy t‑norma, na versão que preserva graus, são paraconsistentes e quais são lógicas de inconsistência formal. É a hibridação paraconsistente+fuzzy no plano das lógicas formais; serve para distinguir o Para‑Fuzzy (fusão de algoritmos) de uma lógica fuzzy paraconsistente propriamente dita.
- **`coniglio2014`** — Coniglio, Esteva & Godo, *Logic Journal of the IGPL* 22(6):880–904, 2014. Lógicas de inconsistência formal (LFI) obtidas de sistemas fuzzy, com operador de consistência. Complementa `ertola2015` e dá base teórica para interpretar a leitura "grau de contradição" em termos fuzzy.

## G8 — Intel Lab (2)

- **`deshpande2004`** — Deshpande, Guestrin, Madden, Hellerstein & Hong, *VLDB 2004*, p. 588–599. Artigo de aquisição de dados dirigida por modelo (BBQ) cujo experimento produziu os dados dos 54 motes do Intel Berkeley Research Lab. É a citação acadêmica do conjunto de dados, complementando a página web já citada (`intel2004` no REFS).
- **`sharma2010`** — Sharma, Golubchik & Govindan, *ACM Trans. Sensor Networks* 6(3), art. 23, 2010. Métodos de detecção de falhas transitórias (SHORT, NOISE, CONSTANT/stuck) e sua prevalência em conjuntos reais, incluindo o Intel Lab. Confirma que o Intel Lab contém falhas reais de sensor e fixa a terminologia para o estudo de caso.

## G9 — Estatística circular (1)

- **`mardia2000`** — Mardia & Jupp, *Directional Statistics*, Wiley, 2000 (DOI da edição on‑line, cujo registro Crossref traz 1999; a impressão é de 2000). Média vetorial de ângulos e comprimento resultante médio R̄, usados na análise temporal do CAPet (direção média no reticulado e dispersão).

---

## Referências localizadas e verificadas, mas deixadas de fora (reserva)

Todas com DOI resolvido no Crossref; podem substituir alguma das 30 acima se o revisor pedir.

| Chave sugerida | Referência | DOI | Motivo de ficar na reserva |
|---|---|---|---|
| ye2015 | Ye, *Artificial Intelligence in Medicine* 63(3):171–179, 2015 — similaridade cosseno de conjuntos neutrosóficos simplificados para diagnóstico médico | 10.1016/j.artmed.2014.12.007 | G2 já com 2; Q1 mas fora de engenharia |
| hamda2023 | Hamda, Hadjali & Lagha, *Sensors* 23(11):5141, 2023 — fusão DS em IoT com distância de evidência melhorada | 10.3390/s23115141 | G4 já com 3; MDPI |
| yuan2016 | Yuan *et al.*, *Sensors* 16(1):113, 2016 — confiabilidade de sensores em diagnóstico com teoria da evidência | 10.3390/s16010113 | anterior a 2018 |
| zhang2017 | Zhang *et al.*, *IEEE Access* 5:12798–12809, 2017 — fusão de decisão em WSN com IFS | 10.1109/ACCESS.2017.2722483 | G1 já com 3 |
| dong2025 | Dong, Zhang & Wang, *Machines* 13(6):445, 2025 — diagnóstico multissensor de rolamentos com IFS | 10.3390/machines13060445 | MDPI; menos próximo |
| lu2022 | Lu *et al.*, *Machines* 10(5):347, 2022 — detecção de falha para sistemas T‑S tipo‑2 intervalar | 10.3390/machines10050347 | teoria de controle, não monitoramento |
| castillo2012 | Castillo & Melin, *Applied Soft Computing* 12(4):1267–1278, 2012 — revisão de controladores tipo‑2 | 10.1016/j.asoc.2011.12.010 | controle, não diagnóstico |
| isermann2005 | Isermann, *Annual Reviews in Control* 29(1):71–85, 2005 — FDD baseado em modelo | 10.1016/j.arcontrol.2004.12.002 | livro de Isermann (2006) já no REFS |
| mahapatro2013 | Mahapatro & Khilar, *IEEE Comm. Surveys & Tutorials* 15(4):2000–2026, 2013 — survey de diagnóstico de falha em WSN | 10.1109/SURV.2013.030713.00062 | G5 já com 5 |
| zhang2010 | Zhang, Meratnia & Havinga, *IEEE Comm. Surveys & Tutorials* 12(2):159–170, 2010 — outliers em WSN | 10.1109/SURV.2010.021510.00088 | idem |
| wang2013 | Wang & Chen, *Computers & Chemical Engineering* 54:140–150, 2013 — detecção e redução de *chattering* por oscilação | 10.1016/j.compchemeng.2013.03.025 | G6 já com 5 |
| izadi2009 | Izadi, Shah, Shook & Chen, *IFAC Proc. Vol.* 42(8):645–650, 2009 — introdução à análise e projeto de alarmes | 10.3182/20090630-4-ES-2003.00107 | congresso |
| avron2016 | Avron, *Fuzzy Sets and Systems* 292:75–84, 2016 — lógica fuzzy paraconsistente que preserva não‑falsidade | 10.1016/j.fss.2014.07.001 | alternativa a `ertola2015` |
| akama2016 | Akama (ed.), *Towards Paraconsistent Engineering*, Springer ISRL, 2016 | 10.1007/978-3-319-40418-9 | coletânea; capítulos dos autores |
| abe2021 | Abe, Nakamatsu, Aharari & Da Silva Filho, *J. Computer Science and Cybernetics* 37(3):171–184, 2021 — revisão de lógicas anotadas em IA | 10.15625/1813-9663/37/3/15955 | coautoria de Da Silva Filho |
| martinez2024 | Martinez *et al.*, *AgriEngineering* 6(2), 2024 — Eτ para condições de alojamento de frangos | 10.3390/agriengineering6020071 | aplicação distante |
| debruijn2016 | de Bruijn, Nguyen, Bucur & Tei, *SENSORNETS 2016*, p. 185–195 — benchmark de falhas injetadas em dados do Intel Lab | 10.5220/0005637901850195 | congresso; útil se quisermos ground truth sintética sobre Intel Lab |

---

## Proposta de tabela comparativa

Legenda: **S** sim · **N** não · **P** parcial. Linhas = famílias de métodos; a penúltima linha é a proposta. Justificativas curtas logo abaixo.

| Família | Evidência favorável e desfavorável independentes | Mede contradição explicitamente | Saída contínua | Adapta‑se à qualidade da evidência ao longo do tempo | Abstenção / indeterminação explícita | Custo computacional | Referência típica |
|---|---|---|---|---|---|---|---|
| Limiar com histerese/banda morta e temporizador | N | N | N (binário) | N | N | muito baixo | `adnan2011`, `isa2016` |
| Detectores estatísticos (CUSUM, EWMA) | N | N | S (estatística) | P | N | muito baixo | `page1954`, `roberts1959` |
| Redundância analítica / FDD baseado em modelo | N | P (resíduo) | S (resíduo) | P | N | médio | `frank1990`, `venkatasubramanian2003` |
| Detecção de falha em WSN/IoT orientada a dados | P | N | varia | P | N | baixo a alto | `ni2009`, `sharma2010`, `jan2021` |
| Fuzzy Mamdani tipo‑1 | P | N | S | N | N | baixo | `mamdani1975`, `eswa2022` (já no REFS) |
| Fuzzy tipo‑2 intervalar | P | N | S | P | N | médio | `mendel2002`, `rocha2020` |
| Conjuntos fuzzy intuicionistas | S | N (μ+ν ≤ 1) | S | N | P (hesitação π) | baixo | `atanassov1986`, `jia2020` |
| Conjuntos neutrosóficos | S | S (T+F > 1 admitido) | S | N | S (I) | baixo–médio | `smarandache2006`, `gou2019` |
| Dempster–Shafer | S | S (conflito K) | S (Bel/Pl) | P (descontos) | S (massa em Θ) | médio–alto | `dempster1967`, `shafer1976`, `xiao2019` |
| Lógicas fuzzy paraconsistentes (LFI fuzzy) | S | S (operador de consistência) | S | N | P | — (teórico) | `ertola2015`, `coniglio2014` |
| Para‑analisador LPA2v (12 estados) | S | S (D_ct) | N (12 estados) | N | S (estados ⊥, ⊤ e quase‑) | baixo | `jilsa2012`, `alotaibi2025` |
| CAPet (Côrtes et al. 2023) | S | S | N | S (m_e_adj, análise temporal) | S | baixo | `cortes2023` |
| **CAPet‑PF (proposta)** | **S** | **S** | **S (Z)** | **S** | **S** | **baixo** | este artigo |

### Justificativas por linha

- **Histerese/banda morta + temporizador** — opera sobre uma única variável escalar e produz alarme on/off; a banda morta e o atraso reduzem *chattering* (`adnan2011`) mas não medem conflito nem distinguem "não sei" de "normal".
- **CUSUM/EWMA** — detectores de mudança em uma série escalar; a estatística é contínua e o EWMA pondera o passado recente (adaptação parcial), mas não há duas fontes de evidência nem noção de contradição ou abstenção.
- **Redundância analítica** — o resíduo r = y − ŷ é contínuo e mede a inconsistência entre modelo e medida (contradição parcial, mas confundida com falta de informação); exige modelo do processo; limiares adaptativos são possíveis (`frank1990`).
- **WSN/IoT orientada a dados** — comparações com vizinhos e classificadores detectam deriva e *stuck‑at* (`ni2009`, `jan2021`); a evidência bilateral aparece só implicitamente; não há medida de contradição nem abstenção; custo depende do modelo.
- **Mamdani tipo‑1** — pode receber μ e λ como entradas (`eswa2022`), mas a semântica de contradição não existe no formalismo; saída contínua; parâmetros fixos.
- **Tipo‑2 intervalar** — a *footprint of uncertainty* modela incerteza sobre a pertinência (segunda ordem), não evidência contrária (`mendel2002`); redução de tipo eleva o custo; adaptação só por reprojeto ou FOU adaptativa.
- **Intuicionistas** — μ e ν independentes, mas a restrição μ+ν ≤ 1 proíbe a contradição; π mede falta de informação (hesitação), não conflito (`atanassov1986`); escores contínuos; sem mecanismo temporal.
- **Neutrosóficos** — T, I, F independentes e T+F > 1 admitido, logo contradição e indeterminação explícitas (`smarandache2006`); a desneutrosoficação dá um escalar (`gou2019`); não há ajuste da qualidade da evidência no tempo.
- **Dempster–Shafer** — massas em {H}, {¬H} e Θ dão evidência bilateral, abstenção explícita e conflito K; a adaptação vem de descontos por confiabilidade/divergência (`xiao2019`); custo exponencial no quadro de discernimento (baixo para duas hipóteses, mas a literatura de fusão usa reponderações iterativas).
- **LFI fuzzy** — lógicas formais que combinam graus de verdade com paraconsistência (`ertola2015`, `coniglio2014`); dão fundamento conceitual, mas não são algoritmos de monitoramento — custo e adaptação não se aplicam.
- **Para‑analisador LPA2v** — o par (D_c, D_ct) separa certeza e contradição e o reticulado tem estados de indeterminação e inconsistência (`jilsa2012`); porém a saída é discreta (12 estados), o que gera trocas de estado em torno das fronteiras; sem adaptação temporal por si só. `alotaibi2025` é o uso recente em WSN por grupo independente.
- **CAPet** — acrescenta filtro de evidência (m_e_adj) e análise temporal ao para‑analisador (`cortes2023`), adaptando‑se à qualidade das evidências, mas mantém a saída discreta.
- **CAPet‑PF** — mantém a entrada bilateral, o filtro e a análise temporal do CAPet e substitui o para‑analisador pelo Para‑Fuzzy, obtendo Z contínuo; a abstenção é preservada quando a evidência filtrada é insuficiente; custo adicional é uma inferência Mamdani de 36 regras (medido em µs no artigo).
