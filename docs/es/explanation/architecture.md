# Explicación: arquitectura

```
Kilo (coordinator, architect, developer, tester, reviewer, designer)
        │
   LiteLLM  ── reintentos, cooldown y respaldo entre proveedores
        │
   NVIDIA · Groq · Cloudflare · OpenRouter   (+ DeepSeek, manual y de pago; PostgreSQL para la configuración)
```

## Las tres piezas

**Kilo** es la herramienta de agentes. Un agente principal (`coordinator`) recibe la tarea y la reparte entre subagentes con funciones y permisos distintos.

**LiteLLM** es una pasarela entre Kilo y los modelos. Kilo solo conoce un servidor local con nombres de alias (`code`, `review`...). Detrás, LiteLLM decide qué modelo real responde y qué hacer si falla.

**Los modelos** son de varios proveedores, gratuitos y de pago. Cambiar uno no obliga a tocar Kilo.

## Por qué existe la pasarela

Los modelos gratuitos fallan, se saturan o cambian sin avisar. Con una pasarela:

- un fallo de un proveedor no detiene al agente: LiteLLM pasa al siguiente (ver [Parámetros de respaldo](../reference/fallback-parameters.md));
- las claves de los proveedores viven en un solo sitio y Kilo solo recibe una clave virtual con límite de gasto;
- puedes cambiar el modelo de un alias sin reconfigurar a los agentes.

El coste es una pieza más que mantener (dos contenedores) y una latencia pequeña añadida.

## Por qué cada agente tiene un alias distinto

El trabajo no cuesta lo mismo en cada fase. El `developer` y el `tester` hacen casi todas las llamadas y el trabajo largo, así que usan el alias `code`, con un modelo gratuito grande. El `architect` y el `reviewer` hacen pocas llamadas pero necesitan razonar bien, y usan `review`, con un modelo más fuerte.

Es una hipótesis razonable, **no un resultado medido**: no comparamos si el `reviewer` encuentra más errores con un modelo que con otro.

## Dónde van tus proyectos

En `projects/`, que git ignora. El repositorio es la infraestructura; lo que los agentes construyen es tuyo y no se sube.

Para el modelo de seguridad, lee [Seguridad y confianza](security-and-trust.md).
