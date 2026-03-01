# 📊 Guida al Monitoring - Hackapizza Bot

## 🎯 Panoramica

Il sistema di monitoring è stato integrato nel bot tramite **OpenTelemetry** e `DatapizzaMonitoringInstrumentor`. Tutte le operazioni critiche vengono tracciate e inviate alla piattaforma Datapizza per analisi in tempo reale.

## ⚙️ Configurazione

### File: `monitoring.py`
```python
from datapizza.tracing import DatapizzaMonitoringInstrumentor

instrumentor = DatapizzaMonitoringInstrumentor(
    api_key=DATAPIZZA_MONITORING_API_KEY,
    project_id=DATAPIZZA_MONITORING_PROJECT_ID,
    endpoint="https://datapizza-monitoring.datapizza.tech/gateway/v1/traces",
    service_name="hackapizza-bot",
    service_version="1.0.0",
)
instrumentor.instrument()
tracer = instrumentor.get_tracer("hackapizza")
```

### Variabili d'Ambiente (.env)
```bash
DATAPIZZA_MONITORING_API_KEY=your_api_key
DATAPIZZA_MONITORING_PROJECT_ID=your_project_id
```

---

## 🎯 PRIORITÀ 1: Log Dettagliato /meals

### Span: `fetch_meals`
**Location**: `bot/bot.py` → `fetch_meals()`

### Cosa Monitora
Recupera e logga **TUTTI gli ordini dei clienti in TUTTI i ristoranti**, organizzati per `restaurant_id` e `turn_id`.

### Attributi Tracciati

#### Metriche Generali
- `meals.total_count`: Numero totale di ordini attivi
- `meals.restaurants_count`: Numero di ristoranti con ordini
- `turn_id`: ID del turno corrente
- `team_id`: ID del nostro team

#### Per il Nostro Ristorante (`our_restaurant.`)
- `our_restaurant.total_orders`: Numero totale ordini
- `our_restaurant.executed_orders`: Ordini completati (revenue effettiva)
- `our_restaurant.pending_orders`: Ordini in attesa
- `our_restaurant.cancelled_orders`: Ordini cancellati
- `our_restaurant.revenue`: Revenue totale dagli ordini completati
- `our_restaurant.orders_details`: JSON con dettagli completi

#### Per Ogni Competitor (`competitor.{id}.`)
- `competitor.{id}.total_orders`: Numero ordini competitor
- `competitor.{id}.executed_orders`: Ordini completati
- `competitor.{id}.pending_orders`: Ordini in attesa
- `competitor.{id}.cancelled_orders`: Ordini cancellati
- `competitor.{id}.revenue`: Revenue competitor
- `competitor.{id}.orders_details`: JSON dettagli ordini

### Formato JSON orders_details
```json
[
  {
    "meal_id": 123,
    "customer_id": 456,
    "customer_name": "Mario Rossi",
    "dish": "Margherita",
    "price": 8.5,
    "status": "completed",
    "executed": true
  },
  ...
]
```

### Log Output
```
[OUR RESTAURANT] Turn 5: 12 orders | Executed: 10 | Pending: 2 | Cancelled: 0 | Revenue: €85.00
  [OUR RESTAURANT] Order #123: Customer=Mario Rossi | Dish=Margherita | Price=€8.5 | Status=completed | Executed=True

[COMPETITOR 3] Turn 5: 8 orders | Executed: 6 | Pending: 1 | Cancelled: 1 | Revenue: €54.00
  [COMPETITOR 3] Order #124: Customer=Luigi Bianchi | Dish=Capricciosa | Price=€9.0 | Status=completed | Executed=True
```

---

## 🎯 PRIORITÀ 2: Log Dettagliato /restaurants

### Span: `fetch_restaurants`
**Location**: `bot/bot.py` → `fetch_restaurants()`

### Cosa Monitora
Recupera e logga informazioni complete su **TUTTI i ristoranti** (noi + competitors), separati per turno.

### Attributi Tracciati

#### Metriche Generali
- `restaurants.total_count`: Numero totale ristoranti
- `competitors.count`: Numero di competitor
- `turn_id`: ID del turno corrente

#### Nostro Ristorante (`our_restaurant.`)
- `our_restaurant.balance`: Balance attuale
- `our_restaurant.is_open`: Se il ristorante è aperto
- `our_restaurant.inventory_items`: Numero tipi ingredienti
- `our_restaurant.inventory`: JSON inventario completo

