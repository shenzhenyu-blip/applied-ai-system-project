# Troubleshooting Guide

## Login Returns 401
A `401 Unauthorized` during login usually means the email or password is incorrect. A `401` on protected endpoints usually means the bearer token is missing, expired, or signed with the wrong `JWT_SECRET`.

## Database Connection Fails
If the database connection fails locally, confirm that Docker is running and that `docker compose up db` started the PostgreSQL container. Also check that `DATABASE_URL` is present in `.env` and matches the local connection string.

## Users Endpoint Returns 403
`GET /api/users` requires an admin role. A non-admin user will receive `403 Forbidden` even if the token is valid.

## Empty Search Results
If documentation search returns no results, check that files are stored in the `docs/` folder and use `.md` or `.txt` extensions.
