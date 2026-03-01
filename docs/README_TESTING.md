# Sistema di Testing per il Client di Gioco

Sistema completo per testare il client del gioco senza necessità del server reale.

## 📁 File del Sistema

```
sdp/
├── test_server.py          # Server mockato con SSE e API
├── send_test_events.py     # Script per inviare eventi di test
├── run_test.sh             # Script per avviare tutto il sistema
├── main.py                 # Client da testare
├── TESTING.md              # Guida completa al testing
├── QUICK_REFERENCE.md      # Comandi rapidi
└── README_TESTING.md       # Questo file
```

## 🚀 Quick Start

### Opzione 1: Script Automatico (Raccomandato)

```bash
./run_test.sh
```

Lo script ti guiderà attraverso le opzioni:
1. Simulazione completa del gioco
2. Test di eventi individuali
3. Modalità manuale per testing personalizzato

### Opzione 2: Manuale (3 Terminali)

**Terminal 1 - Test Server:**
```bash
python test_server.py
```

**Terminal 2 - Client:**
```bash
python main.py
```

**Terminal 3 - Eventi:**
```bash
# Simulazione completa
python send_test_events.py

# O eventi singoli
python send_test_events.py test

# O manualmente con curl
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "game_started", "data": {"turn_id": 1}}'
```

## 📚 Documentazione

### [TESTING.md](TESTING.md)
Guida completa e dettagliata:
- Setup completo del sistema
- Descrizione di tutti gli endpoint
- Tipi di eventi supportati
- Flusso completo di gioco
- Debugging e troubleshooting
- Personalizzazione avanzata

### [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
Riferimento rapido per comandi comuni:
- Comandi curl pronti all'uso
- Sequenze di test predefinite
- Tips e alias utili
- Debug quick commands

## 🎮 Cosa Puoi Testare

### ✅ Eventi SSE
- [x] Game started
- [x] Game phase changes (closed_bid, waiting, serving, stopped)
- [x] Client spawned (con/senza intolleranze)
- [x] Preparation complete
- [x] Server messages
- [x] Heartbeat automatici

### ✅ API REST
- [x] GET recipes
- [x] GET restaurant state
- [x] GET all restaurants
- [x] GET market entries
- [x] POST closed-bid
- [x] POST save-menu
- [x] POST prepare-dish

### ✅ Flussi Completi
- [x] Turno di gioco completo
- [x] Gestione clienti multipli
- [x] Preparazione piatti sequenziale
- [x] Cambio fasi automatico

## 🔧 Caratteristiche del Test Server

### Heartbeat Automatici
Il server invia automaticamente heartbeat ogni 15 secondi a tutte le connessioni attive.

```python
# In test_server.py, puoi personalizzare:
broadcaster.heartbeat_interval = 10  # secondi
broadcaster.heartbeat_enabled = False  # disabilita
```

### Preparazione Piatti Automatica
Quando chiami `prepare-dish`, il server:
1. Risponde immediatamente con successo
2. Dopo 3 secondi invia automaticamente `preparation_complete`

### Dati Realistici
Tutti i dati sono basati sui log reali del gioco:
- 287 ricette disponibili
- Stato ristorante realistico (balance, inventory, reputation)
- Messaggi di asta dettagliati

## 📊 Workflow Tipico

```mermaid
graph TD
    A[Avvia test_server.py] --> B[Avvia main.py]
    B --> C[Client si connette]
    C --> D[Invia eventi con send_test_events.py]
    D --> E[Client riceve ed elabora eventi]
    E --> F[Client chiama API del server]
    F --> G[Server risponde e invia nuovi eventi]
    G --> E
```

## 🎯 Casi d'Uso

### 1. Test di un Nuovo Handler
```bash
# 1. Avvia il sistema
./run_test.sh

# 2. Scegli opzione 3 (manual testing)

# 3. In un altro terminale, invia l'evento specifico
curl -X POST http://localhost:8000/send_event \
  -H 'Content-Type: application/json' \
  -d '{"type": "client_spawned", "data": {...}}'

# 4. Verifica i log del client
```

