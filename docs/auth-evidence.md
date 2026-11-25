# Authentication test evidence

Generated: Wed Nov 25 08:51:43 EST 2026

Tokens appear only as shell variables ($BOB_TOKEN, $TAMPERED). No real tokens or passwords are included.

## 1. Stored password hashing
```
id  email   hash_method       hash_length
--  ------  ----------------  -----------
10  bob***  scrypt:32768:8:1  162        
```

## 2. No token on a protected route (expect 401)
```
$ curl -i http://127.0.0.1:5001/auth/me
HTTP/1.1 401 UNAUTHORIZED
Server: Werkzeug/3.1.9 Python/3.15.2
Date: Wed, 25 Nov 2026 13:51:43 GMT
Content-Type: application/json
Content-Length: 80
Connection: close

{"code":"invalid_token","message":"Missing or malformed Authorization header."}

```

## 3. Tampered token, one character changed (expect 401)
```
$ curl -i http://127.0.0.1:5001/auth/me -H "Authorization: Bearer $TAMPERED"
HTTP/1.1 401 UNAUTHORIZED
Server: Werkzeug/3.1.9 Python/3.15.2
Date: Wed, 25 Nov 2026 13:51:43 GMT
Content-Type: application/json
Content-Length: 55
Connection: close

{"code":"invalid_token","message":"Token is invalid."}

```

## 4. Valid non-admin token on an admin route (expect 403)
```
$ curl -i http://127.0.0.1:5001/admin/users -H "Authorization: Bearer $BOB_TOKEN"
HTTP/1.1 403 FORBIDDEN
Server: Werkzeug/3.1.9 Python/3.15.2
Date: Wed, 25 Nov 2026 13:51:43 GMT
Content-Type: application/json
Content-Length: 56
Connection: close

{"code":"forbidden","message":"Admin access required."}

```
