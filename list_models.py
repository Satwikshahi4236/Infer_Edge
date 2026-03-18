import httpx

try:
    client = httpx.Client()
    resp = client.get('http://localhost:11434/api/tags')
    data = resp.json()
    models = [m['name'] for m in data.get('models', [])]
    print('Available models in Ollama:')
    for m in models:
        print(f'  - {m}')
except Exception as e:
    print(f'Error: {e}')
