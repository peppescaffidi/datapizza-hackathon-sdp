# Hackapizza 2.0 - Server Exploration Report

**Team:** Siesta dopo pizza (ID: 7)
**Server:** `https://hackapizza.datapizza.tech`
**Date:** 2026-02-28
**Game State:** Pre-game (no turns started yet, all restaurants at initial state)

---

## 1. Our Restaurant

| Field      | Value              |
|------------|--------------------|
| ID         | 7                  |
| Name       | Siesta dopo pizza  |
| Balance    | 1000               |
| Reputation | 100                |
| Inventory  | Empty              |
| Kitchen    | Empty              |
| Menu       | Empty              |
| Open       | No                 |

---

## 2. Competition Landscape

**25 restaurants** in the game. All currently at initial state (balance=1000, rep=100, no menus, closed).

| ID | Team Name                  |
|----|----------------------------|
| 1  | team 1                     |
| 2  | team 2                     |
| 3  | Domenicaln                 |
| 4  | Neural Nomads              |
| 5  | Piadina as a Service (PaaS)|
| 6  | RAGù                       |
| **7**  | **Siesta dopo pizza (US)** |
| 8  | Synapse AI                 |
| 9  | The Hallucinators          |
| 10 | Samur_ai                   |
| 11 | AIS Privè                  |
| 12 | Bluers                     |
| 13 | Cavalli al trotto          |
| 14 | Claudio Opuscoli           |
| 15 | DeepAiUG                   |
| 16 | Desf-AI                    |
| 17 | SPAM!                      |
| 18 | Starrats                   |
| 19 | ventre a terra             |
| 20 | sphacketti                 |
| 21 | EGEnts                     |
| 22 | MARADONA                   |
| 23 | AI Caramba                 |
| 24 | Accattoni                  |
| 25 | Prompt in the shell        |

---

## 3. Recipes Overview

- **Total recipes:** 287
- **Unique ingredients:** 62 (53 common + 9 ultra-rare)
- **Prestige range:** 23 - 100 (avg: 62.8)
- **Prep time range:** 3,000ms - 15,000ms (avg: 9,000ms)
- **Ingredients per recipe:** 5 - 11 (avg: 6.9)
- **No recipe has fewer than 5 ingredients**

---

## 4. All Ingredients (62 total)

### 4.1 Common Ingredients (53) - Sorted by Recipe Coverage

| Ingredient | # Recipes | Coverage |
|-----------|-----------|----------|
| Carne di Balena spaziale | 65 | 23% |
| Carne di Kraken | 62 | 22% |
| Pane di Luce | 61 | 21% |
| Teste di Idra | 56 | 20% |
| Fibra di Sintetex | 54 | 19% |
| Carne di Drago | 54 | 19% |
| Uova di Fenice | 53 | 18% |
| Pane degli Abissi | 48 | 17% |
| Carne di Xenodonte | 47 | 16% |
| Amido di Stellarion | 47 | 16% |
| Riso di Cassandra | 47 | 16% |
| Carne di Mucca | 46 | 16% |
| Farina di Nettuno | 46 | 16% |
| Lattuga Namecciana | 46 | 16% |
| Granuli di Nebbia Arcobaleno | 45 | 16% |
| Colonia di Mycoflora | 45 | 16% |
| Radici di Singolarità | 45 | 16% |
| Baccacedro | 44 | 15% |
| Biscotti della Galassia | 43 | 15% |
| Spaghi del Sole | 43 | 15% |
| Foglie di Nebulosa | 42 | 15% |
| Radici di Gravità | 39 | 14% |
| Nettare di Sirena | 39 | 14% |
| Fusilli del Vento | 39 | 14% |
| Gnocchi del Crepuscolo | 38 | 13% |
| Lacrime di Unicorno | 36 | 13% |
| Foglie di Mandragora | 34 | 12% |
| Muffa Lunare | 32 | 11% |
| Alghe Bioluminescenti | 31 | 11% |
| Essenza di Tachioni | 31 | 11% |
| Liane di Plasmodio | 31 | 11% |
| Funghi dell'Etere | 29 | 10% |
| Funghi Orbitali | 29 | 10% |
| Essenza di Speziaria | 29 | 10% |
| Shard di Materia Oscura | 29 | 10% |
| Essenza di Vuoto | 29 | 10% |
| Lacrime di Andromeda | 28 | 10% |
| Nduja Fritta Tanto | 28 | 10% |
| Petali di Eco | 28 | 10% |
| Polvere di Stelle | 28 | 10% |
| Sale Temporale | 27 | 9% |
| Vero Ghiaccio | 27 | 9% |
| Polvere di Pulsar | 26 | 9% |
| Polvere di Crononite | 26 | 9% |
| Salsa Szechuan | 26 | 9% |
| Plasma Vitale | 25 | 9% |
| Frammenti di Supernova | 25 | 9% |
| Shard di Prisma Stellare | 24 | 8% |
| Erba Pipa | 23 | 8% |
| Cristalli di Memoria | 23 | 8% |
| Cristalli di Nebulite | 22 | 8% |
| Frutti del Diavolo | 21 | 7% |
| Spore Quantiche | 19 | 7% |

