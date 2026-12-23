# ai-orquestador

> 🇬🇧 [English version](README.en.md)

Un entorno local para que agentes de IA construyan proyectos por su cuenta: **Kilo Code** (agentes) → **LiteLLM** (pasarela con respaldo entre modelos) → modelos gratuitos y de pago. Todo corre en tu máquina y solo escucha en `127.0.0.1`.

```
Kilo (coordinator, architect, developer, tester, reviewer, designer)
        │
   LiteLLM  ── reintentos, cooldown y respaldo entre proveedores
        │
   NVIDIA · Groq · Cloudflare · OpenRouter   (gratuitos; PostgreSQL para la config)
   + opcionales: respaldo de pago (Anthropic, OpenAI, Gemini, DeepSeek) y modelo local (Ollama)
```

Los proyectos que creen los agentes van en `projects/`. Esa carpeta **no se sube a git**.

> **Estado:** proyecto personal en evolución. Lo documentado como "verificado" se probó; lo marcado como pendiente, no. Mira [`docs/es/index.md`](docs/es/index.md).

## Qué necesitas

| Requisito | Para qué | Comprobar |
|---|---|---|
| Linux o WSL2 | Los scripts son bash | `uname` |
| Docker y Docker Compose | Gateway y base de datos | `docker compose version` |
| Node.js 20+ y npm | Instalar Kilo | `node -v` |
| Python 3 | Scripts auxiliares | `python3 -V` |
| Al menos **una** clave de proveedor | Poder usar un modelo | ver abajo |

## Instalación

```bash
git clone https://github.com/serrano1004/ai-orquestador.git
cd ai-orquestador

# 1. Instala Kilo
npm install -g @kilocode/cli

# 2. Crea infrastructure/.env y rellénalo (ver "Claves")
cp infrastructure/.env.example infrastructure/.env
chmod 600 infrastructure/.env
# edita el fichero con tu editor y pon al menos una clave de proveedor

# 3. Instalador: arranca los contenedores, crea la clave de Kilo e instala las skills
infrastructure/scripts/setup.sh

# 4. Configura Kilo
mkdir -p ~/.config/kilo && cp config/kilo.example.json ~/.config/kilo/kilo.json

# 5. Prueba
infrastructure/scripts/kilo.sh run -m litellm/code "di hola"
```

`setup.sh` se puede repetir sin problema.

### Claves de proveedor (todas opcionales, pero necesitas alguna)

Ponlas **solo** en `infrastructure/.env`, con el editor. Nunca las pegues en un chat.

| Variable | Dónde se consigue | Coste |
|---|---|---|
| `NVIDIA_API_KEY` | build.nvidia.com | Gratuito con límites |
| `GROQ_API_KEY` | console.groq.com | Gratuito con límites (8000 TPM: solo sirve para tareas pequeñas) |
| `CLOUDFLARE_API_KEY` y `CLOUDFLARE_ACCOUNT_ID` | dash.cloudflare.com → Workers AI | Gratuito con límites |
| `OPENROUTER_API_KEY` | openrouter.ai | Gratuito con límites (solo modelos `:free`, último respaldo) |
| `DEEPSEEK_API_KEY` | platform.deepseek.com | **De pago** (saldo prepago). Solo para el alias manual `deepseek` |

Todos son gratuitos salvo `anthropic`, `openai`, `gemini` y `deepseek` (ver abajo).

### Modelos de pago (opcionales)

Por defecto **no se gasta nada**. Al arrancar, el gateway mira qué claves hay y monta las cadenas solo con esos modelos (`infrastructure/litellm/arranque.py`); no prueba con los que no tienen clave.

Para que haya respaldo de pago cuando fallen los gratuitos, en `infrastructure/.env`:

```
RESPALDO_DE_PAGO=anthropic,openai   # anthropic, openai, gemini, deepseek: los que quieras, en orden; vacío = nunca
ANTHROPIC_API_KEY=...               # o OPENAI_API_KEY, GEMINI_API_KEY, DEEPSEEK_API_KEY
ANTHROPIC_MODELO=anthropic/...      # opcional: otro modelo
```

