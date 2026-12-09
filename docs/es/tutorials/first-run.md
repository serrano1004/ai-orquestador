# Tutorial: de cero a tu primera respuesta

Al terminar tendrás el gateway funcionando y un modelo respondiéndote desde Kilo. Son unos 10 minutos. Sigue los pasos tal cual, sin saltarte ninguno.

Necesitas Linux o WSL2, Docker con Compose, Node.js 20+, Python 3 y **una clave gratuita de NVIDIA** (se consigue en build.nvidia.com).

## 1. Descarga el repositorio

```bash
git clone https://github.com/serrano1004/ai-orquestador.git
cd ai-orquestador
```

## 2. Instala Kilo

```bash
npm install -g @kilocode/cli
kilo --version
```

Debe mostrar un número de versión.

## 3. Crea tu fichero de claves

```bash
cp infrastructure/.env.example infrastructure/.env
chmod 600 infrastructure/.env
```

Abre `infrastructure/.env` con tu editor y escribe tu clave de NVIDIA después de `NVIDIA_API_KEY=`. Deja el resto vacío. Guarda el fichero.

## 4. Ejecuta el instalador

```bash
infrastructure/scripts/setup.sh
```

Verás cuatro pasos. Al final debe decir `Skills instaladas: 17`. Si algo falla, el mensaje dice qué falta.

## 5. Conecta Kilo con el gateway

```bash
mkdir -p ~/.config/kilo
cp config/kilo.example.json ~/.config/kilo/kilo.json
```

El ejemplo busca las skills en `~/AI/skills/active`. **Si clonaste el repositorio en otra carpeta**, edita `~/.config/kilo/kilo.json` y cambia esa ruta en `skills.paths` por la de tu carpeta (por ejemplo `/ruta/a/ai-orquestador/skills/active`). Sin eso, Kilo arranca pero no ve las skills.

## 6. Haz tu primera pregunta

```bash
infrastructure/scripts/kilo.sh run -m litellm/fast "Responde solo: ok"
```

Deberías ver una respuesta corta. Si ves `ok`, ha funcionado.

> Con solo la clave de NVIDIA, el alias `fast` (que usa Groq) no tiene clave y no responderá. Usa `litellm/nvidia-nemotron` en su lugar: `kilo.sh run -m litellm/nvidia-nemotron "Responde solo: ok"`.

## Siguiente paso

Pídele a un agente que construya algo: [Tutorial: tu primera tarea con agentes](first-agent-task.md).
