## curl
curl -X POST http://localhost:11442/generate \
-H "Content-Type: application/json" \
-d '{
  "prompt":"Hello",
  "conversation_title":"test"
}'

## database 

curl "http://localhost:11442/agent/data"

curl "http://localhost:11442/agent/data/messages?conversation_title=test"

## through proxy server

curl -X POST http://127.0.0.1:8080/generate \
-H "Content-Type: application/json" \
-d '{
  "agent":"ollama-gemma",
  "action":"generate",
  "prompt":"Hello Gemma",
  "model":"gemma3:4b",
  "conversation_title":"GemmaTest",
  "user_id":"tester"
}'

curl http://127.0.0.1:8080/proxy/ollama-gemma/conversations