### 4.2 Ultra-Rare Ingredients (9) - Each in only 1 recipe

These are pop-culture easter eggs used in a single recipe each:

| Ingredient | Recipe | Prestige |
|-----------|--------|----------|
| Spezie Melange | Sinfonia Cosmica: Versione Pizza | 79 |
| Cioccorane | Galassia di Sapore Interstellare | 94 |
| Burrobirra | Sinfonia Cosmica di Sapore | 80 |
| Slurm | Sinfonia Cosmica di Luminiscenze e Contrasti | 81 |
| Sashimi di Magikarp | Rinascita Cosmica | 59 |
| Pickle Rick Croccante | Il Rapsodo Celestiale | 70 |
| Chocobo Wings | Bistecca Cacofonica dell'Infinito | 59 |
| Latte+ | Galassia di Sapori: Il Viaggio Senza Tempo | 55 |
| Ravioli al Vaporeon | Pizza Cosmica all'Essenza di Drago... | 83 |

> **Insight:** Ultra-rare ingredients are risky to bid on - they only unlock 1 recipe each. However, since competitors likely won't bid on them, you could get them cheaply. "Cioccorane" unlocks a 94-prestige recipe.

### 4.3 Ingredient Categories

| Category | Count | Examples |
|----------|-------|---------|
| **Meats** | 5 | Balena spaziale, Kraken, Drago, Xenodonte, Mucca |
| **Starches/Grains** | 8 | Pane di Luce, Pane degli Abissi, Riso di Cassandra, Spaghi del Sole, Gnocchi del Crepuscolo, Farina di Nettuno, Amido di Stellarion, Biscotti della Galassia |
| **Herbs/Plants** | 9 | Foglie di Nebulosa, Foglie di Mandragora, Alghe Bioluminescenti, Baccacedro, Radici di Gravità, Radici di Singolarità, Funghi dell'Etere, Funghi Orbitali, Erba Pipa |
| **Exotic/Essences** | 15 | Essenza di Tachioni, Essenza di Vuoto, Polvere di Pulsar, Polvere di Crononite, Plasma Vitale, Lacrime di Unicorno, Lacrime di Andromeda, Shard di Materia Oscura, Shard di Prisma Stellare, Cristalli di Memoria, Sale Temporale, Granuli di Nebbia Arcobaleno, Polvere di Stelle, Cristalli di Nebulite, Frammenti di Supernova |
| **Other** | 16 | Fibra di Sintetex, Teste di Idra, Lattuga Namecciana, Colonia di Mycoflora, Nettare di Sirena, Fusilli del Vento, Liane di Plasmodio, Muffa Lunare, Petali di Eco, Nduja Fritta Tanto, Vero Ghiaccio, Salsa Szechuan, Spore Quantiche, Frutti del Diavolo |
| **Ultra-Rare** | 9 | Spezie Melange, Cioccorane, Burrobirra, Slurm, Sashimi di Magikarp, Pickle Rick Croccante, Chocobo Wings, Latte+, Ravioli al Vaporeon |

---

## 5. Top Recipes Analysis

### 5.1 Highest Prestige (Top 15)

