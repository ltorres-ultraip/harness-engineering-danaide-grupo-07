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
| [specs/trazabilidad.toml](specs/trazabilidad.toml) | Asignación de archivos de prueba a historias | Al agregar pruebas de una fase |
| `.agents/skills/` | Skills de Codex, incluida revisión | Al preparar o revisar una fase |
| [docs/harness.md](docs/harness.md) | Comandos, poda y evidencia del harness | Al modificar sus herramientas |
| [docs/plataformas.md](docs/plataformas.md) | Configuración, hooks y comandos de Codex en Linux | Al preparar el entorno |

## Cómo se corre

Harness, con Python 3.12+ y pytest en el entorno activo, desde Bash en Linux:
`python -X utf8 -m pytest -q -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests`.

La aplicación está integrada mediante el PR #2; usar un entorno activo Python 3.14:

```text
python -m pip install -r requirements-test.txt
python -m pip install -c requirements-test.txt -e '.[test]'
python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
docker compose up -d --wait db
docker compose run --rm api python -m alembic upgrade head
docker compose up -d --wait api
```

Build y configuración externa previa: README de MDA-1. Suite completa: `--check --perfil completo`
con PostgreSQL de pruebas y Docker preparados. Lint del harness: `docs/plataformas.md`.
Harness integrado mediante el PR #4 y Gates mediante el PR #3; las verificaciones
de Gates y Harness Linux aprobaron sobre el merge `ec3bfac`. Evidencia: `docs/harness.md`.

## Cómo trabajamos

- **Recordá siempre:** lo que el repo no define se pregunta; no se inventa.
- Una rama por fase: `MDA-n-<slug>`, desde `main`.
- Un commit por tarea: `MDA-n T<k>: <qué>`.
- Cada criterio tiene una prueba; solo cuentan IDs consecutivos tras `test_`: `test_r13_r19_r20_...`.
- La identidad es historia y criterio: `MDA-1/R1` no acredita `MDA-4/R1`.
  Registrar las rutas en `specs/trazabilidad.toml`; las nuevas historias usan
  `tests/mda_<n>/` con `__init__.py`. El número es el de la historia, no el orden
  del backlog. Sin asignación, una prueba solo sirve como regresión.
- PR al `main` del fork (`origin`). `$cerrar-fase` lo prepara y una persona lo mergea.
- Correr el revisor antes del PR; el resultado automático no sustituye la revisión humana.
- Codex: `$cerrar-fase`, `$siguiente-fase`, `$revisar-cambios`.
- Linux usa Bash; seguir los comandos de `docs/plataformas.md`.

## Qué no se toca

- Tests aprobados: no se editan para que pasen; se corrige el código o el spec.
- Casillas del backlog: `$cerrar-fase` coordina el marcado tras revisión humana; el verificador no escribe.
- Migraciones creadas y versiones de `requirements-test.txt`: solo con una tarea explícita.
- `upstream` (repo de la cursada): no empujar ni abrir PR ahí.
