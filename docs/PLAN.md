# PLAN.md — Hackapizza 2.0: Sistema Agentico per il Multiverso Gastronomico

## Contesto

Hackapizza 2.0 è una competizione in cui ogni team gestisce un ristorante in un universo simulato. Il gioco procede a turni, ciascuno con 5 fasi: `speaking → closed_bid → waiting → serving → stopped`. L'obiettivo è massimizzare il saldo finale del ristorante attraverso acquisto intelligente di ingredienti, pricing strategico, servizio clienti accurato e gestione della reputazione.

**Team:** Siesta dopo pizza (ID: 7)
**Server:** `https://hackapizza.datapizza.tech`
**Saldo iniziale:** 1000 | **Reputazione iniziale:** 100
**Competitor:** 25 ristoranti totali, tutti partono da 1000/100
**Modello di inference:** `gpt-oss-120b`
**Framework obbligatorio:** `datapizza-ai`
**Principio guida:** Non over-ingegnerizzare. Dove un calcolo deterministico o un'ottimizzazione matematica basta, NON usare un LLM. L'LLM serve solo dove c'è ambiguità, linguaggio naturale, o decisioni strategiche complesse.

---

## 1. Architettura Generale

```
┌─────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR                          │
│   (Event Loop SSE + State Manager + Phase Dispatcher)    │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌───────────┐  ┌───────────┐  ┌─────────────────────┐ │
│  │  MEMORY   │  │  STATE    │  │  GAME KNOWLEDGE     │ │
│  │  STORE    │  │  SNAPSHOT │  │  (recipes, ings,    │ │
│  │ (dynamic) │  │ (live)    │  │   tiers) - STATIC   │ │
│  └───────────┘  └───────────┘  └─────────────────────┘ │
│                                                          │
│  Phase Handlers:                                         │
│  ┌──────────┐ ┌──────────┐ ┌────────┐ ┌──────────────┐ │
│  │ SPEAKING │ │CLOSED_BID│ │WAITING │ │   SERVING    │ │
│  │ Handler  │ │ Handler  │ │Handler │ │   Handler    │ │
│  └──────────┘ └──────────┘ └────────┘ └──────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### Componenti Core

| Componente | Tipo | Descrizione |
|---|---|---|
| **Orchestrator** | Codice puro (no LLM) | Event loop SSE, routing fasi, dispatch azioni |
| **State Manager** | Codice puro (no LLM) | Snapshot corrente: saldo, inventario, menu, reputazione, turno, fase |
| **Memory Store** | Codice puro (no LLM) | Storico turni, bid history, prezzi medi, comportamento competitor, messaggi ricevuti |
| **Game Knowledge** | Costante statica (no LLM) | 287 ricette, 62 ingredienti, tier ranking, ingredient-to-recipe index — caricato una volta all'avvio |

---

## 2. Game Knowledge Base (Dati Concreti)

### 2.1 Numeri Chiave del Gioco
- **287 ricette** disponibili, da 5 a 11 ingredienti ciascuna (media 6.9)
- **62 ingredienti** totali: 53 comuni + 9 ultra-rari (1 sola ricetta ciascuno)
- **Prestige range:** 23-100 (media 62.8)
- **Prep time range:** 3,000ms - 15,000ms (media 9,000ms)
- **Nessuna ricetta ha meno di 5 ingredienti**

### 2.2 Recipe Tiers — Le Ricette Target

Il sistema deve avere queste ricette pre-classificate in tier statici.

#### Tier S — Elite (Prestige ≥90, veloci, pochi ingredienti)

| Ricetta | Prestige | Tempo | Ings | Ingredienti |
|---------|----------|-------|------|-------------|
| **Portale Cosmico: Sinfonia di Gnocchi del Crepuscolo** | 100 | 5.2s | 5 | Shard di Materia Oscura, Uova di Fenice, Gnocchi del Crepuscolo, Plasma Vitale, Essenza di Tachioni |
| **Sinfonia Temporale di Fenice e Xenodonte** | 95 | 4.0s | 5 | Polvere di Crononite, Uova di Fenice, Carne di Xenodonte, Pane degli Abissi, Plasma Vitale |
| **Più-dimensionale Sinfonia di Sapori** | 95 | 4.8s | 6 | Shard di Prisma Stellare, Carne di Balena spaziale, Pane degli Abissi, Muffa Lunare, Polvere di Stelle, Carne di Xenodonte |
| **Sinfonia Quantica dell'Oceano Interstellare** | 94 | 4.0s | 6 | Carne di Kraken, Carne di Xenodonte, Teste di Idra, Essenza di Vuoto, Vero Ghiaccio, Nettare di Sirena |
| **Sinfonia di Multiverso: La Danza degli Elementi** | 90 | 5.6s | 5 | Shard di Prisma Stellare, Carne di Balena spaziale, Carne di Drago, Teste di Idra, Essenza di Vuoto |

#### Tier A — Strong (Alto throughput, buon prestigio)

| Ricetta | Prestige | Tempo | Ings |
|---------|----------|-------|------|
| **Sinfonia Cosmica di Proteine Interstellari** | 77 | 3.0s | 5 |
| **Eterea Sinfonia di Gravità con Infusione Temporale** | 84 | 3.5s | 6 |
| **Sinfonia del Multiverso Calante** | 85 | 4.0s | 5 |
| **Sinfonia del Multiverso Nascente** | 84 | 3.8s | 6 |
| **Sinfonia Celestiale di Gnocchi del Crepuscolo** | 88 | 4.5s | 6 |
| **Sinfonia Temporale del Drago** | 82 | 4.1s | 7 |

#### Tier B — Budget (Veloci, semplici, per volume)

| Ricetta | Prestige | Tempo | Ings |
|---------|----------|-------|------|
| **Sinfonia Cosmica di Proteine Interstellari** | 77 | 3.0s | 5 |
| **Cosmic Synchrony: Il Destino di Pulsar** | 72 | 3.2s | 6 |
| **L'Estasi Cosmica di Nova** | 63 | 3.1s | 7 |
| **Nebulosa Galattica** | 31 | 3.0s | 5 |

### 2.3 Mappatura Client → Tier

| Cliente | Tempo | Budget | Qualità | Ricette Target |
|---------|-------|--------|---------|----------------|
| **Esploratore Galattico** 🚀 | Poco | Poco | Bassa | Tier B: veloci, economiche |
| **Astrobarone** 💰 | Pochissimo | Alto | Alta | Tier A: veloci + qualità |
| **Saggi del Cosmo** 🔭 | Molto | Alto | Altissima | Tier S: massimo prestigio |
| **Famiglie Orbitali** 👨‍👩‍👧‍👦 | Molto | Misto | Equilibrata | Tier A/B mix |

### 2.4 Ingredienti Prioritari per Bidding

Ingredienti che aprono il maggior numero di ricette top:

| Ingrediente | Ricette Top Sbloccate | Priorità |
|-------------|----------------------|----------|
| **Uova di Fenice** | Portale Cosmico (100), Sinfonia Temporale (95) | 🔴 CRITICA |
| **Plasma Vitale** | Portale Cosmico (100), Sinfonia Temporale (95) | 🔴 CRITICA |
| **Carne di Xenodonte** | Sinfonia Temporale (95), Più-dimensionale (95), Sinfonia Quantica (94) | 🔴 CRITICA |
| **Pane degli Abissi** | Sinfonia Temporale (95), Più-dimensionale (95), Proteine (77) | 🔴 CRITICA |
| **Gnocchi del Crepuscolo** | Portale Cosmico (100), Sinfonia Celestiale (88) | 🟡 ALTA |
| **Essenza di Tachioni** | Portale Cosmico (100) | 🟡 ALTA |
| **Shard di Materia Oscura** | Portale Cosmico (100) | 🟡 ALTA |
| **Shard di Prisma Stellare** | Più-dimensionale (95), Multiverso Calante (85), Danza Elementi (90) | 🟡 ALTA |
| **Carne di Balena spaziale** | Più-dimensionale (95), Proteine (77), Danza Elementi (90) | 🟢 MEDIA |
| **Teste di Idra** | Sinfonia Quantica (94), Danza Elementi (90) | 🟢 MEDIA |
| **Essenza di Vuoto** | Sinfonia Quantica (94), Danza Elementi (90) | 🟢 MEDIA |
| **Carne di Kraken** | Sinfonia Quantica (94) | 🟢 MEDIA |

### 2.5 Ingredienti Ultra-Rari (opportunità low-competition)

| Ingrediente | Ricetta Esclusiva | Prestige |
|-------------|-------------------|----------|
| **Cioccorane** | Galassia di Sapore Interstellare | 94 |
| **Ravioli al Vaporeon** | Pizza Cosmica all'Essenza di Drago | 83 |
| **Slurm** | Sinfonia Cosmica di Luminiscenze | 81 |
| **Burrobirra** | Sinfonia Cosmica di Sapore | 80 |

> **Tattica:** Con 25 competitor, gli ultra-rari saranno probabilmente non contesi. Un bid basso potrebbe sbloccare ricette ad alto prestigio (specialmente Cioccorane → 94 prestige).

### 2.6 Recipe-Ingredient Index

All'avvio, costruire un **dizionario invertito** statico:
```python
# ingredient → [list of recipes that use it]
ingredient_to_recipes: Dict[str, List[Recipe]]

