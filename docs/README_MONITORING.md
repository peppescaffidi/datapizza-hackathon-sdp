# 🚀 Quick Start - Monitoring

## Setup (già fatto ✅)

Il monitoring è già configurato e pronto all'uso!

## Come Funziona

### 1. Configurazione automatica
Il file `monitoring.py` viene importato automaticamente da tutti i moduli del bot.

### 2. Dati tracciati automaticamente
Durante ogni turno, il bot traccia automaticamente:

#### 📊 PRIORITÀ 1: Tutti gli ordini (/meals)
Nella `waiting_phase`, viene chiamato automaticamente:
```python
await bot.fetch_meals()
```

**Output nei log**:
```
[OUR RESTAURANT] Turn 5: 12 orders | Executed: 10 | Revenue: €85.00
[COMPETITOR 3] Turn 5: 8 orders | Executed: 6 | Revenue: €54.00
```

#### 🏆 PRIORITÀ 2: Info competitors (/restaurants)
```python
await bot.fetch_restaurants()
```

**Output nei log**:
```
[TURN 5] COMPETITOR 3: Balance=€300 | Menu=3 dishes | Avg Price=€9.00
  [COMPETITOR 3] Dish: Margherita @ €8.5
```

### 3. Dove vedere i dati

#### Nei Log File
```bash
tail -f logs/session_*.log     # Log generali
tail -f logs/sales_*.log       # Log vendite
```

#### Dashboard Datapizza
1. Vai su https://datapizza-monitoring.datapizza.tech/
2. Filtra per:
   - `service.name = "hackapizza-bot"`
   - `team_id = 7`
   - `turn_id = X` (per un turno specifico)

## Query Utili

### Chi sta vincendo?
```
Attributi da cercare:
- competitor.*.revenue
- competitor.*.executed_orders
```

### Perché non vendo?
```
- our_restaurant.total_orders vs competitor.*.total_orders
- client.rejection_reason
- recipes.not_cookable
```

### Cosa vendono i competitor?
```
- competitor.*.dishes
- competitor.*.avg_price
- competitor.*.menu
```

## Test Rapido

```bash
# Testa che il monitoring funzioni
.venv/bin/python test_monitoring.py

# Avvia il bot
.venv/bin/python main.py
```

## Documentazione Completa

- **MONITORING_GUIDE.md** - Guida dettagliata completa
- **MONITORING_SUMMARY.md** - Riepilogo implementazione
- Questo file - Quick start

## Troubleshooting

### Problema: Non vedo tracce nella dashboard
**Soluzione**: 
1. Verifica che le credenziali nel `.env` siano corrette:
   ```
   DATAPIZZA_MONITORING_API_KEY=...
   DATAPIZZA_MONITORING_PROJECT_ID=...
   ```
2. Controlla i log per errori di connessione

### Problema: Log troppo verbose
**Soluzione**: I log dettagliati sono in `logs/session_*.log`, mentre i log essenziali vengono mostrati in console

### Problema: Import error
**Soluzione**: Usa sempre `.venv/bin/python` per eseguire il bot

## Support

Per maggiori dettagli, vedi `MONITORING_GUIDE.md` 📚
