# Homebrewery V3: regras reais do renderizador

Lido direto do código-fonte em 12/11/2026: repositório `naturalcrit/homebrewery` (commit `0dd7d6e`, 03/11/2026), pacote `marked-hbfm` 1.0.3 (o renderizador V3), tema `themes/V3/5ePHB` sobre `Blank`, `welcome_msg.md` e `faq.md`. Atenção: nas regex do site, `\w` é só ASCII (sem acento).

## Páginas e colunas

- O texto é cortado em páginas por `^\page$` (aceita `\pagebreak` e `\page {classe,estilo}` para estilizar a página). Espaço antes ou depois na linha = não quebra.
- `\column` (ou `\columnbreak`) precisa ser a linha inteira, sem espaço. Vira `<div class='columnSplit'>`.
- O site acrescenta sozinho um `\column` invisível no fim de cada página (emula `column-fill:auto`). Por isso um `\column` manual já usa a 2ª coluna, e um segundo `\column` manda o resto para a 3ª coluna, fora da folha.
- O texto não flui para a próxima página (limite do CSS). Página cheia demais = 3ª coluna invisível.
- `{{wide}}` e `#` (h1, que é `column-span: all`) atravessam as duas colunas e fazem as colunas voltarem a ser balanceadas (`column-fill:balance`). Um `#` no meio de uma página calibrada desarruma tudo.
- FAQ oficial: o mesmo navegador renderiza com diferença de pixels entre máquinas; deixar folga de 1 a 2 linhas no fim de cada coluna.

## Blocos `{{ }}` (div)

- Abertura: `{{` + tags, sozinha na linha (pode ter espaço antes e no fim). Tags separadas por vírgula **sem espaço**: palavra solta = classe, `#nome` = id, `chave:valor` = estilo CSS, `chave=valor` = atributo HTML.
- Valor com espaço só entre aspas duplas: `{{font-family:"trebuchet ms"`. Espaço fora de aspas, aspas simples, `=`, `{` ou `}` invalidam a abertura e o bloco vira texto.
- Fechamento: `}}` sozinho na linha. Pode ter espaço antes, **não pode ter nada depois** (nem espaço).
- Precisa de pelo menos uma linha de conteúdo entre a abertura e o fechamento. Blocos podem ser aninhados.
- Classe que não existe no tema nem no CSS do autor não dá erro: o bloco só fica sem estilo.

## Spans `{{ }}` (na linha)

- `{{classe,estilo:valor Texto}}`: o primeiro espaço fora de aspas separa as tags do conteúdo. Ex.: `{{footnote CAPÍTULO 1}}`, `{{pageNumber,auto}}`, `{{banner HOMEBREW}}`.

## Injeção `{ }`

- Chaves simples logo depois de um elemento aplicam id, classe ou estilo a ele. Mesmas regras de tags (sem espaço, aspas duplas para valor com espaço).
- Elemento de linha (imagem, *itálico*): a injeção fica na mesma linha, pode ter espaço antes. Ex.: `![x](url) {width:300px}`.
- Elemento de bloco (título, parágrafo): a injeção vai na linha seguinte, sozinha.
- Não funciona em tabelas.

## Outras sintaxes do V3 (cuidado ao escrever prosa)

- `:` sozinho na linha = um espaço vertical; `::` = dois, e assim por diante.
- `Termo :: definição` = lista de definição (recuo pendente).
- `^texto^` = sobrescrito, `^^texto^^` = subscrito. É isso que faz `^T^` e `^A^` funcionarem.
- Linha que começa com `[nome]:` define uma variável; `$[nome]` usa. Não escrever isso por acidente.
- `:nome_do_icone:` vira ícone (FontAwesome, dados, game-icons). Evitar `:palavra:` colada.
- Tabelas: `||` no fim de uma célula = mescla colunas; `^` colado antes de `|` = mescla linhas. Em célula de tabela, deixar espaço entre `^A^` e o `|`.
- Smartypants: `--` vira travessão curto, `---` vira travessão longo, aspas viram curvas. `---` ou `___` sozinho na linha = linha horizontal.
- Quebra de linha simples junta as linhas no mesmo parágrafo. Para quebrar sem parágrafo novo: dois espaços ou `\` no fim da linha (regra `br` do marked 15.0.12, versão travada no site: `^( {2,}|\\)\n(?!\s*$)`; não vale se a linha seguinte for em branco). Para parágrafo novo: linha em branco.
- HTML cru é aceito; o editor acusa `<div>`, `<span>` ou `<a>` sem fechar. `<div>` que envolve o bloco inteiro tem o markdown de dentro processado.
- Imagens precisam estar hospedadas online (link direto do Imgur).

## Tema 5ePHB (fontes)

- `#` a `####`: MrEavesRemake (é a fonte em que `|` sai como "1"). `#####`: ScalySansSmallCaps. Texto: BookInsanity/ScalySans.
- `{{footnote}}` usa a fonte do texto; o próprio exemplo oficial usa `{{footnote PART 1 | FANCINESS}}`.
- Capa (`frontCover`) e capa de parte (`partCover`): NodestoCapsCondensed.
- O parágrafo logo depois de um `#` ganha capitular (letra gigante, fonte SolberaImitation) e a 1ª linha em versalete. FAQ: as fontes foram feitas para inglês e podem não ter todo acento.
- Máscaras disponíveis: `imageMaskCorner1` a `37`, `imageMaskEdge1` a `8`, `imageMaskCenter1` a `16`. Manchas: `watercolor1` a `12`. Use `--offsetX`, `--offsetY`, `--rotation`, `--scaleX`, `--scaleY`.