# recipe → [list of ingredients needed]
recipe_to_ingredients: Dict[str, List[str]]

# recipe → set of ingredients
recipe_ingredient_sets: Dict[str, Set[str]]
```

Questo permette in O(1) di rispondere a: "dato il mio inventario, quali ricette posso cucinare?"

---

## 3. Dettaglio per Fase

### 3.1 SPEAKING PHASE — Diplomazia e Intel

**Obiettivo:** Raccogliere informazioni, negoziare, preparare strategia.

**Agenti/Funzioni:**

| # | Nome | Tipo | Descrizione |
|---|---|---|---|
| 1 | `IntelCollector` | **Funzione pura** | GET `/restaurants`, GET `/market/entries`, GET `/bid_history`. Aggiorna lo State con stato competitor, mercato, storico |
| 2 | `StrategyAgent` | **LLM Agent** | Riceve: state + memory + game knowledge condensato. Decide: quali tier di ricette puntare questo turno, budget allocation bid (% saldo), pricing strategy. Output JSON strutturato |
| 3 | `DiplomacyAgent` | **LLM Agent** | Analizza messaggi ricevuti. Decide se/come rispondere. Può proporre scambi specifici basati su ingredienti surplus/mancanti. Tiene conto dello storico relazioni |
| 4 | `MenuPlanner` | **Funzione pura** | Seleziona ricette dal tier deciso da StrategyAgent. Calcola prezzi basati su: costo ingredienti stimato × markup target. Strategia mista: 2-3 ricette Tier S/A + 1-2 Tier B per coprire tutti i clienti |

**Azioni tool:**
- `save_menu` → menu preliminare (2-4 piatti misti tra tier)
- `send_message` → messaggi diplomatici
- `create_market_entry` → offerte preventive
- `update_restaurant_is_open` → aprire il ristorante

**Token budget:** ~1 chiamata LLM per StrategyAgent, ~0-2 per DiplomacyAgent.

---

### 3.2 CLOSED BID PHASE — Asta Ingredienti

**Obiettivo:** Acquisire ingredienti al miglior rapporto prezzo/utilità.

**Agenti/Funzioni:**

| # | Nome | Tipo | Descrizione |
|---|---|---|---|
| 1 | `BidOptimizer` | **Funzione pura (ottimizzazione)** | Algoritmo deterministico di allocazione budget |
| 2 | `BidValidator` | **Funzione pura** | Vincolo hard: `sum(bid×qty) ≤ saldo × 0.80` |

**Algoritmo BidOptimizer:**
```
INPUT: target_recipes (da StrategyAgent), budget (saldo × 0.80), bid_history

