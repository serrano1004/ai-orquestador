# Tutorial: tu primera tarea con agentes

Al terminar habrás visto al `coordinator` repartir un trabajo entre agentes y tendrás un programa pequeño con tests. Necesitas haber hecho antes el [tutorial anterior](first-run.md).

> **Antes de empezar:** este tutorial usa `--auto`, que aprueba todo lo que no esté denegado, incluido instalar paquetes. Úsalo solo en la carpeta de prueba que vas a crear.

## 1. Crea una carpeta de proyecto

```bash
mkdir -p projects/hola && cd projects/hola
git init
```

La carpeta `projects/` está ignorada por git a propósito: aquí van tus proyectos y no se suben.

## 2. Escribe lo que quieres

```bash
cat > BRIEF.md <<'TXT'
# Calculadora de propinas
Un script en Python que recibe un importe y un porcentaje y muestra la propina.
Con tests usando unittest y un README de tres líneas.
TXT
```

## 3. Lanza al coordinador

Desde la raíz del repositorio:

```bash
infrastructure/scripts/kilo.sh run --auto --agent coordinator --dir "$PWD/projects/hola" \
  "Lee BRIEF.md y construye el proyecto. Delega en architect, developer y tester, y revisa con reviewer."
```

Verás líneas como `• Architect: ...` y `✓ Developer: ...`. Cada una es un agente trabajando.

## 4. Comprueba el resultado tú mismo

```bash
cd projects/hola
python3 -m unittest
```

Debe decir `OK`. **Que los tests pasen no demuestra que el programa haga lo que querías.** Ejecútalo y mira la salida.

## Qué has aprendido

Un agente principal (`coordinator`) reparte el trabajo en subagentes. Cada uno tiene permisos distintos: puedes ver cuáles en [Agentes y permisos](../reference/agents-and-permissions.md). Si quieres entender por qué se reparten así, lee [Arquitectura](../explanation/architecture.md).
