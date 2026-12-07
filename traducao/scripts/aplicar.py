"""Monta o livro traduzido a partir de extraido/pNNN.json + pt/pNNN.pt.txt.

Uso: python traducao/scripts/aplicar.py          (livro inteiro)
     python traducao/scripts/aplicar.py 24 61    (o mesmo livro, conferindo só essas páginas)
Gera sempre um PDF só, dist/traducao/UESRPG-PT.pdf, com as 255 páginas: a que tem
pNNN.pt.txt sai em português, as outras em inglês. O PNG de cada página traduzida
no intervalo vai para dist/traducao/conferir/.
"""
import json
import re
import sys
from pathlib import Path

import pymupdf

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
PDF = RAIZ / "fontes" / "pdf" / "UESRPG 3e v4 - Rules Compendium.pdf"
PT = AQUI.parent / "pt"
EXTRAIDO = AQUI.parent / "extraido"
SAIDA = RAIZ / "dist" / "traducao"
ARC = pymupdf.Archive(str(AQUI / "fontes"))

CSS = """
@font-face {font-family: G; src: url(EBGaramond-Regular.ttf);}
@font-face {font-family: G; src: url(EBGaramond-Bold.ttf); font-weight: bold;}
@font-face {font-family: G; src: url(EBGaramond-Italic.ttf); font-style: italic;}
body, p, ul, li, span {font-family: G; color: #231f20; line-height: 1.2; margin: 0; padding: 0;}
ul {padding-left: 13pt;}
.r {color: #7f0000;}
"""


def html(txt):
    """**negrito**, *itálico*, {vermelho} -> HTML."""
    t = txt.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = t.replace(r"\*", "\x00")  # \* = asterisco literal (notas de rodapé "***"), fora da marcação
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
    t = re.sub(r"\{(.+?)\}", r'<span class="r">\1</span>', t)
    return t.replace("\n", "<br>").replace("\x00", "*")  # quebra de linha dentro da unidade (ex.: nome que fica sozinho embaixo)


def ler_pt(n):
    f = PT / f"p{n:03}.pt.txt"
    if not f.exists():
        return None
    partes = re.split(r"^@@ (\d+) \w+\s*$", f.read_text(encoding="utf-8"), flags=re.M)
    return {int(i): t.strip() for i, t in zip(partes[1::2], partes[2::2])}


def equilibra(a, b):
    """Fecha no fim de a e reabre no começo de b a marcação que o corte deixou aberta."""
    for abre, fecha in (("**", "**"), ("{", "}")):
        if a.count(abre) - (a.count(fecha) if abre != fecha else 0) and (a.count(abre) % 2 if abre == fecha else True):
            a, b = a + fecha, abre + b
    if (a.replace("**", "").count("*")) % 2:
        a, b = a + "*", "*" + b
    return a, b


def cabe(r, corpo):
    rascunho = pymupdf.open().new_page()
    return rascunho.insert_htmlbox(r, corpo, css=CSS, archive=ARC, scale_low=1)[0] >= 0


def capitular(p, u, t, limite):
    """Letra capitular no lugar original; as palavras que cabem ao lado dela, depois o resto embaixo."""
    tam = u["tam"]
    cap_r = pymupdf.Rect(u["rects"][0])
    linhas = [pymupdf.Rect(r) for r in u["rects"][1:]]
    ao_lado = [l for l in linhas if l.y0 < cap_r.y1 - 2] or linhas[:1]
    borda = borda_coluna(linhas[0])
    # +2: a letra da EB Garamond é mais larga que a original e encostaria no texto
    caixa_a = pymupdf.Rect(ao_lado[0].x0 + 2, ao_lado[0].y0, borda, ao_lado[-1].y1 + 0.5)
    resto = [l for l in linhas if l not in ao_lado]
    caixa_b = pymupdf.Rect(min((l.x0 for l in resto), default=cap_r.x0), caixa_a.y1, borda, 0)
    caixa_b.y1 = max(caixa_b.y0 + 14, limite(pymupdf.Rect(caixa_b.x0, caixa_b.y0, borda, resto[-1].y1 if resto else caixa_a.y1)))
    p.insert_htmlbox(cap_r + (0, 0, 6, 0), f'<p style="font-size:{cap_r.height * 0.8:.0f}pt;line-height:1">{t[0]}</p>',
                     css=CSS, archive=ARC)
    palavras = t[1:].split(" ")
    lo, hi = 0, len(palavras)  # maior n tal que as n primeiras palavras cabem ao lado da capitular
    while lo < hi:
        m = (lo + hi + 1) // 2
        a, _ = equilibra(" ".join(palavras[:m]), "")
        if cabe(caixa_a, f'<p style="font-size:{tam}pt;text-align:justify">{html(a)}</p>'):
            lo = m
        else:
            hi = m - 1
    a, b = equilibra(" ".join(palavras[:lo]), " ".join(palavras[lo:]))
    p.insert_htmlbox(caixa_a, f'<p style="font-size:{tam}pt;text-align:justify">{html(a)}</p>', css=CSS, archive=ARC)
    sobra, escala = p.insert_htmlbox(caixa_b, f'<p style="font-size:{tam}pt">{html(b)}</p>', css=CSS, archive=ARC,
                                     scale_low=0.72)
    return [f"unidade {u['id']} (capitular) não coube"] if sobra < 0 else []


