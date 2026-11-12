# Regras do harness: RASCUNHO (nada implementado)

Lista em construção com o autor. Nada aqui é regra valendo até ele aprovar. Base técnica: `ferramentas/homebrewery-v3.md`.

## Regras do autor

- **R0. Toda alteração segue as regras do Homebrewery.** Qualquer mudança em `livro/` é conferida contra `ferramentas/homebrewery-v3.md` antes de ser mostrada ao autor. O que der para automatizar vira checagem no `checar.py`; o resto é conferido por leitura (e, na Fase 3, pelo print renderizado).

## Candidatas: erros (travariam a edição)

- `|` em título `#` a `####` (fonte MrEaves desenha "1"). Hoje: 6 títulos de capítulo.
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

## Candidatas: avisos (não travam)

- Nome em inglês solto fora de `^T^(...)`. Hoje: 105.
- Grafia variante (Martelfeira, Malhocaido...). Hoje: 2.
- Termo traduzido que nunca recebe `^T^`. Hoje: 0.
- Quebra de linha simples (sem linha em branco e sem dois espaços no fim). Hoje: 35.
- `#` no meio de página (atravessa as colunas e rebalanceia).
- Variável `[nome]:`, ícone `:nome:` ou `^` colado em `|` de tabela por acidente.

## Fora (vai para a Fase 3)

- Contar linhas por coluna: só o print renderizado mede.
