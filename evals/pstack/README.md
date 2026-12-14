# pstack evals (DSH headless)

Suite ejecutada para las 60 skills pstack portadas (`skills/<name>/`),
en DSH headless real: 1 tarea orgánica por skill, brazo baseline vs
con-skill, workspace aislado por trial, grader determinista por artefacto.

## Cómo correr

```bash
# 1 tarea, 1 trial (secuencial; --jobs hasta 3 si el proveedor lo permite)
DSH_INSTALL_DIR=<dsh apps/cli> python3 evals/pstack/runner.py \
  --tasks TDD1,UNS1 --trials 1 --jobs 3 --run-id mi-corrida

python3 evals/pstack/aggregate.py \
  --results evals/pstack/results/mi-corrida/results.jsonl \
  --out evals/pstack/results/mi-corrida/summary.json
```

- Host: `node $DSH_INSTALL_DIR/lib/bin.js --profile headless --json
  --permission-mode workspace-write --approval-policy never`, con cwd =
  workspace del trial. Sin `--patch`: la skill se descubre desde
  `<ws>/.agents/skills/<name>/SKILL.md` (rank 200 de dsh-skill-filesystem).
- **59/60 skills son user-only** (`disable-model-invocation: true`): el
  modelo no puede auto-cargarlas. El brazo con-skill antepone
  `Load the skill named "<name>" first, then do the task below:` (el
  equivalente DSH de tipear `/<name>`). El trigger solo cuenta si el
  transcript muestra un `tool_call` `skill` con **ese** nombre.
- Paralelismo: `--jobs` acotado a 3 por el runner. Nunca más, por
  rate-limit del proveedor. Delay entre inicios: 5s por defecto.
- Métrica primaria: artifact pass (grader determinista), intención de
  tratar. Triggered y end-to-end se reportan aparte. Convergencia:
  |delta with_skill entre iteraciones consecutivas| < 1pp, dos veces.

## Resultados medidos (1 trial/tarea, grader actual)

| iter | with_skill | baseline | with-vs-base | trigger |
|---|---|---|---|---|
| iter0 (dsh-tanda2..17) | 56/60 = 93.33% | 56/60 = 93.33% | 0.00pp | 100% |
| iter1 (dsh-iter1-A..H + subsets) | 55/60 = 91.67% | 52/60 = 86.67% | +5.00pp | 100% |
| iter2 (dsh-iter2-A..H + FINAL4) | 55/60 = 91.67% | 50/60 = 83.33% | +8.34pp | 100% |

- |delta iter1→iter2| (with_skill) = **0.00pp** (< 1pp, primera lectura).
- Control iter3 (6 tareas estables, sin cambios de skill): 6/6 en ambos brazos — segunda lectura con delta 0.00pp.
- Los archivos crudos están en `results/` (gitignored): `iter0-dsh/`,
  `iter1-dsh-full/`, `iter2-dsh/` guardan los JSONL canónicos 1-trial.

## Lecciones codificadas en las skills (iter1/iter2)

- `figure-it-out`: escribir `plan.md` temprano (esqueleto) antes de deliberar.
- `ketchup-video`: slides numerados con subtítulo, re-leídos antes de entregar.
- `arena`: `synthesis.md` incremental por fase; nunca terminar sin síntesis.
- `create-formal-verification-skill`: generar el skill primero, verificar
  acotado después; sin instalar toolchains enteras en la tarea.
- `no-prose`: nunca título-solo; regla explícita con inventario o check.
- `reframe`: `terms.md` incremental, links verificados antes de citar.
- `principle-build-the-lever`: lever mínimo runnable en el mismo turno.

## Limitaciones honestas

- 1 trial/tarea: la varianza entre corridas domina el ruido fino
  (±1-3 tareas cambian de estado sin cambio de skill). Los deltas
  pequeños deben leerse con los intervalos de Wilson del summary.
- `arena` agota el timeout de 600s en ambos brazos (fan-out + síntesis
  no cierra a tiempo en este host/modelo): el artefacto incremental
  existe, incompleto. No se infló el timeout para maquillar el resultado.
- 7 trials de iter2-B se contaminaron por un merge sin resolver en el
  checkout DSH principal (boot roto); se re-corrieron con el worktree
  limpio `ext-bb1d075` y quedaron marcados (`results-merged.jsonl`).
