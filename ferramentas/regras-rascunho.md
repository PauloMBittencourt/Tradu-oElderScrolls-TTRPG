# Regras do harness

Lista viva: cresce com as correções do autor. Base técnica: `ferramentas/homebrewery-v3.md`. Erros e avisos abaixo estão implementados em `ferramentas/checar.py` (12/11/2026), com teste em `ferramentas/test_checar.py`. O hook trava só erros novos em relação ao último commit.

## Regras do autor

- **R0. Toda alteração segue as regras do Homebrewery.** Qualquer mudança em `livro/` é conferida contra `ferramentas/homebrewery-v3.md` antes de ser mostrada ao autor. O que der para automatizar vira checagem no `checar.py`; o resto é conferido por leitura (e, na Fase 3, pelo print renderizado).
- **R1. Todo fato de lore precisa de fonte.** Toda afirmação de lore nova ou alterada em `livro/` (nome, data, lugar, evento, personagem, divindade, facção) é conferida na UESP: primeiro o namespace `Lore:`, depois as páginas dos jogos (`Skyrim:`, `Oblivion:`, `Morrowind:`, `Online:`). Ao propor o bloco, mostro o link de cada afirmação. O que contradiz a UESP, não tem fonte ou se passa depois de 4E 201 só entra marcado com `^A^` e com o aval do autor. Quando a UESP registra versões contraditórias (Lorkhan, Tiber Septim), o livro pode escolher uma, sem apresentá-la como verdade única. Não vale para diagramação, ortografia nem regras de Pathfinder.
  - Acesso: a página da UESP bloqueia leitor automático (403); usar a API do wiki, que devolve o texto com as referências aos livros do jogo: `https://en.uesp.net/w/api.php?action=parse&page=Lore:Red_Year&prop=wikitext&format=json&formatversion=2` (busca: `action=query&list=search&srsearch=...`).
  - Texto antigo (Cap. 2, Cap. 3 do original) nunca foi conferido: revisão à parte, capítulo por capítulo, quando o autor pedir.

## Erros (travam a edição)

- `|` em título `#` a `####` (fonte MrEaves desenha "1"). Os 6 títulos de capítulo já foram corrigidos para `—`.
- Quebra de linha perdida: linha que tinha 2 espaços no fim no último commit e perdeu (Edit/Write apagam os espaços que escrevem). Use `\` no fim.
- BOM no início do arquivo.
- Abertura `{{` inválida: espaço ou aspas simples nas tags, conteúdo na mesma linha sem fechar.
- `}}` com qualquer coisa depois, inclusive espaço.
- `{{` e `}}` desbalanceados no arquivo.
- `\page` ou `\column` com espaço ou sobra na linha.
- Mais de um `\column` na mesma página (3ª coluna).
- `#` em página de raça (com `{{featclass`).
- URL de imagem do `Homebrewry MD.txt` original que sumiu do livro.
- Arquivo de capítulo que não termina em `\page`.
- `<div>`, `<span>` ou `<a>` sem fechar.
- Classe inexistente no tema 5ePHB e no `estilo.css`. Hoje: `{{desc` (11x no Cap. 3; deveria ser `{{descriptive`).

## Avisos (não travam)

- Nome em inglês solto fora de `^T^(...)`. Hoje: 105.
- Grafia variante (Martelfeira, Malhocaido...). Hoje: 2.
- Termo traduzido que nunca recebe `^T^`. Hoje: 0.
- Quebra de linha simples (sem linha em branco, sem dois espaços e sem `\` no fim). Hoje: 13.
- `#` no meio de página (atravessa as colunas e rebalanceia).
- Variável `[nome]:`, ícone `:nome:` ou `^` colado em `|` de tabela por acidente.

## Conferência visual (`node ferramentas/conferir.mjs`)

- TRANSBORDO (erro): linha de texto fora da folha, à direita (3ª coluna) ou abaixo.
- MASCARA (aviso): linha de texto sobre a área de uma imagem `imageMask`; a máscara desbota nas bordas, então conferir no print.
- Substitui a ideia de contar linhas por coluna: o renderizado mede de verdade.
