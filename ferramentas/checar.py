"""Confere livro/ contra as regras do Homebrewery V3 (ferramentas/homebrewery-v3.md) e do projeto.

Uso:
  python ferramentas/checar.py            livro inteiro: lista erros, resume avisos
  python ferramentas/checar.py --avisos   lista também cada aviso
  python ferramentas/checar.py --hook     modo hook (JSON no stdin): trava só erros NOVOS
                                          em relação ao último commit (exit 2)
Erros (E*) quebram o layout ou apagam algo. Avisos (A*) são editoriais.
"""
import json, re, subprocess, sys, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
A = re.ASCII  # no site, \w das regex é só ASCII
_Q = r'"[\'\w,\-+*/()#%=?.&:!@$^;:\[\]_= ]*"'  # regex copiadas do marked-hbfm 1.0.3
DIV_OPEN = re.compile(r'^ *{{(?=((?:[:=](?:' + _Q + r'|[\w\-()#%.]*)|[^"=\':{}\s]*)*))\1 *$', A)
INJECT = re.compile(r' *{(?=((?:[:=](?:' + _Q + r'|[\w\-+*/()#%.]*)|[^"=\':{}\s]*)*))\1}', A)
QUEBRA = re.compile(r"^\\page(?:break)?(?: *{[^\n{}]*})?$|^\\column(?:break)?$")
TAGS = re.compile(r'(?:[^, ":=]+|[:=](?:"[^"]*"|))+')
IMG = re.compile(r'!\[[^\]]*\]\(\s*(\S+?)\s*\)|<img[^>]*src="([^"]+)"')

EN = {"Skyrim": "Orlacéu", "Morrowind": "Ventálva", "Hammerfell": "Malhocaído", "Elsweyr": "Alhure",
      "Valenwood": "Valenverde", "Summerset": "Ilhas do Solstício", "Black Marsh": "Pântano Negro",
      "Cyrodiil": "Cyrodília", "High Rock": "Alta Rocha", "Stormcloak": "Tempesmanto",
      "Whiterun": "Marcha Branca", "Windhelm": "Dobravento", "Mournhold": "Fortelamento", "Blacklight": "Luz Negra"}
GRAFIA = {"Martelfeira": "Malhocaído", "Malhocaido": "Malhocaído", "Malhocaida": "Malhocaído", "Ventalva": "Ventálva"}


def classes_validas(css):
    tema = (RAIZ / "ferramentas/classes-tema.txt").read_text("utf-8").split()
    return set(tema) | set(re.findall(r"\.([A-Za-z][\w-]*)", css))


def classes_de(tags):
    return [t for t in TAGS.findall(tags) if ":" not in t and "=" not in t and not t.startswith("#")]


def prosa(s):
    return s and not re.match(r"(#|[*+-] |\d+\. |\||{{|}}|!\[|<|:+$|\\|___|---|>)", s)


