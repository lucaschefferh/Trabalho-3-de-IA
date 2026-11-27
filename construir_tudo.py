"""Regenera tudo: especificações em texto, os dois .bcm e a pasta entrega/.
Uso: python3 construir_tudo.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ENTREGA = RAIZ / "entrega"

SISTEMAS = [
    ("base_intelectuais", "intelectuais.bcm", "base_intelectuais.txt"),
    ("base_filmes", "filmes.bcm", "base_filmes.txt"),
]


def rodar(pasta, script):
    r = subprocess.run([sys.executable, script], cwd=RAIZ / pasta, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{pasta}/{script} falhou:\n{r.stderr}")
    print(r.stdout.strip())


ENTREGA.mkdir(exist_ok=True)
for pasta, bcm, txt in SISTEMAS:
    rodar(pasta, "gerar.py")
    rodar(pasta, "construir.py")
    shutil.copy(RAIZ / pasta / bcm, ENTREGA / bcm)
    shutil.copy(RAIZ / pasta / txt, ENTREGA / txt)
print(f"\nArquivos em {ENTREGA}:")
for f in sorted(ENTREGA.iterdir()):
    print(f"  {f.name}  ({f.stat().st_size // 1024} KB)")
