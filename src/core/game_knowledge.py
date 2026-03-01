"""
Game Knowledge Base — dati statici su ricette tier, ingredienti prioritari,
mappatura clienti. Caricato una volta, mai modificato.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ── Tier Recipes (pre-classificate dal PLAN) ─────────────────────────────────

@dataclass(frozen=True)
class TierRecipe:
    name: str
    prestige: int
    prep_time_ms: int
    num_ingredients: int
    ingredients: tuple[str, ...]
    tier: str  # "S", "A", "B"


TIER_S: list[TierRecipe] = [
    TierRecipe(
        "Portale Cosmico: Sinfonia di Gnocchi del Crepuscolo",
        100, 5224, 5,
        ("Shard di Materia Oscura", "Uova di Fenice",
         "Gnocchi del Crepuscolo", "Plasma Vitale", "Essenza di Tachioni"),
        "S",
    ),
    TierRecipe(
        "Sinfonia Temporale di Fenice e Xenodonte",
        95, 4049, 5,
        ("Polvere di Crononite", "Uova di Fenice",
         "Carne di Xenodonte", "Pane degli Abissi", "Plasma Vitale"),
        "S",
    ),
    TierRecipe(
        "Più-dimensionale Sinfonia di Sapori",
        95, 4846, 6,
        ("Shard di Prisma Stellare", "Carne di Balena spaziale",
         "Pane degli Abissi", "Muffa Lunare", "Polvere di Stelle",
         "Carne di Xenodonte"),
        "S",
    ),
    TierRecipe(
        "Sinfonia Quantica dell'Oceano Interstellare",
        94, 4007, 6,
        ("Carne di Kraken", "Carne di Xenodonte", "Teste di Idra",
         "Essenza di Vuoto", "Vero Ghiaccio", "Nettare di Sirena"),
        "S",
    ),
    TierRecipe(
        "Sinfonia di Multiverso: La Danza degli Elementi",
        90, 5600, 5,
        ("Shard di Prisma Stellare", "Carne di Balena spaziale",
         "Carne di Drago", "Teste di Idra", "Essenza di Vuoto"),
        "S",
    ),
]

TIER_A: list[TierRecipe] = [
    TierRecipe(
        "Sinfonia Cosmica di Proteine Interstellari",
        77, 3042, 5,
        ("Carne di Balena spaziale", "Pane degli Abissi",
         "Carne di Mucca", "Funghi dell'Etere", "Carne di Xenodonte"),
        "A",
    ),
    TierRecipe(
        "Eterea Sinfonia di Gravità con Infusione Temporale",
        84, 3462, 6,
        ("Radici di Gravità", "Essenza di Tachioni", "Polvere di Crononite",
         "Foglie di Nebulosa", "Amido di Stellarion", "Sale Temporale"),
        "A",
    ),
    TierRecipe(
        "Sinfonia del Multiverso Calante",
        85, 3965, 5,
        ("Shard di Prisma Stellare", "Foglie di Nebulosa",
         "Carne di Drago", "Polvere di Stelle", "Essenza di Vuoto"),
        "A",
    ),
    TierRecipe(
        "Sinfonia del Multiverso Nascente",
        84, 3797, 6,
        ("Shard di Prisma Stellare", "Carne di Balena spaziale",
         "Foglie di Nebulosa", "Muffa Lunare", "Polvere di Stelle",
         "Essenza di Vuoto"),
        "A",
    ),
    TierRecipe(
        "Sinfonia Celestiale di Gnocchi del Crepuscolo",
        88, 4469, 6,
        ("Gnocchi del Crepuscolo", "Uova di Fenice", "Plasma Vitale",
         "Foglie di Nebulosa", "Carne di Drago", "Essenza di Tachioni"),
        "A",
    ),
    TierRecipe(
        "Sinfonia Temporale del Drago",
        82, 4133, 7,
        ("Carne di Drago", "Polvere di Crononite", "Essenza di Tachioni",
         "Teste di Idra", "Foglie di Nebulosa", "Radici di Gravità",
         "Sale Temporale"),
        "A",
    ),
]

TIER_B: list[TierRecipe] = [
    TierRecipe(
        "Cosmic Synchrony: Il Destino di Pulsar",
        72, 3168, 6,
        ("Polvere di Pulsar", "Carne di Kraken", "Fibra di Sintetex",
         "Riso di Cassandra", "Baccacedro", "Nettare di Sirena"),
        "B",
    ),
    TierRecipe(
        "L'Estasi Cosmica di Nova",
        63, 3084, 7,
        ("Frammenti di Supernova", "Carne di Balena spaziale",
         "Lattuga Namecciana", "Pane di Luce", "Colonia di Mycoflora",
         "Biscotti della Galassia", "Radici di Singolarità"),
        "B",
    ),
    TierRecipe(
        "Nebulosa Galattica",
        31, 3000, 5,
        ("Granuli di Nebbia Arcobaleno", "Lattuga Namecciana",
         "Farina di Nettuno", "Carne di Mucca", "Fibra di Sintetex"),
        "B",
    ),
]

ALL_TIER_RECIPES: list[TierRecipe] = TIER_S + TIER_A + TIER_B

# ── Quick lookup: nome ricetta tier → TierRecipe ─────────────────────────────
TIER_RECIPE_BY_NAME: dict[str, TierRecipe] = {r.name: r for r in ALL_TIER_RECIPES}

# ── Ingredienti prioritari per bidding ────────────────────────────────────────

INGREDIENT_PRIORITY: dict[str, str] = {
    "Uova di Fenice": "CRITICA",
    "Plasma Vitale": "CRITICA",
    "Carne di Xenodonte": "CRITICA",
    "Pane degli Abissi": "CRITICA",
    "Gnocchi del Crepuscolo": "ALTA",
    "Essenza di Tachioni": "ALTA",
    "Shard di Materia Oscura": "ALTA",
    "Shard di Prisma Stellare": "ALTA",
    "Carne di Balena spaziale": "MEDIA",
    "Teste di Idra": "MEDIA",
    "Essenza di Vuoto": "MEDIA",
    "Carne di Kraken": "MEDIA",
}

# ── Mappatura tipo cliente → strategia selezione piatto ───────────────────────

CLIENT_TYPE_KEYWORDS: dict[str, list[str]] = {
    "esploratore": ["esploratore", "galattico", "explorer", "fretta", "veloce", "quick"],
    "astrobarone": ["astrobarone", "barone", "ricco", "lusso", "premium", "esclusivo", "nobile"],
    "saggio": ["saggio", "saggi", "cosmo", "sapienza", "wise", "maestro", "raffinato", "eccellenza"],
    "famiglia": ["famiglia", "famiglie", "orbitale", "bambini", "gruppo", "tutti"],
}

# Tier preference per tipo cliente
CLIENT_TIER_PREFERENCE: dict[str, list[str]] = {
    "esploratore": ["B", "A"],     # Veloci, economiche
    "astrobarone": ["A", "S"],     # Veloci + qualità
    "saggio": ["S", "A"],          # Massimo prestigio
    "famiglia": ["A", "B"],        # Mix equilibrato
    "unknown": ["A", "S", "B"],    # Default: max revenue
}
