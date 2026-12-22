"""Converte um .docx em PDF com o Microsoft Word do Windows (WSL), para conferir a paginação.

Uso:  python3 codigo/word_pdf.py manuscrito/arquivo.docx   -> grava manuscrito/arquivo.pdf
Copia o .docx para a pasta temporária do Windows (o Word abre arquivos da rede do WSL em modo protegido),
exporta pelo COM do Word e traz o PDF de volta. Só a biblioteca padrão.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

PS = "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"


def converte(docx):
    docx = Path(docx).resolve()
    tmp_win = subprocess.run([PS, "-NoProfile", "-Command", "[System.IO.Path]::GetTempPath()"],
                             capture_output=True, text=True, check=True).stdout.strip()
    tmp = Path(subprocess.run(["wslpath", "-u", tmp_win], capture_output=True, text=True, check=True).stdout.strip())
    # nome único por execução: duas conversões ao mesmo tempo não apagam o arquivo uma da outra
    base = f"{docx.stem}_{os.getpid()}_{int(time.time() * 1000)}"
    origem, saida = tmp / (base + ".docx"), tmp / (base + ".pdf")
    shutil.copy(docx, origem)
    w_in = tmp_win.rstrip("\\") + "\\" + base + ".docx"
    w_out = tmp_win.rstrip("\\") + "\\" + base + ".pdf"
    script = (f"$w = New-Object -ComObject Word.Application; $w.Visible = $false; $w.DisplayAlerts = 0; "
              f"try {{ $d = $w.Documents.Open('{w_in}', $false, $true); "
              f"$d.ExportAsFixedFormat('{w_out}', 17); $n = $d.ComputeStatistics(2); $d.Close(0); "
              f"Write-Output \"paginas=$n\" }} finally {{ $w.Quit() }}")
    r = subprocess.run([PS, "-NoProfile", "-Command", script], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()[:2000])
    destino = docx.with_suffix(".pdf")
    if not saida.exists():
        origem.unlink(missing_ok=True)
        sys.exit("o Word não gerou o PDF; veja a mensagem acima")
    shutil.copy(saida, destino)
    origem.unlink(missing_ok=True)
    saida.unlink(missing_ok=True)
    print("gravado", destino)


if __name__ == "__main__":
    converte(sys.argv[1])
