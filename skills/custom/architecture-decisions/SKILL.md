---
name: architecture-decisions
description: Use when a change alters structure, dependencies, data flow or external services. Records the decision as an ADR before implementation.
---

# Decisiones de arquitectura (ADR)

1. Antes de codificar, escribe `docs/adr/NNNN-titulo.md` (número secuencial, sin reutilizar).
2. Secciones obligatorias: Contexto, Decisión, Alternativas descartadas (mínimo una), Consecuencias, Estado (propuesta | aceptada | reemplazada por NNNN).
3. Ley de la pereza: si la decisión se puede tomar sin dependencia nueva ni capa nueva, dilo y no crees ADR.
4. No añadas dependencias externas, servicios o capas sin ADR aceptado.
5. Si el cambio contradice un ADR aceptado, crea un ADR nuevo que lo reemplace; no edites el antiguo.
