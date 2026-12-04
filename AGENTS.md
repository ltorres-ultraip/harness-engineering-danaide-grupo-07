# AGENTS.md

## Qué es

Mesa de Ayuda: API interna de tickets de soporte con SLA y escalamiento. Acuerdos del proyecto
(stack, calidad, seguridad, forma de trabajo): [constitution.md](constitution.md).

## Dónde está cada cosa

| Ruta | Qué es | Cuándo leerlo |
| --- | --- | --- |
| [constitution.md](constitution.md) | Acuerdos del proyecto | Antes de cualquier cambio |
| [README.md](README.md) | Stakeholders e historias `MDA-n` | Al abrir una fase |
| [specs/backlog.md](specs/backlog.md) | Orden de fases (primera casilla sin marcar) | Al elegir qué sigue |
| `specs/NNN-<slug>/spec.md` | Criterios `R<n>` de la fase | Antes de escribir tests o código |
| `specs/NNN-<slug>/plan.md`, `tasks.md` | Decisiones técnicas y tareas `T<nn>` | Al implementar una tarea |

## Cómo se corre

```bash
python -m pip install -c requirements-test.txt -e '.[test]'
python -m pytest -q
python -m uvicorn app.main:app --reload   # uvicorn aún no está en las dependencias
```

Lint: no hay linter configurado. No inventar un comando.

## Cómo trabajamos

- **Recordá siempre:** lo que el repo no define se pregunta; no se inventa.
- Una rama por fase: `MDA-n-<slug>`, desde `main`.
- Un commit por tarea: `MDA-n T<k>: <qué>`.
- Un test por criterio: `def test_r<n>_<qué verifica>` en `tests/test_r<NN>_*.py`.
- PR al `main` del fork (`origin`). `/cerrar-fase` lo prepara y una persona lo mergea.

## Qué no se toca

- Tests aprobados: no se editan para que pasen; se corrige el código o el spec.
- Casillas de `specs/backlog.md`: las marca solo `/cerrar-fase`.
- Migraciones creadas y versiones de `requirements-test.txt`: solo con una tarea explícita.
- `upstream` (repo de la cursada): no empujar ni abrir PR ahí.
