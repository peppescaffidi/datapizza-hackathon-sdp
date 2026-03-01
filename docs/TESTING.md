# Testing Guide

Questa guida spiega come testare il client del gioco usando il test server mockato.

## Setup

Il sistema di testing è composto da tre componenti:

1. **`test_server.py`** - Server mockato che simula il server di gioco
2. **`send_test_events.py`** - Script per inviare eventi di test
3. **`main.py`** - Il client da testare

## Avvio Rapido

### 1. Avvia il Test Server

```bash
python test_server.py
```

Il server si avvierà su `http://localhost:8000` e fornirà:
- Endpoint SSE per eventi in tempo reale
- Endpoint HTTP per API del ristorante
- Heartbeat automatici ogni 15 secondi
- Interfaccia web di informazioni su `http://localhost:8000`

### 2. Avvia il Client

In un altro terminale:

```bash
python main.py
```

Il client si connetterà al test server e aspetterà eventi.

### 3. Invia Eventi

#### Simulazione Completa del Gioco

In un terzo terminale, esegui la simulazione completa:

```bash
python send_test_events.py
```

Questo invierà una sequenza realistica di eventi basata sui log reali:
1. Game started (Turn 5)
2. Heartbeat
3. Phase: closed_bid
4. Auction results message
5. Phase: waiting
6. Market messages
7. Phase: serving
8. Multiple client spawned events
9. More heartbeats
10. Phase: stopped

#### Test di Eventi Individuali

Per testare eventi singoli:

```bash
python send_test_events.py test
```

#### Invio Manuale di Eventi

Puoi anche inviare eventi manualmente con curl:

```bash
# Game started
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_started", "data": {"turn_id": 1}}'

# Phase change
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "closed_bid"}}'

curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "waiting"}}'

curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "serving"}}'

# Client spawned
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "client_spawned", "data": {"clientName": "Nox Vire", "orderText": "Nebulosa Galattica"}}'

curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "stopped"}}'

# Message from server
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "message", "data": {"sender": "server", "payload": "Test message"}}'

# Preparation complete
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "preparation_complete", "data": {"dish": "Nebulosa Galattica"}}'

# Heartbeat
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "heartbeat", "data": {"ts": 1772292746201}}'
```

## Endpoint Disponibili

### SSE (Server-Sent Events)

- **GET** `/events/{team_id}` - Connessione SSE per eventi in tempo reale
  - Invia automaticamente heartbeat ogni 15 secondi
  - Mantiene la connessione aperta

### API REST

- **GET** `/recipes` - Ottieni tutte le ricette disponibili
- **GET** `/restaurant/{team_id}` - Ottieni lo stato del ristorante
- **GET** `/restaurants` - Ottieni tutti i ristoranti
- **GET** `/market/entries` - Ottieni le entry di mercato

### API Ristorante (POST)

- **POST** `/restaurant/{team_id}/closed-bid` - Invia offerte chiuse
  ```json
  [
    {
      "ingredient": "Radici di Gravità",
      "quantity": 1,
      "bid": 69
    }
  ]
  ```

- **POST** `/restaurant/{team_id}/save-menu` - Salva il menu
  ```json
  {
    "items": [
      {
        "name": "Nebulosa Galattica",
        "price": 286
      }
    ]
  }
  ```

- **POST** `/restaurant/{team_id}/prepare-dish` - Prepara un piatto
  ```json
  {
    "dish_name": "Nebulosa Galattica",
    "client_name": "Nox Vire"
  }
  ```
  
  Nota: Questo endpoint invia automaticamente un evento `preparation_complete` dopo 3 secondi.

### Utility

- **POST** `/send_event` - Invia un evento a tutte le connessioni SSE
- **POST** `/mcp` - Endpoint JSON-RPC per chiamate MCP

## Tipi di Eventi

### Game Events

- **`game_started`** - Il gioco è iniziato
  ```json
  {"turn_id": 5}
  ```

- **`game_phase_changed`** - Cambio di fase
  ```json
  {"phase": "closed_bid|waiting|serving|stopped"}
  ```

### Client Events

- **`client_spawned`** - Un cliente è arrivato
  ```json
  {
    "clientName": "Nox Vire",
    "orderText": "I want to eat Nebulosa Galattica. I'm intolerant to Farina di Nettuno"
  }
  ```

- **`preparation_complete`** - Un piatto è pronto
  ```json
  {"dish": "Nebulosa Galattica"}
  ```

### System Events

- **`heartbeat`** - Heartbeat periodico
  ```json
  {"ts": 1772292746201}
  ```

- **`message`** - Messaggio dal server
  ```json
  {
    "sender": "server",
    "payload": "Restaurant 7 try to buy:1 Gnocchi del Crepuscolo..."
  }
  ```

## Flusso di Gioco Tipico

1. **Game Started** → Il gioco inizia con un turn_id
2. **Heartbeats** → Inviati automaticamente ogni 15s
3. **Phase: closed_bid** → Fase di offerte chiuse
   - Il client invia offerte via POST `/restaurant/{team_id}/closed-bid`
4. **Message** → Risultati dell'asta
5. **Phase: waiting** → Fase di attesa
   - Il client salva il menu via POST `/restaurant/{team_id}/save-menu`
6. **Phase: serving** → Fase di servizio
   - Eventi `client_spawned` arrivano per ogni cliente
   - Il client prepara piatti via POST `/restaurant/{team_id}/prepare-dish`
   - Eventi `preparation_complete` vengono inviati quando i piatti sono pronti
7. **Phase: stopped** → Il turno termina

## Debugging

### Log del Test Server

Il test server stampa log colorati per ogni operazione:
- ✓ Connection added/removed
- 📡 Broadcasted events
- 💰 Bids received
- 📋 Menu saved
- 🍕 Dish preparation
- 💓 Heartbeats (silenti)

### Verificare le Connessioni

Visita `http://localhost:8000` nel browser per vedere:
- Endpoint disponibili
- Esempi di curl commands
- Stato del server

### Controllare gli Eventi Ricevuti

Il client stampa tutti gli eventi ricevuti con tag `[SSE]`.

## Tips

1. **Usa la simulazione completa** per testare il flusso end-to-end
2. **Usa eventi individuali** per testare handler specifici
3. **Monitora i log** di entrambi server e client per debug
4. **Modifica `send_test_events.py`** per creare scenari custom
5. **Regola gli intervalli di tempo** in `send_test_events.py` per testing più veloce

## Troubleshooting

### "Server is not running"
Assicurati che `test_server.py` sia in esecuzione su porta 8000.

### Eventi non ricevuti
1. Verifica che il client sia connesso (vedi log "connection open")
2. Controlla che l'URL del server nel client sia `http://localhost:8000`
3. Verifica i log del test server per errori di broadcast

### Preparazione non completa
L'evento `preparation_complete` viene inviato automaticamente 3 secondi dopo la chiamata a `prepare-dish`. Aspetta qualche secondo.

## Personalizzazione

### Modificare l'intervallo di Heartbeat

Nel `test_server.py`:

```python
broadcaster.heartbeat_interval = 10  # secondi
```

### Disabilitare Heartbeat Automatici

Nel `test_server.py`:

```python
broadcaster.heartbeat_enabled = False
```

### Aggiungere Nuovi Eventi

1. Crea un nuovo payload in `send_test_events.py`
2. Invialo con `send_event(type, data)`
3. Gestiscilo nel client nel metodo appropriato

## File di Log

I log del client sono salvati in:
```
logs/session_YYYYMMDD_HHMMSS_XXXXXX.log
```

Ogni sessione ha il suo file di log con timestamp univoco.
