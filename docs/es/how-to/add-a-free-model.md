# Cómo añadir y evaluar un modelo gratuito

1. Mira qué modelos ofrece tu cuenta. Ejemplo con NVIDIA:

```bash
KEY=$(grep '^NVIDIA_API_KEY=' infrastructure/.env | cut -d= -f2-)
curl -s -H "Authorization: Bearer $KEY" https://integrate.api.nvidia.com/v1/models | python3 -c "import sys,json;print('\n'.join(sorted(m['id'] for m in json.load(sys.stdin)['data'])))"
```

2. Añádelo como alias siguiendo [Cómo cambiar el modelo detrás de un alias](change-a-model.md).
3. Pruébalo con **cuatro cosas**, no solo con "hola":
   - que devuelva `tool_calls` reales (un agente sin eso no sirve);
   - un bucle de varias herramientas encadenadas;
   - una tarea de código que puedas comprobar ejecutándola;
   - su latencia varias veces (algunos modelos varían de 1 s a 25 s).
4. Si lo propones en una PR, **incluye el resultado**, no solo "debería funcionar".

Un modelo que responde 200 a un saludo puede fallar en un bucle de agente. Nos pasó con Cloudflare: ver [Diagnosticar errores](diagnose-errors.md).
