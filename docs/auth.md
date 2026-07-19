# Authentication Documentation

## Token Generation
The authentication token is generated in `auth/token_service.py` inside the `create_access_token(user_id, role)` function. The function signs a JWT using the `JWT_SECRET` environment variable and includes the user's id, role, and a 60-minute expiration time.

## Login Flow
Clients send `POST /auth/login` with an email and password. The server validates the credentials, loads the user's role, and then calls `create_access_token` to return an access token.

## Required Headers
Protected endpoints require the `Authorization: Bearer <token>` header. If the token is missing, expired, or signed with the wrong secret, the API returns `401 Unauthorized`.

## Security Notes
Tokens should never be stored in plain text logs. The application logs only the user id and request id so that debugging is possible without leaking secrets.
