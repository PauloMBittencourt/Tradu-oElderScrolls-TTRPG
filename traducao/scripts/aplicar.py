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


LINHAS_REACOES = {
    156: {10: [297, 324, 351, 379, 418, 481, 532, 596, 659, 698],
          12: [102, 141, 168, 244], 13: [313, 331, 370, 421, 473, 572]},
    157: {7: [89, 116, 143, 159, 210, 261, 276, 328, 367, 406],
          9: [89, 116, 155, 195, 222, 261, 300, 340, 379, 418]},
    158: {6: [92, 143, 207, 258, 309, 408],
          7: [92, 143, 230, 333]},
    159: {6: [89, 116, 155, 207, 246, 297, 324, 400, 451, 538],
          8: [89, 116, 143, 171, 186, 213, 276, 364, 403, 502]},
    160: {25: [193, 232, 271, 311, 374, 401, 452, 528, 591, 642],
          29: [180, 207, 222, 274, 313, 352, 391, 419]},
}


def separar_reacoes(n, unidades, pt):
    """Restaura uma unidade por linha nas tabelas de reações adversas."""
    if n not in LINHAS_REACOES:
        return unidades, pt
    original = {u["id"]: u for u in unidades}
    novos = []
    proximo = max(original) + 1
    ignorar = {8, 9, 10} if n == 158 else set()
    for u in unidades:
        i = u["id"]
        if i in ignorar:
            continue
        if i not in LINHAS_REACOES[n]:
            novos.append(u)
            continue
        starts = LINHAS_REACOES[n][i]
        t = pt[i]
        partes = re.findall(r"(?s)\*\*[^*]+?:\*\*.*?(?=\s+\*\*[^*]+?:\*\*|$)", t)
        if n == 156 and i == 13:
            partes.insert(0, t[:t.index("**Retaliação:")].strip())
        if n == 158 and i == 7:
            prefixo, final = pt[10].split("**Um de Nós! Um de Nós!:**", 1)
            partes[2] += "\n" + pt[8] + "\n" + pt[9] + "\n" + prefixo.strip()
            partes.append("**Um de Nós! Um de Nós!:**" + final)
        assert len(partes) == len(starts), (n, i, len(partes), len(starts))
        relacionados = [u]
        if n == 158 and i == 7:
            relacionados += [original[k] for k in (8, 9, 10)]
        x0 = min(r[0] for item in relacionados for r in item["rects"])
        x1 = borda_coluna(pymupdf.Rect(u["rects"][0])) - 1
        fim = max(r[3] for item in relacionados for r in item["rects"])
        for k, (y, parte) in enumerate(zip(starts, partes)):
            y1 = (starts[k + 1] - 1 if k + 1 < len(starts) else fim)
            novo = dict(u, id=proximo, tipo="par", rects=[[x0, y, x1, y1]], en="")
            novos.append(novo)
            pt[proximo] = parte.strip()
            proximo += 1
    return novos, pt