def checar(livro, css, original):
    """livro: {nome: texto}. Devolve lista de (codigo, nome, linha, texto_da_linha, mensagem)."""
    out, validas = [], classes_validas(css)
    nomes = sorted(livro)
    for nome in nomes:
        txt = livro[nome]
        if txt.startswith("﻿"):
            out.append(("E-BOM", nome, 1, "", "arquivo começa com BOM (\\ufeff)"))
        ls = [l.rstrip("\r") for l in txt.lstrip("﻿").split("\n")]
        pilha, html = [], []
        pag_ini, cols, pag_raca, pag_tem_texto = 0, 0, False, False
        pag_h1 = []
        for i, s in enumerate(ls, 1):
            e = lambda cod, msg: out.append((cod, nome, i, s.strip(), msg))
            st = s.strip()
            # títulos
            if re.match(r"^#{1,4} .*\|", s):
                e("E-TITULO-PIPE", "'|' em título #..####: a fonte MrEaves desenha '1'. Use '—' ou ':'")
            # blocos
            if re.match(r"^ *{{", s) and "}}" not in s:
                if DIV_OPEN.match(s):
                    pilha.append(i)
                    for c in classes_de(st[2:]):
                        if c not in validas: e("E-CLASSE", f"classe '{c}' não existe no tema nem no estilo.css")
                else:
                    e("E-ABERTURA", "abertura {{ inválida: espaço/aspas simples nas tags ou texto sem fechar")
            elif re.match(r"^\s*}}", s) and "{{" not in s:
                if not re.match(r"^ *}}$", s):
                    e("E-FECHAMENTO", "'}}' precisa estar sozinho na linha, sem nada depois (nem espaço)")
                elif pilha: pilha.pop()
                else: e("E-BALANCO", "'}}' sem '{{' aberto")
            for m in re.finditer(r"{{([^\s{}]*)[^{}]*}}", s):  # spans de uma linha
                for c in classes_de(m.group(1)):
                    if c not in validas: e("E-CLASSE", f"classe '{c}' não existe no tema nem no estilo.css")
            for m in re.finditer(r"(?<!{){(?!{)", s):  # injeção {…}
                inj = INJECT.match(s, m.start())
                if not inj:
                    e("E-INJECAO", "injeção {…} inválida: espaço fora de aspas ou '}' faltando")
                    break
                for c in classes_de(inj.group(1)):
                    if c not in validas: e("E-CLASSE", f"classe '{c}' não existe no tema nem no estilo.css")
            # quebras
            if st.startswith(("\\page", "\\column")) and not QUEBRA.match(s):
                e("E-QUEBRA", "\\page/\\column precisa ser a linha inteira, sem espaço")
            if QUEBRA.match(s) and s.startswith("\\column"):
                cols += 1
                if cols == 2: e("E-COLUNAS", "2º \\column na mesma página: o texto vai para a 3ª coluna, fora da folha")
            if "{{featclass" in s: pag_raca = True
            if s.startswith("# "):
                pag_h1.append((i, st, pag_tem_texto))
            if prosa(st) or st.startswith("#"): pag_tem_texto = True
            fim = QUEBRA.match(s) and s.startswith("\\page") or i == len(ls)
            if fim:
                for j, t, depois in pag_h1:
                    if pag_raca: out.append(("E-RACA-H1", nome, j, t, "'#' em página de raça empurra o featclass para fora"))
                    elif depois: out.append(("A-H1-MEIO", nome, j, t, "'#' no meio da página atravessa as colunas e rebalanceia"))
                cols, pag_raca, pag_tem_texto, pag_h1 = 0, False, False, []
            # HTML (validate do site)
            for m in re.finditer(r"<(div|span|a)\b|</(div|span|a)>", s):
                if m.group(1): html.append((m.group(1), i))
                elif html and html[-1][0] == m.group(2): html.pop()
                else: e("E-HTML", f"</{m.group(2)}> sem abertura")
            # avisos
            if re.match(r"^ *\[[^\]]+\]:", s) or "$[" in s:
                e("A-VARIAVEL", "'[nome]:' ou '$[nome]' é variável do Homebrewery")
            if st.startswith("|") and re.search(r"\^\||\|\|", s):
                e("A-TABELA-SPAN", "'^|' mescla linhas e '||' mescla colunas")
            for m in re.finditer(r"(?<![\w/]):([a-z][a-z0-9_-]+):(?!\w)", s, A):
                e("A-ICONE", f"'{m.group(0)}' pode virar ícone")
            limpo = re.sub(r"\^T\^\([^)]*\)|!\[[^\]]*\]\([^)]*\)|https?://\S+|<[^>]*>|{{\S*", "", s)
            for en in EN:
                if re.search(rf"\b{en}", limpo): e("A-INGLES", f"'{en}' solto: use {EN[en]}^T^({en}) ou só {EN[en]}")
            for v, certo in GRAFIA.items():
                if re.search(rf"\b{v}\b", s): e("A-GRAFIA", f"'{v}' → {certo}")
            if i > 1 and prosa(st) and prosa(ls[i - 2].strip()) and not ls[i - 2].endswith(("  ", "\\")):
                e("A-QUEBRA-SIMPLES", "linha colada na anterior: o site junta as duas (linha em branco, ou '\\' no fim)")
        for j in pilha: out.append(("E-BALANCO", nome, j, ls[j - 1].strip(), "'{{' sem '}}'"))
        for t, j in html: out.append(("E-HTML", nome, j, ls[j - 1].strip(), f"<{t}> sem fechar"))
        if nome != nomes[-1] and not any(QUEBRA.match(l) and l.startswith("\\page") for l in ls[-2:]):
            out.append(("E-FIM-PAGE", nome, len(ls), "", "arquivo de capítulo precisa terminar em \\page"))
    # livro inteiro
    tudo = "\n".join(livro[n] for n in nomes)
    atuais = {a or b for a, b in IMG.findall(tudo)}
    for u in sorted({a or b for a, b in IMG.findall(original)} - atuais):
        out.append(("E-IMAGEM", "(livro)", 0, u, "imagem do original sumiu do livro"))
    for en, pt in EN.items():
        if pt in tudo and not re.search(re.escape(pt) + r"\**\^T\^", tudo):
            out.append(("A-SEM-T", "(livro)", 0, pt, f"'{pt}' nunca recebe {pt}^T^({en})"))
    return out