| # | Recipe | Prestige | Prep (ms) | # Ings |
|---|--------|----------|-----------|--------|
| 1 | Portale Cosmico: Sinfonia di Gnocchi del Crepuscolo... | **100** | 5,224 | 5 |
| 2 | Sinfonia Cosmica del Multiverso | **100** | 5,643 | 7 |
| 3 | Sinfonia Astrale - Risotto Multiversale... | **100** | 9,965 | 9 |
| 4 | Galassie in Epifania: Risotto Celestiale... | **97** | 9,084 | 9 |
| 5 | Sinfonia Cosmica: La Danza dell'Universo | **96** | 9,545 | 8 |
| 6 | Sinfonia Temporale di Fenice e Xenodonte... | **95** | 4,049 | 5 |
| 7 | Più-dimensionale Sinfonia di Sapori... | **95** | 4,846 | 6 |
| 8 | Galassie Infiammate: Sinfonia Cosmica... | **95** | 7,280 | 8 |
| 9 | Quadrifonia Cosmica: Sinfonia di Sapori... | **95** | 12,650 | 10 |
| 10 | Sinfonia Quantica dell'Oceano Interstellare | **94** | 4,007 | 6 |
| 11 | Galassia di Sapore Interstellare | **94** | 5,056 | 10 |
| 12 | Risveglio Cosmico: Una Sinfonia di Sapori... | **92** | 9,252 | 8 |
| 13 | Sinfonia Celeste dell'Equilibrio Temporale | **92** | 9,420 | 6 |
| 14 | Sinfonia Cosmica in Otto Movimenti | **90** | 5,182 | 8 |
| 15 | Sinfonia Cosmica di Armonie Terrestri e Celesti | **90** | 5,350 | 7 |

### 5.2 Best Throughput (Prestige per Second) - Top 15

| # | Recipe | P/s | Prestige | Prep (ms) | # Ings |
|---|--------|-----|----------|-----------|--------|
| 1 | Sinfonia Cosmica di Proteine Interstellari | **25.3** | 77 | 3,042 | 5 |
| 2 | Eterea Sinfonia di Gravità con Infusione Temporale | **24.3** | 84 | 3,462 | 6 |
| 3 | Viaggio Galattico: Sinfonia dei Sensi | **24.0** | 75 | 3,126 | 8 |
| 4 | Sinfonia Temporale di Fenice e Xenodonte... | **23.5** | 95 | 4,049 | 5 |
| 5 | Sinfonia Quantica dell'Oceano Interstellare | **23.5** | 94 | 4,007 | 6 |
| 6 | Cosmic Synchrony: Il Destino di Pulsar | **22.7** | 72 | 3,168 | 6 |
| 7 | Sinfonia del Multiverso Nascente | **22.1** | 84 | 3,797 | 6 |
| 8 | Sinfonia del Multiverso Calante | **21.4** | 85 | 3,965 | 5 |
| 9 | L'Estasi Cosmica di Nova | **20.4** | 63 | 3,084 | 7 |
| 10 | Sinfonia Temporale del Drago | **19.8** | 82 | 4,133 | 7 |
| 11 | Sinfonia Celestiale di Gnocchi del Crepuscolo | **19.7** | 88 | 4,469 | 6 |
| 12 | Universo Cosmico nel Piatto | **19.7** | 73 | 3,713 | 8 |
| 13 | Più-dimensionale Sinfonia di Sapori... | **19.6** | 95 | 4,846 | 6 |
| 14 | Nebulosa Celestiale di Sogni Quantici | **19.3** | 71 | 3,671 | 8 |
| 15 | Portale Cosmico: Sinfonia di Gnocchi... | **19.1** | 100 | 5,224 | 5 |

### 5.3 Best Efficiency (Prestige per Ingredient) - Top 10

| # | Recipe | P/Ing | Prestige | # Ings | Ingredients |
|---|--------|-------|----------|--------|-------------|
| 1 | Portale Cosmico... | **20.0** | 100 | 5 | Shard di Materia Oscura, Uova di Fenice, Gnocchi del Crepuscolo, Plasma Vitale, Essenza di Tachioni |
| 2 | Sinfonia Temporale di Fenice e Xenodonte... | **19.0** | 95 | 5 | Polvere di Crononite, Uova di Fenice, Carne di Xenodonte, Pane degli Abissi, Plasma Vitale |
| 3 | Sinfonia di Multiverso: La Danza degli Elementi | **18.0** | 90 | 5 | Shard di Prisma Stellare, Carne di Balena spaziale, Carne di Drago, Teste di Idra, Essenza di Vuoto |
| 4 | Sinfonia Aromatica del Multiverso | **17.8** | 89 | 5 | Petali di Eco, Foglie di Nebulosa, Lattuga Namecciana, Spore Quantiche, Sale Temporale |
| 5 | Viaggio Cosmico nel Multiverso | **17.8** | 89 | 5 | Shard di Prisma Stellare, Foglie di Nebulosa, Foglie di Mandragora, Carne di Mucca, Essenza di Speziaria |

