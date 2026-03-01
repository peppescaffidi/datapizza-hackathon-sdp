"""
Test SSE server per simulare il server di eventi del gioco.
Permette di testare il client main.py inviando eventi manualmente.

Avvia il server:
    python test_server.py

Invia eventi:
    curl -X POST http://localhost:8000/send_event \
      -H 'Content-Type: application/json' \
      -d '{"type": "game_started", "data": {"turn_id": 1}}'
"""

from aiohttp import web
import asyncio
import json
import time
from typing import Set


class EventBroadcaster:
    """Gestisce le connessioni SSE attive e fa broadcast degli eventi"""
    
    def __init__(self):
        self.connections: Set[web.StreamResponse] = set()
        self.heartbeat_task = None
        self.heartbeat_enabled = True
        self.heartbeat_interval = 15  # secondi
    
    def add_connection(self, response: web.StreamResponse):
        self.connections.add(response)
        print(f"✓ Connection added (total: {len(self.connections)})")
        
        # Avvia heartbeat se non è già attivo
        if not self.heartbeat_task and self.heartbeat_enabled:
            self.heartbeat_task = asyncio.create_task(self._heartbeat_loop())
    
    def remove_connection(self, response: web.StreamResponse):
        self.connections.discard(response)
        print(f"✗ Connection removed (total: {len(self.connections)})")
        
        # Ferma heartbeat se non ci sono più connessioni
        if not self.connections and self.heartbeat_task:
            self.heartbeat_task.cancel()
            self.heartbeat_task = None
    
    async def _heartbeat_loop(self):
        """Invia heartbeat periodici alle connessioni attive"""
        try:
            while True:
                await asyncio.sleep(self.heartbeat_interval)
                if self.connections:
                    timestamp = int(time.time() * 1000)
                    await self.broadcast('heartbeat', {'ts': timestamp}, silent=True)
        except asyncio.CancelledError:
            print("💓 Heartbeat loop stopped")
    
    async def broadcast(self, event_type: str, event_data: dict, silent: bool = False):
        """Invia un evento a tutte le connessioni attive"""
        if not self.connections:
            if not silent:
                print("⚠ No active connections to broadcast to")
            return
        
        event = {
            'type': event_type,
            'data': event_data
        }
        message = f"data: {json.dumps(event)}\n\n"
        
        dead_connections = set()
        for response in self.connections:
            try:
                await response.write(message.encode('utf-8'))
            except Exception as e:
                print(f"✗ Failed to send to connection: {e}")
                dead_connections.add(response)
        
        for conn in dead_connections:
            self.remove_connection(conn)
        
        if not silent:
            print(f"📡 Broadcasted: {event_type} to {len(self.connections)} connection(s)")


broadcaster = EventBroadcaster()


async def events_handler(request):
    """Endpoint SSE per ricevere eventi in tempo reale"""
    team_id = request.match_info.get('team_id')
    
    response = web.StreamResponse(
        status=200,
        reason='OK',
        headers={
            'Content-Type': 'text/event-stream',
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
        }
    )
    await response.prepare(request)
    
    broadcaster.add_connection(response)
    
    # Invia messaggio di connessione
    await response.write(b'data: connected\n\n')
    print(f"🔌 Client connected to team {team_id}")
    
    try:
        # Mantieni la connessione aperta
        while True:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass
    finally:
        broadcaster.remove_connection(response)
        print(f"🔌 Client disconnected from team {team_id}")
    
    return response


async def send_event_handler(request):
    """Endpoint POST per inviare eventi alle connessioni attive"""
    try:
        data = await request.json()
    except json.JSONDecodeError:
        return web.json_response(
            {'status': 'error', 'message': 'Invalid JSON'},
            status=400
        )
    
    event_type = data.get('type')
    event_data = data.get('data', {})
    
    if not event_type:
        return web.json_response(
            {'status': 'error', 'message': 'Missing "type" field'},
            status=400
        )
    
    await broadcaster.broadcast(event_type, event_data)
    
    return web.json_response({
        'status': 'ok',
        'event': event_type,
        'connections': len(broadcaster.connections)
    })