def borda_coluna(r):
    return 303 if r.x0 < 306 and r.x1 < 310 else 582


def traduz_pagina(p, unidades, pt):
    rect = {u["id"]: pymupdf.Rect(u["rects"][0]).include_rect(pymupdf.Rect(u["rects"][-1])) for u in unidades}
    for u in unidades:
        for r in u["rects"]:
            rect[u["id"]] |= r
    feitas = [u for u in unidades if pt.get(u["id"]) and (pt[u["id"]] != u["en"] or u["tipo"] != "titulo")]  # título igual ao original fica com a fonte original
    preservados = [rect[u["id"]] for u in unidades if u["tipo"] == "titulo" and u not in feitas]
    finos = [d["rect"] + (0, -0.5, 0, 0.5) for d in p.get_drawings() if d["rect"].height < 1.5 and d["rect"].width < 300]  # +-0.5: retângulo vazio não intersecta
    grifos = []
    for u in feitas:
        for r in u["rects"]:
            r = pymupdf.Rect(r)
            # As caixas de títulos consecutivos podem se sobrepor na fonte original.
            for titulo in preservados:
                if r.intersects(titulo):
                    if titulo.y0 < r.y0:
                        r.y0 = max(r.y0, titulo.y1)
                    else:
                        r.y1 = min(r.y1, titulo.y0)
            p.add_redact_annot(r)
            # grifo de link logo abaixo da linha
            grifos += [f for f in finos if u["tipo"] != "celula" and f.intersects(pymupdf.Rect(r) + (0, 0, 0, 3))]
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                       text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    # 2ª passada só nos grifos: apaga o traço que encosta neles, sem mexer em texto, filetes ou fundos de tabela
    for f in grifos:
        p.add_redact_annot(f)
    if grifos:
        p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
                           text=pymupdf.PDF_REDACT_TEXT_NONE)
    # obstáculos: o que sobrou na página (texto, imagens, tabelas) + as outras unidades
    obst = [pymupdf.Rect(b["bbox"]) for b in p.get_text("dict")["blocks"] if b["bbox"][3] - b["bbox"][1] < 700]
    obst += [d["rect"] for d in p.get_drawings() if 4 < d["rect"].height < 300 and d["rect"].width < 560]
    obst += list(rect.values())

    def limite(r):
        abaixo = [o.y0 for o in obst if o.y0 > r.y1 - 1 and o.x0 < r.x1 - 2 and o.x1 > r.x0 + 2]
        return min(abaixo, default=752) - 1.5

    # itens seguidos da mesma lista viram uma caixa só, para dividirem o espaço
    blocos = []
    for u in feitas:
        ant = blocos[-1] if blocos else None
        if (u["tipo"] == "item" and ant and ant[-1]["tipo"] == "item" and ant[-1]["id"] == u["id"] - 1
                and (rect[u["id"]].x0 > 306) == (rect[ant[-1]["id"]].x0 > 306)
                and rect[u["id"]].y0 - rect[ant[-1]["id"]].y1 < 6):
            ant.append(u)
        else:
            blocos.append([u])

    problemas = []
    for bloco in blocos:
        u = bloco[0]
        r = pymupdf.Rect(rect[u["id"]])
        for outro in bloco[1:]:
            r |= rect[outro["id"]]
        t, tam = pt[u["id"]], u["tam"]
        tipo = u["tipo"]
        if tipo == "celula":
            esq = u.get("alinha") == "esq"
            # vizinhas na mesma linha da tabela limitam a largura
            linha = [rect[o["id"]] for o in unidades if o["tipo"] == "celula" and o is not u
                     and min(r.y1, rect[o["id"]].y1) - max(r.y0, rect[o["id"]].y0) > r.height / 2]
            dir_ = min([o.x0 for o in linha if o.x0 >= r.x1 - 1], default=r.x1 + 40)
            esq_ = max([o.x1 for o in linha if o.x1 <= r.x0 + 1], default=r.x0 - 20)
            if esq:
                r = pymupdf.Rect(r.x0 - 1, r.y0 - 1, dir_ - 4, r.y1 + 1)
            else:
                folga = min(r.x0 - esq_, dir_ - r.x1) - 4  # cresce igual dos dois lados, para continuar centrada
                r = r + (-folga, -1, folga, 1)
            cor = "#ffffff" if u["cor"] == 0xFFFFFF else "#231f20"
            peso = "bold" if "b" in u["estilo"] else "normal"
            corpo = (f'<p style="text-align:{"left" if esq else "center"};font-size:{tam}pt;'
                     f'font-weight:{peso};color:{cor}">{html(t)}</p>')
        elif tipo == "titulo":
            r.x1 = max(r.x1, borda_coluna(r))
            cor = "#ffffff" if u["cor"] == 0xFFFFFF else "#7f0000"  # branco na capa, vermelho no miolo
            corpo = f'<p style="font-size:{tam}pt;font-weight:bold;color:{cor}">{html(t)}</p>'
        elif tipo == "centro":
            r = r + (-30, 0, 30, 0)
            cor = ";color:#ffffff" if u["cor"] == 0xFFFFFF else ""  # cabeçalho de tabela em faixa escura
            corpo = f'<p style="text-align:center;font-size:{tam}pt{cor}">{html(t)}</p>'
        else:
            r.x1 = borda_coluna(r)
            if u.get("capitular"):
                problemas += capitular(p, u, t, limite)
                continue
            elif tipo == "item":
                itens = "".join(f"<li>{html(pt[i['id']])}</li>" for i in bloco)
                corpo = f'<ul style="font-size:{tam}pt">{itens}</ul>'
                r.x0 -= 3
            else:
                cor = ";color:#ffffff" if u["cor"] == 0xFFFFFF else ""  # texto branco sobre fundo escuro (capa)
                corpo = f'<p style="font-size:{tam}pt{cor}">{html(t)}</p>'
            r.y1 = max(r.y1 + 1, limite(r))
        sobra, escala = p.insert_htmlbox(r, corpo, css=CSS, archive=ARC, scale_low=0.72)
        if sobra < 0:
            problemas.append(f"unidade {u['id']} não coube")
        elif escala < 0.9:
            problemas.append(f"unidade {u['id']} encolheu para {escala:.0%}")
    return problemas


def main():
    livro = pymupdf.open(PDF)
    total = livro.page_count
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    b = int(sys.argv[2]) if len(sys.argv) > 2 else (a if len(sys.argv) > 1 else total)
    conferir = SAIDA / "conferir"
    conferir.mkdir(parents=True, exist_ok=True)
    feitas = 0
    for n in range(1, total + 1):
        pt = ler_pt(n)
        if pt is None:
            continue
        feitas += 1
        unidades = json.loads((EXTRAIDO / f"p{n:03}.json").read_text(encoding="utf-8"))
        prob = traduz_pagina(livro[n - 1], unidades, pt)
        if a <= n <= b:
            livro[n - 1].get_pixmap(dpi=100).save(conferir / f"p{n:03}.png")
            print(f"p{n:03}: ok" + (f" ({'; '.join(prob)})" if prob else ""))
    livro.subset_fonts()
    nome = SAIDA / "UESRPG-PT.pdf"
    livro.save(nome, garbage=4, deflate=True)
    print(f"{nome}: {feitas} de {total} páginas traduzidas")


if __name__ == "__main__":
    main()
