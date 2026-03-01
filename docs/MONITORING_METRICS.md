# 📊 Metriche di Monitoring Implementate

## Panoramica

Il sistema di monitoring è stato integrato nel bot tramite **OpenTelemetry** e la libreria `DatapizzaMonitoringInstrumentor`. Tutte le metriche vengono inviate automaticamente alla piattaforma Datapizza.

## 🔧 Configurazione

Le credenziali sono configurate in `monitoring.py`:
- `DATAPIZZA_MONITORING_API_KEY`: Chiave API per autenticazione
- `DATAPIZZA_MONITORING_PROJECT_ID`: ID del progetto
- `DATAPIZZA_OTLP_ENDPOINT`: Endpoint per l'invio delle tracce
- `service_name`: "hackapizza-bot"
- `service_version`: "1.0.0"

## 📈 Metriche Tracciate

### 1. 💰 Budget Iniziale del Ristorante

**Span**: `speaking_phase`

**Attributi**:
- `budget.initial`: Budget disponibile all'inizio del turno
- `team_id`: ID del team
- `turn_id`: ID del turno

**Quando**: All'inizio di ogni turno, nella fase "speaking"

---

### 2. 🎯 Bid e Risultati Asta

#### Fase di Bidding
**Span**: `closed_bid_phase`

**Attributi**:
- `bids.count`: Numero totale di bid effettuate
- `bids.ingredients`: Lista degli ingredienti su cui si è fatto bid
- `bids.details`: JSON completo con dettagli delle bid (ingrediente, prezzo, quantità)
- `bids.total_cost`: Costo totale stimato delle bid
- `balance.before_bids`: Balance prima di fare le bid

#### Risultati Asta
**Span**: `waiting_phase`

**Attributi**:
- `auction.inventory_received`: JSON completo dell'inventario ricevuto
- `auction.items_bought`: Numero di tipi di ingredienti comprati
- `auction.total_quantity`: Quantità totale di ingredienti
- `auction.missing_ingredients`: Lista degli ingredienti richiesti ma NON ottenuti

**Cosa mostra**: Confronto tra cosa hai richiesto e cosa hai effettivamente ottenuto dall'asta

---

### 3. 👥 Clienti che Arrivano al Ristorante

**Span**: `handle_client`

**Attributi**:
- `client.id`: ID univoco del cliente
- `client.name`: Nome del cliente
- `client.order_text`: Testo dell'ordine del cliente
- `cookable_recipes`: Ricette che puoi cucinare in quel momento
- `client.exact_match`: `true` se l'ordine corrisponde esattamente, `false` se è fallback
- `client.dish_prepared`: Nome del piatto scelto per il cliente
- `client.dish_price`: Prezzo del piatto

**Quando**: Ogni volta che un cliente entra nel ristorante

---

### 4. ✅ Clienti Soddisfatti e ❌ Non Soddisfatti

#### Clienti SODDISFATTI
**Span**: `handle_preparation_complete`

**Attributi**:
- `client.satisfied`: `true`
- `client.id`: ID del cliente servito
- `dish.served`: Piatto servito
- `dish.price`: Prezzo del piatto (revenue)

**Quando**: Quando un piatto viene completato e servito con successo

#### Clienti NON SODDISFATTI
**Span**: `handle_client` (con errore)

**Attributi**:
- `client.satisfied`: `false`
- `client.rejection_reason`: Motivo del rifiuto
  - `"missing_client_id"`: ID cliente mancante dall'evento
  - `"no_cookable_recipes"`: Nessuna ricetta preparabile (inventario vuoto)

**Status**: `StatusCode.ERROR` con descrizione del problema

---

### 5. 🏆 Informazioni Altri Ristoranti (Competitor)

#### Info da `/restaurants`
**Span**: `fetch_restaurants`

