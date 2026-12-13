#!/bin/sh
# Redacted ownership check: User A creates a caption, User B tries to read,
# edit and delete it. Passwords and tokens are never printed.
BASE="${BASE:-http://127.0.0.1:5001}"
TS=$(date +%s)
PW="Test-$TS-pass"
A="usera$TS@example.com"
B="userb$TS@example.com"
JSON="Content-Type: application/json"

token_for() {
  curl -s -X POST "$BASE/auth/register" -H "$JSON" -d "{\"email\":\"$1\",\"password\":\"$PW\"}" > /dev/null
  curl -s -X POST "$BASE/auth/login" -H "$JSON" -d "{\"email\":\"$1\",\"password\":\"$PW\"}" \
    | python3 -c 'import sys,json; print(json.load(sys.stdin)["access_token"])'
}

TOKEN_A=$(token_for "$A")
TOKEN_B=$(token_for "$B")
echo "Registered and logged in User A and User B (tokens: [REDACTED])"
echo

echo "== User A: POST /captions"
RESP=$(curl -s -w '\n%{http_code}' -X POST "$BASE/captions" -H "$JSON" -H "Authorization: Bearer $TOKEN_A" \
  -d '{"hook":"Stop scrolling if you run a small business","caption_text":"3 ways to turn followers into customers this week.","platform":"instagram"}')
echo "$RESP" | sed '$d'
echo "status: $(echo "$RESP" | tail -n1)"
ID=$(echo "$RESP" | sed '$d' | python3 -c 'import sys,json; print(json.load(sys.stdin)["id"])')
echo

echo "== User A: GET /captions/$ID (owner)"
curl -s -w '\nstatus: %{http_code}\n' "$BASE/captions/$ID" -H "Authorization: Bearer $TOKEN_A"
echo
echo "== User B: GET /captions/$ID (not the owner)"
curl -s -w '\nstatus: %{http_code}\n' "$BASE/captions/$ID" -H "Authorization: Bearer $TOKEN_B"
echo
echo "== User B: PATCH /captions/$ID (not the owner)"
curl -s -w '\nstatus: %{http_code}\n' -X PATCH "$BASE/captions/$ID" -H "$JSON" -H "Authorization: Bearer $TOKEN_B" -d '{"hook":"hacked"}'
echo
echo "== User B: DELETE /captions/$ID (not the owner)"
curl -s -w '\nstatus: %{http_code}\n' -X DELETE "$BASE/captions/$ID" -H "Authorization: Bearer $TOKEN_B"
echo
echo "== No token: GET /captions/$ID"
curl -s -w '\nstatus: %{http_code}\n' "$BASE/captions/$ID"
echo
echo "== User A: GET /captions/$ID again (still unchanged)"
curl -s -w '\nstatus: %{http_code}\n' "$BASE/captions/$ID" -H "Authorization: Bearer $TOKEN_A"