#### Per Ogni Competitor (`competitor.{id}.`)
- `competitor.{id}.balance`: Balance competitor
- `competitor.{id}.is_open`: Se è aperto
- `competitor.{id}.inventory_items`: Numero ingredienti
- `competitor.{id}.inventory`: JSON inventario
- `competitor.{id}.menu_items`: Numero piatti nel menu
- `competitor.{id}.menu`: JSON menu completo
- `competitor.{id}.dishes`: Lista nomi piatti
- `competitor.{id}.avg_price`: Prezzo medio piatti

### Formato JSON
```json
{
  "inventory": {
    "tomato": 10,
    "mozzarella": 8,
    "basil": 5
  },
  "menu": [
    {"name": "Margherita", "price": 8.5},
    {"name": "Marinara", "price": 7.0}
  ]
}
```

### Log Output
```
[TURN 5] OUR RESTAURANT (ID 7): Balance=€250 | Open=True | Inventory Items=5
[TURN 5] COMPETITOR 3: Balance=€300 | Open=True | Inventory=8 items | Menu=3 dishes | Avg Price=€9.00
  [COMPETITOR 3] Dish: Margherita @ €8.5
  [COMPETITOR 3] Dish: Capricciosa @ €10.0
  [COMPETITOR 3] Dish: Diavola @ €8.5
  [COMPETITOR 3] Inventory: tomato=10, mozzarella=8, basil=5
```

### Quando Viene Chiamato
Automaticamente durante la **waiting_phase**, subito dopo l'asta:
```python
# bot/phases/waiting.py
await bot.fetch_restaurants()  # PRIORITÀ 2
await bot.fetch_meals()        # PRIORITÀ 1
```

---

## 📈 Altri Span Implementati

### Game Events

#### `game_started`
- `turn_id`: ID turno iniziato
- `team_id`: ID nostro team

#### `turn_ended`
- `balance.final`: Balance finale turno
- `clients.pending`: Clienti ancora in coda

### Fasi del Gioco

#### `speaking_phase`
- `budget.initial`: Budget iniziale turno
- `selected_recipes`: Lista ricette selezionate
- `bids.count`: Numero bid pianificate
- `bids.total_amount`: Costo totale stimato bid
- `menu.items_count`: Numero piatti nel menu

#### `closed_bid_phase`
- `balance.before_bids`: Balance prima delle bid
- `bids.count`: Numero bid effettuate
- `bids.ingredients`: Lista ingredienti richiesti
- `bids.details`: JSON completo delle bid
- `bids.total_cost`: Costo totale bid

#### `waiting_phase`
- `auction.inventory_received`: JSON inventario ricevuto
- `auction.items_bought`: Tipi ingredienti comprati
- `auction.total_quantity`: Quantità totale ricevuta
- `recipes.cookable`: Ricette preparabili
- `recipes.not_cookable`: Ricette non preparabili
- `restaurant.is_open`: Se abbiamo aperto
- `menu.items_count`: Piatti nel menu finale

### Gestione Clienti

#### `handle_client`
- `client.id`: ID cliente
- `client.name`: Nome cliente
- `client.order_text`: Testo ordine
- `client.intolerances`: Liste intolleranze
- `cookable_recipes`: Ricette disponibili
- `client.exact_match`: Se ordine corrisponde esattamente
- `client.llm_matched`: Se LLM ha scelto il piatto
- `client.dish_prepared`: Piatto scelto
- `client.dish_price`: Prezzo piatto
- `client.satisfied`: `false` se rifiutato
- `client.rejection_reason`: Motivo rifiuto

#### `handle_preparation_complete`
- `dish.name`: Nome piatto completato
- `client.id`: ID cliente servito
- `client.satisfied`: `true` (cliente soddisfatto)
- `dish.served`: Piatto servito
- `dish.price`: Revenue da questo cliente

---

## 📊 Come Analizzare i Dati

### Dashboard Datapizza

#### Filtri Utili
```
team_id = 7                    # Solo i nostri dati
turn_id = 5                    # Analizza un turno specifico
client.satisfied = true        # Solo clienti soddisfatti
client.satisfied = false       # Solo clienti rifiutati
```

#### Query Interessanti

##### 1. Tasso di Successo Clienti
```
COUNT(client.satisfied=true) / COUNT(client.id) * 100
```

##### 2. Revenue per Turno
```
SUM(dish.price WHERE client.satisfied=true)
GROUP BY turn_id
```

##### 3. Confronto con Competitor
```
SELECT 
  competitor.*.total_orders,
  competitor.*.revenue,
  competitor.*.avg_price
ORDER BY competitor.*.revenue DESC
```

