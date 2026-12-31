# Kit de verificación y harness seguro (clase 4)

El kit de la rama `referencia/clase-04` se adaptó al flujo del grupo con Codex en Linux.
La configuración vigente del grupo usa las siguientes herramientas:

| Pieza | Archivo | Qué hace |
|---|---|---|
| Workflow de gates | `.github/workflows/gates.yml` | En cada PR y en cada push a `main`: trazabilidad, eval, secretos, tests y lint |
| Gate de trazabilidad | `gates/trazabilidad.py` | Una fase tachada en el backlog tiene un `test_r<n>_...` por criterio, asignado a su historia en `specs/trazabilidad.toml`; si no, rojo |
| Eval de los specs | `evals/eval_spec.py` | Rúbrica de 0 a 100: ids, forma EARS, tamaño, secciones, sin stack. Umbral arriba del archivo |
| Hook `spec_primero` de Codex | `scripts/hooks/spec_primero.py`; `.codex/hooks.json` | Para determinadas ediciones de aplicación, exige rama de fase y spec |
| Workflow del harness | `.github/workflows/harness.yml` | Diagnóstico, tests y lint del harness; recolección y checks T16 en la imagen |
| GitLab | `docs/gitlab-ci.md` | Ejemplo para adaptar; no es el CI activo del grupo |
| Checklist | `docs/checklist-harness-seguro.md` | Controles del grupo, evidencia y pendientes |

La integración heredada de Cursor se retiró. Los hooks `comandos` y `contexto` del kit no tienen
equivalentes implementados en Codex en este repositorio. El hook `spec_primero` permite continuar
ante errores propios; no sustituye los permisos ni el aislamiento del entorno y solo cubre
las herramientas que intercepta. Su configuración y los límites de la evidencia están en
[plataformas.md](plataformas.md#hook-de-codex) y [harness.md](harness.md).

El gate de trazabilidad vincula por historia y criterio mediante la asignación de archivos en
`specs/trazabilidad.toml`: un `test_r3` de MDA-1 no acredita MDA-4/R3. Este aislamiento está
implementado desde `ad0d46c` e incluido en la entrega publicada `e0dcf8a` de
`MDA-4-prioridad`, con PR #6 abierto y Gates/Harness aprobados; falta integrarlo en `main`.
El [estado comprobado al 31/12/2026](../specs/002-sla-prioridad/validation.md#estado-de-entrega-al-31122026)
registra la evidencia remota. El contrato y la validación local están en
[harness.md](harness.md#trazabilidad-por-historia). Revisar historia, criterio y contenido de
cada test en el PR. La eval comprueba señales de forma, no garantiza calidad.
Gitleaks ayuda a detectar posibles secretos, pero no garantiza encontrarlos todos.
Para bloquear el merge, exigir el check correspondiente en la configuración del repositorio.

## Mantener la adaptación

Revisar el estado antes de modificar la rama `gates` existente:

```bash
git status --short
git branch --show-current
git diff
```

Para incorporar cambios futuros del kit, revisar cada diferencia contra esta adaptación.
No copiar carpetas completas sobre los workflows, las herramientas ni la documentación del grupo.

Después:

1. Comprobar que las Actions estén habilitadas en el fork.
2. Mantener `COMANDO_TESTS` en `.github/workflows/gates.yml` para los tests de eval y gates.
   La suite completa de la aplicación corre en otro paso con PostgreSQL y Compose.
3. Mantener los tests del hook de Codex y del verificador en el workflow del harness.
4. Revisar los cambios y sus resultados antes del PR de `gates` al `main` del fork.

## Probar los controles en la máquina

Desde la raíz, con Python y las dependencias de pruebas preparados según
[plataformas.md](plataformas.md#preparar-python-para-el-harness):

```bash
PYTEST_ADDOPTS= python -m pytest -o addopts= -q -p no:cacheprovider evals/tests gates/tests
PYTEST_ADDOPTS= python -X utf8 -m pytest -o addopts= -q -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests
python evals/eval_spec.py
python gates/trazabilidad.py
```

Estos tests verifican los contratos de las herramientas; no acreditan activación del hook en el
cliente ni la suite funcional completa de la aplicación. Para revisar la confianza del proyecto,
la carga de skills y los casos de bloqueo y permiso en Codex, seguir
[plataformas.md](plataformas.md#hook-de-codex).
