import asyncio
import os
import sys

# Monkeypatch
try:
    import transformers.integrations
    if not hasattr(transformers.integrations, "CodeCarbonCallback"):
        transformers.integrations.CodeCarbonCallback = type("CodeCarbonCallback", (), {})
except:
    pass

async def test():
    print("Testing Database...")
    try:
        import database
        await database.init_db()
        print("DB: Initialized successfully")
    except Exception as e:
        print(f"DB Error: {e}")

    print("Testing ChatService...")
    try:
        import chat_service
        service = chat_service.ChatService()
        print("Service: Initialized successfully")
    except Exception as e:
        print(f"Service Error: {e}")

if __name__ == "__main__":
    asyncio.run(test())
