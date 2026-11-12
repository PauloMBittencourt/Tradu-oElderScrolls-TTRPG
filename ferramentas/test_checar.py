"""Teste do checar.py: python ferramentas/test_checar.py (sem saída = tudo certo)."""
from checar import checar

OK = """{{note,wide
Texto com *Orlacéu^T^(Skyrim)* e quebra intencional\\
na linha seguinte.
}}

![arte](https://i.imgur.com/x.png) {width:300px,mix-blend-mode:multiply}

{{imageMaskCorner37,--offsetX:-5%,--rotation:0
  ![m](https://i.imgur.com/y.png){height:540px}
}}

{{font-family:"trebuchet ms"
Valor com espaço entre aspas.
}}

{{pageNumber,auto}}
{{footnote CAPÍTULO 1 | RAÇAS}}
\\column
## Título — certo
\\page
"""


def codigos(texto, extra=None):
    livro = {"01-a.md": texto, "02-b.md": "fim\n"} | (extra or {})
    return [r[0] for r in checar(livro, ".minhaClasse {}", "")]


assert codigos(OK) == [], codigos(OK)
casos = {
    "# Capítulo 1 | Raças\n\\page\n": "E-TITULO-PIPE",
    "﻿texto\n\\page\n": "E-BOM",
    "{{note, wide\nx\n}}\n\\page\n": "E-ABERTURA",
    "{{note\nx\n}} \n\\page\n": "E-FECHAMENTO",
    "{{note\nx\n\\page\n": "E-BALANCO",
    "x\n}}\n\\page\n": "E-BALANCO",
    "{{desc\nx\n}}\n\\page\n": "E-CLASSE",
    "{{minhaClasse\nx\n}}\n\\page\n": None,   # classe do estilo.css vale
    "![a](u) {width:300 px}\n\\page\n": "E-INJECAO",
    "![a](u) {width:300px\n\\page\n": "E-INJECAO",
    "x\n\\column \n\\page\n": "E-QUEBRA",
    "a\n\\column\nb\n\\column\nc\n\\page\n": "E-COLUNAS",
    "{{featclass,wide\nx\n}}\n# Altmer\n\\page\n": "E-RACA-H1",
    "<div class='x'>\nsem fechar\n\\page\n": "E-HTML",
    "sem quebra no fim\n": "E-FIM-PAGE",
    "Texto sobre Skyrim.\n\\page\n": "A-INGLES",
    "Em Martelfeira.\n\\page\n": "A-GRAFIA",
    "linha um\nlinha dois\n\\page\n": "A-QUEBRA-SIMPLES",
    "Texto.\n\n# Título\n\\page\n": "A-H1-MEIO",
    "[nome]: valor\n\\page\n": "A-VARIAVEL",
    "| a ^| b |\n\\page\n": "A-TABELA-SPAN",
    "use :dragon: aqui\n\\page\n": "A-ICONE",
}
for txt, esperado in casos.items():
    c = codigos(txt)
    assert (esperado in c) if esperado else (c == []), (txt, esperado, c)

# quebra "  " perdida numa edição
from checar import quebras_perdidas
assert quebras_perdidas("a.md", "linha\x20\x20\nB\n", "linha\nB\n")[0][0] == "E-QUEBRA-PERDIDA"
assert quebras_perdidas("a.md", "linha\x20\x20\nB\n", "linha\\\nB\n") == []
assert quebras_perdidas("a.md", "linha\x20\x20\nB\n", "linha reescrita B\n") == []  # linha reescrita de propósito
assert "A-QUEBRA-SIMPLES" not in codigos("linha um\x20\x20\nlinha dois\n\\page\n")

# imagem do original que sumiu
assert [r[0] for r in checar({"01-a.md": "x\n"}, "", "![a](https://i.imgur.com/z.png)")] == ["E-IMAGEM"]
