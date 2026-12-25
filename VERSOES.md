# Versões usadas nos resultados (registro de reprodutibilidade)

Levantadas em 24/12/2026 na máquina em que os resultados dos `resultados/*.json` e as figuras foram gerados.

| Componente | Versão | Uso |
|---|---|---|
| Sistema | Linux 6.18 (WSL2), 16 núcleos | Monte Carlo com `multiprocessing.Pool` |
| Python (cálculos) | 3.14.4, só biblioteca padrão | `codigo/*.py` exceto figuras |
| Python (figuras, via `uv run --no-project`) | 3.12.15 | `codigo/figuras.py` |
| numpy | 2.5.5 | figuras |
| matplotlib | 3.11.2 | figuras |
| PyMuPDF (`pymupdf`) | 2.3 | conversão PDF → PNG das figuras |
| TeX Live (TinyTeX) | 2026, pdfTeX 1.40.29, tlmgr r80687 | `manuscrito_q1/main.tex` (elsarticle) |
| Word → PDF | LibreOffice (ver `codigo/word_pdf.py`) | manuscrito Unisanta |

## Dados externos

| Conjunto | Origem | Baixado por | Arquivo derivado (no git) |
|---|---|---|---|
| Intel Lab Data (motes 21/22/23, 2004) | db.csail.mit.edu/labdata (34 MB) | `codigo/dados_intel.py` | `dados/intel_motes.csv` |
| Gas Sensor Array Drift at Different Concentrations (UCI id 270) | archive.ics.uci.edu | `codigo/dados_gas.py` | `dados/gas_drift.csv` (13 910 linhas) |

Os brutos ficam em `dados/brutos/` (fora do git) e são baixados de novo pelos scripts.

## Sementes

- `codigo/estudo_caso.py`: `random.Random(semente)`; série de referência com semente 7; Monte Carlo com sementes 1000 a 1499 (500 execuções).
- `codigo/saida_2d.py`: 200 execuções, mesma convenção; série espelhada usa a mesma semente da série direta.

## Ordem de regeneração completa

```bash
python3 codigo/varredura.py
python3 codigo/estudo_caso.py          # ~1–2 min
python3 codigo/dados_intel.py && python3 codigo/caso_real.py
python3 codigo/dados_gas.py   && python3 codigo/caso_gas.py
python3 codigo/rede_nos.py
python3 codigo/saida_2d.py             # ~1 min
python3 codigo/numeros_tex.py          # manuscrito_q1/numeros.tex
uv run --no-project --with numpy --with matplotlib --with pymupdf python codigo/figuras.py      # pt
uv run --no-project --with numpy --with matplotlib --with pymupdf python codigo/figuras.py en   # manuscrito_q1/figuras/
cd manuscrito_q1 && latexmk -pdf main.tex
```
