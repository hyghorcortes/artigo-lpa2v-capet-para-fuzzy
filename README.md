# Artigo: CAPET com Para-Fuzzy (LPA2v) – Unisanta Science and Technology

Novo artigo que une o Analisador Paraconsistente Cúbico com Filtro de Evidência e Análise Temporal (CAPET/CPAet) ao método Para-Fuzzy (Lógica Paraconsistente Anotada com anotação de dois valores, LPA2v, combinada com lógica fuzzy), para submissão à revista **Unisanta Science and Technology** (ISSN 2317-1316, https://periodicos.unisanta.br/SAT), do grupo do Prof. João Inácio da Silva Filho.

**Autor:** Hyghor Miranda Côrtes

## Contribuição

O **CAPet-PF**: o CAPet com o para-analisador (passo 7 do algoritmo, que classifica (D_c, D_ct) num dos doze
estados com os limites ±m_e_adj e ±(1 − m_e_adj)) trocado pelo bloco Para-Fuzzy de Da Silva Filho (2009), com os
valores de controle das funções de pertinência presos à altura de corte do cubo: V_c = m_e_adj no eixo da certeza
e V_ct = 1 − m_e_adj no da contradição. Filtro de evidência, abstenção e μ_ER do CAPet não mudam. Saída: μ_ER e
abstenção (CAPet) mais o valor único Z em [−1, 1] e as ativações dos doze estados (Para-Fuzzy). Em m_e_adj = 0,5 o
bloco é o Para-Fuzzy original.

Decisões de projeto (ver `codigo/para_fuzzy.py`):
- picos das funções triangulares em ±1, ±V, ±V/2 (os do Para-Fuzzy com V = 1/2); o pé interno dos termos Q fica
  na origem, como na implementação do artigo da ESWA 2022 (`~/MATLAB/09 - LIVRO - PAULO SANTOS/CAPÍTULO 5/
  livro-aplic-lpa2v-cap06-ddf-redes-dados-python/app/parafuzzy/etapa4_parafuzzy.py`): com o pé em V/2 (desenho
  do capítulo 5 do livro), o quadrado central só ativaria combinações RC × RC, que a tabela de regras deixa sem
  estado, e o bloco ficaria sem saída;
- escala cíclica de saída ⊥ (−1), F (−1/2), ⊤ (0), t (+1/2), ⊥ (+1), passo 1/6; ⊥ entra na ponta do lado de D_c;
- defuzzificação COG com áreas (peso a(2 − a)), como no capítulo 5 do livro; forma com singletons disponível
  (difere no máximo 0,079 na malha);
- referência de comparação: um Para-Fuzzy com V_c = V_ct = 1/2 fixos (valor único Z_0) recebe a mesma anotação
  no estudo de caso, para separar o efeito da inferência fuzzy do efeito da adaptação dos valores de controle.
- A definir pelo autor: coautores e afiliações; a referência exata da Lógica Para-Fuzzy (adotou-se "Santos:
  Paralogike, 2009", a confirmar).

## Trabalhos de origem

- H. M. Côrtes, P. E. Santos, J. I. da Silva Filho. *Cubic Paraconsistent Analysers with Evidence Filter and Temporal Analysis*. **Expert Systems with Applications**, 230, 120536, 2023.
- H. M. Côrtes. *Cubo analisador paraconsistente com filtro de evidências e análise temporal*. Tese de doutorado, Centro Universitário FEI, 2023.
- J. I. da Silva Filho. *Lógica Para-Fuzzy: um método de aplicação da lógica paraconsistente e fuzzy em sistemas
  de controle híbridos*. Santos: Paralogike, 2009 (referência a confirmar).
- H. M. Côrtes, P. E. Santos, J. I. da Silva Filho. *Monitoring electrical systems data-network equipment by means
  of fuzzy and paraconsistent annotated logic*. **ESWA** 187, 115865, 2022 (aplicação do Para-Fuzzy).
- Formulação do Para-Fuzzy seguida: capítulo 5 do livro com o Prof. Paulo Santos
  (`~/OVERLEAF/04 - LIVRO COM PROF. PAULO SANTOS/Capítulo_5___Livro__Aplicações_de_LPA2v_org/chapters/chapter_5.tex`).

## Material reaproveitado (copiado do repositório `~/artigo-lpa2v-para-extrator-capet`)

- `codigo/cpaet.py`: implementação do CAPET (origem: biblioteca LPA2v em `~/MATLAB/103 - BIBLIOTECAS/01 - LPA2V/src/lpa2v/algorithms/cpaet.py`).
- `codigo/docx_unisanta.py` e `codigo/gera_modelo.py`: leiaute Word da revista (medido nos artigos do v. 15, n. 1, 2026; a revista não publica template).
- `manuscrito/modelo/Modelo_Unisanta_SAT.docx`: modelo em branco nesse leiaute.
- Regras conhecidas da revista: português ou inglês, título e resumo também em inglês, até 12 páginas, referências numeradas entre colchetes na ordem de citação, avaliação duplo-cega.

## Como refazer

Na raiz do repositório (Python 3, só a biblioteca padrão nos cálculos; as figuras usam `uv` com numpy, matplotlib e
pymupdf, e a Figura 1, em TikZ, precisa do xelatex; o PDF sai do Word no Windows, pelo WSL):

```
python3 codigo/varredura.py                      # resultados/varredura.json (Tabela 2, propriedades)
python3 codigo/estudo_caso.py                    # resultados/estudo_caso.json e serie.json (Tabelas 2 e 3, Figuras 3 e 4; Monte Carlo
                                                 #   de 500 execuções + sensibilidade em paralelo, ~15 s em 16 núcleos; `rapido` para testar)
python3 codigo/dados_intel.py                    # baixa o Intel Lab (34 MB, dados/brutos/, fora do git) e grava dados/intel_motes.csv
python3 codigo/caso_real.py                      # resultados/caso_real.json e serie_real.json (Tabela 4, Figura 5)
python3 codigo/rede_nos.py                      # rede de três motes -> resultados/rede_nos.json, serie_rede.json (E4)
uv run --no-project --with numpy --with matplotlib --with pymupdf python codigo/figuras.py   # [1 ... 8] (+ en); a fig2 (pertinências)
                                                 #   é gerada mas não entra mais no artigo; no texto, fig3→Figura 2, fig4→3, fig5→4, fig6→5
python3 codigo/gera_artigo.py                    # manuscrito/CAPet_ParaFuzzy_Unisanta.docx
python3 codigo/word_pdf.py manuscrito/CAPet_ParaFuzzy_Unisanta.docx
python3 codigo/gera_modelo.py                    # manuscrito/modelo/Modelo_Unisanta_SAT.docx
```

As figuras entram no .docx em SVG (texto convertido em caminhos) com o PNG de reserva: o Word 2016+ usa o SVG e o
exporta como vetor no PDF; só com PNG ele reamostrava as figuras a 200 dpi e o texto delas saía borrado.
Todo número do texto vem de `resultados/*.json`. Se o .docx for editado à mão, não rode `gera_artigo.py` por cima.
O logotipo da revista no cabeçalho só entra na cópia local (`referencias/origem/unisanta/`, fora do git).

## Estrutura

- `dados/intel_motes.csv`: medianas de 5 min dos motes 21–23 do Intel Lab (gerado por `codigo/dados_intel.py`; o
  bruto de 34 MB fica em `dados/brutos/`, fora do git).

```
codigo/        cpaet.py (CAPet, sem alteração), para_fuzzy.py (bloco Para-Fuzzy com V_c e V_ct ajustáveis),
               cpaet_pf.py (nó CAPet-PF); varredura.py e estudo_caso.py (resultados); figuras.py e
               fig1_capet_pf.tex; docx_unisanta.py (formato da revista); gera_artigo.py, gera_modelo.py e
               word_pdf.py (manuscrito e PDF)
manuscrito/    CAPet_ParaFuzzy_Unisanta.docx/.pdf, figuras/ (fig1 a fig5 em PNG, PDF e SVG) e modelo/
planos/        PLANO_Q1.md (diagnóstico, fases, checklist e plano de ação para o padrão Q1; fora do git)
manuscrito_q1/ versão estendida em inglês (LaTeX elsarticle): main.tex, numeros.tex (gerado), referencias.bib,
               relacionados/ (bibliografia dos trabalhos relacionados); compilar com `latexmk -pdf main.tex`
referencias/   origem/ guarda PDFs e o logotipo (fora do git)
resultados/    varredura.json, estudo_caso.json, serie.json
```

## Situação

- 22/12/2026: repositório criado a pedido do autor ("nova pasta no WSL para artigo para UNISANTA de CAPET Para-Fuzzy").
- 22/12/2026: primeira versão completa do manuscrito (9 páginas, 17 referências, 4 figuras, 4 tabelas).
- 22/12/2026: versão melhorada (10 páginas, 5 figuras; Figura 1 redesenhada: painel do CAPet em cima e as
  três etapas do Para-Fuzzy embaixo, com pictogramas das pertinências em duas alturas de corte, da tabela de regras
  e da escala de Z; o para-analisador original aparece em cinza, fora do nó, com a seta "substituído por").
  Figura 3 sem hachura (o Word desenha mal padrões vindos do SVG): a abstenção é um véu branco translúcido rotulado.
  Referências: 21 (eram 17). Métrica medida em 10 artigos da revista de 2024–2026: mediana 13,5 referências,
  artigos de pesquisa de 6 a 19, revisões 62 e 80; 20–22 é o alto da faixa para um artigo de pesquisa.
  Série do estudo de caso refeita em sete trechos: normal,
  subida, patamar a 90 °C, degrau a 96 °C (enche a memória, m_e_adj ≈ 0,7), desvio súbito de −6 °C no sensor B,
  desvio crescente e sensor morto. O desvio súbito mostra o para-analisador do CAPet trocando de estado 3 amostras
  após a falha, com a anotação parada, só pelo recuo de m_e_adj, enquanto Z se acomoda de forma contínua (Figura 5).
  Acrescentados: Z_0 do Para-Fuzzy fixo como referência (coincide com Z quando m_e_adj = 0,5; difere com a memória
  cheia: média 0,078 em 0,7 e 0,192 em 0,9 na malha), fração sem regra com o pé dos Q em V/2 (12,4/10,4/4,5 %),
  COG áreas × singletons, custo por anotação (≈0,5 µs CAPet, ≈5,9 µs CAPet-PF em Python puro). Pendências: coautores
  e afiliações, referência exata do Para-Fuzzy 2009, versão anônima para a avaliação duplo-cega.
- 22/12/2026: `planos/PLANO_Q1.md` escrito (diagnóstico e plano em fases para levar o trabalho a padrão Q1) e as cinco
  melhorias baratas da sua seção 4 aplicadas (12 páginas, no limite da revista; sem colunas vazias): (1) μ_ER
  reescalado, D_cr = 2μ_ER − 1, nas Figuras 4b e 5b e na Tabela 3, com parágrafo sobre o que Z acrescenta a ele
  (sentido da contradição e memória; a suavidade não é exclusiva de Z); (2) para-analisador com histerese de 3 e
  5 amostras como linha de base (suprime as trocas no patamar, mas só vê o desvio súbito em 68 % das execuções com
  k = 3, 2 amostras depois, e em nenhuma com k = 5); (3) Tabela 3 em Monte Carlo de 100 execuções da série
  (média ± dp); (4) Propriedades 2 e 3 com demonstração curta (a 3 agora exclui a origem, onde só RC × RC está
  ativo); (5) seção "Disponibilidade de código". `estudo_caso.py` leva ~1 min por causa do Monte Carlo.
- 22/12/2026: fases 1–3 do plano Q1 (versão de 12 páginas, 22 referências, 5 figuras, 4 tabelas; repositório privado
  github.com/hyghorcortes/artigo-lpa2v-capet-para-fuzzy). Teoria: lema de cobertura (pé dos Q em αV deixa sem regra a
  fração 2α²V_cV_ct do losango; só α = 0 a anula; medido × fórmula na malha) e constante de Lipschitz numérica de Z
  (5,0/7,7/12,5 para m = 0,5/0,7/0,9, junto ao centro). Experimentos: Monte Carlo de 500 execuções (multiprocessing),
  EWMA de D_cr como quarta linha de base, Tabela 3 de sensibilidade a n_a, s, ruído, α e T_alta (um por vez, 100
  execuções; s = 0,2 quase anula a adaptação; n_a = 5 torna o transitório invisível à histerese). Dados reais: motes
  21 e 22 do Intel Lab (18–25/03/2004, medianas de 5 min): operação normal sobre o limite F/QF (35 trocas em 2,3 dias),
  deriva real do mote 21 até a abstenção em 4 h (PA salta Q⊤→F→⊤, Z desliza −0,21→−0,12), saturação em 122 °C e falha
  dupla com falso acordo (caso para rede de nós). Para caber: Tabela 2 (pontos notáveis) e Figura 2 (pertinências)
  saíram; Resumo/Abstract encurtados; parágrafo redundante da Discussão removido. Os insumos dos equipamentos da
  cápsula Code Ocean do ESWA são sintéticos em espaço de grau; o único dado real ali é o log de ping do enlace satelital
  (16 h, 56 mil amostras), ainda não usado.
- 23/12/2026: Figura 2 (mapa de Z) refeita a pedido ("melhorar imagem"): campo de cor vetorial (contourf com 100
  níveis, bordas fechadas) em vez de pcolormesh rasterizado, que o Word reamostrava e borrava; linhas de nível de Z a
  meio caminho entre centros (os centros têm patamares exatos e dão curvas ruins); nomes dos oito estados não extremos
  no primeiro painel; barra de cor com os doze estados. SVG de 3,5 MB; docx 2,8 MB.
- 23/12/2026: Figura 2 refeita de novo, a pedido, no estilo do grupo ("as figuras com as bolinhas e números", como
  na dissertação e na Fig. 6 do ESWA 2023): grade 2×3 com cinco reticulados (m_e_adj = 0,5; 0,6; 0,7; 0,8; 0,9) e as
  doze regiões numeradas em círculos na ordem do ciclo (1 ⊥, 2 Q⊥→F, …, 12 Q⊥→t; = índice de CICLO + 1), sexto
  painel com a legenda número → estado → Z no centro; campo de cor de Z, linhas de nível e véu de abstenção
  mantidos; vértices t/F/⊤/⊥ fora do losango. Círculos sem alfa (com alfa o Word rasterizava cada um). Para seguir
  em 12 páginas sem vazios, os blocos de largura total mudaram de lugar: Figura 2 no fim da 4.1, Figura 3 e Tabela 2
  logo após a descrição da série, Figura 5 no fim da 4.3.
- 23/12/2026: Figura 2 revista por inteiro a pedido ("tirar esse monte de colorido", "está muito ruim"): agora é
  preto e branco no padrão do grupo (Fig. 8 do ESWA 2023, Fig. 14 da dissertação): seis reticulados (m_e_adj = 0,50
  a 0,90 em passos de 0,08), sem eixos numerados, com eixos D_c/D_ct em seta, letras t/F/⊤/⊥ nos vértices,
  fronteiras V_c e V_ct prolongadas em pontilhado com rótulo, abstenção em cinza, doze regiões em círculos
  numerados e faixa de legenda número → estado. O campo de cor de Z, as linhas de nível e a barra de cor saíram;
  o texto da 4.1 descreve Z sem apoio da figura. O arquivo continua `fig3_mapa_z.*` para não quebrar o fluxo.
- 23/12/2026: `planos/PLANO_Q1.md` ganhou a seção 6 (plano de ação): estratégia Unisanta agora + versão estendida em inglês
  para ESWA, tabela de revistas por faixa (Q1 a não indexadas), etapas E0–E8 com entregável e esforço (25–30 dias
  úteis) e tabela de acompanhamento.
- 24/12/2026: plano de ação, etapa E4 (rede de nós). `codigo/rede_nos.py` monta três nós de par (motes 21/22/23) e
  um nó-objetivo pelas regras de composição do ESWA 2023 (max/min dos mu_ER), com regra de diagnóstico por sensor;
  os três motes falham em cascata (A, C, B). A rede atribui a primeira falha em 2–3 h; com dois falhos iguais a
  regra culpa o são, e com três saturados há falso acordo total. Novos: `resultados/rede_nos.json`,
  `resultados/serie_rede.json`, Figura 8 (`fig8_rede`, pt e en), macros `\nRede*` em `numeros_tex.py`, subseção
  "Network of nodes" em `manuscrito_q1/main.tex` com topologia em TikZ (pacote `tikz` no preâmbulo).
- 23/12/2026: plano de ação, etapa E2 (saída bidimensional). Achado: a escala linear de Z tem uma costura no lado
  de ⊥ (Z(0, D_ct) = 0 por P2 + P3; 30–44 % da metade inferior deslocada em mais de meio estado); a saída
  (Z_c, Z_ct) é a média vetorial dos estados no círculo que passa por t, ⊤, F e ⊥, com R (acordo) e Z_circ.
  Novos: `codigo/saida_2d.py`, `resultados/saida_2d.json`, `serie_espelhada.json`, Figura 7, `manuscrito_q1/`
  (esqueleto elsarticle com a seção 4.4 escrita), `codigo/numeros_tex.py`. `para_fuzzy()` devolve também zc, zct,
  r e z_circ (as saídas antigas não mudam). Etapa E1: 30 referências novas com DOI (`manuscrito_q1/relacionados/`)
  e seção "Related work" com tabela comparativa em `main.tex` (14 páginas compiladas, 37 referências citadas).