async def bid_history_handler(request):
    """Mock endpoint per /bid_history?turn_id=X"""
    turn_id = request.query.get('turn_id', '0')
    try:
        turn_id = int(turn_id)
    except ValueError:
        return web.json_response({'error': 'Invalid turn_id'}, status=400)

    # Genera dati mock realistici per ogni turno
    import random
    random.seed(turn_id)  # Deterministico per turno
    ingredients = [
        'Gnocchi del Crepuscolo', 'Carne di Xenodonte', 'Pane degli Abissi',
        'Radici di Gravità', 'Alghe Bioluminescenti', 'Essenza di Tachioni',
        'Carne di Balena spaziale', 'Carne di Mucca', 'Foglie di Nebulosa',
        'Funghi dell\'Etere', 'Uova di Fenice', 'Shard di Materia Oscura',
        'Plasma Vitale', 'Polvere di Crononite', 'Carne di Drago',
    ]
    bids = []
    # Simula 5-10 bid per turno (matches real server format)
    for i in range(random.randint(5, 10)):
        ing_name = random.choice(ingredients)
        bids.append({
            'id': turn_id * 1000 + i,
            'turnId': turn_id,
            'restaurantId': random.randint(1, 25),
            'ingredientId': random.randint(1, 60),
            'quantity': random.randint(1, 5),
            'priceForEach': round(random.uniform(1.0, 30.0), 2),
            'status': 'COMPLETED',
            'restaurant': {'name': f'Team {random.randint(1, 25)}'},
            'ingredient': {'id': random.randint(1, 60), 'name': ing_name},
        })

    print(f"📊 Bid history for turn {turn_id}: {len(bids)} bids")
    return web.json_response(bids)


async def recipes_handler(request):
    """Mock endpoint per /recipes"""
    with open('data/recipes.json', 'r') as f:
        recipes = json.load(f)
    return web.json_response(recipes)


async def restaurant_handler(request):
    """Mock endpoint per /restaurant/{team_id}"""
    team_id = request.match_info.get('team_id')
    
    # Usa dati realistici basati sui log
    restaurant_data = {
        'id': str(team_id),
        'name': 'Siesta dopo pizza',
        'balance': 3470,
        'inventory': {
            'Gnocchi del Crepuscolo': 1,
            'Carne di Xenodonte': 1,
            'Pane degli Abissi': 1,
            'Radici di Gravità': 1,
            'Alghe Bioluminescenti': 1,
            'Essenza di Tachioni': 1,
            'Carne di Balena spaziale': 1,
            'Carne di Mucca': 1,
            'Foglie di Nebulosa': 1,
            'Funghi dell\'Etere': 1
        },
        'reputation': 92,
        'isOpen': False,
        'kitchen': [],
        'menu': {
            'items': [
                {'name': 'Nebulosa Galattica', 'price': 286},
                {'name': 'Sinfonia Cosmica di Proteine Interstellari', 'price': 286}
            ]
        },
        'receivedMessages': []
    }
    return web.json_response(restaurant_data)


