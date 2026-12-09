# How to start and stop the gateway

From the `infrastructure/` folder:

```bash
docker compose up -d        # starts database and gateway
docker compose ps           # both must appear as healthy
docker compose down         # stops without deleting data
```

The PostgreSQL data is in the `postgres_data` volume and `down` does not delete it. To delete it, use `docker compose down -v` (you lose the models and keys stored in the gateway; `setup.sh` recreates them).

To check that it responds: `curl -s http://127.0.0.1:4000/health/liveliness`.
