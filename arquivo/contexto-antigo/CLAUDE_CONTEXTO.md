# Contexto Completo do Projeto — Guia de Campanha: The Elder Scrolls (Pathfinder 1e)

## 1. Visão Geral
- **Objetivo:** Criar um livro único de Cenário de Campanha (*Campaign Setting*) de *The Elder Scrolls* adaptado para **Pathfinder RPG 1ª Edição**, escrito em Português e diagramado no **Homebrewery V3**.
- **Referências Visuais e Estruturais:**
  - *Pathfinder Campaign Setting: The Inner Sea World Guide* (padrão de capítulos de cenário: Introdução, Raças, O Mundo/Províncias, Religião, Vida, Facções, Aventureiros/Classes/Magicka, Monstros).
  - *Forgotten Realms D20 — Cenário de Campanha* (volume único completo).
  - *Pathfinder RPG — Livro Básico* (referência de regras e estrutura de raças/classes).

## 2. Arquivos Principais do Projeto
Você deve anexar na seção **Contexto** do Projeto do Claude:
1. `Homebrewry MD.txt` (Arquivo original base do autor com 45 páginas e 2.109 linhas — contém todas as URLs de imagens, máscaras, caixas `featclass`, textos originais e tabelas).
2. `Homebrewry MD - Reestruturado V1.3.txt` (Versão mais recente trabalhada, onde as Páginas 2 e 3 foram ajustadas para incluir o trecho do *Ano Vermelho* corrigido pela UESP e evitar que o texto invada a arte `imageMaskCorner36` da Cidade Imperial).
3. `Homebrewry CSS.txt` e `Homebrewry CSS - Refatorado.txt` (Folha de estilos com `.featclass`, polígonos `shape-outside` para todas as 10 raças, 4 subraças Khajiit e 11 classes).