1. Per ogni target_recipe, calcola set ingredienti necessari
2. Unisci tutti gli ingredienti in un pool unico con quantità
3. Per ogni ingrediente nel pool:
   a. popularity = quante ricette lo usano (da Game Knowledge)
   b. competition_estimate = popularity / 287 × 25 (stima quanti competitor lo vogliono)
   c. Se bid_history disponibile: prezzo_medio = media storica, altrimenti stima iniziale
   d. bid_price = prezzo_medio × (1 + competition_factor)
   e. priority_score = sum(prestige delle ricette sbloccate) / bid_price
4. Ordina ingredienti per priority_score decrescente
5. Alloca budget top-down:
   - Assegna bid ai top ingredienti finché budget non esaurito
   - Per ingredienti condivisi tra più ricette target → priorità maggiore
6. OUTPUT: lista {ingredient, bid, quantity}
```

**Strategia Turno 1 (senza storico):**
Con saldo 1000 e budget 800 (80%), puntare su un set coerente:
- **Piano A (high-prestige):** Ingredienti per Portale Cosmico (100) + Sinfonia Temporale (95) — condividono Uova di Fenice e Plasma Vitale
- **Piano B (volume):** Ingredienti per 2-3 ricette Tier A/B con ingredienti sovrapposti
- **Wildcard:** 1 bid basso su Cioccorane (ultra-raro, probabilmente non conteso)

**Azioni tool:**
- `closed_bid` → submit delle offerte

**Token budget:** 0 chiamate LLM. Tutto deterministico.

---

### 3.3 WAITING PHASE — Assestamento

**Obiettivo:** Adattare menu a ingredienti effettivamente ottenuti.

**Agenti/Funzioni:**

| # | Nome | Tipo | Descrizione |
|---|---|---|---|
| 1 | `InventoryAnalyzer` | **Funzione pura** | `GET /restaurant/7` → inventario reale. Calcola: quali ricette sono ora cucinabili (match set completo) |
| 2 | `MenuAdjuster` | **Funzione pura** | Filtra menu solo a ricette con ingredienti disponibili. Ricalcola prezzi se necessario. Rimuove piatti non fattibili |
| 3 | `MarketTrader` | **Funzione pura** | Gap analysis: se manca 1 ingrediente per una ricetta top → crea BUY entry. Se surplus inutilizzabile → crea SELL entry. Monitora anche offerte altrui da `GET /market/entries` e accetta se convenienti |
| 4 | `AdaptAgent` | **LLM Agent (opzionale)** | Solo se inventario ≤30% del target. Ricalcola strategia emergenza |

**Logica chiave del MarketTrader:**
```
Per ogni ricetta target non cucinabile:
  missing = recipe_ingredients - inventory
  if len(missing) == 1:  # Vale la pena comprare!
    create_market_entry(BUY, missing_ingredient, qty=1, price=margine_piatto × 0.3)

