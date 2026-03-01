#!/bin/bash

# Script per avviare il sistema di testing completo
# Usage: ./run_test.sh

echo "=================================="
echo "🧪 Starting Test Environment"
echo "=================================="
echo ""

# Controlla se Python è disponibile
if ! command -v python &> /dev/null; then
    echo "❌ Python non trovato!"
    exit 1
fi

echo "✅ Python trovato"
echo ""

# Funzione per pulire i processi quando lo script termina
cleanup() {
    echo ""
    echo "🧹 Cleaning up..."
    if [ ! -z "$SERVER_PID" ]; then
        kill $SERVER_PID 2>/dev/null
        echo "   Stopped test server (PID: $SERVER_PID)"
    fi
    if [ ! -z "$CLIENT_PID" ]; then
        kill $CLIENT_PID 2>/dev/null
        echo "   Stopped client (PID: $CLIENT_PID)"
    fi
    exit 0
}

trap cleanup SIGINT SIGTERM

# 1. Avvia il test server
echo "🚀 Starting test server..."
python test_server.py &
SERVER_PID=$!
echo "   Server PID: $SERVER_PID"
sleep 2

# Verifica che il server sia attivo
if ! curl -s http://localhost:8000 > /dev/null; then
    echo "❌ Test server failed to start!"
    cleanup
fi
echo "✅ Test server running on http://localhost:8000"
echo ""

# 2. Avvia il client
echo "🤖 Starting client..."
python main.py &
CLIENT_PID=$!
echo "   Client PID: $CLIENT_PID"
sleep 2
echo "✅ Client connected"
echo ""

# 3. Chiedi all'utente cosa fare
echo "=================================="
echo "📋 Options:"
echo "=================================="
echo ""
echo "  1. Run full game simulation (recommended)"
echo "  2. Test individual events"
echo "  3. Keep running for manual testing"
echo "  4. Exit"
echo ""
read -p "Choose option [1-4]: " choice

case $choice in
    1)
        echo ""
        echo "🎮 Running full game simulation..."
        sleep 1
        python send_test_events.py
        ;;
    2)
        echo ""
        echo "🧪 Testing individual events..."
        sleep 1
        python send_test_events.py test
        ;;
    3)
        echo ""
        echo "⏸️  Keeping system running for manual testing..."
        echo ""
        echo "Endpoints:"
        echo "  - Test Server: http://localhost:8000"
        echo "  - Send events: curl -X POST http://localhost:8000/send_event ..."
        echo ""
        echo "Press Ctrl+C to exit"
        wait
        ;;
    4)
        echo ""
        cleanup
        ;;
    *)
        echo ""
        echo "❌ Invalid option!"
        cleanup
        ;;
esac

echo ""
echo "=================================="
echo "✅ Test completed"
echo "=================================="
echo ""
read -p "Press Enter to exit..."

cleanup