### 2. Test di un Turno Completo
```bash
# Esegui la simulazione completa
python send_test_events.py
```

### 3. Test di Stress
```bash
# Modifica send_test_events.py per ridurre i delay
# Poi eseguilo per testare molti eventi rapidi
```

### 4. Debug di un Problema Specifico
```bash
# 1. Identifica la fase problematica dai log
# 2. Invia manualmente gli eventi per quella fase
# 3. Osserva il comportamento del client
```

## 🐛 Troubleshooting

### Server non si avvia
```bash
# Verifica che la porta 8000 sia libera
lsof -i :8000

# Se occupata, uccidi il processo
kill -9 <PID>
```

### Client non si connette
```bash
# Verifica URL nel client (dovrebbe essere localhost:8000)
grep "base_url" main.py

# Verifica che il server sia in ascolto
curl http://localhost:8000
```

### Eventi non arrivano
```bash
# Verifica le connessioni attive nel log del server
# Dovrebbe mostrare "✓ Connection added"

# Testa manualmente la connessione SSE
curl -N http://localhost:8000/events/7
```

## 📈 Metriche di Test

Il test server stampa statistiche utili:
- Numero di connessioni attive
- Eventi broadcastati
- Offerte ricevute
- Piatti preparati
- Menu salvati

## 🔐 Sicurezza

Il test server è **SOLO per testing locale**:
- Non ha autenticazione
- Non ha validazione dei dati robusta
- Non dovrebbe mai essere esposto su internet
- Usa solo per sviluppo locale

## 🎨 Personalizzazione

### Modificare i Dati del Ristorante
Edita `test_server.py` → `restaurant_handler()`:
```python
restaurant_data = {
    'balance': 5000,  # Modifica qui
    'inventory': {...},  # Modifica qui
    ...
}
```

### Aggiungere Nuove Ricette
Edita `test_server.py` → `recipes_handler()`:
```python
recipes = [
    {'name': 'Nuova Ricetta', ...},
    ...
]
```

### Creare Nuove Sequenze di Eventi
Edita `send_test_events.py` → `run_game_simulation()`:
```python
def run_game_simulation():
    # Aggiungi qui i tuoi eventi personalizzati
    send_event("nuovo_evento", {...})
```

## 📞 Supporto

Per problemi o domande:
1. Consulta [TESTING.md](TESTING.md) per dettagli completi
2. Controlla [QUICK_REFERENCE.md](QUICK_REFERENCE.md) per comandi rapidi
3. Verifica i log del server e del client
4. Usa `curl` per testare manualmente gli endpoint

## 🎓 Best Practices

1. **Sempre** avvia il server prima del client
2. **Monitora** i log di entrambi durante i test
3. **Usa** la simulazione completa per test end-to-end
4. **Invia** eventi singoli per test di componenti specifici
5. **Modifica** i delay in `send_test_events.py` per test più rapidi
6. **Salva** configurazioni di test interessanti come script separati

## 🔄 Workflow di Sviluppo

```bash
# 1. Modifica il client (main.py)
vim main.py

# 2. Testa con la simulazione completa
./run_test.sh
# Scegli opzione 1

# 3. Se trova bug, testa l'evento specifico
curl -X POST http://localhost:8000/send_event ...

# 4. Ripeti fino a quando funziona

# 5. Test finale con simulazione completa
python send_test_events.py
```

## 📝 Checklist Pre-Deploy

Prima di deployare il client sul server reale:

- [ ] Tutti gli event handler gestiscono correttamente gli eventi
- [ ] Il client risponde correttamente in tutte le fasi
- [ ] Le offerte vengono inviate correttamente
- [ ] Il menu viene salvato correttamente
- [ ] I piatti vengono preparati correttamente
- [ ] Gli errori sono gestiti gracefully
- [ ] I log sono informativi ma non troppo verbosi
- [ ] Non ci sono memory leak con connessioni lunghe
- [ ] Il client si riconnette automaticamente se disconnesso

## 🎉 Hai Finito!

Ora hai tutto per testare efficacemente il tuo client. Buon testing! 🚀

---

**Ultimo aggiornamento:** 2026-02-28  
**Versione:** 1.0
