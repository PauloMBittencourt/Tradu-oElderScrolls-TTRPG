"""Monta somente as páginas concluídas do restante do livro."""

import re
from pathlib import Path
from preencher_cap6 import FIXOS, PADRAO, RAIZ

MAPA = RAIZ / "restante_traducao.txt"
CELULAS = {
    "Magic": "Mágica", "**Medium**": "**Média**", "**Light**": "**Leve**",
    "**Heavy**": "**Pesada**", "**Super-Heavy**": "**Superpesada**",
    "**Type**": "**Tipo**", "**Price**": "**Preço**", "**Cost**": "**Custo**",
    "**Attributes**": "**Atributos**", "**Effect**": "**Efeito**",
    "**Rules**": "**Regras**", "**ENC**": "**ENC**", "**EL**": "**NE**",
    "**Qualities**": "**Qualidades**", "**Quality**": "**Qualidade**",
    "**Slashing**": "**Cortante**", "**Splitting**": "**Fendente**",
    "**Crushing**": "**Esmagamento**", "**Spell Level**": "**Nível do Feitiço**",
    "**[Spell Str.]**": "**[Força]**", "**Level:**": "**Nível:**",
    "**Cost:**": "**Custo:**", "**Dam**": "**Dano**",
    "**H**": "**Mãos**", "**Dam Mod**": "**Mod. Dano**",
    "**Enchant Lvl**": "**Nível Enc.**", "**Price Mod**": "**Mod. Preço**",
    "**Difficulty**": "**Dificuldade**", "**Char**": "**Car.**",
    "**Proficiencies**": "**Proficiências**", "**Level**": "**Nível**",
    "**Name**": "**Nome**", "**Result**": "**Resultado**",
    "1H": "1 mão", "2H": "2 mãos", "1.5H": "1½ mão",
    "Str": "For", "End": "Res", "Ag": "Agi", "Int": "Int",
    "Wp": "Von", "Prc": "Per", "Prs": "Pre", "SP": "PVg",
    "HP": "PV", "MP": "PM", "AP": "PA", "IR": "RI",
    "WT": "LF", "Luck": "Sorte", "Med": "Médio", "13m": "13 m",
    "Hit Points": "PV", "Morale": "Moral", "Std.": "Padrão",
    "Large": "Grande", "15m": "15 m", "12m": "12 m",
    "Combat": "Combate", "Knowledge": "Conhecimento", "Social": "Social",
    "Physical": "Físico", "Size": "Tamanho", "Speed": "Velocidade",
    "Evade": "Esquiva", "Observe": "Observar", "Stealth": "Furtividade",
    "Attack": "Ataque", "Upkeep, Potion, Instant": "Manutenção, Poção, Instantâneo",
    "Inferior": "Inferior", "Superior": "Superior", "Common": "Comum",
    "No change": "Sem alteração", "White": "Branca",
    "Chitin": "Quitina", "Moonstone": "Pedra da Lua",
    "Orichalcum": "Oricalco", "Malachite": "Malaquita",
    "Ebony": "Ébano", "Dragonbone": "Osso de Dragão",
    "Iron": "Ferro", "Silver": "Prata", "Steel": "Aço",
    "Adamantium": "Adamantino", "Daedric": "Daédrico",
    "Sabre": "Sabre", "Dai-Katana": "Dai-Katana", "Tanto": "Tanto",
    "Katana": "Katana", "Wakizashi": "Wakizashi", "Cestus": "Cestus",
    "Dwemer": "Dwemer", "Stalhrim": "Stalhrim", "Stahlrim": "Stalhrim",
    "10/day": "10/dia", "40/day": "40/dia",
    "Guar": "Guar", "Silt Strider": "Silt Strider",
    "**Rough Cost**": "**Custo estimado**",
    "**Spell Level/Duration Mod**": "**Nível/Mod. Duração**",
    "**Price:**": "**Preço:**", "**Material**": "**Material**",
    "**Willpower**": "**Vontade**",
    "**Item Quality**": "**Qualidade**", "**Profile Changes**": "**Mudança no Perfil**",
    "Increases weight class by one step.": "Aumenta a classe de peso em 1 grau.",
    "Decreases weight class by one step.": "Reduz a classe de peso em 1 grau.",
    "**AR**": "**RA**", "**Magic AR**": "**RA Mágica**",
    "**ENC/Piece (Suit)**": "**ENC/Peça (Traje)**",
    "**Price/Location (Suit)**": "**Preço/Local (Traje)**",
    "**BR**": "**RB**", "**(1/2 value base)**": "**(½ do valor básico)**",
    "Partial": "Parcial", "Full": "Completa", "Leather": "Couro",
    "Netch Leather": "Couro de Netch", "Fur": "Pele",
    "Hide": "Couro Cru", "Mithril": "Mithril",
    "Dragonscale": "Escamas de Dragão", "Padded": "Acolchoada",
    "Shield": "Escudo", "limb": "memb.", "body": "corpo",
    "fire": "fogo", "frost": "gelo", "shock": "choque", "magic": "magia",
}