## 3. Mapa do Conteúdo Existente (no Original / V1.3)
- **Página 1:** Capa (`{{frontCover}}`, logo, título, banner HOMEBREW, arte de fundo).
- **Páginas 2 e 3:** Introdução, Observações (`^A^` e `^T^`), Resumo da 3ª e 4ª Era, Ano Vermelho (corrigido com a queda de *Baar Dau* e ascensão do Novo Templo/Reclamações), Grande Guerra, Concordato de Ouro-Branco, Guerra Civil em Orlacéu, O Draconato **Olarfknir** (Alto Rei em Marcha Branca), A Revolta das Orelhas Pontudas e Reinos Divididos (20 anos pós-Alduin). Contém 3 artes: banner `QuestMark_Cap1_01`, máscara `imageMaskCorner36` (Cidade Imperial), máscara `imageMaskCorner37` (Alduin) e `imgBosmerAmbush`.
- **Páginas 4 e 5:** Grandes Impérios e Independentes (Império, Domínio Aldmeri/Thalmor, Tempesmanto, Malhocaído com Predecessores e Coroas, Pântano Negro com An-Xileel, Ventálva com Casa Redoran). Contém símbolos de todas as facções posicionados com `position:absolute` ou `wrapLeft`/`wrapRight`.
- **Página 6:** Capa de Parte (`{{partCover}}` — Parte 1: Aventureiros e Sobreviventes).
- **Páginas 7 a 16:** As 10 Raças Jogáveis (Altmer, Bosmer, Dunmer, Bretões, Orsimer, Khajiit, Argonianos, Nórdicos, Redguards, Imperiais). Cada uma ocupa 1 página exata com lore em 2 colunas + caixa `{{featclass,wide}}` embaixo e imagem contornada por `shape-outside`.
- **Página 17:** Capa de Parte (`{{partCover}}` — Parte 2: Classes).
- **Páginas 18 a 21:** Classes e Magias (Conceito de Magicka sem divisão arcana/divina clássica, Conjuradores Divinos com *Cartulários*, Feiticeiros como baterias mágicas, e descrição/alterações de Bárbaro, Bardo/Fiadeiro, Clérigo, Druida da Promessa do Carvalho/Pacto Verde, Feiticeiro, Guerreiro, Ladino, Mago, Monge/Barbas-Cinzentas/Dançarinos-das-Garras, Paladino, Patrulheiro).
- **Páginas 22 a 24:** O Mundus / Províncias (Orlacéu, Alta Rocha, Malhocaído, Cyrodília, Ventálva, Ilha do Solstício, Pântano Negro, Fronteiras, Valenwood, Elsweyr).
- **Página 25:** Religião e Panteão (Conceito de Et'Ada, Aedra e Daedra, Earthbones).
- **Páginas 26 a 30:** Economia e Comércio (*Septim*, *Sancar* thalmor, escambo) e Facções/Guildas (Guilda dos Magos, Sínodo, Colégio dos Sussurros, Guilda dos Guerreiros, Os Companheiros, Guilda dos Ladrões, Irmandade das Sombras, Morag Tong, Colégio de Invernalia com o Arquimago Arno^A^, Baluarte do Alvorecer/Dawnguard, Vigília de Stendarr com Isran e a espada *Rompevício*^A^).
- **Páginas 31 a 41:** Capítulo de Divindades — Os Nove Divinos (Santa Alessia, Tabelas de Domínios de Pathfinder, e 1 página inteira dedicada a cada Divino com vitral: Akatosh, Arkay, Dibella, Kynareth, Mara, Julianos, Stendarr, Zenithar, Talos).
- **Páginas 42 e 43:** Os Príncipes Daedra (Tabela dos 16/17 Príncipes com alinhamentos e domínios, Replicação Nírmica, Daedras Menores, Reinos de Oblivion).
- **Página 44:** Magia e/ou Magicka (Magne Ge, Nove Coruscações, origem da Magicka, Artes Maiores e Especializadas).
- **Página 45:** Subtipos Khajiit (Cathay, Cathay-raht, Dagi, Dagi-raht, Ohmes, Ohmes-raht, Pahmar, Pahmar-raht, Suthay, Suthay-raht, Tojay, Tojay-raht, Juba/Mane).

## 4. Lista de Pendências e Correções Conhecidas (Para atacar passo a passo)
1. **Validar a Introdução e História (Páginas 2 e 3):** Garantir que o visual das páginas 2 e 3 no Homebrewery esteja 100% aprovado pelo autor antes de ir para a página 4.
2. **Unificar Geografia e Impérios:** A seção "Grandes Impérios" (págs. 4–5) e "O Mundus / Províncias" (págs. 22–24) falam das mesmas províncias sob ângulos complementares; decidir com o autor como organizá-las mantendo todas as imagens e símbolos.
3. **Revisão das Raças (Páginas 7 a 16 + Página 45):**
   - Integrar a página de Subtipos Khajiit (pág. 45) logo após a página principal dos Khajiit (pág. 12) e corrigir os dois rodapés duplicados no final dela.
   - Corrigir a lista de nomes femininos dos Imperiais (que repete "Severa" 13 vezes).
   - Revisar pequenos erros de digitação/atributos nos traços raciais (ex.: Bosmer diz "+2 Destreza, +2 Força: ágeis e perceptivos"; Dunmer tem bônus de Inteligência separado; Orsimer diz "menos de o ponto de vida"; Bretão tem RM 6 + nível).
4. **Padronização de Termos Traduzidos:** Padronizar onde ainda aparece em inglês solto (ex.: *Valenwood* -> *Valenverde*, *Elsweyr* -> *Alhure*, *Martelfeira/Malhocaido* -> *Malhocaído*, *Predecessores/Antepassados*).
5. **Unificar a Introdução de Religião:** A página 25 ("Religião e Panteão") e a página 31 ("Capítulo 5 - Divindades e Príncipes") explicam Aedra, Daedra e Oblivion duas vezes; fundir o melhor das duas sem perder conteúdo.
6. **Expansões Futuras:** Fichas individuais dos Príncipes Daédricos, mecânicas detalhadas de classes/arquétipos, equipamentos (Ébano, Vidro, Oricalco, Dwemer, Daédrico) e Bestiário de Tamriel.
