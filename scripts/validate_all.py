import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_DIR = ROOT / "analises"
SCRIPTS = sorted(
    script for script in ANALYSIS_DIR.glob("*.py")
    if script.name != "analise_utils.py"
)
SOURCE_FILES = sorted(ANALYSIS_DIR.glob("*.py"))
DATA_FILE = ROOT / "dados" / "data.csv"


def preparar_copia(destino):
    (destino / "dados").mkdir(parents=True)
    (destino / "resultados").mkdir()
    (destino / "analises").mkdir()

    for source in SOURCE_FILES:
        shutil.copy2(source, destino / "analises" / source.name)

    shutil.copy2(DATA_FILE, destino / "dados" / DATA_FILE.name)


def obter_erro(saida):
    for linha in reversed(saida.splitlines()):
        match = re.match(
            r"([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception))(?::|$)",
            linha.strip(),
        )
        if match:
            return linha.strip()[:200]
    return "erro sem exceção Python"


def main():
    if not DATA_FILE.is_file():
        raise FileNotFoundError(f"Base de dados não encontrada: {DATA_FILE}")
    if not SCRIPTS:
        raise RuntimeError("Nenhum script Python para validar foi encontrado.")

    falhas = []
    with tempfile.TemporaryDirectory(prefix="tcc-analysis-check-") as temporario:
        raiz_temporaria = Path(temporario)

        for script in SCRIPTS:
            copia = raiz_temporaria / script.stem
            preparar_copia(copia)

            try:
                resultado = subprocess.run(
                    [sys.executable, str(copia / "analises" / script.name)],
                    cwd=copia,
                    env={**os.environ, "MPLBACKEND": "Agg"},
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    timeout=180,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                print(f"FALHOU {script.name}: excedeu 180 segundos")
                falhas.append(script.name)
                continue

            arquivos_gerados = sum(
                caminho.is_file()
                for caminho in (copia / "resultados").rglob("*")
            )
            if resultado.returncode:
                print(f"FALHOU {script.name}: {obter_erro(resultado.stdout)}")
                falhas.append(script.name)
            else:
                print(f"OK {script.name}: {arquivos_gerados} arquivos gerados")

    total = len(SCRIPTS)
    aprovados = total - len(falhas)
    print(f"\nResultado: {aprovados}/{total} scripts aprovados")
    if falhas:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
