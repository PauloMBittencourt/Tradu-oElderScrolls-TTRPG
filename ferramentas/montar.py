"""Junta livro/NN-*.md em dist/livro.txt (aba Brew) e copia livro/estilo.css (aba Style).

Uso: python ferramentas/montar.py
"""
import pathlib, shutil

raiz = pathlib.Path(__file__).resolve().parent.parent
partes = sorted((raiz / "livro").glob("[0-9][0-9]-*.md"))
(raiz / "dist").mkdir(exist_ok=True)
(raiz / "dist/livro.txt").write_bytes(b"".join(p.read_bytes() for p in partes))
shutil.copyfile(raiz / "livro/estilo.css", raiz / "dist/estilo.css")
print(f"dist/livro.txt: {len(partes)} arquivos")
