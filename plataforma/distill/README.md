# Alumno aislado para skill-distill

> 🇬🇧 [English](README.en.md)

[skill-distill](https://github.com/sybil-solutions/skill-distill) (MIT) hace que Claude escriba una guía («skill») para un modelo más débil:
el alumno repite una tarea, el profesor mira dónde se desvió, corrige la guía y repite.

**No uses sus adaptadores originales con modelos abiertos.** El de Claude ejecuta al alumno en tu máquina con los permisos
desactivados. El de esta carpeta (`ai.sh`) lo ejecuta en el contenedor de la plataforma: sin Internet, sin tus ficheros
y solo con la clave de los agentes.

## Instalar

```bash
git clone https://github.com/sybil-solutions/skill-distill ~/AI/scratch/skill-distill
git -C ~/AI/scratch/skill-distill checkout 4c3b307          # versión revisada; revisa los cambios antes de subirla
ln -s ~/AI/plataforma/distill/ai.sh ~/AI/scratch/skill-distill/skills/skill-distill/adapters/ai.sh
ln -s ~/AI/scratch/skill-distill/skills/skill-distill ~/.claude/skills/skill-distill
```

Necesita además `tmux`.

## Usar

El alumno es `ai:<alias>` (`ai:code`, `ai:review`…) o `ai:` para que decida el enrutado normal.
En `checks.sh` usa siempre el examen aislado; `skill-distill` lo ejecuta en tu máquina y el código es del alumno:

```bash
python3 ~/AI/plataforma/distill/student.py check ~/AI/plataforma/evals/<tarea>
```

No uses `capture_web.py` sobre el trabajo del alumno: arranca su código en tu máquina.

La guía que te convenza se copia a `plataforma/guia-codigo.md` (va en el encargo de cada trabajo) después de medirla:

```bash
EVALS_DIR=evals-reserva python3 evals.py antes            # con la guía actual
EVALS_DIR=evals-reserva python3 evals.py despues          # con la nueva
```

## Límites

- `skill-distill` hace varios intentos por versión (3 por defecto) y hasta 8 versiones: gasta peticiones de los modelos
  gratuitos y tokens de Claude (el profesor).
- El registro del alumno recoge las herramientas del coordinador; de lo que hace cada subagente solo se ve el resultado.
