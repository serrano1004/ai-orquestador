# Cómo arrancar y parar el gateway

Desde la carpeta `infrastructure/`:

```bash
docker compose up -d        # arranca base de datos y gateway
docker compose ps           # ambos deben aparecer como healthy
docker compose down         # para sin borrar datos
```

Los datos de PostgreSQL están en el volumen `postgres_data` y `down` no lo borra. Para borrarlo, `docker compose down -v` (pierdes los modelos y claves guardados en el gateway; `setup.sh` los recrea).

Para comprobar que responde: `curl -s http://127.0.0.1:4000/health/liveliness`.
