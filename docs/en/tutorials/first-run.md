# Tutorial: from zero to your first answer

When you finish, you will have the gateway running and a model answering you from Kilo. It takes about 10 minutes. Follow the steps exactly, without skipping any.

You need Linux or WSL2, Docker with Compose, Node.js 20+, Python 3 and **a free NVIDIA key** (you get it at build.nvidia.com).

## 1. Download the repository

```bash
git clone https://github.com/serrano1004/ai-orquestador.git
cd ai-orquestador
```

## 2. Install Kilo

```bash
npm install -g @kilocode/cli
kilo --version
```

It must show a version number.

## 3. Create your key file

```bash
cp infrastructure/.env.example infrastructure/.env
chmod 600 infrastructure/.env
```

Open `infrastructure/.env` with your editor and write your NVIDIA key after `NVIDIA_API_KEY=`. Leave the rest empty. Save the file.

## 4. Run the installer

```bash
infrastructure/scripts/setup.sh
```

You will see four steps. At the end it must say `Skills instaladas: 17`. If something fails, the message says what is missing.

## 5. Connect Kilo to the gateway

```bash
mkdir -p ~/.config/kilo
cp config/kilo.example.json ~/.config/kilo/kilo.json
```

The example looks for skills in `~/AI/skills/active`. **If you cloned the repository somewhere else**, edit `~/.config/kilo/kilo.json` and change that path in `skills.paths` to your folder (for example `/path/to/ai-orquestador/skills/active`). Without this, Kilo starts but does not see the skills.

## 6. Ask your first question

```bash
infrastructure/scripts/kilo.sh run -m litellm/fast "Responde solo: ok"
```

You should see a short answer. If you see `ok`, it worked.

> With only the NVIDIA key, the alias `fast` (which uses Groq) has no key and will not respond. Use `litellm/nvidia-nemotron` instead: `kilo.sh run -m litellm/nvidia-nemotron "Responde solo: ok"`.

## Next step

Ask an agent to build something: [Tutorial: your first task with agents](first-agent-task.md).