def quebras_perdidas(nome, antes, agora):
    """Edit/Write tiram os espaços do fim das linhas que escrevem: acusa quebra '  ' que sumiu."""
    if not antes or not agora or antes == agora:
        return []
    from collections import Counter
    def quebras(txt):  # quantas vezes cada texto aparece COM quebra no fim
        ls = [l.rstrip("\r") for l in txt.split("\n")]
        return Counter(l.rstrip().rstrip("\\") for l in ls if l.strip() and l.endswith(("  ", "\\"))), ls
    (antes_q, _), (agora_q, ls) = quebras(antes), quebras(agora)
    out = []
    for t, n in antes_q.items():
        i = next((i for i, l in enumerate(ls, 1) if l.rstrip() == t), 0)  # mesma linha, agora sem a quebra
        if agora_q[t] < n and i:
            out.append(("E-QUEBRA-PERDIDA", nome, i, t.strip(), "linha perdeu os 2 espaços do fim (quebra de linha); use '\\' no fim"))
    return out


def ler_atual():
    livro = {p.name: p.read_text("utf-8") for p in sorted((RAIZ / "livro").glob("[0-9][0-9]-*.md"))}
    return livro, (RAIZ / "livro/estilo.css").read_text("utf-8")


def ler_head():
    def show(caminho):
        r = subprocess.run(["git", "-C", str(RAIZ), "show", f"HEAD:{caminho}"], capture_output=True)
        return r.stdout.decode("utf-8") if r.returncode == 0 else None
    nomes = subprocess.run(["git", "-C", str(RAIZ), "ls-tree", "--name-only", "HEAD", "livro/"],
                           capture_output=True, text=True).stdout.split()
    livro = {pathlib.Path(n).name: show(n) for n in nomes if re.match(r"\d\d-.*\.md$", pathlib.Path(n).name)}
    return livro, show("livro/estilo.css") or ""


def main():
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    original = (RAIZ / "arquivo/versoes/Homebrewry MD.txt").read_text("utf-8")
    if "--hook" in sys.argv:
        caminho = json.load(sys.stdin).get("tool_input", {}).get("file_path", "")
        p = pathlib.Path(caminho).resolve() if caminho else None
        if not p or p.parent != (RAIZ / "livro").resolve():
            return 0
        novos = checar(*ler_atual(), original)
        chave = lambda r: (r[0], r[1], r[3])
        antigos = {chave(r) for r in checar(*ler_head(), original)}
        novos = [r for r in novos if r[0].startswith("E-") and chave(r) not in antigos]
        novos += quebras_perdidas(p.name, *(d.get(p.name) for d in (ler_head()[0], ler_atual()[0])))
        if not novos:
            return 0
        print("checar.py: a edição criou erros de Homebrewery. Corrija antes de seguir:", file=sys.stderr)
        for cod, nome, i, _, msg in novos:
            print(f"  livro/{nome}:{i}  {cod}  {msg}", file=sys.stderr)
        return 2
    res = checar(*ler_atual(), original)
    erros = [r for r in res if r[0].startswith("E-")]
    avisos = [r for r in res if r[0].startswith("A-")]
    for cod, nome, i, txt, msg in erros + (avisos if "--avisos" in sys.argv else []):
        print(f"{nome}:{i}  {cod}  {msg}" + (f"  | {txt[:70]}" if txt else ""))
    resumo = {}
    for r in avisos: resumo[r[0]] = resumo.get(r[0], 0) + 1
    print(f"\n{len(erros)} erro(s), {len(avisos)} aviso(s)" + (f": {resumo}" if resumo else ""))
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
