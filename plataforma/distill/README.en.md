# Isolated student for skill-distill

> 🇪🇸 [Español](README.md)

[skill-distill](https://github.com/sybil-solutions/skill-distill) (MIT) has Claude write a guide ("skill") for a weaker model: the student repeats a task, the teacher looks at where it went wrong, fixes the guide and repeats.

**Do not use its original adapters with open models.** The Claude one runs the student on your machine with permissions disabled. The one in this folder (`ai.sh`) runs it in the platform's container: no Internet, none of your files, and only the agents' key.

## Install

```bash
git clone https://github.com/sybil-solutions/skill-distill ~/AI/scratch/skill-distill
git -C ~/AI/scratch/skill-distill checkout 4c3b307          # reviewed version; review the changes before moving it
ln -s ~/AI/plataforma/distill/ai.sh ~/AI/scratch/skill-distill/skills/skill-distill/adapters/ai.sh
ln -s ~/AI/scratch/skill-distill/skills/skill-distill ~/.claude/skills/skill-distill
```

It also needs `tmux`.

## Use

The student is `ai:<alias>` (`ai:code`, `ai:review`…) or `ai:` to let normal routing decide. In `checks.sh` always use the isolated exam; `skill-distill` runs that script on your machine and the code is the student's:

```bash
python3 ~/AI/plataforma/distill/student.py check ~/AI/plataforma/evals/<task>
```

Do not use `capture_web.py` on the student's work: it starts its code on your machine.

The guide that convinces you is copied to `plataforma/guia-codigo.md` (it goes in every job request) after measuring it:

```bash
EVALS_DIR=evals-reserva python3 evals.py before            # with the current guide
EVALS_DIR=evals-reserva python3 evals.py after             # with the new one
```

## Limits

- `skill-distill` makes several attempts per version (3 by default) and up to 8 versions: it spends requests of the free models and Claude tokens (the teacher).
- The student's log records the coordinator's tools; of what each subagent does you only see the result.
