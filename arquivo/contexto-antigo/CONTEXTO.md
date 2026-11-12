# Contexto do Projeto – TES Guia de Campanha (Pathfinder 1e)

Cole ou anexe este arquivo no início de uma nova conversa.

## Objetivo
Cenário de Campanha de The Elder Scrolls, **em um único livro**, para Pathfinder 1ª Edição, em português, no formato Homebrewery. O estilo imita um livro licenciado: layout de *Inner Sea World Guide* e *Forgotten Realms D20*, e a cobertura de assuntos do Livro Básico, da Introdução até a Magia.

## Regras de trabalho combinadas
- Os **nomes traduzidos** (Ventálva, Orlacéu, Malhocaído, Tempesmanto…) são escolha do autor e **ficam**. Padrão: `Nome^T^(Original)`.
- É **Cenário de Campanha**: o jogador já tem o Livro Básico. **Não repetir** regras do sistema (Como Jogar, dados, Glossário, Exemplo de jogo). Só o que muda ou é novo em Tamriel.
- O Livro Básico serve só para saber **o que um livro completo cobre**, e não para copiar texto.
- Layout: seguir os livros de Cenário de Campanha. Para o Inner Sea, o autor vai tentar achar uma versão com texto, porque o PDF em `Fontes` é só imagem.
- Trabalhar **passo a passo**, mostrando cada bloco antes de aplicar.
- Cuidado com **quebras de linha** (no Homebrewery é preciso linha em branco) e com **estourar a página** (`\page`).
- Marcações do autor: `^A^(Adaptação)` e `Traduçãoᵀ(Original)`.

## Arquivos
- `Homebrewry MD.txt` e `Homebrewry CSS.txt`: **originais** (intactos).
- `Homebrewry MD - Reestruturado.txt`: nova ordem de capítulos aplicada (19 capítulos, 3 partes). **Está desatualizada**: ver pendências.
- `Homebrewry CSS - Refatorado.txt`: CSS sem redundância, com os mesmos nomes de classe. Ainda não foi adotado.
- `Fontes/`: PDFs de referência. Texto extraído em `...brain\<id>\scratch\*.txt`. O Inner Sea não tem texto (só imagem).
- `reestruturacao_capitulos.md` (pasta brain): auditoria e a proposta de 19 capítulos.

## Estado atual (atualizado 04/11)
- Estrutura **v2**, no padrão do *Inner Sea World Guide* (PDF novo, com texto, em Fontes/), já aplicada em Homebrewry MD - Reestruturado.txt. A versão antiga de 19 capítulos ficou salva em ... (v1 19 caps).txt.
- Ordem: Introdução, 1 Raças, 2 Tamriel (História, Províncias, Grandes Poderes), 3 Religião, 4 A Vida em Tamriel, 5 Facções, 6 Aventureiros (Classes, Magia e Magicka, Prestígio, Talentos, Equipamento, Magias, Itens), 7 Monstros, Apêndice. Sem "Partes".
- Introdução: só tem blocos "a escrever" (abertura narrada, A Região de Tamriel) mais as convenções do autor (Adaptação, Tradução, Regra de Ouro). A abertura será escrita **junto** com o autor.
- Capítulos novos são blocos "Em construção". Texto do autor não foi alterado, só movido.

## Pendências
- Escrever junto: abertura narrada e "A Região de Tamriel" (modelo: Inner Sea págs. 5–8).
- Decisões em aberto: Magicka como capítulo próprio ou seção? Quantas páginas por província?
- Cap. 1 (Raças): corrigir listas de nomes (Imperiais repetem "Severa"), padronizar a grafia (Malhocaído) e revisar atributos (Bosmer, Dunmer, Orsimer, Bretões).
- Cap. 6: classes sem mecânica real (Magicka, grimório, Cartulário, Fiadeiros, Slayer do Pacto Verde).
- Cap. 3: tirar a repetição entre Aedra e Daedra.
- Decidir se o CSS refatorado entra no projeto.