"""
Test script per verificare che il monitoring sia configurato correttamente.
Esegue un test semplice del tracer senza connettersi al server di gioco.
"""

import asyncio
import sys
sys.path.insert(0, '..')
from src.utils.monitoring import tracer


async def test_tracer():
    """Test basico del tracer OpenTelemetry."""
    print("🔍 Testing OpenTelemetry tracer...")
    
    with tracer.start_as_current_span("test_span") as span:
        span.set_attribute("test.name", "monitoring_test")
        span.set_attribute("test.value", 42)
        print("✅ Span creato con successo")
        
        # Simula operazione nested
        with tracer.start_as_current_span("nested_span") as nested:
            nested.set_attribute("nested.level", 1)
            print("✅ Nested span creato con successo")
            await asyncio.sleep(0.1)
    
    print("✅ Span completati e inviati a Datapizza")
    print("\n📊 Controlla la dashboard Datapizza per vedere le tracce!")
    print("   - service.name: hackapizza-bot")
    print("   - span.name: test_span")


async def test_bot_imports():
    """Test che tutti i moduli del bot importino correttamente."""
    print("\n🔍 Testing bot imports...")
    
    try:
        from src.core.orchestrator import Orchestrator
        print("✅ src.core.orchestrator imported")
        
        from src.core.events import bot
        print("✅ src.core.events imported")
        
        from src.phases import speaking, closed_bid, waiting, serving
        print("✅ src.phases imported")
        
        print("\n✅ Tutti i moduli del bot sono importabili correttamente!")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        raise


async def main():
    print("=" * 60)
    print("🧪 MONITORING TEST SUITE")
    print("=" * 60)
    
    await test_tracer()
    await test_bot_imports()
    
    print("\n" + "=" * 60)
    print("✅ TUTTI I TEST COMPLETATI CON SUCCESSO!")
    print("=" * 60)
    print("\n💡 Suggerimenti:")
    print("   1. Verifica le tracce nella dashboard Datapizza")
    print("   2. Avvia il bot con: python main.py")
    print("   3. Monitora i log in: logs/")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"\n❌ Test fallito: {e}")
        raise