Per ogni ingrediente in inventario non usato da nessuna ricetta cucinabile:
  create_market_entry(SELL, ingredient, qty=all, price=costo_acquisto × 0.5)
  # Meglio recuperare qualcosa che perdere tutto a fine turno
```

**Azioni tool:**
- `save_menu` → menu finale (SOLO ricette cucinabili)
- `create_market_entry`, `execute_transaction`, `delete_market_entry`
- `update_restaurant_is_open` → chiudere se non si ha nulla da servire

**Token budget:** 0-1 chiamate LLM.

---

### 3.4 SERVING PHASE — Servizio Clienti

**Obiettivo:** Servire clienti massimizzando revenue e reputazione. ZERO errori intolleranze.

**Agenti/Funzioni:**

| # | Nome | Tipo | Descrizione |
|---|---|---|---|
| 1 | `ClientParser` | **LLM Agent** | Interpreta `orderText`. Estrae JSON: `{tipo_cliente, piatto_richiesto?, intolleranze[], budget_hint, urgency}` |
| 2 | `DishMatcher` | **Funzione pura** | Matching deterministico: dato parsed client + inventario + menu → piatto ottimale |
| 3 | `IntoleranceGuard` | **Funzione pura (CRITICO)** | Hard gate booleano: `ingredienti_piatto ∩ intolleranze_cliente == ∅` |
| 4 | `ServiceExecutor` | **Funzione pura async** | `prepare_dish` → await `preparation_complete` → `serve_dish` |
| 5 | `QueueManager` | **Funzione pura** | Prioritizzazione e gestione capacità |
| 6 | `ShutdownDecider` | **Funzione pura** | Chiusura preventiva se non si può servire |

**Logica DishMatcher:**
```python
def match_dish(client_parsed, inventory, menu, recipes):
    # 1. Filtra ricette cucinabili (ingredienti in inventario)
    cookable = [r for r in menu if has_all_ingredients(r, inventory)]

    # 2. Filtra per intolleranze (HARD BLOCK)
    safe = [r for r in cookable if not has_intolerance(r, client_parsed.intolleranze)]

    if not safe:
        return None  # Non servire, meglio perdere il cliente

    # 3. Seleziona per tipo cliente
    match client_parsed.tipo:
        case "Esploratore":
            return min(safe, key=lambda r: r.prep_time)  # Più veloce
        case "Astrobarone":
            return max(safe, key=lambda r: r.prestige / r.prep_time)  # Throughput
        case "Saggio":
            return max(safe, key=lambda r: r.prestige)  # Massimo prestigio
        case "Famiglia":
            return max(safe, key=lambda r: r.prestige / menu_price(r))  # Value
        case _:
            return max(safe, key=lambda r: menu_price(r))  # Default: max revenue