async def restaurants_handler(request):
    """Mock endpoint per /restaurants (tutti i ristoranti)"""
    restaurants = [
        {'id': '10', 'name': 'Samur_ai', 'balance': 1550, 'inventory': {'Radici di Gravità': 3, 'Alghe Bioluminescenti': 3, 'Lacrime di Unicorno': 3, 'Shard di Materia Oscura': 3, 'Carne di Xenodonte': 3, 'Shard di Prisma Stellare': 3, 'Carne di Balena spaziale': 3, 'Lattuga Namecciana': 3, 'Amido di Stellarion': 6, 'Carne di Kraken': 3, 'Colonia di Mycoflora': 3, 'Erba Pipa': 3}, 'reputation': 98, 'isOpen': True, 'kitchen': [], 'menu': {'items': [{'name': 'Il Crepuscolo dell\'Unicorno', 'price': 500}, {'name': 'Galassia di Sapore', 'price': 750}]}, 'receivedMessages': []},
        {'id': '7', 'name': 'Siesta dopo pizza', 'balance': 2600, 'inventory': {}, 'reputation': 100, 'isOpen': False, 'kitchen': [], 'menu': {'items': []}, 'receivedMessages': []},
        {'id': '19', 'name': 'ventre a terra', 'balance': 4532, 'inventory': {}, 'reputation': 98, 'isOpen': False, 'kitchen': [], 'menu': {'items': [{'name': 'Sinfonia Cosmica di Terracotta', 'price': 425}, {'name': 'Interstellar Requiem', 'price': 300}, {'name': 'Mandragola e Radici', 'price': 290}]}, 'receivedMessages': []},
        {'id': '26', 'name': 'The Transformer guys', 'balance': 4000, 'inventory': {}, 'reputation': 0, 'isOpen': False, 'kitchen': [], 'menu': {'items': []}, 'receivedMessages': []},
        {'id': '2', 'name': 'team 2', 'balance': 5000, 'inventory': {}, 'reputation': 100, 'isOpen': False, 'kitchen': [], 'menu': {'items': []}, 'receivedMessages': []},
        {'id': '3', 'name': 'Domenicaln', 'balance': 5000, 'inventory': {}, 'reputation': 100, 'isOpen': False, 'kitchen': [], 'menu': {'items': []}, 'receivedMessages': []},
        {'id': '4', 'name': 'Neural Nomads', 'balance': 5000, 'inventory': {}, 'reputation': 100, 'isOpen': False, 'kitchen': [], 'menu': {'items': []}, 'receivedMessages': []},
        {'id': '5', 'name': 'Piadina as a Service (PaaS)', 'balance': 5000, 'inventory': {}, 'reputation': 100, 'isOpen': False, 'kitchen': [], 'menu': {'items': []}, 'receivedMessages': []},
        {'id': '8', 'name': 'Synapse AI', 'balance': 5000, 'inventory': {}, 'reputation': 100, 'isOpen': False, 'kitchen': [], 'menu': {'items': []}, 'receivedMessages': []},
        {'id': '9', 'name': 'The Hallucinators', 'balance': 5000, 'inventory': {}, 'reputation': 100, 'isOpen': False, 'kitchen': [], 'menu': {'items': []}, 'receivedMessages': []},
        {'id': '25', 'name': 'Prompt in the shell', 'balance': 3700, 'inventory': {'Foglie di Nebulosa': 1, 'Essenza di Tachioni': 1, 'Gnocchi del Crepuscolo': 1, 'Uova di Fenice': 2, 'Shard di Materia Oscura': 1, 'Plasma Vitale': 2, 'Carne di Xenodonte': 2, 'Shard di Prisma Stellare': 2, 'Carne di Balena spaziale': 2, 'Polvere di Crononite': 1, 'Carne di Drago': 1, 'Teste di Idra': 1, 'Essenza di Vuoto': 1, 'Pane degli Abissi': 2, 'Petali di Eco': 1, 'Spore Quantiche': 1, 'Lattuga Namecciana': 1, 'Polvere di Stelle': 1, 'Muffa Lunare': 1, 'Sale Temporale': 1}, 'reputation': 98, 'isOpen': True, 'kitchen': [], 'menu': {'items': [{'name': 'Nebulosa Galattica', 'price': 62}, {'name': 'Sinfonia Cosmica di Proteine Interstellari', 'price': 154}, {'name': "L'Estasi Cosmica di Nova", 'price': 126}, {'name': 'Viaggio Galattico: Sinfonia dei Sensi', 'price': 150}, {'name': 'Cosmic Synchrony: Il Destino di Pulsar', 'price': 144}, {'name': 'Il Crepuscolo dell\'Unicorno', 'price': 94}, {'name': 'Galassia di Sapore', 'price': 122}, {'name': "Il Risveglio della Fenice sull'Arcobaleno d'Oceano", 'price': 94}, {'name': 'Il Viaggio Celeste', 'price': 98}]}, 'receivedMessages': []},
    ]
    return web.json_response(restaurants)


