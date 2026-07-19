# API Endpoints

## User Endpoints
`GET /api/users` returns all active users. It requires an admin role and returns a JSON array with `id`, `email`, `display_name`, and `role` fields.

`GET /api/users/{user_id}` returns one user by id. It can be used by admins or by the same user requesting their own profile.

`POST /api/users` creates a new user. It requires an admin role and validates that the email is unique.

## Project Endpoints
`GET /api/projects` returns all projects visible to the authenticated user. Admins see every project, while normal users see only projects where they are assigned.

`POST /api/projects` creates a project and assigns the authenticated user as the owner.

## Error Responses
Validation errors return `400 Bad Request`. Permission problems return `403 Forbidden`. Missing resources return `404 Not Found`.
