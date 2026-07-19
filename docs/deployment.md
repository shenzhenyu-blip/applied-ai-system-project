# Deployment Notes

## Environment Variables
Production deployments require `DATABASE_URL`, `JWT_SECRET`, `LOG_LEVEL`, and `ALLOWED_ORIGINS`. The `JWT_SECRET` must be different from the local development secret.

## Deployment Steps
Build the container with `docker build -t docubot-api .`. Run database migrations before routing traffic to a new version. After deployment, check `/health` to confirm the API can reach the database.

## Rollback Plan
If a deployment fails, roll back to the previous container image and verify that migrations did not create incompatible schema changes.
