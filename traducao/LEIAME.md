# Tradução do UESRPG 3e (v4) para português

Tradução do PDF `fontes/pdf/UESRPG 3e v4 - Rules Compendium.pdf` (255 págs., fora do git), mantendo o visual (fundo, artes, tabelas, títulos). Este é o único projeto ativo nesta pasta.

## Pastas

- `pt/`: **a tradução**, um `pNNN.pt.txt` por página. É aqui que se edita.
- `extraido/`: o que o extrator gera a partir do PDF (`pNNN.en.txt` com o inglês, `pNNN.json` com a geometria). Não editar.
- `scripts/`: `extrair.py`, `aplicar.py` e a fonte EB Garamond.
- `glossario.md`: os termos de regra.
- Saída (fora do git): `dist/traducao/UESRPG-PT.pdf`, o livro inteiro, e `dist/traducao/conferir/pNNN.png`.

## Fluxo (3 passos)

1. **Extrair:** `python traducao/scripts/extrair.py 71 95` gera `extraido/pNNN.en.txt` e `pNNN.json`. O `.en.txt` tem uma unidade por cabeçalho `@@ id tipo`. Trocar o intervalo pelo trecho a traduzir.
2. **Traduzir:** escrever `pt/pNNN.pt.txt` com **os mesmos cabeçalhos** `@@ id tipo` e o texto em português.
   - Marcação: `**negrito**`, `*itálico*`, `{termo em vermelho}`; manter a do original.
   - Termos de regra: sempre os do `glossario.md`. Termo novo entra no glossário.
   - Título igual ao original (nome de raça, de lugar) fica com a fonte original da página.
   - Célula de tabela é estreita: preferir forma curta (ex.: "Pen. em Testes").
3. **Aplicar:** `python traducao/scripts/aplicar.py 71 95` monta **o livro inteiro** em `dist/traducao/UESRPG-PT.pdf` (páginas sem tradução saem em inglês) e gera o PNG das páginas 71 a 95 em `dist/traducao/conferir/`. Sem números, gera o PNG de todas as traduzidas. Avisa a unidade que encolheu (<90%) ou não coube: conferir no PNG. A geração pode levar alguns minutos.

Rodar o extrator de novo é seguro enquanto ele não mudar: os ids saem iguais. Se o extrator mudar, comparar os `.en.txt` antes e depois.

Dependência: `pip install pymupdf`.

## Tipos de unidade

- `par`: parágrafo (linhas reagrupadas). `item`: item de lista; itens seguidos viram uma lista só no PDF.
- `titulo`: título (fonte Jubilee do original; no PDF vira EB Garamond negrito vermelho).
- `centro`: linha única centrada (legenda de tabela, citação, fragmento de célula de várias linhas).
- `celula`: célula de tabela. Alinhamento por coluna (3+ células com o mesmo x = à esquerda); largura limitada pelas vizinhas.
- Linhas só de números ficam intactas (valores de tabela).
- Capitular: a letra grande fica no lugar; as palavras que cabem ao lado dela são encaixadas por busca binária.
- Unidade que não aparece no `.pt.txt` fica intacta, com a fonte original (ex.: nomes nos Créditos).
- Quebra de linha dentro de uma unidade vira `<br>` (ex.: nome que fica sozinho embaixo do parágrafo).
- Texto branco no original (capa, cabeçalho de tabela em faixa escura) continua branco.
- Asterisco literal (notas "*", "**", "***"): escrever `\*` no `.pt.txt`, senão vira itálico/negrito.
- Página só de nomes (págs. 58 e 59): gerada por script, trocando só os rótulos.

## Como o extrator reconhece as coisas

- Tabela: faixa de cabeçalho preenchida (altura < 20pt) ou área com 3+ filetes horizontais; também linha com spans muito espaçados.
- Na p63, o cabeçalho duplo e as linhas altas da tabela de graus recebem limites próprios. A extração dessa página foi refeita e a tradução remapeada; a extração das páginas anteriores permanece igual.
- Na p114, as tabelas de Pânico e Horror são divididas por linha para que cada efeito caiba em sua faixa. A extração e os ids dessa página foram refeitos.
- Parágrafo novo: espaço vertical > 3pt, marcador `•`, ou início da linha a mais de 30pt do da anterior (coluna de tabela sem filetes).

## Armadilhas já resolvidas (não repetir)

- O PDF só embute as letras usadas em inglês (sem á, ã, ç...): a fonte original (Adobe Garamond Pro) não serve. Usa **EB Garamond** (OFL) em `scripts/fontes/`.
- `insert_htmlbox`: não usar o seletor CSS `*` (quebra o cálculo de tamanho); `float` não funciona.
- Retângulo de altura zero (filete) não entra em união nem intersecção no PyMuPDF: somar `(0, -0.5, 0, 0.5)`.
- `areas[i] |= f` dentro de `for a in areas` não altera a lista.
- Grifo de link: removido numa 2ª passada de redação (`LINE_ART_REMOVE_IF_TOUCHED`) só sobre os grifos, para não apagar filetes e fundos de tabela.
- `&nbsp;` não funciona no `.pt.txt` (o `&` é escapado): usar o caractere de espaço fixo (U+00A0).
- Salvar com `subset_fonts()` + `garbage=4, deflate=True` (sem isso, 30 MB por página).
- As caixas de títulos consecutivos podem se sobrepor. Ao apagar o inglês, recortar a área de remoção para preservar títulos que permanecem no original, como os nomes de raça nas págs. 88 a 91.

## Estado

- Texto traduzido: págs. 1 e 3 a 254, totalizando 253 das 255 páginas. As págs. 2 e 255 não contêm conteúdo a traduzir.
- PNGs das páginas 62 a 70 conferidos visualmente. A tabela da p63 foi corrigida; sua célula de Estilo de Combate usa 81% do tamanho original e continua legível.
- PNGs das páginas 71 a 95 conferidos visualmente, sem avisos de texto encolhido ou que não coube. Tabela da p72 ajustada e títulos preservados nas págs. 88 a 91.
- Sumário (págs. 7 a 9) traduzido e conferido visualmente com números de página preservados.
- PNGs do Capítulo 5 conferidos visualmente; tabelas e trechos estreitos ajustados.
- PNGs das páginas 125 a 166 conferidos visualmente, sem avisos de texto encolhido ou que não coube. As tabelas de reações adversas das páginas 156 a 160 foram divididas por linha durante a aplicação para manter os efeitos alinhados.
- As páginas 167 a 254 foram traduzidas localmente. As tabelas das páginas 196, 236, 237 e 244 a 253 (exceto 248) são reconstruídas por linha durante a aplicação.
- A versão final do livro está em `dist/traducao/UESRPG-PT-final.pdf`, com 255 páginas. Os PDFs e PNGs em `dist/` ficam fora do Git.
- As páginas 200 a 254 e o sumário foram conferidos por imagens de contato; as tabelas de referência, após reconstrução, também foram renderizadas e conferidas individualmente. As páginas 167 a 199 e trechos anteriores foram conferidos durante cada etapa da tradução.
