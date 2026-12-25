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
codigo/        scripts, agrupados em modelo, experimentos, dados e figuras (ver codigo/LEIAME.md)
  cpaet.py  para_fuzzy.py  cpaet_pf.py                 nó CAPet, bloco Para-Fuzzy e nó CAPet-PF
  varredura.py  estudo_caso.py  caso_real.py
  caso_gas.py  rede_nos.py  saida_2d.py                experimentos  -> resultados/<experimento>/
  dados_intel.py  dados_gas.py                         download dos dados  -> dados/<conjunto>/
  figuras.py  fig1_capet_pf.tex                        Figuras 1 a 7, numeradas como no artigo
dados/         intel_lab/ e gas_drift/, cada um com o CSV derivado (no git) e brutos/ (download, fora do git); ver dados/LEIAME.md
resultados/    uma subpasta por experimento, com os JSON de números e de séries; ver resultados/LEIAME.md
```

## Como reproduzir

Na raiz do repositório, com Python 3 (só a biblioteca padrão):

```bash
python3 codigo/varredura.py
python3 codigo/estudo_caso.py                                 # ~1–2 min (multiprocessing); `rapido` para um teste curto
python3 codigo/dados_intel.py && python3 codigo/caso_real.py  # baixa 34 MB em dados/intel_lab/brutos/
python3 codigo/dados_gas.py   && python3 codigo/caso_gas.py   # baixa 10 MB em dados/gas_drift/brutos/
python3 codigo/rede_nos.py
python3 codigo/saida_2d.py                                    # ~1 min
```

Figuras (numpy, matplotlib e PyMuPDF; a Figura 1 precisa de xelatex):

```bash
uv run --no-project --with numpy --with matplotlib --with pymupdf python codigo/figuras.py        # todas
uv run --no-project --with numpy --with matplotlib --with pymupdf python codigo/figuras.py 3 4    # só as Figuras 3 e 4
```

Os arquivos de `resultados/` e `dados/` já estão no repositório: as figuras podem ser geradas sem rodar as
simulações. Cada script grava na sua subpasta de `resultados/` e cada figura sai com o número que tem no artigo. As sementes estão fixadas no código: série de referência com semente 7 e Monte Carlo com sementes 1000 a
1499 (`estudo_caso.py`); `saida_2d.py` usa 200 execuções com a mesma convenção.

## Dados externos

| Conjunto | Origem | Script | Arquivo derivado |
|---|---|---|---|
| Intel Lab Data (54 motes, 2004) | db.csail.mit.edu/labdata | `codigo/dados_intel.py` | `dados/intel_lab/intel_motes.csv` (motes 21, 22 e 23, medianas de 5 min) |
| Gas Sensor Array Drift at Different Concentrations (UCI, id 270) | archive.ics.uci.edu | `codigo/dados_gas.py` | `dados/gas_drift/gas_drift.csv` (13 910 exposições) |

## Versões usadas nos resultados

Levantadas em 24/12/2026 na máquina em que os arquivos de `resultados/` e as figuras foram gerados.

| Componente | Versão | Uso |
|---|---|---|
| Sistema | Linux 6.18 (WSL2), 16 núcleos | Monte Carlo com `multiprocessing.Pool` |
| Python (cálculos) | 3.14.4, só biblioteca padrão | `codigo/*.py`, exceto `figuras.py` |
| Python (figuras, via `uv run --no-project`) | 3.12.15 | `codigo/figuras.py` |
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
