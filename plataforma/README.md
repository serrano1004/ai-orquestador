# Plataforma: agentes que hacen proyectos y se corrigen

> 🇬🇧 [English](README.en.md)

Describes un proyecto, los agentes lo construyen en `projects/<nombre>` (el coordinador lo hace y puede delegar en desarrollador, pruebas y revisor; en las tareas pequeñas probadas no delegó) y la plataforma comprueba el resultado. Si falla, les devuelve el error y lo intentan otra vez. Usa modelos gratuitos; los de pago solo como respaldo si los activas (ver el README principal).

## Puesta en marcha (una vez)

Los comandos suponen el repositorio en `~/AI`. Si está en otra carpeta, ajusta las rutas y exporta `AI_HOME` con ella.

```bash
bash ~/AI/infrastructure/scripts/setup.sh        # crea la clave de los agentes y aplica la configuración
ln -s ~/AI/plataforma/ai.py ~/.local/bin/ai      # comando «ai»
chmod +x ~/AI/plataforma/ai.py
```

La primera ejecución construye la imagen `ai-agente:1` (unos 1,5 GB).

## Uso

```bash
ai tablero                                   # web en http://127.0.0.1:8777
ai nuevo lista-compra "Una lista de la compra por línea de comandos en Python, con pruebas"
ai lista                                     # estado de todos
ai ver 3                                     # registro del trabajo 3
ai parar 3
ai reanudar 3
```

Opciones de `ai nuevo`: `--check "comando"` (por defecto `python3 -m pytest -q`) e `--intentos N` (por defecto 4). Desde VS Code, los mismos comandos en su terminal.

Estados: `en_cola`, `trabajando`, `comprobando`, `ok` (la comprobación pasó) y `necesita_ayuda` (mismo fallo dos veces o sin intentos).

## Contexto y «por dónde vamos»

- **Cambio de modelo (respaldo):** el historial completo viaja en cada petición, así que el modelo de respaldo recibe lo mismo. Solo se resume si es enorme (`handoff_hook.py`).
- **Entre intentos y al reanudar:** el agente sigue su conversación anterior y recibe la salida del fallo. Cada intento queda en el git del proyecto.
- **Menos contexto:** los agentes cargan `config/instrucciones-brevedad.md` (respuestas telegráficas y código mínimo) más reglas para leer y escribir poco. Las instrucciones son una petición: cada modelo las cumple a su manera.
- **Bitácora:** los agentes mantienen `AVANCE.md` (hecho, pendiente, decisiones); el tablero la muestra en «Por dónde van». La escriben ellos: es una guía, no una prueba.

## Examen oculto

Los agentes escriben sus propias pruebas, así que «ok» solo significa que pasan las suyas. Para juzgar de verdad, deja pruebas tuyas en `projects/.ai/examenes/<nombre>/`. Los agentes no ven la carpeta; si fallan, reciben la salida del error (que incluye el fragmento de la prueba que falla).

Límite: el examen importa el código del agente, así que un código hostil a propósito podría leerlo o forzar la salida. Protege de errores y atajos, no de un atacante.

## Aislamiento

| Qué | Cómo |
|---|---|
| Archivos | El contenedor solo ve `projects/<nombre>` y su configuración (solo lectura) |
| Red | Red interna sin internet; solo alcanza el gateway |
| Claves | Solo `AI_AGENTS_KEY`: no puede pedir modelos de pago. Con `RESPALDO_DE_PAGO` llega a ellos como respaldo, con tope de 5 USD cada 30 días |
| Comprobación | Otro contenedor, sin red ni claves |
| Carpetas tuyas | No acepta un nombre de proyecto que ya exista y no haya creado ella |
| Tablero | Solo `127.0.0.1` |

## Límites

- Sin internet no pueden instalar dependencias: tienen Python 3, pytest, Node 22 y git. Lo demás se añade en el `Dockerfile`.
- Sirve para proyectos pequeños y con pruebas. Los modelos gratuitos se equivocan y tienen límites de peticiones; corre un trabajo cada vez.
- Pueden hacer trampas para pasar la comprobación (en una prueba crearon commits a mano). Revisa el resultado.
- El contenido de `projects/<nombre>` lo ha escrito un modelo, incluido su `.git/`. Léelo antes de ejecutarlo o de abrirlo como carpeta de confianza en tu equipo.
- Cada trabajo deja un volumen de Docker `ai-home-<id>` con su sesión; no se borran solos.
- Los textos se envían a NVIDIA, Groq, Cloudflare u OpenRouter (respaldo). No metas datos de clientes. Sus condiciones de uso no están revisadas.

## Pruebas

```bash
cd ~/AI/plataforma && python3 -m unittest -v
```

## Medir y mejorar a los agentes

`evals.py` lanza un banco de tareas con examen oculto y cuenta cuántas salen a la primera:

```bash
python3 evals.py base                           # las 10 de evals/
EVALS_DIR=evals-reserva python3 evals.py base   # las 6 que no se usan para escribir la guía
```

Los resultados quedan en `projects/.ai/evals/`. Cada etiqueta se ejecuta una vez; para repetir, usa otra.

`guia-codigo.md` se añade al encargo de cada trabajo (`AI_GUIA=` vacía la desactiva). Puesta en las instrucciones de los
agentes no cambiaba nada: 2 de 6 tareas de reserva, igual que sin ella; en el encargo, 5 de 6 (un intento por tarea, y
el método se eligió con esas mismas 6). Escríbela a partir
de fallos reales y mídela en las tareas de reserva: si no sube el número de aciertos, no aporta. Con un intento por
tarea, una diferencia de una o dos tareas puede ser azar.

Para que Claude destile guías con [skill-distill](distill/README.md), el alumno corre aislado.

