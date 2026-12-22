# Explicación: el traspaso de contexto

Cuando un modelo falla y LiteLLM pasa a otro, el segundo recibe la misma conversación. Si es muy larga y el nuevo modelo tiene un límite pequeño, la petición falla o se trunca.

El traspaso (`handoff_hook.py`) lo evita: antes de enviar la petición a un modelo que no sea de contexto grande, sustituye los mensajes antiguos por un resumen y conserva literales los últimos.

## Decisiones y por qué

- **Se conservan literales los últimos mensajes** porque son los que el modelo necesita para continuar sin perder el hilo.
- **El resumen conserva rutas, comandos, nombres de funciones, identificadores de herramientas y errores exactos.** Un resumen vago ("arreglamos el login") no deja continuar; uno con datos exactos, sí.
- **Si el resumen falla, la petición sigue sin resumir.** Es preferible una petición larga a bloquear al agente.
- **El historial que va a Groq sí se resume**, y el que va a Nemotron Ultra o VL no, porque el límite de 8000 TPM del plan gratuito de Groq lo hace necesario.

## Qué no sabemos

El resumen lo escribía Gemini, que se retiró. Ahora lo hace `nvidia-nemotron`, y **no hemos probado su calidad en una sesión larga**. Tampoco sabemos a partir de qué tamaño compacta Kilo su propio historial.
