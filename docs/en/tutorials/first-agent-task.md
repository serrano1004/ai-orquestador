# Tutorial: your first task with agents

When you finish, you will have seen the `coordinator` split a job among agents, and you will have a small program with tests. You need to have done the [previous tutorial](first-run.md) first.

> **Before you start:** this tutorial uses `--auto`, which approves everything that is not denied, including installing packages. Use it only in the test folder you are going to create.

## 1. Create a project folder

```bash
mkdir -p projects/hola && cd projects/hola
git init
```

The `projects/` folder is ignored by git on purpose: your projects go here and are not uploaded.

## 2. Write what you want

```bash
cat > BRIEF.md <<'TXT'
# Calculadora de propinas
Un script en Python que recibe un importe y un porcentaje y muestra la propina.
Con tests usando unittest y un README de tres líneas.
TXT
```

## 3. Launch the coordinator

From the root of the repository:

```bash
infrastructure/scripts/kilo.sh run --auto --agent coordinator --dir "$PWD/projects/hola" \
  "Lee BRIEF.md y construye el proyecto. Delega en architect, developer y tester, y revisa con reviewer."
```

You will see lines like `• Architect: ...` and `✓ Developer: ...`. Each one is an agent working.

## 4. Check the result yourself

```bash
cd projects/hola
python3 -m unittest
```

It must say `OK`. **Passing tests does not prove that the program does what you wanted.** Run it and look at the output.

## What you have learned

A main agent (`coordinator`) splits the work among subagents. Each one has different permissions: you can see which in [Agents and permissions](../reference/agents-and-permissions.md). If you want to understand why the work is split this way, read [Architecture](../explanation/architecture.md).