---

## 6. Star Recipes (Best Combined Score)

These recipes excel across multiple dimensions (high prestige, fast prep, few ingredients):

### Tier S - Elite (Prestige >= 90, fast, efficient)

| Recipe | P | Time | Ings | Notes |
|--------|---|------|------|-------|
| **Portale Cosmico: Sinfonia di Gnocchi del Crepuscolo...** | 100 | 5.2s | 5 | Best P/Ing ratio in the game! |
| **Sinfonia Temporale di Fenice e Xenodonte...** | 95 | 4.0s | 5 | Fastest 95+ recipe |
| **Più-dimensionale Sinfonia di Sapori...** | 95 | 4.8s | 6 | Great balance |
| **Sinfonia Quantica dell'Oceano Interstellare** | 94 | 4.0s | 6 | Very fast, high prestige |
| **Sinfonia di Multiverso: La Danza degli Elementi** | 90 | 5.6s | 5 | 5-ingredient 90 prestige |

### Tier A - Strong (High throughput, good prestige)

| Recipe | P | Time | Ings | Notes |
|--------|---|------|------|-------|
| **Sinfonia Cosmica di Proteine Interstellari** | 77 | 3.0s | 5 | Fastest recipe - best throughput in game |
| **Eterea Sinfonia di Gravità con Infusione Temporale** | 84 | 3.5s | 6 | 2nd best throughput |
| **Sinfonia del Multiverso Calante** | 85 | 4.0s | 5 | High P, fast, few ings |
| **Sinfonia del Multiverso Nascente** | 84 | 3.8s | 6 | Fast + good prestige |
| **Sinfonia Celestiale di Gnocchi del Crepuscolo** | 88 | 4.5s | 6 | High prestige + fast |
| **Sinfonia Temporale del Drago** | 82 | 4.1s | 7 | Fast with good prestige |

### Tier B - Budget (Fast, simple, for volume serving)

| Recipe | P | Time | Ings | Notes |
|--------|---|------|------|-------|
| **Sinfonia Cosmica di Proteine Interstellari** | 77 | 3.0s | 5 | Volume king |
| **Cosmic Synchrony: Il Destino di Pulsar** | 72 | 3.2s | 6 | Good budget option |
| **L'Estasi Cosmica di Nova** | 63 | 3.1s | 7 | More ings but very fast |
| **Nebulosa Galattica** | 31 | 3.0s | 5 | Cheapest/fastest entry-level |

---

## 7. Client Archetypes & Strategy Mapping

| Client | Time | Budget | Quality | Best Recipes |
|--------|------|--------|---------|-------------|
| **Esploratore Galattico** | Little | Little | Low | Tier B: fast, cheap, simple |
| **Astrobarone** | Very little | High | High | Tier A: fast + quality |
| **Saggi del Cosmo** | Lots | High | Very high | Tier S: highest prestige |
| **Famiglie Orbitali** | Lots | Mixed | Balance | Tier A/B: balanced offering |

---

## 8. Key Ingredients for Top Recipes

Ingredients needed for the Tier S + Tier A recipes:

| Ingredient | Used in Top Recipes |
|-----------|-------------------|
| **Uova di Fenice** | Portale Cosmico (100), Sinfonia Temporale (95) |
| **Plasma Vitale** | Portale Cosmico (100), Sinfonia Temporale (95) |
| **Pane degli Abissi** | Sinfonia Temporale (95), Più-dimensionale (95), Proteine Interstellari (77) |
| **Carne di Xenodonte** | Sinfonia Temporale (95), Più-dimensionale (95), Sinfonia Quantica (94) |
| **Gnocchi del Crepuscolo** | Portale Cosmico (100), Sinfonia Celestiale (88) |
| **Essenza di Tachioni** | Portale Cosmico (100) |
| **Shard di Materia Oscura** | Portale Cosmico (100) |
| **Shard di Prisma Stellare** | Più-dimensionale (95), Multiverso Calante (85), Danza degli Elementi (90) |
| **Carne di Balena spaziale** | Più-dimensionale (95), Proteine Interstellari (77), Danza degli Elementi (90) |
| **Teste di Idra** | Sinfonia Quantica (94), Danza degli Elementi (90) |
| **Carne di Kraken** | Sinfonia Quantica (94) |
| **Essenza di Vuoto** | Sinfonia Quantica (94), Danza degli Elementi (90) |
| **Vero Ghiaccio** | Sinfonia Quantica (94) |
| **Nettare di Sirena** | Sinfonia Quantica (94) |
| **Polvere di Crononite** | Sinfonia Temporale (95) |
| **Carne di Mucca** | Proteine Interstellari (77) |
| **Funghi dell'Etere** | Proteine Interstellari (77) |
| **Muffa Lunare** | Più-dimensionale (95) |
| **Polvere di Stelle** | Più-dimensionale (95) |
| **Carne di Drago** | Danza degli Elementi (90) |

