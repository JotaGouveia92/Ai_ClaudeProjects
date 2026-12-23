-- Run once per environment, as the database owner. Passwords never go into a migration:
--   psql "$ADMIN_DATABASE_URL" -v api_password="..." -v worker_password="..." -f set-role-passwords.sql
alter role studio_api login password :'api_password';
alter role studio_worker login password :'worker_password';
