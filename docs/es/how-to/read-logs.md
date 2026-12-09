# Cómo leer los registros

```bash
cd infrastructure
docker compose logs -f litellm                       # en directo
docker compose logs litellm | grep -i error          # errores de proveedor
docker compose logs litellm | grep -i fallback       # cambios de modelo
docker compose logs litellm | grep "HANDOFF model="  # resúmenes de traspaso
```

Los registros pueden contener fragmentos de tus peticiones. **No los compartas sin revisarlos.**
