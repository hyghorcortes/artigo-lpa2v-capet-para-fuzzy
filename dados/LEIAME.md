# Dados

Cada subpasta corresponde a um conjunto de dados externo. O arquivo CSV derivado, usado pelos scripts do artigo, fica
versionado no git; a subpasta `brutos/` recebe o download original e fica fora do git (o script baixa de novo).

## intel_lab/

Intel Berkeley Research Lab Data (Madden, 2004), 54 motes Mica2Dot com leituras a cada 31 s, de 28/02 a 05/04/2004.
Origem: http://db.csail.mit.edu/labdata/labdata.html. Gerado por `codigo/dados/dados_intel.py`.

- `intel_motes.csv`: medianas de 5 min dos motes 20 a 23, de 18/03 a 25/03/2004 (o artigo usa 21, 22 e 23).

| Coluna | Conteúdo |
|---|---|
| `bin` | índice do intervalo de 5 min a partir de 18/03 00:00 |
| `instante` | início do intervalo (AAAA-MM-DD HH:MM) |
| `t20` … `t23` | mediana da temperatura (°C) de cada mote no intervalo; vazio quando o mote não reportou |
| `v20` … `v23` | mediana da tensão da bateria (V) de cada mote |

- `brutos/intel_lab_data.txt.gz` (34 MB) e `brutos/mote_locs.txt`: arquivos originais, fora do git.

## gas_drift/

Gas Sensor Array Drift Dataset at Different Concentrations (Vergara et al., 2012; Rodriguez-Lujan et al., 2014),
UCI Machine Learning Repository, id 270: 13 910 exposições de 16 sensores de óxido metálico a seis gases, em dez lotes
ao longo de 36 meses. Origem: https://archive.ics.uci.edu/dataset/270. Gerado por `codigo/dados/dados_gas.py`.

- `gas_drift.csv`: uma linha por exposição.

| Coluna | Conteúdo |
|---|---|
| `lote` | lote de 1 a 10 |
| `ordem` | ordem da exposição dentro do arquivo do lote |
| `mes_ini`, `mes_fim` | meses cobertos pelo lote, contados do início do experimento |
| `gas` | gás: 1 etanol, 2 etileno, 3 amônia, 4 acetaldeído, 5 acetona, 6 tolueno |
| `ppm` | concentração (ppm) |
| `s1` … `s16` | resposta em regime permanente (ΔR) de cada sensor; o artigo usa as exposições a etanol |

- `brutos/gas_sensor_array_drift_conc.zip` (10 MB): arquivo original, fora do git.