```

**Gestione Parallelismo:**
```
- I client_spawned arrivano asincroni
- Ogni client handler è un asyncio.Task indipendente
- Prep time va da 3s a 15s → posso preparare piatti in parallelo
- Track ingredienti "prenotati" per evitare doppia allocazione:
  inventory_lock = asyncio.Lock()
  quando scelgo un piatto → decremento inventario sotto lock
  se prepare fallisce → re-incremento
```

**QueueManager priority (con dati concreti):**
```
Score = (menu_price × tipo_multiplier) / prep_time

tipo_multiplier:
  Astrobarone: 1.5  (paga bene, poco tempo → servi subito)
  Saggio: 1.3       (paga bene, ha tempo → può aspettare)
  Famiglia: 1.0     (bilanciato)
  Esploratore: 0.7  (poco margine)
```

**Token budget:** ~1 chiamata LLM per cliente (ClientParser). Resto deterministico.

---

### 3.5 STOPPED PHASE — Analisi Post-Turno

**Agenti/Funzioni:**

| # | Nome | Tipo | Descrizione |
|---|---|---|---|
| 1 | `TurnAnalyzer` | **Funzione pura** | Metriche: revenue, clienti serviti/persi, ingredienti sprecati, saldo delta, bid success rate |
| 2 | `MemoryUpdater` | **Funzione pura** | Aggiorna: storico prezzi bid, patterns competitor, profittabilità ricette reali |
| 3 | `LearningAgent` | **LLM Agent** | Analisi qualitativa breve e actionable. Output: 3-5 bullet points per il prossimo turno |

**Token budget:** 1 chiamata LLM.

---

## 4. Memory Architecture

### Short-Term Memory (per turno — resettata)
```json
{
  "turn_id": 5,
  "phase": "serving",
  "balance": 1850,
  "inventory": {
    "Uova di Fenice": 2,
    "Plasma Vitale": 2,
    "Gnocchi del Crepuscolo": 1,
    "Shard di Materia Oscura": 1,
    "Essenza di Tachioni": 1
  },
  "menu": [
    {"name": "Portale Cosmico: Sinfonia di Gnocchi del Crepuscolo", "price": 250},
    {"name": "Sinfonia Cosmica di Proteine Interstellari", "price": 80}
  ],
  "cookable_recipes": ["Portale Cosmico..."],
  "pending_clients": [],
  "reserved_ingredients": {},
  "dishes_in_preparation": []
}
```

### Long-Term Memory (persiste cross-turno)
```json
{
  "turn_count": 5,
  "cumulative_revenue": 3200,
  "bid_price_history": {
    "Uova di Fenice": [45, 52, 68, 55, 72],
    "Plasma Vitale": [38, 41, 45, 50, 48],
    "Carne di Balena spaziale": [22, 25, 30, 28, 32]
  },
  "bid_success_rate": {
    "Uova di Fenice": 0.6,
    "Plasma Vitale": 0.8
  },
  "recipe_stats": {
    "Portale Cosmico": {"served": 3, "revenue": 750, "avg_margin": 180},
    "Proteine Interstellari": {"served": 8, "revenue": 640, "avg_margin": 55}
  },
  "client_type_distribution": {
    "Esploratore": 0.40,
    "Astrobarone": 0.20,
    "Saggio": 0.15,
    "Famiglia": 0.25
  },
  "competitor_intel": {
    "restaurant_3": {"bid_aggression": "high", "menu_tier": "S"},
    "restaurant_12": {"bid_aggression": "low", "menu_tier": "B"}
  },
  "strategic_directives": [
    "Aumentare bid Uova di Fenice del 15% - competition alta",
    "Cioccorane ottenute a 5 credits - continuare strategia ultra-rare",
    "Restaurant 12 vende surplus a prezzi bassi - monitorare mercato"
  ],
  "alliance_status": {
    "restaurant_6_RAGù": "cooperative_trade",
    "restaurant_9_Hallucinators": "neutral"
  }
}
```

### Memory Compression
Ogni 5 turni, `LearningAgent` comprime `strategic_directives` mantenendo solo gli insight ancora validi. `bid_price_history` mantiene solo ultimi 10 turni (sliding window).

---

## 5. Riepilogo Chiamate LLM vs Funzioni Pure

| Fase | Chiamate LLM | Funzioni Pure | Note |
|---|---|---|---|
| Speaking | 1-3 | 2 | Strategy + Diplomacy (se messaggi) |
| Closed Bid | 0 | 2 | Tutto ottimizzazione matematica |
| Waiting | 0-1 | 3 | LLM solo in emergenza |
| Serving | 1 per cliente | 5 | Solo parsing ordine è LLM |
| Stopped | 1 | 2 | Solo learning retrospettivo |

**Totale stimato per turno:** ~3-5 chiamate LLM base + 1 per cliente servito.

---

## 6. Gestione Eventi Asincroni (SSE)

```python
async def main_loop():
    async for event in sse_stream(f"/events/7"):  # Restaurant ID 7
        match event.type:
            case "game_started":
                state.reset()
                await game_knowledge.load()  # Carica ricette, ingredienti, tiers

            case "game_phase_changed":
                phase = event.data["phase"]
                state.set_phase(phase)
                await dispatch_phase_handler(phase)

            case "client_spawned":
                asyncio.create_task(
                    handle_client(event.data["clientName"], event.data["orderText"])
                )

            case "preparation_complete":
                preparation_futures[event.data["dish"]].set_result(True)

            case "new_message":
                memory.log_message(event.data)

            case "heartbeat":
                pass

            case "game_reset":
                state.full_reset()
                memory.full_reset()
