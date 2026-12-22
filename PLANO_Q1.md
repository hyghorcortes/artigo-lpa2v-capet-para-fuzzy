# Plano para levar o artigo CAPet Para-Fuzzy ao padrão Q1

Estado em 22/12/2026: manuscrito de 10 páginas no formato da Unisanta, 21 referências, 5 figuras, 4 tabelas,
código reprodutível em `codigo/`. O plano abaixo lista o que um revisor de periódico Q1 (ESWA, EAAI, Applied Soft
Computing, Information Sciences, IEEE TFS) cobraria, em ordem de gravidade, e as fases para atender.

## 1. Diagnóstico: o que falta para Q1

### Graves (um revisor rejeita por qualquer um destes)

1. **Motivação incompleta: o CAPet já tem uma saída contínua, μ_ER.** O artigo compara Z só com o estado discreto do
   para-analisador e com o Para-Fuzzy fixo. A pergunta óbvia "por que não usar μ_ER, que já é contínuo?" não é
   respondida. É preciso mostrar, nos mesmos trechos (patamar, súbito, deriva), o que Z carrega e μ_ER não: a direção
   e o tamanho da contradição (tendência a ⊤), que μ_ER = (D_cr + 1)/2 descarta. Sem isso a contribuição parece
   redundante.
2. **Baselines fracos.** Falta o baseline mais barato e mais provável de um revisor: histerese ou "debounce" no
   para-analisador (só troca de estado após k amostras do novo estado), que também elimina as 56 trocas do patamar.
   Também faltam EWMA/média móvel sobre μ_ER ou sobre o estado, e a comparação com o Para-Fuzzy fixo já feita deve
   entrar em todas as tabelas. Z precisa vencer ou empatar com esses baselines em métricas padronizadas, ou o texto
   precisa dizer com clareza em quê ele é diferente (informação de contradição, sem atraso).
3. **Validação só simulada, uma falha por vez, uma execução.** Q1 exige: (a) Monte Carlo com centenas de execuções
   da série inteira e intervalos de confiança em todas as tabelas; (b) pelo menos um conjunto de dados real; (c)
   métricas padronizadas de detecção de falha (atraso de detecção, taxa de falsos alarmes, variação total do sinal,
   ROC/AUC quando se usa um limiar), em vez de só "trocas" e "passo médio".
4. **Propriedades "conferidas numericamente".** As Propriedades 1 a 3 (redução, antissimetria, continuidade) são
   demonstráveis em meia página. Q1 pede a prova; a conferência numérica fica como confirmação. A Propriedade 4 é
   empírica e deve ser apresentada como tal, com a explicação geométrica já existente.
5. **Decisão de projeto alterando o método original.** O pé dos termos Q na origem muda o Para-Fuzzy do livro. É
   preciso: um lema de cobertura (toda anotação do losango dispara ao menos uma regra se e só se o pé interno dos
   Q está em α·V com α ≤ α*), a análise do que acontece com α ∈ [0, 0,5] e a justificativa de α = 0.

### Importantes (pedem revisão maior)

6. **Ambiguidade da escala cíclica.** Z = 0,5 pode ser t puro ou mistura de Qt→⊤ e Qt→⊥. O artigo reconhece, mas
   Q1 quer solução: propor e avaliar a saída bidimensional (Z_c no eixo da certeza, Z_ct no da contradição) ou o par
   (Z, a_max), e mostrar que desambigua nos casos do estudo de caso.
7. **Posicionamento na literatura.** Faltam as hibridações vizinhas que tratam evidência favorável e desfavorável
   independentes: conjuntos fuzzy intuicionistas (Atanassov, 1986), conjuntos neutrosóficos (Smarandache), fuzzy
   tipo-2 (Mendel), teoria da evidência (Dempster–Shafer) e fusão de sensores redundantes (votação, resíduos,
   Isermann). Uma seção de trabalhos relacionados de uma página, com tabela comparativa, e 30 a 45 referências.
8. **Parâmetros herdados sem justificativa.** n_a = 10 e s = 0,1 vêm do código do CAPet. Falta sensibilidade do
   resultado principal a n_a, s, nível de ruído e taxa de deriva, e à geometria das funções (α do pé, COG × singletons
   já feito).
9. **Escala.** O CAPet foi proposto para redes de nós (ESWA 2023). Mostrar o CAPet-PF em uma rede, com os dados dos
   equipamentos de rede, é o que separa "um bloco trocado" de "um método aplicável".
10. **Reprodutibilidade formal.** Código público com DOI (GitHub + Zenodo), seeds fixas, versões das bibliotecas,
    dados reais disponibilizados ou referenciados, declaração de disponibilidade.
11. **Escrita.** Para Q1, inglês; resumo quantitativo; seção de limitações e ameaças à validade; contribuições
    numeradas e verificáveis; cada figura com uma afirmação clara.

### O que já está no nível

Definição precisa do nó, pseudocódigo, propriedades enunciadas, comparação com Para-Fuzzy fixo (separa inferência
fuzzy de adaptação), estudo de caso com o efeito "troca de estado com anotação parada" (resultado original e bom),
figuras vetoriais, custo computacional, referências verificadas.

## 2. Dados reais disponíveis

