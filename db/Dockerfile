FROM postgres:16-alpine

# Copy schema and seed data to init directory so Postgres loads it on first start
COPY init-db.sql /docker-entrypoint-initdb.d/init-db.sql

EXPOSE 5432