TERMOS = {
    "Great Sword": "Montante", "Longsword": "Espada Longa",
    "Broadsword": "Espada Larga", "Scimitar": "Cimitarra",
    "Shortsword": "Espada Curta", "Rapier": "Florete", "Dagger": "Adaga",
    "Great Axe": "Machado Grande", "Battle Axe": "Machado de Batalha",
    "War Axe": "Machado de Guerra", "Hand Axe": "Machado de Mão",
    "Great Flail": "Mangual Grande", "Warhammer": "Martelo de Guerra",
    "Halberd": "Alabarda", "Pike": "Pique", "Lance": "Lança de Montaria",
    "Spear": "Lança", "Trident": "Tridente", "Quarterstaff": "Bordão",
    "Javelin": "Azagaia", "Parrying Dagger": "Adaga de Aparar",
    "War Talons": "Garras de Guerra", "Hook Sword": "Espada-Gancho",
    "Bill Hook": "Foice de Gancho", "Maul": "Marreta", "Mace": "Maça",
    "Flail": "Mangual", "Sabre": "Sabre", "Cestus": "Cestus",
    "Dai-Katana": "Dai-Katana", "Wakizashi": "Wakizashi",
    "Katana": "Katana", "Tanto": "Tanto",
    "Arbalest": "Arbalesta", "Crossbow": "Besta", "Longbow": "Arco Longo",
    "Shortbow": "Arco Curto", "Throwing Star/Dart": "Estrela/Dardo de Arremesso",
    "Net": "Rede", "Bola": "Boleadeira", "Sling": "Funda",
    "Leather Straps": "Tiras de Couro", "Netch L. Straps": "Tiras de Netch",
    "Dreugh Hide": "Couro de Dreugh", "Bonemold": "Osso Moldado",
    "Stalhrim": "Stalhrim", "Wood": "Madeira", "Bone": "Osso",
    "Cloth": "Tecido", "Hemp": "Cânhamo", "Silk": "Seda",
    "Dueling Weapon": "Duelo", "Exploit Weakness": "Explorar Fraqueza",
    "Shield-Splitter": "Quebra-Escudos", "Shield Splitter": "Quebra-Escudos",
    "Hand to Hand": "Corpo a Corpo", "Thrown": "Arremesso",
    "Slashing": "Cortante", "Splitting": "Fendente",
    "Crushing": "Esmagamento", "Concussive": "Concussiva",
    "Unwieldy": "Desajeitada", "Impaling": "Empaladora",
    "Mounted": "Montada", "Hooked": "Gancho",
    "Complex": "Complexa", "Reload": "Recarga",
    "Snare": "Laço", "Entangling": "Enredante",
    "Small": "Pequena", "Silvered": "Prateada",
    "Runed": "Rúnica", "Focus": "Foco",
    "Magic": "Mágica", "Range": "Alcance", "Reach": "Alcance",
    "Price": "Preço", "Type": "Tipo", "Dam": "Dano", "EL": "NE",
    "Qualities": "Qualidades", "Enchant Lvl": "Nível Enc.",
    "Price Mod": "Mod. Preço", "Dam Mod": "Mod. Dano",
    "Exotic Weapons": "Armas Exóticas", "Uses Nat. Weapon": "Usa Arma Natural",
    "**Total**": "**Total**", "**Price Per Day**": "**Preço/dia**",
    "**Price per Day**": "**Preço/dia**",
    "Squalid": "Miserável", "Poor": "Pobre", "Modest": "Modesto",
    "Comfortable": "Confortável", "Wealthy": "Rico",
    "Aristocratic": "Aristocrático", "Free": "Grátis",
    "Ale": "Cerveja", "Meat": "Carne", "Wine": "Vinho",
    "Bread": "Pão", "Cheese": "Queijo", "mug": "caneca",
    "gallon": "galão", "serving": "porção", "common": "comum",
    "pitcher": "jarra", "fine": "fino", "bottle": "garrafa",
    "loaf": "pão", "hunk": "pedaço",
    "Errand Runner": "Mensageiro", "Courier": "Estafeta",
    "Post": "Correio", "letter": "carta", "box": "caixa",
    "province crossed": "província cruzada", "per task": "por tarefa",
    "per 5 kilometers": "por 5 km", "Uncomfortable": "Desconfortável",
    "Transport": "Transporte", "land or sea": "terra ou mar",
    "w/food": "com comida", "Slave": "Escravo",
    "Laborers": "Trabalhadores", "Servants": "Servos",
    "Thugs": "Capangas", "enforcers": "brutamontes",
    "thieves": "ladrões", "Guard": "Guarda", "sentries": "sentinelas",
    "town militia": "milícia", "Ranger": "Patrulheiro",
    "scout": "batedor", "guide": "guia",
    "Craftsmen": "Artesãos", "smith": "ferreiro", "tailor": "alfaiate",
    "jeweler": "joalheiro", "Apprentice": "Aprendiz",
    "spellcaster": "conjurador", "alchemist": "alquimista",
    "enchanter": "encantador", "Mercenary": "Mercenário",
    "professional soldier": "soldado profissional",
    "Scribe/Clerk": "Escriba/Funcionário", "lawyer": "advogado",
    "bureaucrat": "burocrata", "Mage": "Mago",
    "Abacus": "Ábaco", "Backpack": "Mochila", "Bedroll": "Saco de Dormir",
    "Blanket": "Cobertor", "Bottle": "Garrafa",
    "Caltrops": "Estrepes", "Candle": "Vela", "Case": "Estojo",
    "Chain": "Corrente", "Chalk": "Giz", "Chest": "Baú",
    "Crowbar": "Pé de Cabra", "Flask": "Frasco",
    "Grappling Hook": "Gancho de Escalada",
    "Hammer/Saw/Mallet/Chisel": "Martelo/Serra/Maço/Cinzel",
    "Holy Symbol": "Símbolo Sagrado", "Hourglass": "Ampulheta",
    "Hunting Trap": "Armadilha de Caça", "Ink Pen": "Pena",
    "Ink": "Tinta", "Iron Spike": "Prego de Ferro",
    "Jug": "Jarro", "Ladder": "Escada", "Lantern": "Lanterna",
    "Lock": "Fechadura", "Magnifying Glass": "Lupa",
    "Manacles": "Algemas", "Mirror": "Espelho",
    "Oil": "Óleo", "Paper": "Papel", "Parchment": "Pergaminho",
    "Pick": "Picareta", "Pole": "Vara", "Pot": "Panela",
    "Pouch": "Bolsa", "Quiver": "Aljava", "Rations": "Rações",
    "Rope": "Corda", "Scale": "Balança", "Shovel": "Pá",
    "Spyglass": "Luneta", "Survival Kit": "Kit de Sobrevivência",
    "Tent": "Tenda", "Torch": "Tocha", "Vial": "Ampola",
    "Water-skin": "Odre", "Whistle": "Apito",
    "Alchemist": "Alquimista", "Smithy": "Forja",
    "Delicate Craft": "Ofício Delicado", "Simple Craft": "Ofício Simples",
    "Thief": "Ladrão", "Cooking": "Cozinha",
    "small": "pequeno", "large": "grande", "holds": "comporta",
    "glass": "vidro", "bag of": "saco com", "map/scroll": "mapa/pergaminho",
    "meters": "metros", "piece": "unidade", "rope": "corda",
    "bullseye": "direcional", "hooded": "com tampa",
    "per success threshold": "por limiar de sucesso",
    "10 sheets": "10 folhas", "miner": "mineiro",
    "30 arrows/bolts": "30 flechas/virotes", "2 days": "2 dias",
    "hempen": "cânhamo", "silk": "seda", "merchant": "mercador",
    "tinderbox": "pederneira", "knife": "faca", "etc": "etc.",
    "per person": "por pessoa", "includes oil": "inclui óleo",
    "1 potion": "1 poção", "2 liters": "2 litros",
    "Field": "Campo", "Lab": "Laboratório",
    "max depth 4 ingredients": "ingredientes até Prof. 4",
    "cartographer": "cartógrafo", "potter": "oleiro",
    "carpenter": "carpinteiro", "lockpicks": "gazuas",
    "probes": "sondas", "travel": "viagem",
    "Dice": "Dados", "Game Set": "Jogo", "Deck of Cards": "Baralho",
    "Tickets to local Event": "Ingresso para evento local",
    "Book": "Livro", "Lute/Harp": "Alaúde/Harpa",
    "Drum": "Tambor", "Flute": "Flauta", "Horn": "Trompa",
    "Clothes": "Roupas", "Robes": "Vestes",
    "Gemstone": "Gema", "Flawless": "Perfeita",
    "Ring": "Anel", "Necklace/Amulet": "Colar/Amuleto",
    "simple": "simples", "jeweled": "com joias",
    "extravagant": "extravagante", "Cow": "Vaca",
    "Horse": "Cavalo", "draft": "de carga", "riding": "de montaria",
    "war": "de guerra", "Chicken": "Galinha", "Pig": "Porco",
    "Sheep": "Ovelha", "Hovel/Shack": "Casebre/Barraco",
    "Cabin/Cottage": "Cabana/Chalé", "Apartment": "Apartamento",
    "House": "Casa", "Villa/Mansion": "Vila/Mansão",
    "Estate": "Propriedade", "Cart": "Carroça",
    "Wagon": "Vagão", "Rowboat": "Barco a Remo",
    "Sailboat": "Veleiro", "Ship": "Navio",
    "Warship": "Navio de Guerra",
}
TERMOS.update({k: v for k, v in CELULAS.items() if not k.startswith("**") and len(k) > 2})