**Attributi**:
- `competitors.count`: Numero totale di competitor
- `competitor.{id}.balance`: Balance di ogni competitor
- `competitor.{id}.is_open`: Se il ristorante competitor è aperto
- `competitor.{id}.inventory_items`: Numero di tipi di ingredienti nel loro inventario

#### Info da `/meals`
**Span**: `fetch_meals`

**Attributi**:
- `meals.total_count`: Numero totale di pasti in giro
- `competitors.count`: Numero di competitor rilevati nei meals
- `competitors.data`: JSON con:
  - `meals_count`: Quanti pasti ha ogni competitor
  - `dishes`: Lista dei piatti che stanno servendo

**Quando**: 
- `/restaurants`: Durante la `waiting_phase` (dopo l'asta)
- `/meals`: Ogni volta che viene chiamato (per analizzare ordini)

---

## 🔍 Span Aggiuntivi per Debugging

### HTTP Requests
**Span**: `http_request`

**Attributi**:
- `http.url`: URL della richiesta
- `http.method`: Metodo HTTP (GET/POST)
- `http.status_code`: Codice di stato della risposta
- `team_id`: ID del team

### Fasi del Gioco
- `game_started`: Inizio turno
- `speaking_phase`: Fase di pianificazione
- `closed_bid_phase`: Fase di bidding
- `waiting_phase`: Fase di attesa (post-asta)
- `turn_ended`: Fine turno con statistiche finali
  - `balance.final`: Balance finale del turno
  - `clients.pending`: Clienti ancora in coda

### Operazioni Dati
- `fetch_restaurant`: Recupero dati ristorante
- `fetch_recipes`: Recupero ricette
- `fetch_meals`: Recupero meals attivi
- `fetch_restaurants`: Recupero info competitor

---

## 📊 Come Visualizzare le Metriche

1. **Dashboard Datapizza**: Accedi alla piattaforma di monitoring Datapizza
2. **Filtri utili**:
   - Filtra per `team_id = 7` per vedere solo i tuoi dati
   - Filtra per `turn_id` per analizzare un turno specifico
   - Usa `client.satisfied = true/false` per analizzare successi/fallimenti

3. **Query interessanti**:
   - **Tasso di successo clienti**: `COUNT(client.satisfied=true) / COUNT(client.id)`
   - **Revenue per turno**: `SUM(dish.price WHERE client.satisfied=true)`
   - **Efficienza asta**: `auction.items_bought / bids.count`
   - **Confronto competitor**: Analizza `competitors.data` per strategie avversarie

---

## 🚀 Esempio di Analisi

### Analizzare perché non vendi
```
1. Guarda `auction.missing_ingredients` → Quali ingredienti non hai ottenuto?
2. Controlla `recipes.not_cookable` → Quali piatti non puoi fare?
3. Vedi `client.rejection_reason = "no_cookable_recipes"` → Quanti clienti hai perso?
4. Confronta con `competitors.data` → Chi sta vendendo di più?
```

### Ottimizzare le bid
```
1. Guarda `bids.total_cost` vs `auction.items_bought` → Stai spendendo bene?
2. Confronta `competitor.{id}.balance` → Gli altri hanno più soldi?
3. Analizza `auction.missing_ingredients` → Su cosa dovresti puntare di più?
```

---

## ⚙️ Status Codes

- **OK**: Operazione completata con successo
- **ERROR**: Operazione fallita
  - Controlla il campo `status.message` per dettagli

---

## 📝 Note

- Tutti gli span includono sempre `team_id` e `turn_id` quando disponibili
- Gli attributi JSON (come `bids.details`, `competitors.data`) possono essere parsati per analisi avanzate
- I timestamp sono automatici in OpenTelemetry e permettono di calcolare durate

---

## 🔗 File Correlati

- `monitoring.py`: Configurazione instrumentor
- `main.py`: Implementazione degli span
- `TESTING.md`: Documentazione testing generale
- `PLAN.md`: Piano strategico del bot