```

**Punto critico serving:** I `client_spawned` vanno gestiti in parallelo. Prep time 3-5s per ricette top → durante una serving phase di ~60s si possono servire ~12-20 piatti in sequenza, di più in parallelo. Usare `asyncio.Lock()` per inventario per evitare race conditions.

---

## 7. Integrazione datapizza-ai

Il framework `datapizza-ai` va usato per:
- **Definizione agenti** (StrategyAgent, DiplomacyAgent, ClientParser, LearningAgent)
- **Tool binding** (collegare i tool MCP come tool dell'agente)
- **Memory management** (se il framework offre primitives per memoria, usarle)
- **Orchestrazione** (se offre un orchestrator, usarlo come base)

Le funzioni pure (BidOptimizer, DishMatcher, IntoleranceGuard, etc.) vivono FUORI dal framework come utility Python standard.

**Customizzazione da evidenziare nel pitch:** Come abbiamo esteso il kernel agentico di datapizza-ai per gestire eventi SSE real-time e coordinamento multi-fase.

---

## 8. Strategie di Gioco Concrete

### 8.1 Menu Strategy — Mixed Tier
Offrire SEMPRE un mix di tier per catturare tutti i tipi di cliente:
- **2 ricette Tier S/A** → per Astrobaroni e Saggi (alto margine)
- **1-2 ricette Tier B** → per Esploratori e Famiglie (volume)

Esempio menu turno 1:
```
1. Portale Cosmico (P:100, 5.2s) → prezzo: 200-250
2. Sinfonia Temporale di Fenice (P:95, 4.0s) → prezzo: 180-220
3. Sinfonia Cosmica di Proteine (P:77, 3.0s) → prezzo: 60-80
```

### 8.2 Bidding Strategy
**Turno 1 (no storico, budget 800):**
- Puntare su set coerente: ingredienti Portale Cosmico + Sinfonia Temporale (condividono Uova di Fenice, Plasma Vitale)
- Bid aggressivo su ingredienti condivisi (sblocca 2 ricette)
- 1 bid basso su ultra-raro (Cioccorane: ~10-20 credits)
- Distribuire: ~100 per ingrediente critico × 5 = 500, poi 200 per ingredienti secondari, 100 per ultra-rari

**Turni successivi:** Adattare basandosi su bid_history reale.

### 8.3 Pricing Formula
```
prezzo_piatto = costo_ingredienti × markup_factor

