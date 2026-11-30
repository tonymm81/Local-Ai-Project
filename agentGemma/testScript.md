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