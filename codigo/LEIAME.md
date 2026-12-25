# Código

Scripts em Python 3, só com a biblioteca padrão (exceto `figuras.py`). Rodam a partir da raiz do repositório e
gravam em `resultados/<experimento>/`. Ordem e tempos no README da raiz.

| Grupo | Arquivo | O que faz | Saída |
|---|---|---|---|
| Modelo | `cpaet.py` | nó CAPet (Côrtes, Santos e Da Silva Filho, 2023): filtro de evidência, abstenção, μ_ER e para-analisador | — |
| Modelo | `para_fuzzy.py` | bloco Para-Fuzzy com valores de controle ajustáveis: pertinências, base de regras, COG, saída 2D | — |
| Modelo | `cpaet_pf.py` | nó CAPet-PF: CAPet com o bloco Para-Fuzzy no lugar do para-analisador | — |
| Experimento | `varredura.py` | varredura do reticulado: Propriedades 1 a 4, lema de cobertura, pontos notáveis (Seções 3.4 e 4.1) | `resultados/varredura/` |
| Experimento | `estudo_caso.py` | série sintética de dois sensores, Monte Carlo de 500 execuções, histerese, EWMA, CUSUM, sensibilidade (Seção 4.2, A.1, A.2) | `resultados/estudo_caso/` |
| Experimento | `caso_real.py` | motes 21 e 22 do Intel Lab (Seção 4.3) | `resultados/caso_real/` |
| Experimento | `caso_gas.py` | sensores de gás réplica da UCI, 36 meses, ROC/AUC (Apêndice A.3) | `resultados/caso_gas/` |
| Experimento | `rede_nos.py` | rede de três nós CAPet-PF com os motes 21, 22 e 23 (Apêndice A.4) | `resultados/rede_nos/` |
| Experimento | `saida_2d.py` | saída bidimensional (Z_c, Z_ct), costura da escala cíclica, série espelhada (usada em A.3) | `resultados/saida_2d/` |
| Dados | `dados_intel.py` | baixa o Intel Lab Data e grava as medianas de 5 min | `dados/intel_lab/` |
| Dados | `dados_gas.py` | baixa o Gas Sensor Array Drift (UCI) e extrai as exposições | `dados/gas_drift/` |
| Figuras | `figuras.py` | Figuras 2 a 7 a partir de `resultados/`; compila a Figura 1 | `manuscrito/figuras/` |
| Figuras | `fig1_capet_pf.tex` | Figura 1 (cadeia do nó) em TikZ, compilada por `figuras.py` com xelatex | — |

A subpasta `manuscrito/` (fora do repositório público) guarda os scripts que montam o docx e o PDF do artigo.
