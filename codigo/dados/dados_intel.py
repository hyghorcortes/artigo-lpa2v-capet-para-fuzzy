"""Dados reais: temperatura de motes vizinhos do Intel Berkeley Research Lab (Madden, 2004).

Fonte pública: http://db.csail.mit.edu/labdata/labdata.html (data.txt.gz, 2,3 milhões de leituras de 54 motes,
28/02 a 05/04/2004; colunas: data, hora, época, mote, temperatura °C, umidade, luz, tensão da bateria V).
Os motes morrem por esgotamento da bateria e, antes de calar, a leitura de temperatura deriva para cima até
saturar em 122,15 °C: uma deriva real de sensor seguida de falha total. Este script baixa o arquivo (se não
estiver em dados/intel_lab/brutos/), seleciona os motes de interesse em uma janela e grava medianas de 5 minutos em
dados/intel_lab/intel_motes.csv (bin, instante, temperatura e tensão por mote; vazio quando o mote não reportou no bin).
Uso (na raiz): python3 -m codigo.dados.dados_intel
"""
import csv
import datetime as dt
import gzip
import statistics
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
BRUTO = RAIZ / "dados" / "intel_lab" / "brutos" / "intel_lab_data.txt.gz"
URL = "http://db.csail.mit.edu/labdata/data.txt.gz"
SAIDA = RAIZ / "dados" / "intel_lab" / "intel_motes.csv"
MOTES = (20, 21, 22, 23)
INICIO, FIM = dt.datetime(2004, 3, 18), dt.datetime(2004, 3, 25)
PASSO_MIN = 5


def baixa():
    if not BRUTO.exists():
        BRUTO.parent.mkdir(parents=True, exist_ok=True)
        print("baixando", URL)
        urllib.request.urlretrieve(URL, BRUTO)


def main():
    baixa()
    bins = {}
    with gzip.open(BRUTO, "rt") as f:
        for linha in f:
            c = linha.split()
            if len(c) < 8:
                continue
            try:
                mote = int(c[3])
                if mote not in MOTES:
                    continue
                t = dt.datetime.fromisoformat(c[0] + " " + c[1][:15])
                temp, volt = float(c[4]), float(c[7])
            except ValueError:
                continue
            if not (INICIO <= t < FIM):
                continue
            k = int((t - INICIO).total_seconds() // (60 * PASSO_MIN))
            bins.setdefault(k, {}).setdefault(mote, []).append((temp, volt))
    n = int((FIM - INICIO).total_seconds() // (60 * PASSO_MIN))
    with SAIDA.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["bin", "instante"] + [f"t{m}" for m in MOTES] + [f"v{m}" for m in MOTES])
        for k in range(n):
            inst = (INICIO + dt.timedelta(minutes=k * PASSO_MIN)).strftime("%Y-%m-%d %H:%M")
            temps = [f"{statistics.median(x[0] for x in bins[k][m]):.3f}" if m in bins.get(k, {}) else "" for m in MOTES]
            volts = [f"{statistics.median(x[1] for x in bins[k][m]):.3f}" if m in bins.get(k, {}) else "" for m in MOTES]
            w.writerow([k, inst] + temps + volts)
    print("gravado", SAIDA, n, "bins de", PASSO_MIN, "min;", "cobertura:",
          {m: sum(1 for k in range(n) if m in bins.get(k, {})) for m in MOTES})


if __name__ == "__main__":
    main()
