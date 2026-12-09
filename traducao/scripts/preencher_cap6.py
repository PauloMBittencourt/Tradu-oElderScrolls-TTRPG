"""Monta os arquivos de tradução do capítulo 6 a partir do mapa revisado."""

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MAPA = RAIZ / "cap6_traducao.txt"
PADRAO = re.compile(r"(?ms)^@@ (\d+) (\w+)\n(.*?)(?=^@@ |\Z)")

FIXOS = {
    "**Level:**": "**Nível:**",
    "**Cost:**": "**Custo:**",
    "**[Spell Str]**": "**[Força]**",
    "**Result**": "**Resultado**",
    "**Effect**": "**Efeito**",
    "**Type**": "**Tipo**",
    "**Price**": "**Preço**",
    "**Level**": "**Nível**",
    "**Cost**": "**Custo**",
    "**Name**": "**Nome**",
    "**Damage**": "**Dano**",
    "**Strength**": "**Força**",
    "**Depth**": "**Profundidade**",
    "**DoS**": "**GS**",
    "**Ingredients Used**": "**Ingredientes usados**",
    "**Poisons**": "**Venenos**",
    "**Minor Effects**": "**Efeitos menores**",
    "**Soul Types**": "**Tipos de alma**",
    "**Max. Soul Energy**": "**Energ. máx. da alma**",
    "**Types of Soul Gems**": "**Tipos de gemas da alma**",
    "**Strike Enchantments**": "**Encantamentos de golpe**",
    "**Total Spell Level(s)**": "**Nível total de feitiços**",
    "**Minimum Soul Energy**": "**Energia mínima da alma**",
    "**Soul Energy and Enchant Levels**": "**Energia da alma e níveis de encantamento**",
    "**Alchemical Ingredients (any school)**": "**Ingredientes alquímicos (qualquer escola)**",
    "**Ingredient Gathering (Quality)**": "**Coleta de ingredientes (qualidade)**",
    "**Maximum Result (any school)**": "**Resultado máximo (qualquer escola)**",
    "White": "Branca", "Black": "Negra", "Any": "Qualquer",
    "Common": "Comum", "Ubiquitous": "Onipresente", "Plentiful": "Abundante",
    "Uncommon": "Incomum", "Rare": "Raro", "Very Rare": "Muito raro",
    "Extremely Rare": "Extremamente raro", "Legendary": "Lendário",
    "Puny": "Ínf.", "Tiny": "Mín.", "Small": "Peq.",
    "Std.": "Padr.", "Lrg.": "Grd.", "Huge": "Enor.", "Mass.": "Mac.",
    "Petty": "Ínfima", "Lesser": "Menor", "Greater": "Maior", "Grand": "Grandiosa",
    "**Cost:** 16": "**Custo:** 16", "**Cost:** 13": "**Custo:** 13",
    "**Cost:** 11": "**Custo:** 11", "**Cost:** 9": "**Custo:** 9",
    "**Cost:** 6": "**Custo:** 6", "**Cost:** 2": "**Custo:** 2",
}

def main():
    texto = MAPA.read_text(encoding="utf-8") if MAPA.exists() else ""
    mapa = {(int(p), int(i)): v.strip() for p, i, v in re.findall(
        r"(?ms)^@@ (\d+):(\d+)\n(.*?)(?=^@@ |\Z)", texto
    )}
    faltam = []
    for p in range(135, 167):
        origem = (RAIZ / "extraido" / f"p{p:03}.en.txt").read_text(encoding="utf-8")
        unidades = []
        for m in PADRAO.finditer(origem):
            i, tipo, ingles = int(m[1]), m[2], m[3].strip()
            chave = (p, i)
            if chave in mapa:
                pt = mapa[chave]
            elif ingles in FIXOS:
                pt = FIXOS[ingles]
            elif re.fullmatch(r"[\d\s+\-d/,.%()]+", ingles):
                pt = ingles
            elif re.fullmatch(r"[\d\s+xSLY]+", ingles):
                pt = ingles.replace("SL", "NF").replace(" x ", " × ")
            else:
                faltam.append(chave)
                continue
            unidades.append(f"@@ {i} {tipo}\n{pt}")
        (RAIZ / "pt" / f"p{p:03}.pt.txt").write_text("\n\n".join(unidades) + "\n", encoding="utf-8")
    print(f"Faltam {len(faltam)} unidades:", " ".join(f"{p}:{i}" for p, i in faltam))

if __name__ == "__main__":
    main()