def traduz_pagina(p, unidades, pt):
    tabelas_referencia = {
        244: {5, 6, 7, 8, 9}, 245: set(), 246: set(range(5, 15)),
        247: set(), 249: {21}, 250: {13}, 251: {7},
        252: {21}, 253: {15},
    }
    if p.number + 1 in tabelas_referencia:
        pt = {i: t for i, t in pt.items() if i in tabelas_referencia[p.number + 1]}
    if p.number + 1 in (7, 8, 9):
        # O sumário agrupa vários verbetes em uma unidade separada por \b.
        # Cada tradução fica no retângulo da linha correspondente.
        novos = []
        proximo = 1000
        for u in unidades:
            partes = pt.get(u['id'], '').split('|')
            if len(u['rects']) > 1 and len(partes) == len(u['rects']):
                for r, parte in zip(u['rects'], partes):
                    v = dict(u, id=proximo, rects=[r], en='')
                    novos.append(v)
                    pt[proximo] = parte.strip()
                    proximo += 1
            else:
                novos.append(u)
        unidades = novos
    unidades, pt = separar_reacoes(p.number + 1, unidades, pt)
    if p.number + 1 == 196:
        pt = {i: t for i, t in pt.items() if i in (1, 2, 19, 20)}
    if p.number + 1 in (236, 237):
        pt = {u['id']: pt[u['id']] for u in unidades
              if u['tipo'] == 'titulo' and u['id'] in pt}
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
            if p.number + 1 not in LINHAS_REACOES and p.number + 1 != 196:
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
    if p.number + 1 == 196:
        # O extrator juntou linhas de uma tabela sem fundo. Preservamos os
        # filetes e os números originais e recolocamos cada efeito na sua linha.
        linhas = (PT / "p196_linhas.pt.txt").read_text(encoding="utf-8").splitlines()
        bordas = [138.25, 153.85, 169.1, 196.35, 211.6, 226.85, 242.1,
                  257.35, 284.6, 311.85, 327.1, 354.35, 369.6, 384.85,
                  412.1, 427.35, 442.6, 469.85, 497.1, 512.35, 527.6]
        assert len(linhas) == len(bordas) - 1
        p.add_redact_annot(pymupdf.Rect(70, bordas[0] + 0.6, 576, bordas[-1] - 0.6))
        p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                           graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                           text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        for i, linha in enumerate(linhas):
            r = pymupdf.Rect(72, bordas[i] + 1, 575, bordas[i + 1] - 1)
            sobra, escala = p.insert_htmlbox(
                r, f'<p style="font-size:9pt">{html(linha)}</p>',
                css=CSS, archive=ARC, scale_low=0.72)
            if sobra < 0:
                problemas.append(f"linha de corrupção {i + 1} não coube")
            elif escala < 0.85:
                problemas.append(f"linha de corrupção {i + 1} encolheu para {escala:.0%}")
    if p.number + 1 in (236, 237):
        n = p.number + 1
        faixas = [d['rect'].y0 for d in p.get_drawings()
                  if d['rect'].width > 400 and d['rect'].height < 2]
        faixas = sorted(set(round(y, 2) for y in faixas))
        linhas = (PT / f'p{n}_linhas.pt.txt').read_text(encoding='utf-8').splitlines()
        assert len(linhas) == len(faixas) - 1
        p.add_redact_annot(pymupdf.Rect(34, 69, 577, faixas[-1] - .2))
        p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                           graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                           text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        titulo_tabela = 'Desarmonias Menores' if n == 236 else 'Desarmonias Maiores'
        p.insert_htmlbox(pymupdf.Rect(95, 48, 515, 70),
                         f'<p style="font-size:16pt;color:#7f0000;text-align:center"><b>{titulo_tabela}</b></p>',
                         css=CSS, archive=ARC)
        borda = 125 if n == 236 else 85
        p.insert_htmlbox(pymupdf.Rect(37, 71, borda - 2, 86),
                         '<p style="font-size:8pt;color:white"><b>Resultado</b></p>',
                         css=CSS, archive=ARC)
        p.insert_htmlbox(pymupdf.Rect(borda + 3, 71, 575, 86),
                         '<p style="font-size:8pt;color:white"><b>Efeito</b></p>',
                         css=CSS, archive=ARC)
        for i, (linha, cima, baixo) in enumerate(zip(linhas, faixas, faixas[1:])):
            numero, efeito = linha.split('|', 1)
            for conteudo, x0, x1 in ((numero, 37, borda - 3),
                                    (efeito, borda + 3, 575)):
                sobra, escala = p.insert_htmlbox(
                    pymupdf.Rect(x0, cima + .6, x1, baixo - .5),
                    f'<p style="font-size:8.5pt">{html(conteudo)}</p>',
                    css=CSS, archive=ARC, scale_low=.68)
                if sobra < 0:
                    problemas.append(f'linha {i+1} da tabela {n} não coube')
                elif escala < .8:
                    problemas.append(f'linha {i+1} da tabela {n} encolheu para {escala:.0%}')
    if p.number + 1 in tabelas_referencia:
        n = p.number + 1
        marcas = sorted(set(round(d['rect'].y0, 2) for d in p.get_drawings()
                            if d['rect'].width > 100 and d['rect'].height < 2))
        grupos = [marcas] if n != 252 else [marcas[:4], marcas[4:]]
        for g, faixas in enumerate(grupos, 1):
            sufixo = f'_tabela{g}' if n == 252 else '_tabela'
            linhas = (PT / f'p{n}{sufixo}.pt.txt').read_text(encoding='utf-8').splitlines()
            assert len(linhas) == len(faixas) - 1, (n, len(linhas), len(faixas))
            topo = faixas[0] - 15
            p.add_redact_annot(pymupdf.Rect(36, topo, 577, faixas[-1] - .2))
            p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                               graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                               text=pymupdf.PDF_REDACT_TEXT_REMOVE)
            colunas = [(39, 125), (129, 401), (405, 518), (522, 574)]
            for cab, (x0, x1) in zip(('Efeito', 'Regra', 'Atributos', 'Custo'), colunas):
                p.insert_htmlbox(pymupdf.Rect(x0, topo + 1, x1, faixas[0] - .5),
                                 f'<p style="font-size:8pt;color:white"><b>{cab}</b></p>',
                                 css=CSS, archive=ARC)
            for i, (linha, cima, baixo) in enumerate(zip(linhas, faixas, faixas[1:])):
                partes = linha.split('|')
                assert len(partes) == 4, (n, i, linha)
                for parte, (x0, x1) in zip(partes, colunas):
                    sobra, escala = p.insert_htmlbox(
                        pymupdf.Rect(x0, cima + .6, x1, baixo - .5),
                        f'<p style="font-size:8.4pt;line-height:1.12">{html(parte)}</p>',
                        css=CSS, archive=ARC, scale_low=.68)
                    if sobra < 0:
                        problemas.append(f'tabela {n}, linha {i+1}: não coube')
                    elif escala < .8:
                        problemas.append(f'tabela {n}, linha {i+1}: {escala:.0%}')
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
