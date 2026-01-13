import sys
print("Step 1: Python started")

# Monkeypatch
try:
    import transformers.integrations
    if not hasattr(transformers.integrations, "CodeCarbonCallback"):
        transformers.integrations.CodeCarbonCallback = type("CodeCarbonCallback", (), {})
    print("Step 2: Monkeypatch applied")
except Exception as e:
    print(f"Step 2: Monkeypatch failed: {e}")

try:
    import sentence_transformers
    print("Step 3: sentence_transformers imported")
except Exception as e:
    print(f"Step 3: sentence_transformers failed: {e}")

try:
    from sentence_transformers import SentenceTransformer
    print("Step 4: SentenceTransformer class imported")
    # This is often the crash point
    model = SentenceTransformer('all-MiniLM-L6-v2')
    print("Step 5: Model loaded")
except Exception as e:
    print(f"Step 4/5: failed: {e}")

print("Test finished")
