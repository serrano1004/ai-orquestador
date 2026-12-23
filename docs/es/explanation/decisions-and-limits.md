# Explicación: decisiones y límites

## Por qué `STORE_MODEL_IN_DB`

LiteLLM guarda los modelos en la base de datos para poder cambiarlos desde el panel sin reiniciar. La consecuencia incómoda es que el YAML deja de ser la fuente de verdad en una instalación que ya funciona: editarlo no cambia nada. En una instalación nueva, sí se carga. Las guías lo explican donde importa.

## Por qué hay modelos excluidos

Se prueban con una batería fija y se descartan los que no responden o son demasiado lentos. Hay dos tipos de exclusión:

- **Medida:** MiniMax tardaba de 33 a 40 s por petición, y Mistral Large 4 llegó a 730 s en total.
- **No explicada:** Kimi y GLM no respondieron con la clave usada y **no sabemos por qué**. Pueden funcionar con otra cuenta, así que no los damos por malos, solo por no probados.

## Por qué Gemini es de pago aquí

Se creía gratuito y devolvió un error 402 por falta de crédito, así que hoy solo está como respaldo de pago opcional. Es un ejemplo de por qué no conviene dar por gratuito algo sin comprobarlo con la clave real.

## Los modelos gratuitos tienen letra pequeña

- Los límites (por ejemplo, los 8000 TPM de Groq) y la disponibilidad **cambian sin avisar**.
- Que un modelo responda a un saludo no prueba que sirva como agente: Cloudflare respondía bien a peticiones simples y fallaba en el bucle de herramientas por un problema del adaptador.
- Los términos de uso de cada proveedor (por ejemplo, el uso de NVIDIA en producción o el de Copilot a través de una pasarela) **no los hemos revisado**. Compruébalos antes de usarlo en algo serio.

## Qué es cada tabla de resultados

Las pruebas son una sola ejecución por modelo. Orientan, no sentencian.