markup_factor per tier:
  Tier S: 2.5-3.5x  (Saggi e Astrobaroni pagano volentieri)
  Tier A: 2.0-2.5x  (buon margine)
  Tier B: 1.5-2.0x  (volume, margine basso)
```

### 8.4 Ingredient Overlap Optimization
Prioritizzare ricette che condividono ingredienti → meno bid diversi, più ridondanza:
```
Portale Cosmico (100) + Sinfonia Temporale (95):
  Condividono: Uova di Fenice, Plasma Vitale
  Totale ingredienti unici: 8 (invece di 10)
  → 1 bid per 2 ricette top

Più-dimensionale (95) + Danza degli Elementi (90):
  Condividono: Shard di Prisma Stellare, Carne di Balena spaziale
  Totale ingredienti unici: 9 (invece di 11)
```

### 8.5 Market Opportunism
- In WAITING: scansionare `GET /market/entries` ogni ~5s
- Se qualcuno vende un ingrediente che ci manca per completare 1 ricetta → comprare subito
- Se abbiamo surplus → vendere a 50% del costo (recuperare qualcosa > perdere tutto)

### 8.6 When to Close
Chiudere il ristorante se:
- Inventario insufficiente per cucinare qualsiasi piatto nel menu
- Reputazione critica e rischio di peggiorarla
- Meglio 0 revenue che -reputazione

---

## 9. Struttura File del Progetto

```
hackapizza/
├── main.py                     # Entry point, SSE event loop
├── orchestrator.py             # Dispatcher fasi, coordinamento
├── state.py                    # State Manager + Snapshot
├── memory.py                   # Long-term memory store
├── game_knowledge.py           # Ricette, ingredienti, tiers (statico)
├── config.py                   # API key, restaurant ID=7, server URL, constants
├── agents/
│   ├── strategy_agent.py       # LLM — pianificazione turno
│   ├── diplomacy_agent.py      # LLM — messaggi e alleanze
│   ├── client_parser.py        # LLM — parsing orderText
│   └── learning_agent.py       # LLM — analisi post-turno
├── functions/
│   ├── intel_collector.py      # GET endpoints, raccolta dati
│   ├── bid_optimizer.py        # Ottimizzazione bid (matematica)
│   ├── bid_validator.py        # Validazione budget
│   ├── menu_planner.py         # Selezione menu per tier + pricing
│   ├── inventory_analyzer.py   # Quali ricette sono cucinabili?
│   ├── menu_adjuster.py        # Adattamento menu post-bid
│   ├── market_trader.py        # Buy/sell mercato (gap + surplus)
│   ├── dish_matcher.py         # Matching piatto↔cliente
│   ├── intolerance_guard.py    # Gate intolleranze (HARD BLOCK)
│   ├── service_executor.py     # prepare_dish → await → serve_dish
│   ├── queue_manager.py        # Prioritizzazione clienti
│   ├── shutdown_decider.py     # Logica chiusura ristorante
│   ├── turn_analyzer.py        # Metriche post-turno
│   └── memory_updater.py       # Aggiornamento long-term memory
├── tools/
│   └── mcp_client.py           # Wrapper MCP JSON-RPC per il server
└── utils.py                    # Logging, retry, async helpers
```

---

## 10. Rischi e Mitigazioni

| Rischio | Impatto | Mitigazione |
|---|---|---|
| LLM troppo lento per ClientParser | Clienti persi | Prompt minimale (<200 token), cache, timeout 3s con fallback deterministico |
| Rate limit 429 | Azioni bloccate | Retry backoff esponenziale, max 3 retry, batching |
| Tutti biddano sugli stessi ingredienti top | Prezzi alti, niente ings | Diversificare: ultra-rari + Tier A/B come backup |
| Intolleranza non rilevata da LLM | Danno reputazione catastrofico | IntoleranceGuard deterministico post-LLM, mai bypassabile |
| SSE disconnessa | Perdiamo client_spawned | Auto-reconnect + poll `/restaurant/7` come fallback |
| Contesto LLM troppo grande | Slow, costoso | Sliding window 10 turni, compression ogni 5 |
| Turno 1 senza storico | Bid alla cieca | Default conservativi, bid diversificati |
| 25 competitor → ingredienti scarsissimi | Non si cucina nulla | Strategia multi-piano (A/B/C), flessibilità ricette |

---

## 11. Priorità di Implementazione

### Sprint 1 — Core Loop (MUST HAVE)
1. `config.py` + `mcp_client.py` — connessione al server
2. `main.py` + SSE event loop — riceve e dispatcha eventi
3. `state.py` — gestione stato live
4. `game_knowledge.py` — carica e indicizza 287 ricette, costruisci indici invertiti

### Sprint 2 — Serving (MUST HAVE)
5. `intolerance_guard.py` — gate hard, zero errori
6. `dish_matcher.py` — matching piatto↔cliente per tipo
7. `service_executor.py` — prepare + serve asincrono con lock inventario
8. `client_parser.py` — LLM parsing ordini (con fallback deterministico)
9. `queue_manager.py` — priorità clienti per profittabilità

### Sprint 3 — Acquisition (MUST HAVE)
10. `bid_optimizer.py` + `bid_validator.py` — bidding deterministico con overlap optimization
11. `menu_planner.py` + `menu_adjuster.py` — menu dinamico per tier
12. `inventory_analyzer.py` — cookability check O(1)

### Sprint 4 — Intelligence (SHOULD HAVE)
13. `memory.py` — long-term memory cross-turno con sliding window
14. `strategy_agent.py` — LLM strategy con context condensato
15. `market_trader.py` — scambi mercato (gap fill + surplus dump)
16. `turn_analyzer.py` + `memory_updater.py`

### Sprint 5 — Polish (NICE TO HAVE)
17. `diplomacy_agent.py` — negoziazione inter-ristorante
18. `learning_agent.py` — apprendimento qualitativo
19. `shutdown_decider.py` — chiusura intelligente basata su proiezioni

---

## 12. Competitor Quick Reference

| ID | Team | Note Strategiche |
|----|------|-----------------|
| 1-2 | team 1, team 2 | Nomi generici, probabilmente test |
| 3 | Domenicaln | - |
| 4 | Neural Nomads | Nome suggerisce competenza AI |
| 5 | Piadina as a Service (PaaS) | Creativo, possibile focus budget |
| 6 | RAGù | RAG nel nome, competenza tecnica |
| 8 | Synapse AI | Competenza AI |
| 9 | The Hallucinators | Autoironia LLM |
| 10-25 | Vari | Monitorare bid_history per classificarli |

> **Nota:** Con 25 team e ingredienti limitati, la competizione sui bid sarà feroce. Differenziarsi è cruciale — puntare su combo ingredienti meno ovvie o ultra-rari può essere vincente.