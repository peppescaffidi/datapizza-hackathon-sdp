# Quick Reference - Testing Commands

## 🚀 Avvio Rapido

```bash
# Tutto in uno (interattivo)
./run_test.sh

# O manualmente in 3 terminali:

# Terminal 1: Test Server
python test_server.py

# Terminal 2: Client
python main.py

# Terminal 3: Send Events
python send_test_events.py
```

## 📨 Eventi Comuni (curl)

### Game Control

```bash
# Start game
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_started", "data": {"turn_id": 5}}'

# Change phase to CLOSED_BID
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "closed_bid"}}'

# Change phase to WAITING
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "waiting"}}'

# Change phase to SERVING
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "serving"}}'

# Change phase to STOPPED
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "stopped"}}'
```

### Clients

```bash
# Spawn client (simple order)
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "client_spawned", "data": {"clientName": "Nox Vire", "orderText": "Nebulosa Galattica"}}'

# Spawn client (with intolerance)
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "client_spawned", "data": {"clientName": "Gale Tris", "orderText": "I want Sinfonia Cosmica. I am intolerant to Farina di Nettuno"}}'
```

### System

```bash
# Heartbeat
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "heartbeat", "data": {"ts": '$(date +%s000)'}}'

# Server message
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "message", "data": {"sender": "server", "payload": "Test message"}}'

# Preparation complete
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "preparation_complete", "data": {"dish": "Nebulosa Galattica"}}'
```

## 🍽️ API Calls (curl)

### Read Operations

```bash
# Get recipes
curl http://localhost:8000/recipes

# Get restaurant state
curl http://localhost:8000/restaurant/7

# Get all restaurants
curl http://localhost:8000/restaurants

# Get market entries
curl http://localhost:8000/market/entries
```

### Write Operations

```bash
# Submit bids
curl -X POST http://localhost:8000/restaurant/7/closed-bid \
  -H 'Content-Type: application/json' \
  -d '[
    {"ingredient": "Radici di Gravità", "quantity": 1, "bid": 69},
    {"ingredient": "Alghe Bioluminescenti", "quantity": 1, "bid": 69}
  ]'

# Save menu
curl -X POST http://localhost:8000/restaurant/7/save-menu \
  -H 'Content-Type: application/json' \
  -d '{
    "items": [
      {"name": "Nebulosa Galattica", "price": 286},
      {"name": "Sinfonia Cosmica di Proteine Interstellari", "price": 286}
    ]
  }'

# Prepare dish
curl -X POST http://localhost:8000/restaurant/7/prepare-dish \
  -H 'Content-Type: application/json' \
  -d '{
    "dish_name": "Nebulosa Galattica",
    "client_name": "Nox Vire"
  }'
```

## 🎮 Sequenze di Test Comuni

### Test Completo di un Turno

```bash
# 1. Start game
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_started", "data": {"turn_id": 1}}'

sleep 2

# 2. Enter closed_bid phase
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "closed_bid"}}'

sleep 5

# 3. Enter waiting phase
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "waiting"}}'

sleep 3

# 4. Enter serving phase
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "serving"}}'

sleep 2

# 5. Spawn clients
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "client_spawned", "data": {"clientName": "Client 1", "orderText": "Nebulosa Galattica"}}'

sleep 5

curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "client_spawned", "data": {"clientName": "Client 2", "orderText": "Sinfonia Cosmica di Proteine Interstellari"}}'

sleep 20

# 6. Stop phase
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_phase_changed", "data": {"phase": "stopped"}}'
```

### Test Stress (Multiple Clients)

```bash
# Spawn 5 clients rapidamente
for i in {1..5}; do
  curl -X POST http://localhost:8000/send_event \
    -H 'Content-Type: application/json' \
    -d "{\"type\": \"client_spawned\", \"data\": {\"clientName\": \"Client $i\", \"orderText\": \"Nebulosa Galattica\"}}"
  sleep 1
done
```

## 🔍 Monitoring

```bash
# Check server status
curl http://localhost:8000

# Monitor logs in real-time
# Terminal 1 (server logs)
python test_server.py

# Terminal 2 (client logs)
tail -f logs/session_*.log

# Terminal 3 (send events)
python send_test_events.py
```

## 💡 Tips

### Inviare JSON da File

```bash
# Crea un file event.json
cat > event.json << EOF
{
  "type": "client_spawned",
  "data": {
    "clientName": "Nox Vire",
    "orderText": "Nebulosa Galattica"
  }
}
EOF

# Invialo
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d @event.json
```

### Loop di Eventi

```bash
# Invia heartbeat ogni 10 secondi
while true; do
  curl -X POST http://localhost:8000/send_event \
    -H 'Content-Type: application/json' \
    -d "{\"type\": \"heartbeat\", \"data\": {\"ts\": $(date +%s000)}}"
  sleep 10
done
```

### Alias Utili

Aggiungi al tuo `.bashrc` o `.zshrc`:

```bash
# Test server shortcuts
alias test-server='python test_server.py'
alias test-client='python main.py'
alias test-events='python send_test_events.py'
alias test-all='./run_test.sh'

# Quick event sending
send-event() {
  curl -X POST http://localhost:8000/send_event \
    -H 'Content-Type: application/json' \
    -d "$1"
}

# Usage:
# send-event '{"type": "heartbeat", "data": {"ts": 1234567890}}'
```

## 📊 Fasi del Gioco

| Fase | Descrizione | Durata Tipica |
|------|-------------|---------------|
| `closed_bid` | Fase di offerte chiuse | 30s |
| `waiting` | Preparazione menu | 10s |
| `serving` | Servizio clienti | 3min |
| `stopped` | Turno terminato | - |

## 🐛 Debug Quick Commands

```bash
# Verifica connessione SSE
curl -N http://localhost:8000/events/7

# Verifica stato ristorante
curl http://localhost:8000/restaurant/7 | jq .

# Verifica ricette disponibili
curl http://localhost:8000/recipes | jq 'length'

# Kill test processes
pkill -f test_server.py
pkill -f main.py
```

## 📝 Note

- Tutti i timestamp sono in millisecondi
- Il team_id di default è `7`
- Heartbeat automatici ogni 15s quando ci sono connessioni attive
- `preparation_complete` viene inviato automaticamente dopo 3s dalla chiamata `prepare-dish`
