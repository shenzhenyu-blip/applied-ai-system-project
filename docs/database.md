# Database Guide

## Local Connection
To connect to the database locally, copy `.env.example` to `.env` and set `DATABASE_URL=postgresql://docubot:docubot@localhost:5432/docubot_dev`. The application reads this value through `database/settings.py`.

## Starting Postgres
For local development, run `docker compose up db`. This starts a PostgreSQL container with the database name `docubot_dev`, username `docubot`, and password `docubot`.

## Migrations
Run `python manage.py migrate` after starting the database. Migrations create the users, projects, and audit_logs tables.

## Connection Safety
Production database credentials must be stored as environment variables. Do not commit `.env` files or passwords to GitHub.
