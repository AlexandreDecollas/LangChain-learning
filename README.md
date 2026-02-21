## Pour lancer en mode API avec histo : 
uv run uvicorn src.historized_with_api:app --host 0.0.0.0 --port 8001                           
Et le curl pour tester : 

```bash 
## Sans stream
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "J’aime bien les crêpes"},
      {"role": "assistant", "content": "Ah ouais ? Sucrées ou salées ?"},
      {"role": "user", "content": "Les deux ! Tu as une bonne recette ?"}
    ],
    "stream": false
  }'
```
## Sans stream
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "J’aime bien les crêpes"},
      {"role": "assistant", "content": "Ah ouais ? Sucrées ou salées ?"},
      {"role": "user", "content": "Les deux ! Tu as une bonne recette ?"}
    ],
    "stream": false
  }'
```

```bash 
## Avec stream
curl -N http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Raconte-moi une blague"}
    ],
    "stream": true
  }'
```