#!/usr/bin/env bash
# Runs once, when the PostgreSQL container starts with an EMPTY data volume.
# It does not run again on restart. It creates the application role and database,
# and a separate role and database for the tests.
# It does NOT create the tables: that is exercise E04.

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres \
  -v app_db="$CAMPUS_DB_NAME" \
  -v app_user="$CAMPUS_DB_USER" \
  -v app_password="$CAMPUS_DB_PASSWORD" \
  -v test_db="$CAMPUS_TEST_DB_NAME" \
  -v test_user="$CAMPUS_TEST_DB_USER" \
  -v test_password="$CAMPUS_TEST_DB_PASSWORD" <<'SQL'
CREATE ROLE :"app_user" LOGIN PASSWORD :'app_password';
CREATE DATABASE :"app_db" OWNER :"app_user";
REVOKE ALL ON DATABASE :"app_db" FROM PUBLIC;

CREATE ROLE :"test_user" LOGIN PASSWORD :'test_password';
CREATE DATABASE :"test_db" OWNER :"test_user";
REVOKE ALL ON DATABASE :"test_db" FROM PUBLIC;
SQL
