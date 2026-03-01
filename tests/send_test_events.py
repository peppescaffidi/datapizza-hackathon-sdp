"""
Script per inviare una sequenza di eventi di test al test_server.py
basata sui log reali del gioco.

Usage:
    python send_test_events.py
"""

import requests
import time
from typing import Dict, Any


SERVER_URL = "http://localhost:8000"
TURN_STATE_FILE = ".test_turn_id"


def send_event(event_type: str, event_data: Dict[Any, Any]):
    """Invia un evento al test server"""
    url = f"{SERVER_URL}/send_event"
    payload = {
        "type": event_type,
        "data": event_data
    }
    
    try:
        response = requests.post(url, json=payload, timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ {event_type}: {result}")
        else:
            print(f"❌ {event_type} failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error sending {event_type}: {e}")


def _next_turn_id() -> int:
    """Auto-increment turn_id across runs."""
    import os
    turn = 1
    if os.path.exists(TURN_STATE_FILE):
        with open(TURN_STATE_FILE, "r") as f:
            try:
                turn = int(f.read().strip()) + 1
            except ValueError:
                pass
    with open(TURN_STATE_FILE, "w") as f:
        f.write(str(turn))
    return turn


def run_game_simulation():
    """Simula una sequenza di gioco completa basata sui log reali"""

    turn_id = _next_turn_id()
    print("🎮 Starting game simulation...\n")

    # 1. Game started
    print(f"📢 Game started - Turn {turn_id}")
    send_event("game_started", {"turn_id": turn_id})
    time.sleep(2)
    
    # 2. Heartbeat
    print("💓 Heartbeat")
    send_event("heartbeat", {"ts": 1772292746201})
    time.sleep(1)
    
    # 3. Phase: closed_bid
    print("\n🔒 Phase: CLOSED BID")
    send_event("game_phase_changed", {"phase": "closed_bid"})
    time.sleep(20)
    
    # Simula l'invio delle offerte
    print("   → Client would submit bids here...")
    time.sleep(10)
    
    # 4. Auction results message
    print("\n📨 Auction results message")
    auction_message = (
        "Restaurant 7 try to buy:1 Gnocchi del Crepuscolo at single price of: 69 result:Bought 1 Gnocchi del Crepuscolo for 69\n"
        "Restaurant 7 try to buy:1 Carne di Xenodonte at single price of: 69 result:Bought 1 Carne di Xenodonte for 69\n"
        "Restaurant 7 try to buy:1 Pane degli Abissi at single price of: 69 result:Bought 1 Pane degli Abissi for 69\n"
        "Restaurant 7 try to buy:1 Radici di Gravità at single price of: 69 result:Bought 1 Radici di Gravità for 69\n"
        "Restaurant 7 try to buy:1 Alghe Bioluminescenti at single price of: 69 result:Bought 1 Alghe Bioluminescenti for 69\n"
        "Restaurant 7 try to buy:1 Essenza di Tachioni at single price of: 69 result:Bought 1 Essenza di Tachioni for 69\n"
        "Restaurant 7 try to buy:1 Carne di Balena spaziale at single price of: 69 result:Bought 1 Carne di Balena spaziale for 69\n"
        "Restaurant 7 try to buy:1 Carne di Mucca at single price of: 69 result:Bought 1 Carne di Mucca for 69\n"
        "Restaurant 7 try to buy:1 Foglie di Nebulosa at single price of: 69 result:Bought 1 Foglie di Nebulosa for 69\n"
        "Restaurant 7 try to buy:1 Funghi dell'Etere at single price of: 69 result:Bought 1 Funghi dell'Etere for 69"
    )
    send_event("message", {"sender": "server", "payload": auction_message})
    time.sleep(2)
    
    # 5. Phase: waiting
    print("\n⏳ Phase: WAITING")
    send_event("game_phase_changed", {"phase": "waiting"})
    time.sleep(3)
    
    # Simula salvataggio menu
    print("   → Client would save menu here...")
    time.sleep(2)
    
    # Market messages
    print("\n📢 Market activity")
    send_event("message", {"sender": "server", "payload": "The restaurant: DeepAiUG has created a new market entry."})
    time.sleep(1)
    
    # 6. Phase: serving
    print("\n🍽️  Phase: SERVING")
    send_event("game_phase_changed", {"phase": "serving"})
    time.sleep(2)
    
    # 7. Client spawned events
    print("\n👤 Clients arriving...")
    
    clients = [
        {"clientName": "Nox Vire", "orderText": "I want to eat Nebulosa Galattica. I'm intolerant to Farina di Nettuno"},
        {"clientName": "Gale Tris", "orderText": "Sinfonia Cosmica di Proteine Interstellari"},
        {"clientName": "Vela Croft", "orderText": "Nebulosa Galattica"},
        {"clientName": "Pavel Morn", "orderText": "Nebulosa Galattica"},
        {"clientName": "Ula Merin", "orderText": "I want to eat Sinfonia Cosmica di Proteine Interstellari. I'm intolerant to Uova di Fenice"},
    ]
    
    for i, client in enumerate(clients):
        print(f"   Client {i+1}: {client['clientName']}")
        send_event("client_spawned", client)
        time.sleep(3 if i < 2 else 1)  # Primi due clienti con più delay
    
    # 8. Heartbeats durante serving
    print("\n💓 Heartbeats...")
    for _ in range(3):
        send_event("heartbeat", {"ts": int(time.time() * 1000)})
        time.sleep(5)
    
    # 9. More clients
    print("\n👤 More clients arriving...")
    late_clients = [
        {"clientName": "Niva Torq", "orderText": "Nebulosa Galattica"},
        {"clientName": "Samir Oris", "orderText": "Nebulosa Galattica"},
    ]
    
    for client in late_clients:
        print(f"   Late client: {client['clientName']}")
        send_event("client_spawned", client)
        time.sleep(2)
    
    # 10. Phase: stopped
    print("\n🛑 Phase: STOPPED")
    time.sleep(10)
    send_event("game_phase_changed", {"phase": "stopped"})
    time.sleep(3)
    
    print("\n✅ Game simulation complete!\n")


def test_individual_events():
    """Testa eventi individuali"""
    print("🧪 Testing individual events...\n")
    
    print("1. Game started")
    send_event("game_started", {"turn_id": 1})
    time.sleep(1)
    
    print("\n2. Heartbeat")
    send_event("heartbeat", {"ts": int(time.time() * 1000)})
    time.sleep(1)
    
    print("\n3. Phase change to closed_bid")
    send_event("game_phase_changed", {"phase": "closed_bid"})
    time.sleep(1)
    
    print("\n4. Message from server")
    send_event("message", {"sender": "server", "payload": "Test message from server"})
    time.sleep(1)
    
    print("\n5. Client spawned")
    send_event("client_spawned", {
        "clientName": "Test Client",
        "orderText": "Nebulosa Galattica"
    })
    time.sleep(1)
    
    print("\n6. Preparation complete")
    send_event("preparation_complete", {"dish": "Nebulosa Galattica"})
    
    print("\n✅ Individual event tests complete!\n")


if __name__ == "__main__":
    import sys
    
    print("\n" + "="*60)
    print("🎮 Test Event Sender")
    print("="*60)
    print(f"\nServer: {SERVER_URL}")
    print("\nOptions:")
    print("  1. Run full game simulation (default)")
    print("  2. Test individual events")
    print("\n" + "="*60 + "\n")
    
    # Check if server is running
    try:
        response = requests.get(SERVER_URL, timeout=2)
        print("✅ Server is running\n")
    except:
        print("❌ Error: Server is not running!")
        print("   Start it with: python test_server.py\n")
        sys.exit(1)
    
    # Get user choice
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_individual_events()
    else:
        run_game_simulation()
