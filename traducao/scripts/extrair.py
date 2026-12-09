"""Extrai o texto de páginas do UESRPG 3e em unidades traduzíveis.

Uso: python traducao/scripts/extrair.py 10 23   (páginas do PDF, 1-based, inclusivo)

Para cada página gera, em traducao/extraido/:
  pNNN.json    geometria das unidades (gerado; não editar)
  pNNN.en.txt  o texto em inglês, uma unidade por cabeçalho "@@ id tipo"
O tradutor escreve traducao/pt/pNNN.pt.txt com os mesmos cabeçalhos (ver LEIAME.md).

Marcação no texto: **negrito**, *itálico*, {termo em vermelho}.
"""
import json
import re
import sys
from pathlib import Path

import pymupdf

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
PDF = RAIZ / "fontes" / "pdf" / "UESRPG 3e v4 - Rules Compendium.pdf"
SAIDA = AQUI.parent / "extraido"

VERMELHO = 0x7F0000
LIXO = re.compile(r"[\x07 ]")


def estilo(s):
    f = s["font"]
    return ("b" if "Bold" in f or "Semibold" in f else "") + ("i" if "Italic" in f else "") + ("r" if s["color"] == VERMELHO else "")


def marca(spans):
    """Spans -> texto com **negrito**, *itálico*, {vermelho}."""
    out = []
    for s in spans:
        t = LIXO.sub("", s["text"])
        if not t:
            continue
        e = estilo(s)
        core = t.strip()
        if not core or not e:
            out.append(t)
            continue
        pre, pos = t[: len(t) - len(t.lstrip())], t[len(t.rstrip()):]
        if "r" in e:
            core = "{" + core + "}"
        if "b" in e:
            core = "**" + core + "**"
        if "i" in e:
            core = "*" + core + "*"
        out.append(pre + core + pos)
    txt = "".join(out)
    for m in ("**", "*"):  # junta marcações vizinhas: **a** **b** -> **a b**
        txt = txt.replace(m + " " + m, " ")
    return re.sub(r"\s+", " ", txt).strip()


def eh_titulo(l):
    s = l["spans"][0]
    return "Jubilee" in s["font"] or ("Garamond" not in s["font"] and "Minion" not in s["font"] and s["size"] > 12)


def eh_celula(l, celulas):
    """Linha de tabela: dentro de um retângulo preenchido ou com spans muito espaçados."""
    r = pymupdf.Rect(l["bbox"])
    meio = (r.tl + r.br) / 2
    if any(c.contains(meio) for c in celulas):
        return True
    sp = [s for s in l["spans"] if s["text"].strip()]
    return any(b["bbox"][0] - a["bbox"][2] > 12 for a, b in zip(sp, sp[1:]))


def so_numero(t):
    return re.fullmatch(r"[\d\s\-–+/%×x.,()]*", t) is not None


