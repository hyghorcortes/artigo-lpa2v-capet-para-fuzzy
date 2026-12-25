"""Baixa o UCI Gas Sensor Array Drift Dataset at Different Concentrations (Vergara et al., 2012; Rodriguez-Lujan
et al., 2014; UCI id 270) e grava dados/gas_drift/gas_drift.csv com, por medição: lote (1 a 10), ordem no arquivo, gás
(1 etanol, 2 etileno, 3 amônia, 4 acetaldeído, 5 acetona, 6 tolueno), concentração (ppm) e a resposta em regime
permanente ΔR (primeira das oito características) dos 16 sensores, s1 a s16.

Os 16 sensores são quatro unidades de cada um de quatro modelos (TGS2600, TGS2602, TGS2610, TGS2620). O
agrupamento por réplica foi conferido pela correlação de log|ΔR| no lote 1: {s1, s2, s9, s10}, {s3, s4, s11, s12},
{s5, s6, s13, s14} e {s7, s8, s15, s16}. Lotes e meses (Vergara et al., 2012): 1: 1–2; 2: 3–10; 3: 11–13; 4: 14–15;
5: 16; 6: 17–20; 7: 21; 8: 22–23; 9: 24–30; 10: 36.
Uso (na raiz): python3 -m codigo.dados.dados_gas   (o zip de 10 MB fica em dados/gas_drift/brutos/, fora do git)
"""
import csv
import io
import urllib.request
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
URL = "https://archive.ics.uci.edu/static/public/270/gas+sensor+array+drift+dataset+at+different+concentrations.zip"
ZIP = RAIZ / "dados" / "gas_drift" / "brutos" / "gas_sensor_array_drift_conc.zip"
CSV = RAIZ / "dados" / "gas_drift" / "gas_drift.csv"
MESES = {1: (1, 2), 2: (3, 10), 3: (11, 13), 4: (14, 15), 5: (16, 16), 6: (17, 20), 7: (21, 21), 8: (22, 23), 9: (24, 30), 10: (36, 36)}


def main():
    if not ZIP.exists():
        ZIP.parent.mkdir(parents=True, exist_ok=True)
        print("baixando", URL)
        urllib.request.urlretrieve(URL, ZIP)
    z = zipfile.ZipFile(ZIP)
    nomes = sorted([n for n in z.namelist() if n.endswith(".dat")], key=lambda s: int(s.split("batch")[1].split(".")[0]))
    n_lin = 0
    with CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["lote", "ordem", "mes_ini", "mes_fim", "gas", "ppm"] + [f"s{k}" for k in range(1, 17)])
        for n in nomes:
            lote = int(n.split("batch")[1].split(".")[0])
            for k, l in enumerate(x for x in z.read(n).decode("utf-8", "replace").splitlines() if x.strip()):
                toks = l.split()
                gas, ppm = toks[0].split(";")
                feats = {int(t.split(":")[0]): float(t.split(":")[1]) for t in toks[1:]}
                w.writerow([lote, k, *MESES[lote], int(gas), float(ppm)] + [f"{feats[1 + 8 * s]:.3f}" for s in range(16)])
                n_lin += 1
    print(n_lin, "medições em", CSV)


if __name__ == "__main__":
    main()