async def mcp_handler(request):
    """Mock endpoint per JSON-RPC MCP calls"""
    try:
        data = await request.json()
    except json.JSONDecodeError:
        return web.json_response(
            {'jsonrpc': '2.0', 'error': {'code': -32700, 'message': 'Parse error'}, 'id': None},
            status=400
        )
    
    method = data.get('method')
    params = data.get('params', {})
    request_id = data.get('id', 1)
    
    if method == 'tools/call':
        tool_name = params.get('name')
        tool_args = params.get('arguments', {})
        
        response = {
            'jsonrpc': '2.0',
            'id': request_id,
            'result': {
                'content': [
                    {
                        'type': 'text',
                        'text': f'Mock success: {tool_name} called with {tool_args}'
                    }
                ],
                'isError': False
            }
        }
        print(f"🔧 MCP call: {tool_name} with args {tool_args}")
        return web.json_response(response)
    
    return web.json_response({
        'jsonrpc': '2.0',
        'error': {'code': -32601, 'message': 'Method not found'},
        'id': request_id
    })


async def market_entries_handler(request):
    """Mock endpoint per /market/entries"""
    entries = [
        {
            'id': 1,
            'restaurant_id': 5,
            'side': 'SELL',
            'ingredient_name': 'Radici di Gravità',
            'quantity': 3,
            'price': 10.5
        },
        {
            'id': 2,
            'restaurant_id': 3,
            'side': 'BUY',
            'ingredient_name': 'Alghe Bioluminescenti',
            'quantity': 2,
            'price': 8.0
        }
    ]
    return web.json_response(entries)


async def meals_handler(request):
    """Mock endpoint per /meals - ordini per il turno corrente"""
    with open('data/meals.json', 'r') as f:
        meals = json.load(f)
    return web.json_response(meals)


async def closed_bid_handler(request):
    """Mock endpoint per POST /restaurant/{team_id}/closed-bid"""
    team_id = request.match_info.get('team_id')
    
    try:
        bids = await request.json()
    except json.JSONDecodeError:
        return web.json_response(
            {'error': 'Invalid JSON'},
            status=400
        )
    
    print(f"💰 Team {team_id} submitted {len(bids)} bids")
    for bid in bids:
        print(f"   - {bid.get('ingredient')}: {bid.get('quantity')} @ {bid.get('bid')}")
    
    # Simula successo
    return web.json_response({
        'status': 'ok',
        'bids_submitted': len(bids),
        'message': f'Received {len(bids)} bids'
    })


async def save_menu_handler(request):
    """Mock endpoint per POST /restaurant/{team_id}/save-menu"""
    team_id = request.match_info.get('team_id')
    
    try:
        menu_data = await request.json()
    except json.JSONDecodeError:
        return web.json_response(
            {'error': 'Invalid JSON'},
            status=400
        )
    
    items = menu_data.get('items', [])
    print(f"📋 Team {team_id} saved menu with {len(items)} items:")
    for item in items:
        print(f"   - {item.get('name')}: ${item.get('price')}")
    
    # Simula successo
    return web.json_response({
        'status': 'ok',
        'items_saved': len(items),
        'restaurant_is_open': True
    })


async def prepare_dish_handler(request):
    """Mock endpoint per POST /restaurant/{team_id}/prepare-dish"""
    team_id = request.match_info.get('team_id')
    
    try:
        data = await request.json()
    except json.JSONDecodeError:
        return web.json_response(
            {'error': 'Invalid JSON'},
            status=400
        )
    
    dish_name = data.get('dish_name')
    client_name = data.get('client_name')
    
    print(f"🍕 Team {team_id} preparing '{dish_name}' for client '{client_name}'")
    
    # Simula successo e invia evento preparation_complete dopo un delay
    asyncio.create_task(send_preparation_complete(dish_name))
    
    return web.json_response({
        'status': 'ok',
        'dish': dish_name,
        'client': client_name,
        'message': 'Dish is being prepared'
    })


