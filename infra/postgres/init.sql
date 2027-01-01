CREATE ROLE unearth_ro LOGIN PASSWORD 'unearth_ro';
CREATE DATABASE legacy_demo;
\connect legacy_demo
GRANT CONNECT ON DATABASE legacy_demo TO unearth_ro;
GRANT USAGE ON SCHEMA public TO unearth_ro;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO unearth_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO unearth_ro;