Y vuelve a ejecutar `bash infrastructure/scripts/setup.sh`. Los de pago van siempre al final de cada cadena. Los agentes no pueden pedirlos directamente y su clave tiene un tope de 5 USD cada 30 días (según los precios que conozca LiteLLM; pon además un límite en tu proveedor). La clave de Kilo mantiene su tope de 10 USD.

### Modelo local como último recurso (Ollama)

Cuando fallan los gratuitos (y los de pago, si los activas), el gateway puede usar un modelo de tu máquina:

```
ollama pull qwen3.5:4b
# en infrastructure/.env: la dirección de Ollama vista desde los contenedores
OLLAMA_API_BASE=http://<ip>:11434
```

Sin esa línea no se usa. Es para no quedarse parado, no para dar la misma calidad: en una CPU de 16 núcleos sin GPU tarda un minuto en leer 14.000 tokens. `OLLAMA_MODELO` cambia el modelo (con prefijo `ollama_chat/`).

## Cómo se reparten los modelos

| Alias | Primer modelo | Respaldo | Lo usan |
|---|---|---|---|
| `smart` | `code` o `review`, según la tarea | el del elegido | developer, tester |
| `code` | NVIDIA Nemotron VL | Nemotron Lightning, OpenRouter | tareas de código (vía `smart`) |
| `review` | NVIDIA Nemotron 3 Ultra | Nemotron VL, OpenRouter | coordinator, architect, reviewer |
| `design` | NVIDIA Nemotron 3 Ultra | Nemotron VL, OpenRouter | designer |
| `fast` | Groq gpt-oss-120b | Cloudflare, Nemotron | tareas auxiliares |

Resultados de las pruebas por modelo, límites y exclusiones: [Modelos y alias](docs/es/reference/models-and-aliases.md).

## Crear un proyecto en modo automático

Con la [plataforma](plataforma/README.md) (web o comando `ai`), los agentes trabajan aislados, con modelos gratuitos (o con respaldo de pago si lo activas), y reintentan hasta que la comprobación pasa. A mano, con Kilo:

```bash
mkdir -p projects/mi-juego && cd projects/mi-juego
git init
# describe lo que quieres en un BRIEF.md
infrastructure/scripts/kilo.sh run --auto --agent coordinator --dir "$PWD" \
  "Lee BRIEF.md y construye el proyecto. Delega en architect, developer, designer, tester y reviewer."
```

> ⚠️ **`--auto` aprueba todo lo que no esté denegado**, incluido instalar paquetes y ejecutar comandos. Úsalo solo en carpetas de prueba. Que los tests pasen no demuestra que algo funcione: en nuestra prueba los agentes dieron por terminado un juego cuyas cartas no se veían. **Ábrelo y míralo tú.**

## Documentación

Organizada con [Diátaxis](https://diataxis.fr/). Empieza por el tutorial si es tu primera vez.

| Qué necesitas | Dónde |
|---|---|
| Aprender haciendo | [Tutoriales](docs/es/index.md#tutoriales-aprender-haciendo) |
| Resolver una tarea concreta | [Guías prácticas](docs/es/index.md#guías-prácticas-resolver-una-tarea-concreta) |
| Consultar datos exactos | [Referencia](docs/es/index.md#referencia-datos-exactos) |
| Entender el porqué | [Explicación](docs/es/index.md#explicación-entender-el-porqué) |
| Saber qué está verificado | [Estado del proyecto](docs/es/status.md) |

Índice completo: [`docs/es/index.md`](docs/es/index.md).

## Seguridad: léelo antes de usarlo

- El bash global de `config/kilo.example.json` está en **`ask`**: Kilo te pregunta antes de ejecutar comandos. Con `allow`, un agente puede leer tu `.env` usando un intérprete aunque haya reglas `deny`.
- El gateway solo escucha en `127.0.0.1`. No lo expongas sin autenticación.
- `setup.sh` crea la clave de Kilo con un presupuesto máximo de **10 USD**. La clave de los agentes solo llega a modelos de pago si activas `RESPALDO_DE_PAGO`, y con tope.

## Contribuir

Las contribuciones llegan por **pull request** y las revisa y fusiona el mantenedor. Lee [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licencia

[MIT](LICENSE). El software de terceros que se descarga al instalar se lista en [THIRD_PARTY.md](THIRD_PARTY.md).