##### 4. Efficienza Asta
```
auction.items_bought / bids.count * 100
```

##### 5. Analisi Prezzi Competitor
```
SELECT 
  competitor.*.dishes,
  competitor.*.avg_price
WHERE competitor.*.is_open = true
```

### Esempi di Analisi Pratiche

#### Perché non sto vendendo?
```
1. Controlla our_restaurant.total_orders vs competitor.*.total_orders
   → I competitor hanno più ordini di noi?

2. Guarda client.rejection_reason
   → Perché stiamo rifiutando clienti?
   
3. Analizza recipes.not_cookable + auction.missing_ingredients
   → Quali ingredienti ci mancano?
   
4. Confronta our_restaurant.avg_price vs competitor.*.avg_price
   → Siamo troppo cari?
```

#### Come ottimizzare le bid?
```
1. auction.items_bought vs bids.count
   → Stiamo comprando abbastanza?
   
2. competitor.*.balance vs our_restaurant.balance
   → I competitor hanno più soldi?
   
3. competitor.*.inventory_items
   → Cosa stanno comprando loro?
   
4. bids.total_cost vs budget.initial
   → Stiamo spendendo la percentuale giusta?
```

#### Chi sta vincendo?
```
1. Ordina competitor.*.revenue DESC per turno
   → Chi fattura di più?
   
2. competitor.*.executed_orders
   → Chi serve più clienti?
   
3. competitor.*.dishes + competitor.*.avg_price
   → Che strategia di prezzo usano?
```

---

## 🔍 Struttura del Progetto

```
bot/
├── bot.py                 # Orchestrator (fetch_meals, fetch_restaurants)
├── config.py             # Configurazione
├── events.py             # Event handlers (game_started, turn_ended)
├── logging_setup.py      # Setup logging tradizionale
├── models.py             # Data models
├── phases/
│   ├── speaking.py       # Fase planning
│   ├── closed_bid.py     # Fase bidding
│   ├── waiting.py        # Fase post-asta (chiama fetch_restaurants + fetch_meals)
│   └── serving.py        # Gestione clienti
└── agents/
    ├── client_parser.py  # Parse ordini
    ├── dish_matcher.py   # Match LLM piatti
    └── intolerance_guard.py  # Check intolleranze

monitoring.py             # Setup OpenTelemetry
main.py                   # Entry point
```

---

## 🚀 Testing

### Avvia il Bot
```bash
python main.py
```

### Verifica Logs
I log vengono salvati in:
- `logs/session_{timestamp}.log` - Log generali
- `logs/sales_{timestamp}.log` - Log vendite

### Verifica Tracing
Accedi a Datapizza monitoring dashboard e filtra per:
- `service.name = "hackapizza-bot"`
- `team_id = 7`

---

## 📝 Note Importanti

1. **Tutti gli span includono sempre `team_id` e `turn_id`** quando disponibili
2. **Gli attributi JSON** possono essere parsati nella dashboard per analisi avanzate
3. **I timestamp sono automatici** in OpenTelemetry
4. **Status codes**: `OK` = successo, `ERROR` = fallimento (vedi `status.message` per dettagli)
5. **fetch_meals e fetch_restaurants vengono chiamati automaticamente** nella waiting_phase

---

## 🔗 Riferimenti

- **OpenTelemetry Docs**: https://opentelemetry.io/
- **Datapizza Platform**: https://datapizza-monitoring.datapizza.tech/
- **Project Files**:
  - `MONITORING_METRICS.md` - Metriche legacy (main.py vecchio)
  - `TESTING.md` - Testing generale
  - `PLAN.md` - Piano strategico bot

---

## ✅ Checklist Implementazione

- [x] Setup `monitoring.py` con instrumentor
- [x] Import `tracer` in tutti i moduli
- [x] **PRIORITÀ 1**: Monitoring dettagliato `/meals` con organizzazione per restaurant_id
- [x] **PRIORITÀ 2**: Monitoring dettagliato `/restaurants` separato per turno
- [x] Chiamata automatica in `waiting_phase`
- [x] Monitoring fasi gioco (speaking, closed_bid, waiting, serving)
- [x] Monitoring eventi (game_started, turn_ended)
- [x] Monitoring gestione clienti (handle_client, handle_preparation_complete)
- [x] Test sintassi Python ✅
- [x] Documentazione completa

🎉 **Sistema di monitoring completamente funzionale!**