def traduz_celula(ingles):
    s = ingles
    for en, pt in sorted(TERMOS.items(), key=lambda pair: len(pair[0]), reverse=True):
        s = re.sub(r"(?<!\w)" + re.escape(en) + r"(?!\w)", pt, s)
    s = re.sub(r"(\d+(?:\.\d+)?) x (?:Price|Preço)",
               lambda m: m[1].replace(".", ",") + " × Preço", s)
    s = re.sub(r"(\d+(?:\.\d+)?) x P$",
               lambda m: m[1].replace(".", ",") + " × P", s)
    s = re.sub(r"\+(\d+)m all ranges", r"+\1 m todos alc.", s)
    return s if s != ingles else None

def main():
    texto = MAPA.read_text(encoding="utf-8") if MAPA.exists() else ""
    mapa = {(int(p), int(i)): v.strip() for p, i, v in re.findall(
        r"(?ms)^@@ (\d+):(\d+)\n(.*?)(?=^@@ |\Z)", texto
    )}
    faltas = []
    prontas = []
    for p in range(167, 256):
        origem = (RAIZ / "extraido" / f"p{p:03}.en.txt").read_text(encoding="utf-8")
        unidades = []
        faltam = []
        for m in PADRAO.finditer(origem):
            i, tipo, ingles = int(m[1]), m[2], m[3].strip()
            if (p, i) in mapa:
                pt = mapa[(p, i)]
            elif p in (236, 237):
                # As tabelas são reconstruídas linha a linha em aplicar.py.
                pt = ingles
            elif ingles in CELULAS and tipo == "celula":
                pt = CELULAS[ingles]
            elif ingles in FIXOS and tipo in ("celula", "centro"):
                pt = FIXOS[ingles]
            elif tipo == "celula" and p in range(173, 188) and (pt := traduz_celula(ingles)):
                pass
            elif re.fullmatch(r"[\d\s+\-d/,.%()]+", ingles):
                pt = ingles
            elif tipo == "celula" and re.fullmatch(r"\d+(?:-\d+)?m|\*+", ingles):
                pt = ingles
            else:
                faltam.append(i)
                continue
            unidades.append(f"@@ {i} {tipo}\n{pt}")
        if faltam:
            faltas.append((p, len(faltam)))
        elif unidades:
            (RAIZ / "pt" / f"p{p:03}.pt.txt").write_text("\n\n".join(unidades) + "\n", encoding="utf-8")
            prontas.append(p)
    print("Prontas:", prontas)
    print("Pendentes:", faltas)

if __name__ == "__main__":
    main()
