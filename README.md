# CAPet Para-Fuzzy (CAPet-PF): código e dados do artigo

Código e dados que reproduzem todos os números, tabelas e figuras do artigo

> Côrtes, H. M.; Da Silva Filho, J. I. **CAPet Para-Fuzzy: Saída Contínua e Sensível à Contradição para Sensores
> Redundantes.** Unisanta Science and Technology (submetido, 2026).

O CAPet-PF é o Cubo Analisador Paraconsistente com Filtro de Evidência e Análise Temporal (CAPet) com o seu
para-analisador substituído pelo bloco Para-Fuzzy, cujas funções de pertinência usam os valores de controle do cubo,
V_c = m_e_adj e V_ct = 1 − m_e_adj. O filtro de evidência, a abstenção e o grau de evidência resultante do CAPet não
se alteram. A saída do nó é o grau μ_ER com a abstenção (CAPet) e o valor único Z com as ativações dos doze estados
(Para-Fuzzy).

*English:* code and data of the paper "CPAet Para-Fuzzy: A Contradiction-Aware Continuous Readout for Redundant
Sensors". The scripts use only the Python standard library; the figures use numpy, matplotlib and PyMuPDF.

## Estrutura

```
codigo/
  modelo/         cpaet.py (nó CAPet), para_fuzzy.py (bloco Para-Fuzzy), cpaet_pf.py (nó CAPet-PF)
  experimentos/   varredura.py, estudo_caso.py, caso_real.py, caso_gas.py, rede_nos.py, saida_2d.py  -> resultados/<experimento>/
  dados/          dados_intel.py, dados_gas.py (download e extração)                                  -> dados/<conjunto>/
  figuras/        figuras.py (Figuras 2 a 7) e fig1_capet_pf.tex (Figura 1, TikZ)                      -> manuscrito/figuras/
  LEIAME.md       o que cada script faz e onde grava
dados/            intel_lab/ e gas_drift/: CSV derivado (no git) e brutos/ (download, fora do git); ver dados/LEIAME.md
resultados/       uma subpasta por experimento, com os JSON de números e de séries; ver resultados/LEIAME.md
```

## Como reproduzir

Na raiz do repositório, com Python 3 (só a biblioteca padrão). Os scripts são módulos do pacote `codigo` e rodam
com `python3 -m`:

```bash
python3 -m codigo.experimentos.varredura
python3 -m codigo.experimentos.estudo_caso                                  # ~1–2 min (multiprocessing); `rapido` para um teste curto
python3 -m codigo.dados.dados_intel && python3 -m codigo.experimentos.caso_real   # baixa 34 MB em dados/intel_lab/brutos/
python3 -m codigo.dados.dados_gas   && python3 -m codigo.experimentos.caso_gas    # baixa 10 MB em dados/gas_drift/brutos/
python3 -m codigo.experimentos.rede_nos
python3 -m codigo.experimentos.saida_2d                                     # ~1 min
```

Figuras (numpy, matplotlib e PyMuPDF; a Figura 1 precisa de xelatex), numeradas como no artigo:

```bash
uv run --no-project --with numpy --with matplotlib --with pymupdf python -m codigo.figuras.figuras        # todas
uv run --no-project --with numpy --with matplotlib --with pymupdf python -m codigo.figuras.figuras 3 4    # só as Figuras 3 e 4
```

Os arquivos de `resultados/` e `dados/` já estão no repositório: as figuras podem ser geradas sem rodar as
simulações. As sementes estão fixadas no código: série de referência com semente 7 e Monte Carlo com sementes 1000 a
1499 (`estudo_caso.py`); `saida_2d.py` usa 200 execuções com a mesma convenção.

## Dados externos

| Conjunto | Origem | Script | Arquivo derivado |
|---|---|---|---|
| Intel Lab Data (54 motes, 2004) | db.csail.mit.edu/labdata | `codigo/dados/dados_intel.py` | `dados/intel_lab/intel_motes.csv` (motes 21, 22 e 23, medianas de 5 min) |
| Gas Sensor Array Drift at Different Concentrations (UCI, id 270) | archive.ics.uci.edu | `codigo/dados/dados_gas.py` | `dados/gas_drift/gas_drift.csv` (13 910 exposições) |

## Versões usadas nos resultados

Levantadas em 24/12/2026 na máquina em que os arquivos de `resultados/` e as figuras foram gerados.

| Componente | Versão | Uso |
|---|---|---|
| Sistema | Linux 6.18 (WSL2), 16 núcleos | Monte Carlo com `multiprocessing.Pool` |
| Python (cálculos) | 3.14.4, só biblioteca padrão | modelo, experimentos e dados |
| Python (figuras, via `uv run --no-project`) | 3.12.15 | `codigo/figuras/figuras.py` |
| numpy | 2.5.5 | figuras |
| matplotlib | 3.11.2 | figuras |
| PyMuPDF (`pymupdf`) | 2.3 | conversão PDF → PNG das figuras |
| TeX Live 2026 (xelatex) | pdfTeX 1.40.29 | Figura 1 (TikZ) |

## Trabalhos de origem

- Côrtes, H. M.; Santos, P. E.; Da Silva Filho, J. I. Cubic paraconsistent analysers with evidence filter and temporal
  analysis. *Expert Systems with Applications*, v. 230, 120536, 2023. https://doi.org/10.1016/j.eswa.2023.120536
- Da Silva Filho, J. I. *Lógica Para-Fuzzy*: um método de aplicação da lógica paraconsistente e fuzzy em sistemas de
  controle híbridos. Santos: Paralogike, 2009.
- Côrtes, H. M.; Santos, P. E.; Da Silva Filho, J. I. Monitoring electrical systems data-network equipment by means
  of fuzzy and paraconsistent annotated logic. *Expert Systems with Applications*, v. 187, 115865, 2022.
  https://doi.org/10.1016/j.eswa.2021.115865

## Licença e citação

Código sob a licença MIT (ver `LICENSE`). Para citar, use `CITATION.cff` ou a referência do artigo acima.