- `~/MATLAB/07 - APLICAÇÃO DE RCAPS/01 - REDES DOS EQUIPAMENTOS/`: registros de ping, memória, processamento e
  acesso de equipamentos de rede de sistemas elétricos (ESWA 2022 e 2023). Já têm evidências μ e λ geradas por
  blocos fuzzy; servem diretamente ao CAPet-PF e à rede de nós.
- Públicos, para o cenário de sensores redundantes com deriva: UCI "Gas Sensor Array Drift" (Vergara et al., 2012;
  16 sensores, 36 meses, deriva real), Intel Berkeley Research Lab (54 motes de temperatura vizinhos, falhas reais
  de sensor), NASA C-MAPSS (sensores redundantes de turbina).

## 3. Fases

| Fase | Conteúdo | Entregável | Esforço |
|---|---|---|---|
| 0. Decisão | Um artigo só (Q1) ou Unisanta curto agora + versão estendida Q1 depois. Se os dois, a versão Q1 precisa de contribuição nova substancial (dados reais, rede, provas, saída 2D) para não ser autoplágio; a Unisanta vira "nota preliminar" citada. | Decisão registrada no README | 0,5 dia |
| 1. Rigor teórico | Provas das Propriedades 1–3; lema de cobertura e papel de α; análise da ambiguidade e proposta (Z_c, Z_ct); formalizar Z como função Lipschitz fora da abstenção (constante dependente de m_e_adj). | Seção 3 reescrita + apêndice | 3–5 dias |
| 2. Experimentos sintéticos fortes | Monte Carlo (≥ 500 execuções da série inteira); métricas: atraso de detecção, falsos alarmes, variação total, AUC; baselines: estado PA, PA com histerese k = 2, 3, 5, μ_ER, EWMA(μ_ER), Para-Fuzzy fixo; sensibilidade a n_a, s, ruído, deriva, α; tabelas com IC 95 %. | Seção 4.1–4.3 novas, 3 figuras | 3–5 dias |
| 3. Dados reais | Equipamentos de rede (dados próprios) + um conjunto público com deriva real; mesmas métricas e baselines; rótulos de falha conhecidos. | Seção 4.4, 2 figuras, tabela | 5–10 dias |
| 4. Rede de nós | CAPet-PF na arquitetura de rede do ESWA 2023 com os dados de rede; comparar saída agregada com CAPet. | Seção 4.5, 1 figura | 3–5 dias |
| 5. Escrita Q1 | Inglês; trabalhos relacionados com tabela; limitações; disponibilidade de código e dados (Zenodo DOI); 35–45 referências; revisão de inglês. | Manuscrito completo | 5 dias |

Total: 4 a 6 semanas de trabalho efetivo.

## 4. Melhorias baratas que já cabem na versão Unisanta (1 dia)

1. Acrescentar μ_ER à Figura 4b e às Tabelas 3 e 4, com um parágrafo dizendo o que Z mostra e μ_ER não (a direção
   da contradição nos trechos súbito e deriva).
2. Baseline de histerese (k = 3) no para-analisador nas Tabelas 3 e 4: mostra que a histerese elimina as trocas do
   patamar mas atrasa a resposta no súbito e não dá informação de tendência.
3. Monte Carlo da série inteira (100 execuções) para a Tabela 3, com desvio-padrão.
4. Prova curta das Propriedades 2 e 3 em texto (três frases cada), mantendo a conferência numérica.
5. Declaração de disponibilidade de código (repositório GitHub público após o aceite).

## 5. Critérios de pronto (checklist Q1) — estado em 22/12/2026 (noite)

- [x] Toda afirmação de propriedade tem prova ou é rotulada como empírica (P1 por construção, P2 e P3 demonstradas,
      P4 medida; lema de cobertura para α; Lipschitz numérico).
- [x] Toda tabela de resultados tem n de execuções e desvio-padrão (Tabela 2: 500 execuções; Tabela 3: 100 por
      configuração). IC 95 % ainda não impresso (dp está no JSON).
- [x] Um conjunto de dados real (Intel Lab, motes 21/22): a falha é conhecida (bateria), mas o instante de início é
      definido por regra (|ΔT| > 2 °C por 1 h), não por rótulo externo.
- [x] Z comparado com μ_ER (D_cr), PA com histerese k = 3 e 5, EWMA(D_cr) e Para-Fuzzy fixo nas mesmas métricas.
- [~] Métricas: atraso de detecção e fração de resposta no súbito, trocas como falsos alarmes; AUC não cabe porque Z
      não é detector de falha (a abstenção é, e é comum aos dois nós) — justificado no texto, não medido.
- [x] Sensibilidade a n_a, s, ruído, α e T_alta (Tabela 3) e à rampa do caso real.
- [ ] Trabalhos relacionados com tabela comparativa (IFS, neutrosófico, tipo-2, D–S, fusão de sensores): não cabe nas
      12 páginas da Unisanta; fica para a versão estendida.
- [~] Ambiguidade da escala cíclica: reconhecida e contornada pelas ativações; saída 2D fica como trabalho futuro.
- [~] Código público após o aceite (repositório privado já existe); seeds declaradas; DOI (Zenodo) pendente.
- [~] Limitações no último parágrafo da Discussão; seção própria não cabe.

Pendências de autor: coautores/afiliações, referência exata do Para-Fuzzy 2009, versão anônima. Próximas fases, se o
artigo for para a versão estendida: rede de nós com os motes 21/22/23 (falha dupla), log de ping satelital como
segundo caso real, trabalhos relacionados, inglês.