async def send_preparation_complete(dish_name: str):
    """Invia evento preparation_complete dopo un delay"""
    await asyncio.sleep(3)  # Simula tempo di preparazione
    await broadcaster.broadcast('preparation_complete', {'dish': dish_name})


async def index_handler(request):
    """Pagina di info del server"""
    html = """
    <html>
    <head><title>Test SSE Server</title></head>
    <body>
        <h1>Test SSE Server</h1>
        <p>Server running on port 8000</p>
        <h2>Endpoints:</h2>
        <ul>
            <li><strong>GET</strong> /events/{team_id} - SSE endpoint for real-time events</li>
            <li><strong>POST</strong> /send_event - Send event to all connections</li>
            <li><strong>GET</strong> /recipes - Get available recipes (22 cosmic recipes)</li>
            <li><strong>GET</strong> /restaurant/{team_id} - Get single restaurant state</li>
            <li><strong>GET</strong> /restaurants - Get all restaurants (11 teams)</li>
            <li><strong>POST</strong> /restaurant/{team_id}/closed-bid - Submit closed bids</li>
            <li><strong>POST</strong> /restaurant/{team_id}/save-menu - Save menu items</li>
            <li><strong>POST</strong> /restaurant/{team_id}/prepare-dish - Prepare a dish</li>
            <li><strong>POST</strong> /mcp - JSON-RPC MCP endpoint for tool calls</li>
            <li><strong>GET</strong> /bid_history?turn_id=X - Get bid history for a turn</li>
            <li><strong>GET</strong> /market/entries - Get market entries</li>
            <li><strong>GET</strong> /meals - Get customer orders/meals for current turn (3 orders)</li>
        </ul>
        <h2>Example curl commands:</h2>
        <h3>Send a game phase event:</h3>
        <pre>curl -X POST http://localhost:8000/send_event \\
  -H 'Content-Type: application/json' \\
  -d '{"type": "game_phase_changed", "data": {"phase": "closed_bid"}}'</pre>
        <h3>Send a client spawn event:</h3>
        <pre>curl -X POST http://localhost:8000/send_event \\
  -H 'Content-Type: application/json' \\
  -d '{"type": "client_spawned", "data": {"clientName": "Nox Vire", "orderText": "Nebulosa Galattica"}}'</pre>
        <h3>Get recipes:</h3>
        <pre>curl http://localhost:8000/recipes</pre>
        <h3>Get restaurant state:</h3>
        <pre>curl http://localhost:8000/restaurant/7</pre>
        <h3>Get customer orders/meals:</h3>
        <pre>curl http://localhost:8000/meals</pre>
    </body>
    </html>
    """
    return web.Response(text=html, content_type='text/html')


app = web.Application()
app.router.add_get('/', index_handler)
app.router.add_get('/events/{team_id}', events_handler)
app.router.add_post('/send_event', send_event_handler)
app.router.add_get('/bid_history', bid_history_handler)
app.router.add_get('/recipes', recipes_handler)
app.router.add_get('/restaurant/{team_id}', restaurant_handler)
app.router.add_get('/restaurants', restaurants_handler)
app.router.add_post('/mcp', mcp_handler)
app.router.add_get('/market/entries', market_entries_handler)
app.router.add_get('/meals', meals_handler)
app.router.add_post('/restaurant/{team_id}/closed-bid', closed_bid_handler)
app.router.add_post('/restaurant/{team_id}/save-menu', save_menu_handler)
app.router.add_post('/restaurant/{team_id}/prepare-dish', prepare_dish_handler)


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Test SSE Server Starting")
    print("="*60)
    print("\n📍 Server: http://localhost:8000")
    print("\n📋 Available events:")
    print("   - game_started")
    print("   - game_phase_changed")
    print("   - game_reset")
    print("   - client_spawned")
    print("   - preparation_complete")
    print("   - message")
    print("\n🔧 Usage:")
    print("   1. Terminal 1: python test_server.py")
    print("   2. Terminal 2: python main.py")
    print("   3. Terminal 3: curl -X POST http://localhost:8000/send_event ...")
    print("\n" + "="*60 + "\n")
    
    web.run_app(app, host='localhost', port=8000)