def pagina(doc, n):
    p = doc[n - 1]
    desenhos = p.get_drawings()
    # A tabela de graus da p63 tem cabeçalho duplo e linhas de até três linhas de texto.
    celulas = [d["rect"] for d in desenhos if d.get("fill") and 6 < d["rect"].height < (35 if n == 63 else 20)]
    # tabelas sem fundo: área coberta por filetes horizontais (2 ou mais) + o cabeçalho logo acima
    filetes = sorted((d["rect"] + (0, -0.5, 0, 0.5) for d in desenhos if d["rect"].height < 1.5 and 15 < d["rect"].width < 560), key=lambda r: r.y0)
    areas = []
    for f in filetes:  # (retângulo vazio não entra em união: por isso o +-0.5 acima)
        for i, a in enumerate(areas):
            if f.x0 < a.x1 and f.x1 > a.x0 and f.y0 - a.y1 < (42 if n == 63 else 25):
                areas[i] = a | f  # |= reatribuiria só a variável do laço
                break
        else:
            areas.append(pymupdf.Rect(f))
    for a in areas:
        # 3+ filetes: tabela. Menos que isso é borda de caixa ou grifo de link.
        if a.height > 10 and sum(1 for f in filetes if a.contains(f)) >= 3:
            topo = [c for c in celulas if c.x0 < a.x1 and c.x1 > a.x0 and -3 <= a.y0 - c.y1 < 20]
            celulas.append(pymupdf.Rect(a.x0, min([c.y0 for c in topo], default=a.y0 - 16), a.x1, a.y1))
    linhas = []
    for b in p.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            txt = LIXO.sub("", "".join(s["text"] for s in l["spans"])).strip()
            if not txt:
                continue
            linhas.append(l)
    # número da página (canto de baixo) fica
    linhas = [l for l in linhas if not (l["bbox"][1] > 750 and so_numero("".join(s["text"] for s in l["spans"])))]
    unidades = []
    # células de tabela: span a span
    resto = []
    for l in linhas:
        if eh_celula(l, celulas):
            for s in l["spans"]:
                t = LIXO.sub("", s["text"]).strip()
                if t and not so_numero(t):
                    unidades.append({"tipo": "celula", "rects": [list(s["bbox"])], "en": marca([s]),
                                     "tam": round(s["size"], 1), "estilo": estilo(s), "cor": s["color"]})
        else:
            resto.append(l)
    # coluna de tabela alinhada à esquerda: 3+ células começando no mesmo x; o resto é centrado
    cels = [u for u in unidades if u["tipo"] == "celula"]
    for u in cels:
        mesmos = sum(1 for o in cels if abs(o["rects"][0][0] - u["rects"][0][0]) < 2)
        u["alinha"] = "esq" if mesmos >= 3 else "centro"
    # capitular (letra grande isolada) é absorvida pelo parágrafo seguinte
    capitulares = [l for l in resto if len(LIXO.sub("", l["spans"][0]["text"]).strip()) == 1 and l["spans"][0]["size"] > 20]
    resto = [l for l in resto if l not in capitulares]
    # agrupa por coluna e ordem vertical
    # linhas só de números (valores de tabela sem fundo) ficam como estão
    resto = [l for l in resto if not so_numero(LIXO.sub("", "".join(s["text"] for s in l["spans"])))]
    # agrupa por coluna e ordem vertical
    resto.sort(key=lambda l: (l["bbox"][0] > 306, l["bbox"][1]))
    atual = None
    for l in resto:
        x0, y0, x1, y1 = l["bbox"]
        bala = LIXO.sub("", "".join(s["text"] for s in l["spans"])).strip().startswith("•")
        spans = [dict(s, text=s["text"].replace("•", "", 1)) if bala and i == 0 else s for i, s in enumerate(l["spans"])]
        txt = marca(spans)
        if eh_titulo(l):
            s = l["spans"][0]
            unidades.append({"tipo": "titulo", "rects": [list(l["bbox"])], "en": re.sub(r"[{}*]", "", txt), "tam": round(s["size"], 1),
                             "estilo": "", "cor": s["color"]})
            atual = None
            continue
        # início da linha muito longe do da anterior: outra coluna de uma tabela sem filetes
        novo = (atual is None or (x0 > 306) != (atual["col"]) or y0 - atual["rects"][-1][3] > 3 or bala
                or abs(x0 - atual["rects"][-1][0]) > 30)
        if novo:
            atual = {"tipo": "item" if bala else "par", "rects": [list(l["bbox"])], "en": txt, "col": x0 > 306,
                     "tam": round(l["spans"][-1]["size"], 1), "estilo": "", "cor": l["spans"][-1]["color"]}
            # -2: a caixa da capitular às vezes invade um pouco a da linha ao lado
            cap = [c for c in capitulares if abs(c["bbox"][1] - y0) < 8 and -2 <= x0 - c["bbox"][2] < 6]
            if cap:
                atual["en"] = LIXO.sub("", cap[0]["spans"][0]["text"]).strip() + txt
                atual["rects"].insert(0, list(cap[0]["bbox"]))
                atual["capitular"] = True
            unidades.append(atual)
        else:
            atual["rects"].append(list(l["bbox"]))
            ant = atual["en"]
            sep = " "
            if ant.endswith("­*") and txt.startswith("*"):  # palavra hifenizada dentro de itálico
                ant, txt, sep = ant[:-2], txt[1:], ""
            elif ant.endswith("­"):  # hífen de separação silábica
                ant, sep = ant[:-1], ""
            atual["en"] = ant + sep + txt
    for u in unidades:
        t = u["en"].replace("­", "")
        t = re.sub(r"\*\* \*\*", " ", t)
        t = re.sub(r"(?<!\*)\*(\s+)\*(?!\*)", r"\1", t)  # *a* *b* -> *a b*
        u["en"] = re.sub(r"\s+", " ", t).strip()
        # linha única centrada na coluna (legenda de tabela)
        if u["tipo"] == "par" and len(u["rects"]) == 1:
            r = u["rects"][0]
            borda = 36 if r[0] < 306 else 315
            if r[0] - borda > 15:
                u["tipo"] = "centro"
        u.pop("col", None)
    if n == 114:
        # As tabelas de Medo não têm filetes em todas as linhas. Sem esta
        # divisão, cada coluna de efeitos vira um único parágrafo sobreposto.
        partidas = []
        for u in unidades:
            if u["en"].startswith("**Startled:"):
                limites = [88, 115, 143, 182, 221, 271]
                esperado = 5
            elif u["en"].startswith("**Momentary Blackout:"):
                limites = [309, 348, 388, 439, 478, 505, 557, 594]
                esperado = 7
            else:
                partidas.append(u)
                continue
            trechos = re.findall(r"\*\*[^*]+:\*\*.*?(?=\s+\*\*[^*]+:\*\*|$)", u["en"])
            assert len(trechos) == esperado, (n, len(trechos))
            for i, trecho in enumerate(trechos):
                rects = [r for r in u["rects"] if limites[i] <= r[1] < limites[i + 1]]
                assert rects, (n, i)
                partidas.append(dict(u, rects=rects, en=trecho.strip()))
        unidades = partidas
    for i, u in enumerate(unidades, 1):
        u["id"] = i
    return unidades


def main():
    a, b = int(sys.argv[1]), int(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
    SAIDA.mkdir(exist_ok=True)
    doc = pymupdf.open(PDF)
    for n in range(a, b + 1):
        u = pagina(doc, n)
        (SAIDA / f"p{n:03}.json").write_text(json.dumps(u, ensure_ascii=False, indent=1), encoding="utf-8")
        en = "\n\n".join(f"@@ {x['id']} {x['tipo']}\n{x['en']}" for x in u)
        (SAIDA / f"p{n:03}.en.txt").write_text(en + "\n", encoding="utf-8")
        print(f"p{n:03}: {len(u)} unidades")


if __name__ == "__main__":
    main()