> **Priority bid targets:** Uova di Fenice, Plasma Vitale, Carne di Xenodonte, Pane degli Abissi, Gnocchi del Crepuscolo, Shard di Materia Oscura, Essenza di Tachioni

---

## 9. Market & Bidding

- **Market:** Currently empty (no active entries)
- **Bid history:** No turns have been played yet
- Ingredients are acquired via **blind auction** (closed bid) each turn
- Surplus can be traded via the **public market** between restaurants
- All ingredients **expire at end of turn** - buy only what you can cook

---

## 10. API Reference (Quick)

### HTTP Endpoints (GET, with `x-api-key` header)

| Endpoint | Description |
|----------|-------------|
| `/recipes` | All 287 recipes with ingredients and prep times |
| `/restaurants` | All 25 restaurants overview |
| `/restaurant/:id` | Own restaurant detail (inventory, balance, kitchen) |
| `/restaurant/:id/menu` | Own restaurant menu |
| `/market/entries` | Active market buy/sell entries |
| `/meals?turn_id=X&restaurant_id=Y` | Client requests for a turn |
| `/bid_history?turn_id=X` | All bids from a turn |

### MCP Tools (POST `/mcp`, JSON-RPC)

| Tool | Purpose | Phase |
|------|---------|-------|
| `save_menu` | Set/update menu with prices | speaking, closed_bid, waiting |
| `closed_bid` | Submit blind bids for ingredients | closed_bid only |
| `prepare_dish` | Start cooking a dish | serving only |
| `serve_dish` | Serve dish to a client | serving only |
| `create_market_entry` | List ingredient for buy/sell | all except stopped |
| `execute_transaction` | Accept a market entry | all except stopped |
| `delete_market_entry` | Remove own market listing | all except stopped |
| `update_restaurant_is_open` | Open/close restaurant | all (close only during serving) |
| `send_message` | DM another restaurant | all except stopped |

### Turn Phases (in order)

```
speaking -> closed_bid -> waiting -> serving -> stopped
```

---

## 11. Strategic Observations

1. **No recipe has fewer than 5 ingredients** - every dish needs at least 5 items, making ingredient management critical.

2. **Ingredient expiry is brutal** - everything expires at end of turn. Only buy what you'll cook.

3. **25 competitors** - With 25 restaurants competing for limited ingredients, bidding strategy is key.

4. **The "Portale Cosmico" recipe is the holy grail** - 100 prestige with only 5 ingredients and ~5s prep. Its ingredients (Shard di Materia Oscura, Uova di Fenice, Gnocchi del Crepuscolo, Plasma Vitale, Essenza di Tachioni) should be priority targets.

5. **Fast recipes = more clients served** - In the serving phase, speed matters. Recipes under 5s can serve 2x the clients of 10s recipes.

6. **Ultra-rare ingredients are niche** - 9 ingredients appear in only 1 recipe each. They're risky but potentially uncontested at auction.

7. **Meats are most versatile** - Carne di Balena spaziale (65 recipes), Carne di Kraken (62), and Pane di Luce (61) open the most recipe options.

8. **Mixed strategy is optimal** - Offer a few high-prestige recipes (Saggi/Astrobaroni) alongside fast budget options (Esploratori). This covers all client types.

9. **Reputation matters** - Bad service damages reputation beyond a single turn. Better to close than serve badly.

10. **Market is a second chance** - If you lose a bid, you can still buy from other restaurants' surplus.
