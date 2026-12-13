#!/bin/sh
# Redacted auth check. Passwords and tokens are never printed.
BASE="${BASE:-http://127.0.0.1:5001}"
EMAIL="test$(date +%s)@example.com"
PW="Test-$(date +%s)-pass"
show() { sed -E 's/"access_token": *"[^"]*"/"access_token": "[REDACTED]"/'; echo; }

echo "== POST /auth/register"
curl -s -w '\nstatus: %{http_code}\n' -X POST "$BASE/auth/register" -H "Content-Type: application/json" -d "{\"email\":\"$EMAIL\",\"password\":\"$PW\"}" | show
echo "== POST /auth/login (correct password)"
curl -s -w '\nstatus: %{http_code}\n' -X POST "$BASE/auth/login" -H "Content-Type: application/json" -d "{\"email\":\"$EMAIL\",\"password\":\"$PW\"}" | show
echo "== POST /auth/login (wrong password)"
curl -s -w '\nstatus: %{http_code}\n' -X POST "$BASE/auth/login" -H "Content-Type: application/json" -d "{\"email\":\"$EMAIL\",\"password\":\"wrong-$PW\"}" | show
echo "== POST /auth/login (unregistered email)"
curl -s -w '\nstatus: %{http_code}\n' -X POST "$BASE/auth/login" -H "Content-Type: application/json" -d "{\"email\":\"nobody$(date +%s)@example.com\",\"password\":\"$PW\"}" | show
