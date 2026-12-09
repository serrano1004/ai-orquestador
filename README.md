# ai-orquestador

> 🇬🇧 [English version](README.en.md)

Un entorno local para que agentes de IA construyan proyectos por su cuenta: **Kilo Code** (agentes) → **LiteLLM** (pasarela con respaldo entre modelos) → modelos gratuitos y de pago. Todo corre en tu máquina y solo escucha en `127.0.0.1`.

```
Kilo (coordinator, architect, developer, tester, reviewer, designer)
        │
   LiteLLM  ── reintentos, cooldown y respaldo entre proveedores
        │
   NVIDIA · Groq · Cloudflare · GitHub Copilot        (+ PostgreSQL para la config)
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
| GitHub Copilot | Se conecta en el panel de LiteLLM, no por variable | Requiere suscripción |

Si no tienes Copilot, los alias `copilot-sonnet`, `auto` y `review` no responderán. Cambia el modelo de esos alias en `infrastructure/litellm/config.yaml` por uno que sí tengas.

## Cómo se reparten los modelos

| Alias | Primer modelo | Respaldo | Lo usan |
|---|---|---|---|
| `code` | NVIDIA Nemotron 3 Ultra | Copilot Sonnet | coordinator, developer, tester |
| `review` | Copilot Sonnet | Nemotron Ultra | architect, reviewer |
| `design` | NVIDIA Nemotron VL | Copilot Sonnet | designer |
| `fast` | Groq gpt-oss-120b | Cloudflare, Nemotron | tareas auxiliares |

Resultados de las pruebas por modelo, límites y exclusiones: [Modelos y alias](docs/es/reference/models-and-aliases.md).

## Crear un proyecto en modo automático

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
- `setup.sh` crea la clave de Kilo con un presupuesto máximo de **10 USD**. Con modelos gratuitos no se gasta, pero Copilot puede consumir cuota.

## Contribuir

Las contribuciones llegan por **pull request** y las revisa y fusiona el mantenedor. Lee [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licencia

[MIT](LICENSE). El software de terceros que se descarga al instalar se lista en [THIRD_PARTY.md](THIRD_PARTY.md).
