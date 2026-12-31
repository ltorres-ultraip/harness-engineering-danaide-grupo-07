# MDA-4 — Evidencia de implementación

## Estado de entrega al 31/12/2026

**T01–T13 implementadas y publicadas** en `origin/MDA-4-prioridad` desde
`e0dcf8a`. Última revisión comprobada:
`80f0d317196aa683bd4dd72b0cd59ad6f0b04cea`, incluida la corrección documental
posterior. El [PR #6](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/6)
está abierto hacia `main` del fork, con siete checks aprobados sobre ese SHA:
[Gates](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52971103984)
y [Harness](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52971103992).

La [verificación de cierre](#verificación-de-cierre--31122026) mediante
`$cerrar-fase` fue satisfactoria: perfil completo con **1625 pruebas aprobadas,
cero omitidas y R1–R13 propios acreditados**, 206.85 s. Las herramientas
aprobaron **200 pruebas y 42 subtests**, 21.44 s. Esa sección conserva los
comandos, el entorno y los límites de la ejecución.

**MDA-4 sigue abierta:** faltan revisión y aprobación humana, marcado del
backlog e integración en `main`; no hay revisiones humanas registradas en la
consulta del PR. Las nuevas modificaciones documentales de cierre y su
sincronización permanecen locales y no están incluidas en los checks de `80f0d31`.
Los apartados históricos conservan sus resultados y pendientes originales.

## Comprobación histórica de publicación de e0dcf8a · 31/12/2026

El siguiente bloque registra la consulta anterior a la publicación de
`80f0d31`; sus referencias a cambios locales y verificaciones pendientes
describen aquel momento.

**T01–T13 completadas localmente y publicadas** en `origin/MDA-4-prioridad`,
commit `e0dcf8a4252dde793762a8aa0cc6b3f74e0afe0a`.
El [PR #6](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/6)
está abierto hacia `main` del fork, sin revisiones registradas ni merge.
**MDA-4 sigue abierta:** faltan revisión y aprobación humana, coordinación del
cierre mediante `$cerrar-fase` e integración en `main`.

Comprobación de solo lectura realizada el 31/12/2026 con `git ls-remote origin`
para ambas ramas y la API de GitHub para el PR, sus revisiones, los checks y
las ejecuciones de Actions:

- `MDA-4-prioridad`: `e0dcf8a`; `main`: `37021f6`, sin integrar MDA-4.
- [Gates aprobado](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52784102748)
  y [Harness Linux aprobado](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52784102695)
  por el evento `pull_request`, ambos sobre `e0dcf8a`; los siete checks terminaron
  con `success`. Esta evidencia incluye el ajuste de trazabilidad y T01–T13.
- La consulta de revisiones del PR devolvió una lista vacía; el PR continúa
  abierto y `merged_at` es nulo.

Este estado actualiza los pendientes de publicación y CI registrados al terminar
T13. Los apartados siguientes conservan la evidencia histórica de cada tarea;
sus pendientes describen aquel momento. Los checks citados acreditan `e0dcf8a`,
sin incluir esta corrección documental todavía local. No se reejecutó la suite
funcional para esta corrección ni se cambió la casilla del backlog.

Validación de esta corrección documental: `git diff --check` sin errores y
`python3 -B evals/eval_spec.py specs/002-sla-prioridad/spec.md` aprobado con
80/100. Comprobación local de los nueve Markdown modificados: 96 enlaces
locales y sus anclas válidos; criterios R1–R13, casillas del backlog y evidencia
histórica de T01–T13 conservados. No se modificaron aplicación ni pruebas.

## T01 · RED · 30/12/2026

Estado al finalizar RED: pruebas preparadas; GREEN y cierre pendientes de aprobación explícita.
Esta evidencia no acredita R1 aprobado ni cierre de fase.

### Inspección y entorno

- Rama `MDA-4-prioridad`, HEAD inicial `495e6fc`; índice y árbol de trabajo
  limpios al comenzar. No se ejecutaron operaciones Git de escritura.
- T01 depende del spec y del plan aprobados; no depende de T02–T13.
  Se cubre R1 y el contrato técnico D2; R11 se prepara, pero no se acredita
  completo: las consultas de tickets anteriores corresponden a T08.
- El Python inicial era 3.10.12, sin pytest; el enlace local a Python 3.14
  apuntaba a un archivo inexistente. Se preparó CPython 3.14.11 en
  `/tmp/mda4-t01/python` y un venv en `/tmp/mda4-t01/venv`.
- Distribución: `astral-sh/python-build-standalone`, release `20261215`, archivo
  `cpython-3.14.11+20261215-x86_64-unknown-linux-gnu-install_only.tar.gz`.
  SHA256 contrastado con los metadatos de la release:
  `a4077fcbc4043af06bde0e6739bacc660dcbacb52d39d0f69287031f6113d018`.
- Se instalaron las versiones exactas de `requirements-test.txt` en el venv,
  sin cambiar dependencias del repo. `python -m pip check`: salida 0,
  `No broken requirements found`.
- La suite inicial dentro del sandbox quedó detenida durante contratos HTTP.
  Se terminó ese proceso y se repitió en el host, con límite de 120 segundos:
  **1145 passed, 174 deselected**, salida 0, 25.64 s.
  PostgreSQL y Compose no se ejecutaron: están excluidos del perfil SQLite.
- Aislamiento de trazabilidad antes de los cambios: **45 passed**, salida 0.

### Interfaz temporal autorizada

El usuario autorizó expresamente usar un directorio temporal para la interfaz
mínima y avanzar con las pruebas. No se creó `app/sla.py` en el repo.

Contrato interno propuesto para T01:
`calcular_vencimientos(*, prioridad, fecha_creacion) -> tuple[datetime, datetime]`,
en orden primera respuesta y resolución, representados en Buenos Aires.
No anticipa hitos, situaciones, middleware ni enriquecimiento HTTP.

Contenido completo de `/tmp/mda4-t01/interfaz/app/sla.py`:

```python
"""Interfaz temporal autorizada para RED; no implementa reglas de SLA."""


def calcular_vencimientos(*, prioridad, fecha_creacion):
    """Pendiente: calcular los dos vencimientos y validar la zona de creación."""
    return (None, None)
```

El lanzador `/tmp/mda4-t01/ejecutar_red.py` agrega únicamente esa ruta al final
de `app.__path__`, sin sustituir el paquete productivo ni módulos existentes.
Rechaza ejecutarse si ya encuentra un `app.sla` productivo. Su contenido:

```python
"""Cargar la interfaz temporal sin sustituir ningún módulo productivo existente."""

from importlib.util import find_spec
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
import app

if find_spec('app.sla') is not None:
    raise SystemExit('Ya existe app.sla: ejecutar pytest directamente sin interfaz temporal.')
app.__path__.append('/tmp/mda4-t01/interfaz/app')
import app.sla
import pytest

print(f'Interfaz temporal RED: {app.sla.__file__}', flush=True)
raise SystemExit(pytest.main(sys.argv[1:]))
```

### Pruebas y causas observadas

Archivo: `tests/mda_4/test_plazos.py`. Todos los resultados esperados son
fechas explícitas; la comparación verifica instantes y representación ISO
para evitar que la igualdad de datetime oculte una zona de salida incorrecta.

| Función | Casos | Qué verifica | Causa observada de RED temporal |
| --- | ---: | --- | --- |
| `test_r1_plazos_desde_minuto_persistido_independientes_del_nivel` | 12 | Cuatro prioridades por niveles 1/2/3, ambos plazos desde el minuto leído realmente en otra sesión SQLite, sin recuperar segundos. | Persistencia y precisión pasan; `(None, None)` no coincide con los vencimientos explícitos. |
| `test_r1_horas_corridas_en_noches_feriados_y_cambios_de_calendario` | 8 | Noches, viernes a lunes, feriado sin prórroga y cruces de día, mes y año. | Faltan los dos vencimientos esperados. |
| `test_r1_offsets_equivalentes_producen_vencimientos_en_buenos_aires` | 12 | Cuatro prioridades por tres offsets del mismo instante, con salida Buenos Aires. | Faltan los vencimientos y su representación. |
| `test_r1_suma_tiempo_transcurrido_ante_cambio_historico_de_offset` | 2 | Ocho y 72 horas corridas ante adelanto y atraso históricos del reloj argentino. | Faltan los vencimientos calculados sobre instantes UTC. |
| `test_rechaza_fecha_de_creacion_sin_zona` | 4 | Rechazo técnico de creación sin zona, para cada prioridad, según D2. | `DID NOT RAISE ValueError`. |

Resultado contra la interfaz temporal: **38 failed**, salida 1, sin errores
de recolección, sintaxis o infraestructura. Las dos zonas del host repiten
**38 failed**; esto demuestra que las pruebas llegan a sus aserciones en
ambos entornos, no que el cálculo ausente sea independiente de la zona.

Sin el lanzador temporal, pytest devuelve salida 2 durante recolección por
`ModuleNotFoundError: No module named 'app.sla'`. Ese error no se cuenta como
RED funcional. Los fallos anteriores describen exclusivamente la interfaz
mínima temporal; no son fallos observados en una implementación productiva.

### Comandos ejecutados

Desde la raíz del repo, `python` en los comandos siguientes designa
`/tmp/mda4-t01/venv/bin/python`. Las ejecuciones de pytest usaron
`PYTHONDONTWRITEBYTECODE=1`.

```bash
python -m pip install --disable-pip-version-check --no-cache-dir -r requirements-test.txt
python -m pip check
# Suite inicial, antes de crear pruebas MDA-4; ejecutada en el host.
timeout 120 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
python -X utf8 -m pytest scripts/tests/test_trazabilidad_historias.py -q -o addopts= -p no:cacheprovider
python -X utf8 /tmp/mda4-t01/ejecutar_red.py tests/mda_4/test_plazos.py -q -o addopts= -p no:cacheprovider -W error --tb=short
TZ=UTC python -X utf8 /tmp/mda4-t01/ejecutar_red.py tests/mda_4/test_plazos.py -q -o addopts= -p no:cacheprovider -W error --tb=no
TZ=America/Argentina/Buenos_Aires python -X utf8 /tmp/mda4-t01/ejecutar_red.py tests/mda_4/test_plazos.py -q -o addopts= -p no:cacheprovider -W error --tb=no
# Sin interfaz temporal: limitación de recolección, no RED funcional.
python -X utf8 -m pytest tests/mda_4/test_plazos.py -q -o addopts= -p no:cacheprovider -W error
python -B gates/trazabilidad.py
git diff --check
```

La suite de trazabilidad se repitió después del registro: **45 passed**,
salida 0. El gate da salida 0 e identifica únicamente R1 con pruebas propias
en MDA-4; R2–R13 siguen sin pruebas propias. Es análisis de existencia,
no aprobación funcional ni GREEN de R1.

Logs locales en `/tmp/mda4-t01/`: `baseline-sqlite-host.log`,
`baseline-trazabilidad.log`, `red-temporal.log`, `red-utc.log`,
`red-argentina.log`, `sin-interfaz-temporal.log`, `trazabilidad-red.log`
y `gate-trazabilidad.log`. Los archivos temporales pueden desaparecer;
la interfaz y el lanzador quedan reproducidos arriba.

Cambios del repo: paquete y pruebas MDA-4, registro exclusivo de esa historia
y este documento de evidencia. Sin cambios productivos, migraciones,
dependencias, pruebas históricas, spec, plan, tareas o backlog. Sin staging
ni commit. No se ejecutaron GREEN, regresión posterior a GREEN, lint,
PostgreSQL, Docker ni CI.

## T01 · GREEN · 30/12/2026

El usuario aprobó expresamente RED y el paso a GREEN en esta conversación.
Estado al presentar GREEN: implementación verificada, pendiente de aprobación de GREEN
antes del cierre. T01 continúa pendiente en `tasks.md`.

### Implementación y alcance

- Se agregó únicamente `app/sla.py` como código productivo: tabla fija para
  las prioridades existentes y `calcular_vencimientos` con el contrato
  presentado en RED. Devuelve una tupla de dos datetime, primera respuesta
  y resolución; no incorpora las situaciones ni los DTO de tareas siguientes.
- Rechaza fechas sin zona con `ValueError`. Convierte la creación registrada
  a UTC, suma cada duración desde esa misma creación y convierte ambos
  resultados a `America/Argentina/Buenos_Aires`. Conserva la precisión
  persistida; no agrega un reloj ni reinicia plazos de tickets antiguos.
- El módulo usa solo la biblioteca estándar, sin ORM, autenticación, routers,
  base de datos, red ni dependencias del harness. No recibe el nivel de soporte.
- Se comprobó que el módulo importado es el `app/sla.py` del checkout.
  Ninguna ejecución GREEN usa el lanzador ni la interfaz temporal de RED.
- Las pruebas aprobadas y el registro de trazabilidad conservan exactamente
  sus bytes de RED, comprobados mediante SHA256. No se modificaron pruebas
  históricas ni código de tareas anteriores.

### Comandos y resultados

Mismo Python 3.14.11 temporal y dependencias fijadas de RED. Desde la raíz:

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_plazos.py -q -o addopts= -p no:cacheprovider -W error
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_plazos.py -q -o addopts= -p no:cacheprovider -W error
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_plazos.py -q -o addopts= -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 120 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
PYTHONDONTWRITEBYTECODE=1 python -B gates/trazabilidad.py
git diff --check
```

| Validación | Resultado observado |
| --- | --- |
| Pruebas T01 contra módulo productivo | 38 passed, salida 0, 0.13 s |
| T01 con `TZ=UTC` | 38 passed, salida 0, 0.11 s |
| T01 con `TZ=America/Argentina/Buenos_Aires` | 38 passed, salida 0, 0.11 s |
| Regresión SQLite completa, ejecutada en el host | 1183 passed, 174 deselected, salida 0, 17.00 s |
| Harness, scripts, gates y evals; incluye aislamiento por historia | 200 passed, 42 subtests passed, salida 0, 18.97 s |
| Gate de trazabilidad | Salida 0; MDA-1 conserva R1–R29; MDA-4 tiene pruebas propias de R1 y R2–R13 pendientes |
| Espacios y sintaxis de los archivos nuevos | Sin errores |

Logs de regresión en `/tmp/mda4-t01/green-sqlite.log` y
`/tmp/mda4-t01/green-herramientas.log`. El diff completo de la tarea,
incluidos archivos nuevos, queda en `/tmp/mda4-t01/green.diff` para revisión.

Alcance de evidencia: R1 y el rechazo técnico de fechas sin zona pasan en la
implementación productiva. R11 completo y R2–R13 continúan pendientes de sus
tareas. PostgreSQL y Compose están excluidos del perfil ejecutado; no se
ejecutaron Docker, lint, CI ni verificación de cierre de fase.

Al comenzar GREEN ya existían las pruebas, el registro y este documento de
RED, todos de esta misma tarea. GREEN agrega el módulo y esta evidencia.
Sin cambios a spec, plan, backlog, tareas, modelos, migraciones ni versiones
de dependencias. Todos los cambios siguen sin staging y sin commit.

## T01 · Cierre aprobado · 30/12/2026

El usuario aprobó explícitamente la implementación GREEN y autorizó cerrar T01
en esta conversación. Se marcó exclusivamente T01 como completada en
`tasks.md`; T02–T13 permanecen pendientes y el backlog no se modificó.

Se conserva el código y las pruebas verificados en GREEN. El cierre solo
actualiza `tasks.md` y esta evidencia: no se repitieron las suites porque no
hubo cambios de código, pruebas ni configuración después de GREEN.
Resultados conservados: 38 pruebas propias aprobadas, también con ambas zonas
del host; 1183 pruebas SQLite aprobadas y 174 contratos PostgreSQL/Compose
excluidos del perfil; 200 pruebas de herramientas y 42 subtests aprobados.
Se mantienen las limitaciones de infraestructura y alcance registradas arriba.
No surgieron decisiones ni desviaciones adicionales durante el cierre.

Archivos finales de T01:

- Nuevos: `app/sla.py`, `tests/mda_4/__init__.py`,
  `tests/mda_4/test_plazos.py` y este `validation.md`.
- Modificados: `specs/trazabilidad.toml` y `tasks.md` de MDA-4.

El cálculo, las pruebas y el registro conservan sus bytes de GREEN, comprobados
mediante SHA256. La inspección final de Git confirma índice vacío; todos los
cambios quedan sin staging y sin commit. Se controlaron espacios y el diff
completo, incluidos los archivos nuevos, mediante operaciones de solo lectura.

Mensaje de commit propuesto: `MDA-4 T01: calcular vencimientos de SLA por prioridad`.
El commit queda a cargo del usuario; cerrar T01 no cierra la fase MDA-4.

## T02 · Preparación de RED · 30/12/2026

Estado: pruebas escritas; falta observar RED funcional. No se ejecutaron GREEN
ni cierre. T02 permanece pendiente. No se atribuye aprobación funcional a R2
ni a R10 por la existencia o recolección de estas pruebas.

### Inspección y estado inicial

- Rama `MDA-4-prioridad`, HEAD `62a1fe0`; árbol e índice limpios al empezar.
  T01, única dependencia de T02, está implementada, aprobada y registrada como
  completada. Se inspeccionaron el cálculo y sus 38 pruebas propias.
- Leídos constitución, backlog, spec, plan y tareas de MDA-4, contratos vigentes,
  configuración de pruebas y evidencia anterior. No hay instrucciones anidadas
  `AGENTS.md`. Se conserva el registro existente `tests/mda_4` de trazabilidad.
- Se reutilizó `/tmp/mda4-t01/venv/bin/python`, CPython 3.14.11.
  `pip check`: salida 0, `No broken requirements found`.
- Suite inicial SQLite: primer intento en el sandbox detenido tras 47 casos,
  terminado por `timeout 45`, salida 124; no se considera una regresión ni RED.
  Repetición autorizada por el control de ejecución en el host, con límite de
  60 segundos: **1183 passed, 174 deselected**, salida 0, 26.95 s.
  PostgreSQL y Compose están excluidos del perfil y no fueron ejecutados.
- Herramientas: **200 passed, 42 subtests passed**, salida 0, 18.73 s.

### Pruebas propuestas de T02

Nuevo archivo: `tests/mda_4/test_hitos.py`, 18 casos, cuatro funciones.
Contrato interno propuesto: `HitosSLA(primera_respuesta=..., resolucion=...)`
conserva los dos eventos y expone `primera_respuesta_efectiva` como el menor
instante disponible, sin descartar segundos ni microsegundos. `resolucion`
conserva exclusivamente el cierre válido recibido. No recibe fecha de consulta.
La normalización al minuto y la clasificación de situaciones quedan para T03.

| Función | Casos | Comportamiento exigido |
| --- | ---: | --- |
| `test_r2_r10_selecciona_respuesta_mas_temprana_y_resolucion_solo_cierre` | 13 | Ningún hito, solo respuesta, solo cierre, ambos órdenes, igualdad, diferencias de segundos/microsegundos y offsets diferentes/equivalentes; preservar ambos eventos y no completar resolución con una respuesta. |
| `test_r2_compara_instantes_utc_durante_hora_argentina_repetida` | 2 | Durante el atraso histórico argentino, elegir el instante UTC menor aunque tenga una hora de pared mayor; probar ambos órdenes. |
| `test_r2_no_descarta_hitos_por_el_reloj_actual` | 1 | Aceptar eventos sintéticos futuros sin filtrarlos según el reloj global; la selección no recibe una consulta. |
| `test_rechaza_hitos_sin_zona_horaria` | 2 | Rechazo técnico de cualquiera de los hitos sin zona conforme a D2; no es un criterio HTTP nuevo. |

Los eventos suministrados representan respuestas/cierres ya válidos. Una
propuesta sin confirmar ni respuesta válida se representa con ambos ausentes;
esto no acredita validación ni registro de eventos de MDA-2/3. R10 se comprueba
solo en cuanto al uso exclusivo del cierre como hito de resolución; referencia
única por petición e integración HTTP siguen pendientes de sus tareas.

### Comandos y resultados

Desde la raíz; `python` designa el intérprete temporal indicado arriba:

```bash
python --version
python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 45 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
# Repetición en el host tras el timeout del sandbox:
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_hitos.py -q -o addopts= -p no:cacheprovider -W error --tb=short
git diff --no-index -- /dev/null tests/mda_4/test_hitos.py
git diff --check
git diff --cached --exit-code
```

La ejecución de las nuevas pruebas termina con salida 2 durante recolección:
`ImportError: cannot import name 'HitosSLA' from 'app.sla'`.
El DTO todavía no existe en producción; **esto no es RED funcional**, según
las condiciones comunes de `tasks.md`. No se observaron aún las aserciones de
los 18 casos. Se comprobaron separadamente sintaxis mediante `ast.parse` y
los dos offsets/fold del escenario histórico (0 y 1), sin sustituir esos
controles por evidencia de ejecución de las pruebas.

Se solicitó autorización específica para una interfaz mínima exclusivamente
en `/tmp`, como en T01: `tasks.md` pide interfaz para RED funcional, mientras
que la skill prohíbe scaffolding de producción durante RED. Esa autorización
de T01 no se extiende a T02. Hasta recibir respuesta no se creó ninguna interfaz
temporal ni se modificó `app/sla.py`. Luego de observar RED y presentar sus
causas también será necesaria la aprobación específica para pasar a GREEN.

Cambios de esta etapa: únicamente el nuevo archivo de pruebas y esta evidencia.
Sin cambios productivos, pruebas aprobadas, spec, plan, tareas, backlog,
migraciones, dependencias ni trazabilidad. Índice vacío; sin staging ni commit.

## T02 · RED con interfaz temporal autorizada · 30/12/2026

El usuario respondió «sí» a la solicitud de usar una interfaz mínima solo en
`/tmp`. La autorización permite completar RED de T02; no habilita GREEN.
Estado: RED presentado, implementación productiva pendiente de aprobación.

### Interfaz y aislamiento

Se crearon exclusivamente estos archivos temporales; no forman parte del repo.
Contenido completo de `/tmp/mda4-t02/interfaz_hitos.py`:

```python
"""Interfaz temporal de T02 autorizada para observar RED, sin selección."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class HitosSLA:
    primera_respuesta: datetime | None
    resolucion: datetime | None

    @property
    def primera_respuesta_efectiva(self) -> datetime | None:
        """Pendiente: seleccionar el menor instante y rechazar hitos sin zona."""
        return None
```

Contenido completo de `/tmp/mda4-t02/ejecutar_red.py`:

```python
"""Agregar solo el DTO ausente en memoria; no reemplazar el módulo de T01."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
import app.sla
from interfaz_hitos import HitosSLA
import pytest

if hasattr(app.sla, 'HitosSLA'):
    raise SystemExit('Ya existe HitosSLA en producción: ejecutar pytest sin interfaz temporal.')
app.sla.HitosSLA = HitosSLA
print(f'Módulo productivo T01 sin sustituir: {app.sla.__file__}', flush=True)
print(f'DTO temporal RED: {sys.modules[HitosSLA.__module__].__file__}', flush=True)
raise SystemExit(pytest.main(sys.argv[1:]))
```

El lanzador incorpora en memoria únicamente el símbolo ausente. El cálculo
de T01 se importa del `app/sla.py` original, sin reemplazar el módulo ni escribir
producción. Se niega a sustituir una implementación productiva de `HitosSLA`
si ya existe. GREEN deberá ejecutarse con pytest directamente, sin este lanzador.

En la prueba nueva de hora repetida se explicitó `assert efectiva is not None`
antes de examinar su representación ISO. Así, la ausencia del resultado genera
una aserción clara, en lugar de un `AttributeError` incidental. No se modificaron
las expectativas temporales ni ninguna prueba aprobada de tareas anteriores.

### Resultados y causas de RED

| Prueba | Resultado temporal | Causa observada |
| --- | --- | --- |
| Selección de respuesta y conservación exclusiva del cierre | 12 fallos, 1 aprobado | Con eventos, devuelve `None` en lugar del instante esperado. El caso sin eventos ya devuelve el `None` esperado y pasa; no se fuerza su fallo. |
| Comparación UTC durante hora argentina repetida | 2 fallos | Falta el hito efectivo: falla `assert efectiva is not None`; los fixtures históricos tienen offsets y `fold` correctos. |
| Eventos sintéticos futuros | 1 fallo | Falta el evento esperado de 2099: devuelve `None`. |
| Rechazo de hitos sin zona | 2 fallos | `DID NOT RAISE ValueError` en cualquiera de los dos campos. |

Resultado principal: **17 failed, 1 passed**, salida 1, 0.04 s. No hay errores
de recolección, sintaxis ni infraestructura. Los fallos son aserciones sobre
comportamiento aún ausente de la interfaz mínima; no son observaciones de una
implementación productiva de T02. Las aserciones de conservación posteriores
a la selección fallida todavía no se alcanzan en esos casos.

Con `TZ=UTC` y `TZ=America/Argentina/Buenos_Aires`: **17 failed, 1 passed**
en cada ejecución, salida 1, 0.02 s. Solo acredita ejecución equivalente de RED
en ambas zonas, no independencia temporal de una implementación aún ausente.

Pruebas T01 y T02 en el mismo proceso temporal: **17 failed, 39 passed**,
salida 1, 0.14 s. Pasan los 38 casos originales de T01 y el caso sin eventos
de T02; fallan exclusivamente los mismos 17 casos nuevos.

### Comandos y diff

Desde la raíz, mismo Python 3.14.11 de la inspección inicial:

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 /tmp/mda4-t02/ejecutar_red.py tests/mda_4/test_hitos.py -q -o addopts= -p no:cacheprovider -W error --tb=short
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 /tmp/mda4-t02/ejecutar_red.py tests/mda_4/test_hitos.py -q -o addopts= -p no:cacheprovider -W error --tb=no
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 /tmp/mda4-t02/ejecutar_red.py tests/mda_4/test_hitos.py -q -o addopts= -p no:cacheprovider -W error --tb=no
PYTHONDONTWRITEBYTECODE=1 python -X utf8 /tmp/mda4-t02/ejecutar_red.py tests/mda_4/test_plazos.py tests/mda_4/test_hitos.py -q -o addopts= -p no:cacheprovider -W error --tb=no
git diff --no-index -- /dev/null tests/mda_4/test_hitos.py
git diff -- specs/002-sla-prioridad/validation.md
git diff --check
git diff --cached --exit-code
git diff --exit-code -- app/sla.py tests/mda_4/test_plazos.py specs/trazabilidad.toml specs/002-sla-prioridad/tasks.md
```

Logs completos en `/tmp/mda4-t02/`: `red.log`, `red-utc.log`,
`red-argentina.log` y `red-con-t01.log`. Los temporales pueden desaparecer;
los archivos necesarios para reproducir esta ejecución quedan transcritos arriba.

Cambios del repo siguen limitados a `tests/mda_4/test_hitos.py` y este documento.
La preparación previa de RED de esta misma tarea ya estaba sin staging al
retomar. No había cambios ajenos adicionales. Producción, T01, spec, plan,
tareas, backlog y trazabilidad permanecen intactos; índice vacío, sin commits.
No se repitió la suite completa ya validada: no hubo cambios productivos.
PostgreSQL, Compose, lint y CI no se ejecutaron. T02 no está marcada completada.

## T02 · GREEN · 30/12/2026

El usuario aprobó expresamente las pruebas presentadas y el paso a GREEN.
Estado: implementación verificada, pendiente de aprobación explícita antes
del cierre. T02 permanece pendiente en `tasks.md`.

### Implementación y alcance

- Se agregó `HitosSLA` a `app/sla.py`, con los dos eventos explícitos y una
  propiedad `primera_respuesta_efectiva`. El DTO inmutable conserva los eventos
  originales, incluidos zona, segundos y microsegundos.
- La propiedad selecciona el menor instante disponible comparando en UTC,
  también durante la hora argentina repetida. Sin ambos eventos devuelve
  `None`. El hito de resolución conserva exclusivamente el cierre recibido.
- Al construir el DTO se rechaza con `ValueError` cualquier evento sin zona.
  No se usa reloj global ni fecha de consulta para filtrar eventos.
- Solo se usa la biblioteca estándar. No se agregó ORM, persistencia, red,
  endpoints, adaptador HTTP ni situaciones de SLA de T03. Los eventos sintéticos
  de las pruebas se presuponen válidos; no acreditan flujos de MDA-2/3.
- No se modificó el cálculo de vencimientos de T01 ni sus pruebas. Las huellas
  SHA256 de `test_hitos.py`, `test_plazos.py` y `specs/trazabilidad.toml`
  coinciden antes y después de GREEN: las pruebas aprobadas conservan sus bytes.
- Todas las ejecuciones GREEN usan pytest directamente, sin el lanzador ni
  la interfaz temporal. Se importa el módulo productivo del checkout.

### Comandos y resultados

Desde la raíz, `python` designa `/tmp/mda4-t01/venv/bin/python`, CPython 3.14.11:

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_hitos.py -q -o addopts= -p no:cacheprovider -W error
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
# Regresión en el host: el sandbox bloqueó contratos HTTP en la inspección inicial.
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
python -B gates/trazabilidad.py
git diff --check
git diff --cached --exit-code
```

| Validación | Resultado observado |
| --- | --- |
| T02 contra producción | 18 passed, salida 0, 0.02 s |
| MDA-4 completa con `TZ=UTC` | 56 passed, salida 0, 0.19 s |
| MDA-4 completa con `TZ=America/Argentina/Buenos_Aires` | 56 passed, salida 0, 0.19 s |
| Regresión SQLite completa en el host | 1201 passed, 174 deselected, salida 0, 16.55 s |
| Harness, scripts, gates y evals | 200 passed, 42 subtests passed, salida 0, 19.20 s |
| Gate de trazabilidad | Salida 0; MDA-1 conserva R1–R29 y MDA-4 declara pruebas de R1, R2 y R10 |
| Espacios e índice | Sin errores de espacios; índice vacío |

Las aserciones de selección y conservación se alcanzan y pasan. R2 queda
verificado en dominio; R10 solo en cuanto al uso exclusivo del cierre para
resolución. El gate comprueba presencia de IDs: no acredita por sí solo R10
completo, que aún necesita referencia única e integración HTTP de sus tareas.
Los otros criterios y el cierre de la fase continúan pendientes.

Logs de regresión: `/tmp/mda4-t02/green-sqlite.log` y
`/tmp/mda4-t02/green-herramientas.log`. Diff completo para revisión, incluidos
archivos nuevos: `/tmp/mda4-t02/green.diff`.

Al comenzar GREEN ya existían las pruebas y la evidencia de RED de esta misma
tarea, sin staging. GREEN agrega únicamente el DTO productivo y esta evidencia.
No se encontraron cambios ajenos superpuestos. Sin cambios de spec, plan,
tareas, backlog, migraciones, modelos ni dependencias; sin staging ni commit.
PostgreSQL y Compose se excluyeron del perfil, como en la base; no se ejecutaron
Docker, lint, CI ni verificación de cierre de fase.

## T02 · Cierre aprobado · 30/12/2026

El usuario aprobó explícitamente la implementación GREEN y autorizó cerrar T02.
Se marcó exclusivamente T02 como completada en `tasks.md` y se actualizaron
sus resúmenes de avance; T03–T13 permanecen pendientes. El backlog no se modificó
y la fase MDA-4 sigue abierta.

El cierre solo cambia `tasks.md` y este registro. Se conservaron el código y
las pruebas aprobados en GREEN, verificados mediante SHA256. No se repitieron
las suites porque no hubo cambios de código, pruebas ni configuración.

Resultados de GREEN conservados: 18 pruebas propias de T02; 56 de MDA-4
en cada una de las dos zonas del host; 1201 pruebas SQLite aprobadas, con
174 contratos PostgreSQL/Compose excluidos; 200 pruebas de herramientas y
42 subtests aprobados. R2 está verificado en dominio y R10 solo en su regla
de hito de resolución. No se acreditan los flujos de MDA-2/3 ni el cierre de
fase; se mantienen los límites registrados en GREEN.

Archivos finales de T02:

- Nuevo: `tests/mda_4/test_hitos.py`.
- Modificados: `app/sla.py`, `specs/002-sla-prioridad/tasks.md` y este
  `specs/002-sla-prioridad/validation.md`.

No surgieron decisiones ni desviaciones adicionales. La inspección final de
Git confirma índice vacío y cambios sin staging ni commit. Se revisaron los
espacios y el diff de cierre mediante operaciones de solo lectura.

Mensaje de commit propuesto: `MDA-4 T02: seleccionar hitos efectivos de SLA`.
El commit queda a cargo del usuario.

## T03 · RED con interfaz temporal autorizada · 30/12/2026

Estado: RED observado y presentado; GREEN y cierre pendientes de aprobación
explícita. El usuario autorizó una interfaz mínima exclusivamente en `/tmp`
para resolver la diferencia entre `tasks.md` (interfaz para RED funcional) y
la skill invocada (sin scaffolding productivo durante RED). Su respuesta «si»
autoriza esa preparación de T03; no autoriza implementar en producción.

### Inspección y estado inicial

- Rama `MDA-4-prioridad`, HEAD `a72199b`; árbol e índice limpios al empezar
  y al retomar después de la autorización. Sin cambios previos que preservar.
- Leídos constitución, backlog, spec, plan, tareas, contratos, configuración
  y evidencia de MDA-4. Dependencias T01 y T02 implementadas, aprobadas y
  completadas; inspeccionados `app/sla.py` y sus 56 casos propios existentes.
  No hay instrucciones `AGENTS.md` anidadas; se conserva la trazabilidad vigente.
- Entorno reutilizado: `/tmp/mda4-t01/venv/bin/python`, CPython 3.14.11.
  `pip check`: salida 0, sin dependencias incompatibles.
- Suite inicial SQLite: intento en sandbox detenido tras 65 casos, terminado
  por `timeout 45`, salida 124. No es defecto funcional ni RED. Repetición
  autorizada por el control de ejecución en el host: **1201 passed,
  174 deselected**, salida 0, 25.57 s. PostgreSQL/Compose excluidos del perfil.
- Herramientas: **200 passed, 42 subtests passed**, salida 0, 18.66 s.
  Estos controles se hicieron antes de escribir pruebas; no se repitieron tras
  autorizar la interfaz porque Git confirmó la misma base limpia.

### Pruebas y causas observadas

Nuevo archivo `tests/mda_4/test_situaciones.py`: 75 casos, diez funciones.
Contrato del plan: `evaluar_sla(prioridad=..., fecha_creacion=...,
hitos=HitosSLA(...), referencia=...)` devuelve ramas `primera_respuesta` y
`resolucion`, cada una con `vencimiento` y `situacion`. Los códigos esperados
son los cuatro aprobados en D6; fechas y situaciones se expresan explícitamente,
sin usar el propio cálculo para obtener los oráculos.

Todas las funciones de la tabla pertenecen al archivo nuevo. Los nombres
con R acreditan únicamente criterios de **MDA-4** cuando pasen en producción;
su existencia y este RED no acreditan aún cumplimiento.

| Función | Casos | Comportamiento esperado y resultado temporal |
| --- | ---: | --- |
| `test_r3_r4_r5_r6_r10_ejemplos_temporales_del_spec` | 14 | Todos los ejemplos temporales del spec: situaciones separadas, solo cierre, respuesta posterior al cierre y combinaciones de atención. Fallan por `(None, None)` en vez de las situaciones esperadas. |
| `test_r3_r4_minuto_limite_completo_sin_hito_en_cada_sla` | 12 | Sin hito, minuto anterior, límite `:00`, `:59`, `:59.999999`, minuto siguiente y consulta posterior para ambos SLA. Falla `None != situacion`. |
| `test_r5_r6_hito_en_frontera_de_cada_sla_conserva_situacion_al_consultar_despues` | 24 | Las mismas fronteras con hito para cada plazo, en dos consultas posteriores. Falta la clasificación esperada; ambas ramas contienen `None`. |
| `test_r3_r4_r5_r6_situaciones_segun_prioridad` | 4 | Integra las cuatro prioridades con vencimientos y situaciones explícitos, incluidos cruces de día/año. Fallan las situaciones ausentes. |
| `test_r5_r6_r10_no_filtra_hitos_recibidos_segun_referencia` | 4 | Cada hito válido se clasifica según su vencimiento, incluso con referencia anterior al evento; solo cierre completa ambos plazos. Fallan las situaciones ausentes. |
| `test_r5_r10_offsets_equivalentes_normalizan_hitos_al_minuto_argentino` | 3 | Entradas equivalentes en Buenos Aires, UTC y +09, con último microsegundo incluido. Faltan situaciones de cumplimiento. |
| `test_r3_r4_r5_r6_r10_compara_instantes_utc_durante_hora_argentina_repetida` | 3 | Consulta/respuesta tardía con hora de pared menor y cierre a tiempo con hora mayor, durante el atraso de 2008. Fallan las situaciones ausentes. |
| `test_rechaza_entradas_temporales_sin_zona_incluso_con_hitos` | 4 | Rechaza creación o referencia sin zona, con y sin eventos. Falla `DID NOT RAISE ValueError`. Contrato técnico D2, sin nuevo requisito HTTP. |
| `test_resultado_y_ambas_ramas_son_inmutables` | 6 | Impide reasignar ambas ramas y sus cuatro campos, incluso al mismo valor. Ya pasan contra los DTO congelados temporales; no se fuerza RED ni se atribuye implementación productiva. |
| `test_r3_r4_referencias_explicitas_preservan_entradas_y_resultados_anteriores` | 1 | Referencias de 2099 antes/después del límite, repetibilidad y conservación de entradas/resultados previos. Falla la primera comprobación de situaciones. |

Las aserciones de vencimientos y conservación posteriores a las situaciones
fallidas aún no se alcanzan. En los casos de propuesta no confirmada y ticket
sin eventos se suministran ambos hitos ausentes; no se acredita validez o registro
de respuestas/cierres de MDA-2/3 ni lectura de tickets anteriores desde la base.
R10 se cubre solo en dominio; recepción ASGI y referencia única por petición
siguen pendientes de T04/T07. No se acredita persistencia, HTTP ni acciones.

### Interfaz temporal y reproducción

No se escribió producción. Contenido completo de
`/tmp/mda4-t03/interfaz_situaciones.py`:

```python
"""Interfaz temporal autorizada para RED de T03; sin reglas de evaluación."""

from dataclasses import dataclass
from datetime import datetime

from app.sla import HitosSLA


@dataclass(frozen=True)
class ResultadoPlazoSLA:
    vencimiento: datetime | None = None
    situacion: str | None = None


@dataclass(frozen=True)
class ResultadoSLA:
    primera_respuesta: ResultadoPlazoSLA
    resolucion: ResultadoPlazoSLA


def evaluar_sla(
    *, prioridad: str, fecha_creacion: datetime, hitos: HitosSLA, referencia: datetime
) -> ResultadoSLA:
    """Pendiente: validar entradas, calcular vencimientos y clasificar ambos SLA."""
    return ResultadoSLA(ResultadoPlazoSLA(), ResultadoPlazoSLA())
```

Contenido completo de `/tmp/mda4-t03/ejecutar_red.py`:

```python
"""Incorporar solo el evaluador ausente en memoria, preservando T01 y T02."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
import app.sla
from interfaz_situaciones import evaluar_sla
import pytest

if hasattr(app.sla, "evaluar_sla"):
    raise SystemExit("Ya existe evaluar_sla en producción: ejecutar pytest directamente.")
app.sla.evaluar_sla = evaluar_sla
print(f"Módulo T01/T02 sin sustituir: {app.sla.__file__}", flush=True)
print(f"Interfaz RED de T03: {sys.modules[evaluar_sla.__module__].__file__}", flush=True)
raise SystemExit(pytest.main(sys.argv[1:]))
```

El lanzador solo incorpora el símbolo ausente en memoria y se niega a reemplazar
una implementación ya existente. T01/T02 se importan del checkout sin sustituir
su módulo. Los DTO temporales tienen estructura e inmutabilidad, pero no calculan
fechas, situaciones ni validan entradas. GREEN deberá usar pytest directamente.

Desde la raíz, `python` designa el intérprete 3.14.11 indicado arriba:

```bash
python --version
python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 45 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
# Repetición en el host tras el timeout del sandbox:
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 45 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_situaciones.py -q -o addopts= -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 python -X utf8 /tmp/mda4-t03/ejecutar_red.py tests/mda_4/test_situaciones.py -q -o addopts= -p no:cacheprovider -W error --tb=short
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 /tmp/mda4-t03/ejecutar_red.py tests/mda_4/test_situaciones.py -q -o addopts= -p no:cacheprovider -W error --tb=no
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 /tmp/mda4-t03/ejecutar_red.py tests/mda_4/test_situaciones.py -q -o addopts= -p no:cacheprovider -W error --tb=no
PYTHONDONTWRITEBYTECODE=1 python -X utf8 /tmp/mda4-t03/ejecutar_red.py tests/mda_4 -q -o addopts= -o junit_family=xunit1 -p no:cacheprovider -W error --tb=no --junit-xml=/tmp/mda4-t03/red-con-dependencias.xml
python -B gates/trazabilidad.py
git diff --no-index -- /dev/null tests/mda_4/test_situaciones.py
git diff -- specs/002-sla-prioridad/validation.md
git diff --check
git diff --cached --exit-code
git diff --exit-code -- app tests/mda_4/test_plazos.py tests/mda_4/test_hitos.py specs/trazabilidad.toml specs/002-sla-prioridad/tasks.md
```

| Validación | Resultado observado |
| --- | --- |
| Pytest directo sin interfaz temporal | Salida 2, `ImportError: cannot import name 'evaluar_sla'`; no se considera RED funcional. |
| RED con interfaz autorizada | **69 failed, 6 passed**, salida 1, 0.22 s; sin errores de recolección, sintaxis o infraestructura. |
| RED con `TZ=UTC` y con `TZ=America/Argentina/Buenos_Aires` | **69 failed, 6 passed** en cada ejecución, salida 1, 0.05 s cada una. No acredita independencia del host de una implementación aún ausente. |
| T01/T02/T03 en el mismo proceso temporal | **69 failed, 62 passed**, salida 1, 0.24 s. Pasan los 56 casos productivos existentes y los seis de inmutabilidad temporal. |
| Gate de trazabilidad | Salida 0; identifica MDA-4/R1–R6 y R10 por sus nombres, sin acreditar ejecución ni cumplimiento. |
| Sintaxis y Git | Sintaxis válida; producción, pruebas anteriores, registro y tareas sin cambios; índice vacío y sin errores de espacios. |

Logs y JUnit en `/tmp/mda4-t03/`: `red.log`, `red-utc.log`,
`red-argentina.log`, `red-con-dependencias.log` y `red-con-dependencias.xml`.
Diff completo de RED, incluidos los archivos nuevos: `/tmp/mda4-t03/red.diff`.
Los temporales pueden desaparecer; el código necesario para reproducirlos
queda transcrito arriba. La base verde corresponde a la inspección inicial
de esta ejecución; no se repitió toda la suite después de agregar estas pruebas.

Cambios del repo limitados al nuevo archivo de pruebas y este registro.
Sin modificaciones a implementación, pruebas aprobadas, spec, plan, tareas,
backlog, migraciones, dependencias ni trazabilidad. Todo sin staging ni commit.
No se ejecutaron PostgreSQL, Compose, Docker, lint, CI ni cierre de fase.
T03 continúa pendiente; estos resultados describen exclusivamente RED temporal.

## T03 · GREEN · 30/12/2026

El usuario aprobó explícitamente las pruebas de RED y el paso a GREEN con «si».
Estado: implementación verificada, pendiente de aprobación antes del cierre.
No se marcó T03 como completada ni se avanzó sobre T04 u otras tareas.

### Implementación y revisión de alcance

- `app/sla.py` agrega `ResultadoPlazoSLA` y `ResultadoSLA`, ambos DTO congelados,
  y `evaluar_sla` con los cuatro códigos de situación aprobados en D6. Cada
  rama contiene su vencimiento y situación, sin valores nulos de la interfaz
  temporal. Los resultados y sus ramas no permiten reasignación.
- La referencia se valida y normaliza una vez al inicio del minuto argentino;
  los hitos también se normalizan antes de comparar. Todas las comparaciones
  se realizan en UTC, incluidos los casos de hora repetida. La creación se
  conserva con su precisión registrada y los plazos reutilizan el cálculo T01.
- Sin hito se usa la referencia; con hito se usa su instante, sin filtrarlo
  por la consulta. El minuto límite completo está incluido. Respuesta reutiliza
  el hito efectivo de T02; resolución utiliza exclusivamente el cierre recibido.
  Ambos resultados se clasifican de manera independiente.
- D1/D2/D4/D6 respetadas para este alcance: únicamente biblioteca estándar,
  entradas temporales explícitas y resultados inmutables. Sin ORM, reloj global,
  red, acciones, persistencia, migraciones, esquemas HTTP ni middleware.
- Se comparó el AST de `HitosSLA` y `calcular_vencimientos` con HEAD: su
  implementación permanece idéntica. Solo se amplió el módulo y su docstring.
  SHA256 confirma que las pruebas aprobadas T01/T02/T03, `trazabilidad.toml`
  y `tasks.md` conservan los mismos bytes de antes de GREEN.
- Las ejecuciones usan pytest directamente y el módulo productivo del checkout,
  sin lanzador, inyección de símbolos ni interfaz temporal. Las aserciones de
  situaciones, vencimientos, conservación e inmutabilidad se alcanzan y pasan.

### Comandos y resultados

Desde la raíz, `python` es `/tmp/mda4-t01/venv/bin/python`, CPython 3.14.11:

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_situaciones.py -q -o addopts= -p no:cacheprovider -W error
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
# Regresión en el host por el bloqueo de contratos HTTP del sandbox observado en RED:
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 45 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
python -B gates/trazabilidad.py
git diff --check
git diff --cached --exit-code
```

| Validación | Resultado observado |
| --- | --- |
| T03 contra producción | **75 passed**, salida 0, 0.04 s. |
| MDA-4 completa con `TZ=UTC` | **131 passed**, salida 0, 0.19 s. |
| MDA-4 completa con `TZ=America/Argentina/Buenos_Aires` | **131 passed**, salida 0, 0.22 s. |
| Regresión SQLite completa en el host | **1276 passed, 174 deselected**, salida 0, 17.47 s. |
| Harness, scripts, gates y evals | **200 passed, 42 subtests passed**, salida 0, 19.08 s. |
| Gate de trazabilidad | Salida 0; conserva MDA-1/R1–R29 e identifica pruebas propias MDA-4/R1–R6 y R10. |
| Git y conservación | Sin errores de espacios; índice vacío; pruebas, registro, tareas y funciones anteriores conservados. |

R3–R6 quedan verificados en dominio. R10 sigue parcialmente cubierto por la
evaluación independiente y el uso de hitos; referencia de recepción y su
integración HTTP permanecen pendientes de sus tareas. No se acreditan flujos
reales de respuesta/cierre de MDA-2/3, persistencia de SLA ni acciones MDA-5/6.

Logs: `/tmp/mda4-t03/green-sqlite.log` y `green-herramientas.log`.
Diff completo de la tarea, incluidos los archivos nuevos: `/tmp/mda4-t03/green.diff`.
No se ejecutaron PostgreSQL, Compose, Docker, lint, CI ni cierre de fase;
se mantienen las exclusiones de infraestructura del perfil inicial.

Al comenzar GREEN ya estaban sin staging `test_situaciones.py` y la evidencia
de RED, ambos de esta tarea. GREEN agrega únicamente la implementación en
`app/sla.py` y esta evidencia. No había cambios ajenos superpuestos. Sin cambios
de spec, plan, tareas, backlog, migraciones, modelos ni dependencias; todo
permanece sin staging y sin commit, pendiente de aprobación de implementación.

## T03 · Cierre aprobado · 30/12/2026

El usuario aprobó explícitamente la implementación GREEN y autorizó cerrar T03
con «si». Se marcó exclusivamente T03 como completada en `tasks.md` y se
actualizaron sus resúmenes de avance. T04–T13 siguen pendientes y la fase
MDA-4 permanece abierta; no se modificó el backlog.

Este cierre solo actualiza `tasks.md` y este registro. SHA256 confirma que
`app/sla.py`, las pruebas T01/T02/T03 y `specs/trazabilidad.toml` conservan
los mismos bytes de GREEN. No se repitieron las suites porque no hubo cambios
de código, pruebas ni configuración después de la implementación aprobada.

Se conservan los resultados de GREEN: 75 pruebas propias T03; 131 de MDA-4
en cada una de las dos zonas del host; 1276 SQLite aprobadas y 174 contratos
PostgreSQL/Compose excluidos del perfil; 200 pruebas de herramientas y
42 subtests aprobados. R3–R6 quedan verificados en dominio y R10 parcialmente;
no se acreditan recepción e integración HTTP ni los flujos de MDA-2/3.
Se mantienen las limitaciones documentadas en GREEN, sin decisiones ni
desviaciones nuevas.

Archivos finales de T03:

- Nuevo: `tests/mda_4/test_situaciones.py`.
- Modificados: `app/sla.py`, `specs/002-sla-prioridad/tasks.md` y este
  `specs/002-sla-prioridad/validation.md`.

Se revisaron espacios y el diff de cierre. La inspección final de Git confirma
índice vacío; todos los cambios siguen sin staging y sin commit. No se
ejecutaron operaciones Git de escritura ni se avanzó sobre otras tareas.

Mensaje de commit propuesto:
`MDA-4 T03: evaluar situaciones de SLA y límites temporales`.
El commit queda a cargo del usuario; cerrar T03 no cierra la fase MDA-4.

## T04 · RED · 30/12/2026

Estado: pruebas presentadas; GREEN y cierre pendientes de aprobación explícita.
Alcance: infraestructura de R10 según D3, capturar una referencia por petición
HTTP al recibir el scope ASGI, antes del router, con reloj independiente del de
autenticación. T05–T07 integrarán su consumo y comprobarán ambos handlers.

### Inspección y base

- Rama `MDA-4-prioridad`, HEAD `eafde10`; árbol e índice limpios al comenzar.
  Sin archivos previos modificados ni sin seguimiento que preservar.
- Leídos constitución, backlog, spec completo, plan completo y tareas;
  inspeccionados entrada ASGI, autenticación, evaluador y pruebas existentes.
  Solo hay instrucciones `AGENTS.md` en la raíz. Dependencia T03 y transitivas
  T01/T02 completadas y aprobadas; sus 131 pruebas pasan en esta ejecución.
- Entorno reutilizado: `/tmp/mda4-t01/venv/bin/python`, CPython 3.14.11;
  `pip check` sin incompatibilidades. No se instalaron ni cambiaron versiones.
- Suite inicial SQLite en sandbox: timeout, salida 124 tras 45 segundos; no es
  RED ni un defecto de la aplicación. Repetición en el host autorizada por el
  control de ejecución: **1276 passed, 174 deselected**, salida 0, 28.69 s.
- Herramientas: **200 passed, 42 subtests passed**, salida 0, 19.06 s.
  Ambas suites se ejecutaron antes de modificar archivos del proyecto.

### Pruebas nuevas y RED observado

Nuevo `tests/mda_4/test_referencia_temporal.py`: seis funciones, diez casos.
Contrato interno del estado: `request.state.sla_referencia` conserva el instante
con zona y su precisión; T03 ya normaliza al minuto al evaluar. El reloj se
inyecta como `clock` al construir el middleware, sin entradas HTTP nuevas.

| Función | Casos | Qué verifica y por qué falla ahora |
| --- | ---: | --- |
| `test_r10_aplicacion_captura_referencia_antes_del_router` | 1 | Ejecuta la aplicación real con una sonda temporal en el router, conservando su registro productivo. Espera una referencia UTC tomada entre entrada y salida. Falla la aserción de presencia: el router recibe estado vacío. |
| `test_middleware_de_recepcion_registrado_una_sola_vez` | 1 | Exige instalar el middleware previsto en `app/sla_http.py`. Falla porque no hay ninguno registrado. |
| `test_r10_una_lectura_al_recibir_scope_y_referencia_propia_por_peticion` | 2 | Reloj secuencial, una lectura antes del cuerpo/destino y otra referencia para la siguiente petición; conserva precisión, estado anterior y primer resultado. Con/sin estado inicial. Se detiene en la aserción de registro ausente. |
| `test_r10_peticiones_solapadas_conservan_su_referencia` | 1 | Dos peticiones coordinadas con eventos, sin dormir, conservan referencias independientes al completar en distinto orden. Se detiene en el registro ausente antes de crear las tareas concurrentes. |
| `test_scopes_no_http_pasan_intactos_sin_consultar_reloj` | 4 | Lifespan/WebSocket, con/sin estado: mismos scope/callbacks y cero lecturas. Se detiene en el registro ausente. |
| `test_mensajes_asgi_y_excepciones_del_destino_se_conservan` | 1 | Conserva mensajes de entrada/salida y propaga la misma excepción del destino, tras una sola captura. Se detiene en el registro ausente. |

La sonda del primer caso sustituye únicamente el router durante esa prueba;
`monkeypatch` restaura router y stack al terminar. No acredita persistencia,
autorización ni respuestas de los handlers. Los otros casos obtienen la clase
desde el registro real para comprobar su instalación antes de construirla con
un reloj sintético. No se importa un módulo inexistente ni se crea scaffolding
productivo o temporal. El RED es la referencia/configuración ausente; las
aserciones posteriores al registro todavía no se alcanzan. No se presenta este
resultado como diez fallos independientes de la lógica temporal.

### Comandos y resultados

Desde la raíz, `python` representa `/tmp/mda4-t01/venv/bin/python`:

```bash
python --version
python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 45 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
# Repetición en el host después del timeout del sandbox:
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 45 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_referencia_temporal.py -q -o addopts= -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -o junit_family=xunit1 -p no:cacheprovider -W error --tb=short --junit-xml=/tmp/mda4-t04/red.xml
git diff --no-index -- /dev/null tests/mda_4/test_referencia_temporal.py
git diff -- specs/002-sla-prioridad/validation.md
git diff --check
git diff --cached --exit-code
```

Pruebas T04: **10 failed**, salida 1, 0.08 s. Tras reforzar la conservación de
estado y limitar la espera de coordinación: MDA-4 completa **10 failed,
131 passed**, salida 1, 0.24 s. Sin errores de importación, recolección,
sintaxis o infraestructura. Los 131 casos previos siguen pasando en el mismo
proceso. Log y JUnit: `/tmp/mda4-t04/red.log` y `red.xml`.
Diff completo de RED: `/tmp/mda4-t04/red.diff`.

Solo se agregan las pruebas y este registro; no se modifica producción ni tests
aprobados, tareas, spec, plan, backlog, migraciones o dependencias. Todo queda
sin staging ni commit. PostgreSQL/Compose están excluidos de la base SQLite;
no se ejecutaron Docker, lint, CI ni cierre de fase. R10 continúa pendiente de
implementación e integración; no se acredita expiración HTTP ni uso de la
referencia por los handlers. T04 sigue sin marcar hasta aprobar GREEN y cierre.

## T04 · GREEN · 30/12/2026

El usuario aprobó explícitamente RED y el paso a GREEN con «si».
Estado: implementación verificada, pendiente de aprobación antes del cierre.
T04 permanece sin marcar y no se avanza sobre T05–T13.

### Implementación y alcance comprobado

- Nuevo `app/sla_http.py`: middleware ASGI puro `ReferenciaSLAMiddleware`,
  construido con un callable `clock`. El predeterminado `reloj_sla` devuelve
  UTC con zona, sin depender del reloj de autenticación ni de la zona del host.
- Cada scope HTTP provoca una sola lectura antes de invocar al destino o leer
  el cuerpo; se guarda en `request.state.sla_referencia` conservando segundos
  y microsegundos. El evaluador de T03 ya normaliza la referencia al comparar;
  la integración de los handlers corresponde a T05–T07.
- El estado existente conserva sus otros valores. Peticiones siguientes y
  solapadas mantienen sus propias referencias, sin caché global por petición.
  Lifespan/WebSocket no consultan el reloj ni modifican el scope. Los callbacks,
  mensajes y excepciones del destino pasan sin sustituciones.
- `app/main.py` solo importa y registra el middleware. Comparación AST contra
  HEAD confirma el mismo lifespan; no se cambian configuración, permisos,
  motor, manejadores de errores, routers ni contratos HTTP.
- SHA256 de los 81 archivos inventariados antes de GREEN confirma conservación
  de todos los tests, incluida la versión aprobada de RED; registro de
  trazabilidad, tareas, autenticación, autorización y evaluador sin cambios.
  Las aserciones antes detenidas por falta de registro ahora se alcanzan y pasan.
- D3 respetada sin dependencias nuevas, control temporal desde el cliente,
  escrituras persistentes ni acciones. No se modifican migraciones ni modelos.

### Comandos y resultados

Desde la raíz, `python` es `/tmp/mda4-t01/venv/bin/python`, CPython 3.14.11:

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_referencia_temporal.py -q -o addopts= -p no:cacheprovider -W error
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
# En el host por el bloqueo HTTP del sandbox comprobado durante la base:
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 45 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
git diff --check
git diff --no-index --check -- /dev/null app/sla_http.py
git diff --cached --exit-code
```

| Validación | Resultado observado |
| --- | --- |
| T04 contra producción | **10 passed**, salida 0, 0.02 s. |
| MDA-4 con `TZ=UTC` | **141 passed**, salida 0, 0.29 s. |
| MDA-4 con `TZ=America/Argentina/Buenos_Aires` | **141 passed**, salida 0, 0.28 s. |
| Regresión SQLite completa en el host | **1286 passed, 174 deselected**, salida 0, 16.95 s. |
| Harness, scripts, gates y evals | **200 passed, 42 subtests passed**, salida 0, 19.42 s. |
| Conservación y Git | 81 archivos conservados, lifespan idéntico a HEAD; sin errores de espacios ni cambios en el índice. |

Logs: `/tmp/mda4-t04/green-sqlite.log` y `green-herramientas.log`.
Diff completo de la tarea, incluidos archivos nuevos: `/tmp/mda4-t04/green.diff`.
Inventario SHA256 previo a GREEN: `/tmp/mda4-t04/antes-green.json`.

Al retomar estaban sin staging las pruebas y la evidencia RED de esta tarea;
no había cambios ajenos superpuestos. GREEN agrega únicamente el middleware,
su registro y esta evidencia. Todo sigue sin staging ni commit, sin marcar
tareas ni backlog y sin cambios de spec, plan o versiones.

R10 queda comprobado en su infraestructura ASGI; no se acredita todavía que
detalle/listado consuman la referencia ni la separación de vencimientos HTTP
durante autenticación, que corresponden a T05–T07. Se mantienen las exclusiones
PostgreSQL/Compose del perfil inicial; no se ejecutaron Docker, lint, CI ni
verificador de cierre de fase. No se acreditan flujos de MDA-2/3 ni acciones
de MDA-5/6. No surgieron decisiones ni desviaciones nuevas.

## T04 · Cierre aprobado · 30/12/2026

El usuario aprobó explícitamente la implementación GREEN y autorizó cerrar T04
con «si». Se marcó exclusivamente T04 como completada en `tasks.md` y se
actualizaron sus resúmenes de avance. T05–T13 siguen pendientes; la fase MDA-4
permanece abierta y el backlog no se modifica.

Antes del cierre se contrastaron `app/main.py`, `app/sla_http.py` y las pruebas
T04 con el diff GREEN aprobado: coinciden. Este cierre solo modifica `tasks.md`
y este registro; SHA256 confirma conservación de producción, pruebas,
trazabilidad y backlog. No se repitieron las suites porque no hubo cambios de
código, pruebas ni configuración tras GREEN.

Se conservan los resultados ejecutados de GREEN: **10 pruebas T04**, **141 de
MDA-4 en cada una de las dos zonas del host**, **1286 SQLite aprobadas**, con
**174 contratos PostgreSQL/Compose excluidos**, y **200 pruebas de herramientas
con 42 subtests aprobados**. R10 está comprobado en su infraestructura ASGI;
el consumo de la referencia por detalle/listado y su integración temporal con
autenticación corresponden a T05–T07. Se mantienen los restantes límites de
GREEN, sin nuevas decisiones ni desviaciones.

Archivos finales de T04:

- Nuevos: `app/sla_http.py` y `tests/mda_4/test_referencia_temporal.py`.
- Modificados: `app/main.py`, `specs/002-sla-prioridad/tasks.md` y este
  `specs/002-sla-prioridad/validation.md`.

Se verificaron espacios y el diff documental de cierre. Git de solo lectura
confirma índice vacío; los cambios quedan sin staging ni commit. No se avanzó
sobre otras tareas ni se ejecutaron operaciones Git de escritura.

Mensaje de commit propuesto:
`MDA-4 T04: capturar referencia temporal por petición ASGI`.
El commit queda a cargo del usuario; cerrar T04 no cierra la fase MDA-4.

## T05 · RED · 30/12/2026

El usuario solicitó implementar exclusivamente T05, continuar sin pausas que
solo requieran aprobación de paso y agregar los archivos al índice; el commit
queda a su cargo. Esa indicación sustituye para esta tarea las pausas y la
restricción de staging de la skill. No autoriza tareas siguientes ni cierre
de fase, publicación o cambios al spec/plan.

### Inspección y base

- Rama `MDA-4-prioridad`, HEAD `f44ac6f`, árbol e índice inicialmente limpios.
  Leídos completos constitución, backlog, spec, plan y tareas; inspeccionados
  modelos, permisos, middleware, evaluador, pruebas y utilidades. Solo hay
  `AGENTS.md` en la raíz. T03/T04 y transitivas T01/T02 están implementadas
  y aprobadas; sus pruebas integran la regresión inicial.
- Entorno reutilizado: `/tmp/mda4-t01/venv/bin/python`, Python 3.14.11,
  `pip check` sin incompatibilidades; sin instalar ni cambiar dependencias.
- Base SQLite: el sandbox agota 45 s (salida 124; no es RED). Repetición
  autorizada fuera del sandbox: **1286 passed, 174 deselected**, salida 0,
  27.06 s. Los contratos HTTP necesitan ese contexto de ejecución.

### Inventario C1 previo a modificar comparaciones históricas

Se buscaron llamadas GET, igualdades de cuerpos completos, `TicketDetail`,
snapshots y usos de `assert_page` en todo `tests/`, incluyendo utilidades,
PostgreSQL y Compose. Los snapshots y contratos POST/base no se amplían.

| Comparación afectada | Asignación |
| --- | --- |
| `test_r11_t07_detail_http.py`: claves exactas y detalle igual al POST/snapshot | T05 |
| `test_r01_t07_detail_access.py`: detalle exitoso antes de expirar | T05 |
| `test_r24_t14_success_logs.py`: rama detalle igual al snapshot | T05 |
| `test_r05_r25_t15_postgres.py`: detalle tras migración y tras POST/reinicio | T05 |
| `test_r24_r29_t15_deployed.py`: detalle tras recrear servidor | T05 |
| `test_r04_t08_list_http.py`, `test_r01_t08_list_access.py`, `test_r18_t08_list_order.py`: elementos/cuerpos de listado completos | T06 |
| `test_r24_t14_success_logs.py`: ramas listado/búsqueda/combinación | T06 |
| `t09_support.assert_page`: usado por paginación T09, filtros T10, fechas T11, búsqueda T12, combinaciones/paginación T13 | T06 |
| `t15_support.assert_page`: Unicode SQLite/PostgreSQL y listados PostgreSQL de `test_r05_r25_t15_postgres.py` | T06 |

Sin comparaciones adicionales de cuerpo de detalle en utilidades compartidas
o Compose. `t06_support`, `t14_support` y `t15_support.Database` generan
snapshots base de persistencia: se conservan íntegros. `t15_compose_support`
provee transporte/aislamiento, sin igualdad de cuerpos que adaptar. Las
aserciones de colección vacía, permisos, errores, persistencia, filtros,
orden y total no requieren cambios en T05.

### Pruebas y fallo funcional observado

Nuevos `tests/mda_4/conftest.py`, `test_consultas.py` y `test_contratos.py`.
La fixture conserva HTTP, lifespan, autenticación, permisos y SQL reales;
inyecta solo el reloj SLA al construir el middleware, separado del de auth.

| Función | Casos | Resultado RED y comportamiento |
| --- | ---: | --- |
| `test_r7_detalle_de_ticket_ajeno_conserva_datos_y_agrega_sla` | 12 | Falla igualdad exacta: faltan SLA con vencimientos/situaciones explícitos; tres roles con identidad distinta del creador y cuatro prioridades. Los diez campos persistidos coinciden. |
| `test_r7_detalle_presenta_hitos_validos_sinteticos` | 5 | Falta SLA: respuesta/cierre a tiempo o tardíos, cierre alternativo y respuesta posterior. Solo se sustituye la fuente interna prevista de hitos, no persistencia ni acceso. |
| `test_r7_r10_detalle_usa_referencia_de_recepcion_para_ambos_plazos` | 4 | Falta `sla`: último instante del minuto incluido y minuto siguiente de cada plazo. |
| `test_r7_r13_openapi_separa_detalle_sla_y_creacion` | 1 | OpenAPI GET aún describe el modelo base sin SLA. Protege campos exactos, requeridos, formatos y códigos, así como POST y modelos base. |
| `test_r13_post_conserva_status_campos_tipos_y_persistencia` | 8 | Pasa como regresión: status 201, campos/tipos exactos, persistencia y ausencia de SLA. |
| `test_r13_post_rechaza_campos_sla_sin_escribir` | 5 | Pasa como regresión: campos SLA adicionales rechazados con 422 y sin SQL. |
| `test_r13_post_conserva_validacion_vigente` | 2 | Pasa como regresión: prioridad inválida/título vacío, sin escrituras. |

Comandos desde la raíz (`python` es el intérprete temporal indicado):

```bash
python --version
python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 45 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
# Fuera del sandbox, tras el bloqueo HTTP:
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests/mda_4/test_consultas.py tests/mda_4/test_contratos.py -q -o addopts= -p no:cacheprovider -W error --tb=short
```

RED: **22 failed, 15 passed**, salida 1, 1.31 s, por comportamiento ausente;
sin errores de sintaxis, importación o infraestructura. No se fabrica RED para
POST, que ya cumple. Logs, diff de pruebas e inventario SHA256 anterior a GREEN
en `/tmp/mda4-t05/`; esos archivos temporales no forman parte de la entrega.
Antes de GREEN solo se agregan pruebas y evidencia; producción y comparaciones
históricas siguen intactas. La autorización inicial habilita continuar a GREEN.

## T05 · GREEN · 30/12/2026

### Implementación y revisión de alcance

- `app/schemas.py` agrega `TicketDetailSLA`, `DetalleSLA` y
  `PlazoSLADetalle`, con ambos vencimientos y los cuatro códigos aprobados
  de situación. `TicketCreate`, `TicketDetail` y `TicketList` conservan
  exactamente sus campos y contratos. OpenAPI diferencia GET de POST.
- `app/tickets.py` cambia exclusivamente la salida del detalle: tras autorizar
  y leer el ticket, usa prioridad/creación persistidas, `leer_hitos_sla` y
  `request.state.sla_referencia` con el evaluador aprobado. El adaptador
  devuelve explícitamente `HitosSLA(None, None)`; no usa atributos futuros
  ni infiere eventos del estado, nivel o asignación. No hay nuevos relojes,
  consultas, escrituras, columnas, migraciones ni dependencias.
- La presentación de hitos a tiempo/tardíos pasa con fuente sintética interna.
  La API sigue sin registrar respuestas ni cierres; estas pruebas no acreditan
  los flujos de MDA-2/3 ni acciones de MDA-5/6.
- Se adaptaron las cinco rutas de pruebas de detalle inventariadas en C1,
  incluyendo PostgreSQL/Compose. `t06_support.assert_detail_fields` exige
  todas las claves base más únicamente `sla`, y compara exactamente cada
  campo base con el snapshot/POST ya contrastado con persistencia. No elimina
  arbitrariamente campos ni sustituye snapshots por respuestas HTTP.
  Se conservan permisos, errores, confidencialidad de logs y aserciones POST.
- Inventario SHA256 anterior a GREEN: las tres pruebas/fixtures nuevas
  conservan sus bytes de RED; los únicos archivos anteriores de código/pruebas
  modificados son los dos módulos productivos y las seis rutas de adaptación
  C1 (cinco módulos históricos y su helper). Evaluador, middleware, modelo,
  auth, main, filtros, spec, plan, backlog y dependencias permanecen intactos.
- Revisión del diff: listado/SQL/conteo/paginación y POST no cambian;
  no se implementa T06. Los modelos de lectura para listado quedan para esa
  tarea. El uso temporal HTTP completo durante procesamiento/auth sigue
  pendiente de T07; T05 verifica el consumo de la referencia en detalle.

### Comandos y resultados

Desde la raíz, mismo intérprete Python 3.14.11. Las suites HTTP se ejecutaron
fuera del sandbox debido al bloqueo observado al validar la base:

```bash
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests/mda_4/test_consultas.py tests/mda_4/test_contratos.py -q -o addopts= -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -B gates/trazabilidad.py
git diff --check
```

| Validación | Resultado observado |
| --- | --- |
| Pruebas nuevas T05 | **37 passed**, salida 0, 1.28 s |
| Regresión SQLite completa | **1323 passed, 174 deselected**, salida 0, 17.21 s |
| Herramientas, incluye aislamiento por historia | **200 passed, 42 subtests passed**, salida 0, 18.61 s |
| MDA-4 con `TZ=UTC` | **178 passed**, salida 0, 1.01 s |
| MDA-4 con `TZ=America/Argentina/Buenos_Aires` | **178 passed**, salida 0, 0.89 s |
| Contratos PostgreSQL históricos, módulo completo afectado | **31 passed**, salida 0, 3.57 s |
| Contrato Compose de detalle/reinicio, repetido sobre cambios finales | **1 passed**, salida 0, 62.28 s |
| Gate de trazabilidad | Salida 0: pruebas propias R1–R7, R10 y R13; R8/R9/R11/R12 aún pendientes. Solo acredita existencia. |
| Espacios y sintaxis Python | Sin errores |

PostgreSQL se ejecutó con la imagen fijada en Compose y un proyecto sintético
nuevo, usando `compose_settings` y `Compose` existentes. Se inició únicamente
`db-test` con espera de salud; se obtuvo su puerto y se proporcionó mediante
`TEST_DATABASE_URL` una URL local sintética, sin `DATABASE_URL` heredada.
El módulo creó/limpió esquemas temporales con sus fixtures y migraciones vigentes.
Comando efectivo:

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/test_r05_r25_t15_postgres.py -q -o addopts= -m postgres -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/test_r24_r29_t15_deployed.py::test_r11_r27_r28_r29_restart_revocation_and_replacement_from_external_environment -q -o addopts= -p no:cacheprovider -W error --tb=short
```

El lanzador temporal `/tmp/mda4-t05/validar_pg.py` coordinó la configuración y
ejecutó `down --volumes --remove-orphans` sobre su propio proyecto al terminar.
No se introducen credenciales en archivos del repositorio ni se afectan
servicios existentes. La regresión de motor acredita los contratos ejecutados;
las pruebas propias PostgreSQL de MDA-4 corresponden a T10.

Compose usó su fixture existente con proyecto/credenciales sintéticos,
construcción de imagen, migración, servidor/transporte HTTP reales y limpieza
automática de sus recursos. Una ejecución exploratoria previa pasó en 94.94 s;
se repitió sobre producción y aserciones finales con el resultado de la tabla.
Este contrato histórico conserva su identidad MDA-1: no sustituye T12 ni prueba
fronteras exactas de SLA contra el despliegue.

Logs GREEN y diff completo en `/tmp/mda4-t05/`. No se ejecutaron Ruff
(no está instalado), CI, PR ni verificador/perfil completo de cierre de fase.
No se atribuye cierre completo de MDA-4 a estas validaciones.

## T05 · Cierre autorizado · 30/12/2026

Se cierra exclusivamente T05 según la autorización inicial del usuario para
continuar cuando la pausa sea solo de aprobación de paso. Se marca su casilla
y se actualizan los resúmenes de avance en `tasks.md`; T06–T13 y el backlog
siguen pendientes. No se presenta este cierre de tarea como revisión humana
de la fase ni como aprobación del PR.

Archivos de esta tarea:

- Nuevos: `tests/mda_4/conftest.py`, `tests/mda_4/test_consultas.py` y
  `tests/mda_4/test_contratos.py`.
- Modificados: `app/schemas.py`, `app/tickets.py`, `tests/t06_support.py`,
  `tests/test_r01_t07_detail_access.py`, `tests/test_r11_t07_detail_http.py`,
  `tests/test_r24_t14_success_logs.py`, `tests/test_r05_r25_t15_postgres.py`,
  `tests/test_r24_r29_t15_deployed.py`, este registro y `tasks.md` de MDA-4.

Se conservan los resultados GREEN anteriores; el cierre solo agrega evidencia
y actualiza tareas. No hay cambios preexistentes mezclados ni nuevas decisiones
o desviaciones de alcance. El diff completo, incluidos archivos nuevos, queda
en `/tmp/mda4-t05/final.diff` para revisión. Según el pedido expreso del usuario,
los trece archivos quedan agregados al índice, sin commit, push ni PR.

Mensaje de commit propuesto:
`MDA-4 T05: enriquecer detalle con SLA y conservar contrato de creación`.
El commit queda a cargo del usuario; cerrar T05 no cierra la fase MDA-4.

## T06 · Inspección y RED · 30/12/2026

Alcance exclusivo: listado enriquecido según R8 e integración parcial de R10.
El usuario invocó `implementar-tarea-sdd-tdd`, autorizó continuar cuando la
pausa fuera solo de aprobación de paso y pidió agregar los archivos al índice.
Esto permite RED → GREEN → cierre y staging de T06, sin commit, push ni PR.

Base: rama `MDA-4-prioridad`, HEAD `922790d`, árbol e índice limpios.
Se leyeron instrucciones, constitución, README, backlog, spec, plan y tareas;
se comprobaron T01–T05 y sus dependencias en implementación, pruebas y commits.
Entorno reutilizado: `/tmp/mda4-t01/venv/bin/python`, Python 3.14.11,
`pip check` sin incompatibilidades; sin instalar ni cambiar dependencias.

La suite SQLite inicial agotó 45 s dentro del sandbox (salida 124, sin resultado
funcional); repetida fuera de él dio **1323 passed, 174 deselected**, salida 0,
27.75 s. Como en T05, los contratos TestClient requieren ese contexto. No se
usó el bloqueo como RED. Las 174 exclusiones corresponden a PostgreSQL/Compose.

Se agregó únicamente `tests/mda_4/test_listado.py` antes de implementar.
El diff RED y el contraste posterior confirman que sus bytes se conservaron
durante GREEN. Las expectativas no invocan el evaluador ni los filtros SQL.
Autenticación, permisos, selección y persistencia son reales; solo se controlan
el reloj SLA y, en los casos explícitos, la fuente interna de hitos sintéticos.

| Función | Casos | Resultado RED y comportamiento |
| --- | ---: | --- |
| `test_r8_listado_ajeno_conserva_campos_y_solo_agrega_situaciones` | 3 | Falta SLA en igualdad exacta: tres identidades lectoras ajenas, cuatro prioridades, todos los campos persistidos y situaciones explícitas por ticket. |
| `test_r8_filtros_unicode_orden_y_navegacion_sin_duplicados` | 3 | Falta SLA en primera página. Prueba los tres roles, seis filtros combinados, seis distractores que incumplen una condición, casefold Unicode y literales, búsqueda en título/descripción/ambos, empate UUID, páginas 1/2/final/fuera de rango y enorme, total, repetición y ningún ID duplicado u omitido. Cuenta la fuente de hitos para exigir enriquecimiento solo de la página. |
| `test_r8_r10_listado_usa_referencia_para_ambos_plazos` | 4 | Falta SLA: último microsegundo del minuto incluido y minuto siguiente de ambos plazos, manteniendo separado el reloj de autenticación. |
| `test_r8_listado_presenta_hitos_validos_sinteticos` | 1 | Falta SLA: cinco tickets en una página presentan respuesta/cierre a tiempo o tardíos y cierre alternativo, sin vencimientos. No acredita los flujos MDA-2/3. |
| `test_r8_coleccion_vacia_conserva_sobre_exacto` | 3 | Pasa como regresión: `items=[]`, `total=0`, tres roles. No se fabrica RED. |
| `test_r8_openapi_listado_sin_vencimientos_y_modelos_base_intactos` | 1 | OpenAPI aún describe elementos sin SLA. Exige claves/requeridos exactos, cuatro códigos y únicamente `situacion` en cada rama; conserva modelos base. |

Comando RED, desde la raíz y con el intérprete anterior:

```bash
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests/mda_4/test_listado.py -q -o addopts= -p no:cacheprovider -W error --tb=short
```

Resultado: **12 failed, 3 passed**, salida 1, 0.68 s. Fallos por ausencia de
SLA en respuesta/OpenAPI, sin errores de importación, configuración o sintaxis.
Log y diff RED en `/tmp/mda4-t06/`; no forman parte de la entrega versionada.

## T06 · GREEN · 30/12/2026

`app/schemas.py` agrega modelos de lectura separados: `PlazoSLAResumen`,
`ResumenSLA`, `TicketListItemSLA` y `TicketListSLA`. Cada rama del resumen
serializa exclusivamente `situacion`; no hay vencimientos, siquiera nulos.
`TicketCreate`, `TicketDetail`, `TicketList` y el POST conservan sus contratos.

`app/tickets.py` cambia solo la salida del listado. Tras seleccionar la página,
evalúa cada ticket con prioridad/creación persistidas, el adaptador de hitos
existente y `request.state.sla_referencia`. No cambia condiciones SQL, conteo,
orden, búsqueda, offset, límite, permisos ni errores. La página vacía conserva
el total. No hay nuevos relojes, consultas, escrituras, dependencias o migraciones.
El evaluador, middleware, detalle, modelo, autenticación y filtros no se modifican.

Se completó el inventario C1 de listado de T05: `test_r04_t08_list_http.py`,
`test_r01_t08_list_access.py`, `test_r18_t08_list_order.py`, ramas de listado
de `test_r24_t14_success_logs.py`, `t09_support.assert_page` y
`t15_support.assert_page`. El helper nuevo `t06_support.assert_list_fields`
exige sobre exacto, total, cantidad y todos los campos anteriores por elemento
en su orden; reutiliza la comprobación que admite solo `sla` como campo adicional.
Snapshots, expectativas POST, permisos, errores, filtros, orden, paginación y
logs se conservan. Las pruebas históricas mantienen su identidad MDA-1.
La utilidad PostgreSQL también cubre búsqueda Unicode; se ejecutó toda la
selección `postgres`, no solo los ejemplos del inventario.

Comandos GREEN y regresión, desde la raíz con Python 3.14.11. Los contratos
HTTP y las herramientas con subprocesos se ejecutaron fuera del sandbox:

```bash
PYTHONDONTWRITEBYTECODE=1 timeout 60 python -X utf8 -m pytest tests/mda_4/test_listado.py -q -o addopts= -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout 90 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout 90 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -B gates/trazabilidad.py
git diff --check
```

| Validación | Resultado observado |
| --- | --- |
| Nuevas T06 | **15 passed**, salida 0, 0.74 s |
| Regresión SQLite completa | **1338 passed, 174 deselected**, salida 0, 18.17 s |
| Herramientas y trazabilidad por historia | **200 passed, 42 subtests passed**, salida 0, 18.95 s |
| MDA-4 con `TZ=UTC` | **193 passed**, salida 0, 1.84 s |
| MDA-4 con `TZ=America/Argentina/Buenos_Aires` | **193 passed**, salida 0, 2.23 s |
| Regresión PostgreSQL completa | **167 passed, 1345 deselected**, salida 0, 11.64 s |
| Contrato Compose de listado, acceso y confidencialidad | **1 passed**, salida 0, 50.72 s |
| Gate de trazabilidad | Salida 0: pruebas propias R1–R8, R10 y R13; R9/R11/R12 siguen pendientes. Acredita existencia, no ejecución. |
| Diff y conservación de pruebas RED | `git diff --check` y `cmp` de los diffs RED/GREEN sin errores |

Para PostgreSQL se reutilizaron las fixtures `compose_settings`/`Compose` y el
lanzador temporal `/tmp/mda4-t06/validar_pg.py`: proyecto sintético nuevo,
solo `db-test`, puerto local obtenido tras salud, `TEST_DATABASE_URL` separada
y sin `DATABASE_URL` heredada. Cada caso creó/limpió su esquema temporal con
las migraciones vigentes; el lanzador ejecutó `down --volumes --remove-orphans`
únicamente sobre su proyecto al terminar. Comando efectivo:

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests -q -o addopts= -m postgres -p no:cacheprovider -W error --tb=short
```

Esta regresión no reemplaza las pruebas propias PostgreSQL de T10.

El contrato Compose existente ejecutó construcción de imagen, migración,
servidor y transporte HTTP reales, con consultas de listado/búsqueda/filtros,
validación, permisos y confidencialidad de logs. Usó su fixture sintética con
proyecto propio y limpieza automática. Comando efectivo:

```bash
PYTHONDONTWRITEBYTECODE=1 timeout 240 python -X utf8 -m pytest tests/test_r24_r29_t15_deployed.py::test_r24_deployed_http_and_postgresql_logs_omit_markers_on_success_and_errors -q -o addopts= -p no:cacheprovider -W error --tb=short
```

Se ejecutó ese contrato Compose, no toda la selección de siete casos ni las
pruebas propias futuras de T12. No acredita fronteras temporales remotas.
T07 verificará el avance del reloj durante autenticación/procesamiento; T09
completará snapshots y coste de lectura. Los hitos presentados siguen siendo
sintéticos: no se implementan respuesta/cierre ni marcado/escalamiento.
No se ejecutaron CI, PR ni perfil completo de cierre; Ruff no está instalado.
No se atribuye cierre de fase a estos resultados.

## T06 · Cierre autorizado · 30/12/2026

Se marca exclusivamente T06 y se actualizan los resúmenes de `tasks.md`,
conforme a la autorización inicial para continuar entre pasos. T07–T13 y la
casilla del backlog siguen pendientes. No hay decisiones nuevas ni desviaciones
del spec/plan; las adaptaciones históricas se limitan al acuerdo C1 aprobado.
No había cambios preexistentes y no se modificaron otras tareas.

Archivos de esta tarea, preparados para agregar al índice según el pedido
expreso del usuario:

- Nuevo: `tests/mda_4/test_listado.py`.
- Producción: `app/schemas.py` y `app/tickets.py`.
- Adaptación C1: `tests/t06_support.py`, `tests/t09_support.py`,
  `tests/t15_support.py`, `tests/test_r01_t08_list_access.py`,
  `tests/test_r04_t08_list_http.py`, `tests/test_r18_t08_list_order.py`
  y `tests/test_r24_t14_success_logs.py`.
- Evidencia y estado: `specs/002-sla-prioridad/validation.md` y `tasks.md`.

Diff completo, incluido el archivo nuevo, en `/tmp/mda4-t06/final.diff`.
El staging autorizado es la única operación Git de escritura de esta tarea;
no se crea commit, push ni PR. Mensaje propuesto:
`MDA-4 T06: enriquecer listado con situaciones de SLA`.

## T07 · Inspección y comprobación inicial · 30/12/2026

Rama `MDA-4-prioridad`, HEAD inicial `ef716ed`; árbol e índice limpios.
Se leyeron constitución, backlog, spec R1–R13, plan D1–D10 y tareas completas.
Dependencias T05/T06 y transitivas T01–T04 comprobadas en evaluador, middleware,
modelos de lectura, handlers y pruebas existentes. No se encontraron dependencias
incumplidas, decisiones nuevas ni defectos previos.

Se reutilizó `/tmp/mda4-t01/venv/bin/python`, **CPython 3.14.11**, con versiones
fijadas; `python -m pip check` devolvió salida 0, sin requisitos incompatibles.
`python` no estaba en PATH. El primer intento SQLite dentro del sandbox quedó
bloqueado en TestClient y terminó por `timeout` con salida 124, sin resultado
funcional. Se repitió fuera del sandbox con el mismo intérprete: **1338 passed,
174 deselected**, salida 0, 26.28 s. Ese bloqueo de entorno no es RED.

Comando de la suite inicial y final (desde la raíz, fuera del sandbox):

```bash
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 90 /tmp/mda4-t01/venv/bin/python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error --tb=short
```

El intento inicial fuera del sandbox usó `timeout 90`; la ejecución final agregó
`-k 5`. No se instalaron dependencias ni se cambiaron versiones.

## T07 · Pruebas y ausencia de RED funcional · 30/12/2026

Archivo nuevo: `tests/mda_4/test_integracion_temporal_seguridad.py`. Sus cuatro
funciones aportan **66 casos**, propios de MDA-4; la ruta ya está asignada en
`specs/trazabilidad.toml`, que conserva sus bytes.

| Función | Casos | Comportamiento verificado |
| --- | ---: | --- |
| `test_r7_r8_r10_referencia_unica_aunque_el_procesamiento_cambie_de_minuto` | 12 | Dos P1 creados por POST a las 10:00; detalle y listado, cambios de reloj durante autenticación, selección SQL real y presentación. Recepción 10:15:59 → procesamiento 10:16:01; ambos SLA conservan referencia inicial y la siguiente petición informa respuesta vencida. Repite en 12:00:59 → 12:01:01 para acreditar también la frontera de resolución. Cuenta una lectura por petición, exige IDs/campos previos y contratos SLA exactos. |
| `test_r9_rechazo_exacto_sin_revelar_tickets_ni_sla` | 16 | Detalle/listado con token ausente, inválido, vencido o retirado; entradas válidas e inválidas. Exige 401, Bearer, cuerpo exacto vigente por caso y ausencia de SQL. La revocación comprueba primero acceso en la instancia vigente y luego rechazo tras reconstruir aplicación/lifespan. |
| `test_r9_r10_expiracion_del_token_no_se_trunca_ni_se_extiende_por_sla` | 2 | P1 con respuesta pendiente durante el minuto límite. Token válido un microsegundo antes de 10:15:37.123456 y rechazado exactamente al vencer y un microsegundo después, sin SQL. Recepción SLA fija a las 10:15:00; el reloj independiente de autenticación avanza, sin truncar ni prorrogar vigencia. |
| `test_r7_r8_r9_consultas_con_sla_conservan_permisos_y_logs_privados` | 36 | Tres roles × detalle/listado × éxito/validación/rechazo × INFO/DEBUG. Exige campos persistidos y ramas SLA exactos en éxito, errores sin datos de ticket/SLA ni entrada sensible, sin SQL en rechazo/validación y sin descripción, búsqueda ni credenciales en logs del servicio. Referencia SLA controlada, sin depender del reloj del host. |

Comando de las pruebas nuevas, fuera del sandbox:

```bash
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 60 /tmp/mda4-t01/venv/bin/python -X utf8 -m pytest tests/mda_4/test_integracion_temporal_seguridad.py -q -o addopts= -p no:cacheprovider -W error --tb=short
```

Primera ejecución: **66 passed**, salida 0, 2.48 s. Al revisar las aserciones se
explicitó el P1 del caso de expiración, se separó su recepción del reloj de
autenticación y se fijó la referencia SLA de los casos de logs. La versión final
dio **66 passed**, salida 0, 2.21 s. No hubo fallos funcionales nuevos, errores
de importación ni de configuración. Conforme a las condiciones comunes y T07,
se registra regresión ya verde: no se fabrica RED ni se modifica producción.
El usuario autorizó al inicio continuar entre pasos y realizar el cierre.

Se usan autenticación, permisos, validación, sesiones y consultas reales. Solo
se controlan relojes y la fuente interna de hitos ausentes autorizada por D4;
el listener SQL únicamente observa y adelanta el reloj de prueba. No hay sleeps,
dependencias nuevas ni sustitución del evaluador o de las salidas productivas.

## T07 · Regresión y cierre autorizado · 30/12/2026

Además de la suite SQLite completa anterior, se ejecutaron:

```bash
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 90 /tmp/mda4-t01/venv/bin/python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
TZ=UTC PYTHONDONTWRITEBYTECODE=1 timeout -k 5 60 /tmp/mda4-t01/venv/bin/python -X utf8 -m pytest tests/mda_4/test_integracion_temporal_seguridad.py -q -o addopts= -p no:cacheprovider -W error --tb=short
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 timeout -k 5 60 /tmp/mda4-t01/venv/bin/python -X utf8 -m pytest tests/mda_4/test_integracion_temporal_seguridad.py -q -o addopts= -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 /tmp/mda4-t01/venv/bin/python -B gates/trazabilidad.py
/tmp/mda4-t01/venv/bin/python -m pip check
git diff --check
git diff --no-index --check -- /dev/null tests/mda_4/test_integracion_temporal_seguridad.py
```

| Validación | Resultado observado |
| --- | --- |
| Nuevas T07 finales | **66 passed**, salida 0, 2.21 s |
| Regresión SQLite completa | **1404 passed, 174 deselected**, salida 0, 20.86 s |
| Harness, gates, evals y trazabilidad | **200 passed, 42 subtests passed**, salida 0, 19.65 s |
| T07 con `TZ=UTC` | **66 passed**, salida 0, 1.67 s |
| T07 con `TZ=America/Argentina/Buenos_Aires` | **66 passed**, salida 0, 1.59 s |
| Gate de trazabilidad | Salida 0: MDA-4 incorpora R9; reconoce R1–R10 y R13. R11/R12 permanecen pendientes. La existencia de nombres no acredita ejecución. |
| Dependencias y espacios | `pip check` sin incompatibilidades; diff de archivos seguidos y archivo nuevo sin errores de espacios. |

Los contratos HTTP y las herramientas con subprocesos se ejecutaron fuera del
sandbox. PostgreSQL/Compose no se ejecutaron en T07: no hubo cambios productivos
ni contratos C1 afectados; los 174 casos excluidos no se presentan como aprobados.
No se ejecutaron imagen, perfil completo, CI ni PR. Los hitos siguen siendo
sintéticos: no se acreditan respuesta, cierre, marcado o escalamiento reales.

Se marca exclusivamente T07 y se actualizan los resúmenes de `tasks.md`.
T08–T13 y la casilla del backlog siguen pendientes; no se declara cierre de fase.
Sin cambios a producción, pruebas aprobadas, constitución, spec, plan,
migraciones ni dependencias. No hay decisiones nuevas ni desviaciones.

Archivos de esta tarea, para staging según el pedido expreso del usuario:

- Nuevo: `tests/mda_4/test_integracion_temporal_seguridad.py`.
- Estado y evidencia: `specs/002-sla-prioridad/tasks.md` y `validation.md`.

El staging autorizado es la única operación Git de escritura; no se crea commit,
push ni PR. Mensaje propuesto:
`MDA-4 T07: verificar integración temporal y seguridad de SLA`.

## T08 · Inspección y comprobación inicial · 30/12/2026

Rama `MDA-4-prioridad`, HEAD inicial `e98de7b`; árbol e índice limpios.
Se leyeron instrucciones, constitución, README, backlog, spec, plan y tareas.
T05/T06 y transitivas T01–T04 comprobadas en evaluador, adaptador, middleware,
modelos de salida, handlers y pruebas; T07 también está completada.
Sin dependencias incumplidas, defectos previos ni decisiones nuevas detectadas.

Se reutilizó `/tmp/mda4-t01/venv/bin/python`, **CPython 3.14.11**;
`python -m pip check` terminó con salida 0, sin requisitos incompatibles.
No se instalaron dependencias ni se cambiaron versiones. La suite SQLite
inicial dentro del sandbox agotó `timeout -k 5 45`, salida 124, sin resultado
funcional. Repetida fuera de él con límite de 90 s: **1404 passed,
174 deselected**, salida 0, 30.87 s. El bloqueo de TestClient no se usa como RED.

## T08 · Pruebas y ausencia de RED funcional · 30/12/2026

Se agregó únicamente `tests/mda_4/test_existentes.py` antes de validar.
La función `test_r1_r3_r4_r11_existentes_sin_extension_ni_hitos_inferidos`
aporta **8 casos**: cuatro prioridades × detalle/listado. La ruta ya pertenece
a MDA-4 en `specs/trazabilidad.toml`, que no requiere cambios.

Cada caso crea una SQLite vacía mediante Alembic y comprueba la revisión
`0001_create_tickets`, vigente desde MDA-1. No usa `metadata.create_all`,
backfill ni migraciones nuevas. Antes del primer lifespan inserta doce tickets
con creación original `2026-12-04T10:00:00-03:00`: producto de niveles 1/2/3,
estado abierto/cerrado y asignación ausente/presente. Son datos sintéticos;
un estado cerrado sin hito registrado no acredita un cierre válido de MDA-3.

Con el servicio ya iniciado se inserta un decimotercer ticket desde otra sesión,
idéntico al primero salvo su UUID, incluida creación/prioridad. Ambos grupos
deben presentar exactamente los mismos plazos y situaciones, independientemente
de su inserción anterior o posterior al inicio. Se consultan el minuto anterior,
el último microsegundo del minuto límite y el minuto siguiente de **cada** SLA.
En detalle se exigen vencimientos ISO exactos desde la creación; en listado,
solo las situaciones, junto con todos los campos previos y el sobre exacto.
Una segunda instancia con nuevo motor/lifespan consulta el 30/12: ambos plazos
siguen vencidos, sin reinicio ni extensión. La simulación local de despliegue
consiste en iniciar/reiniciar la aplicación; no ejecuta un servidor remoto.

Las lecturas ORM previas y posteriores usan sesiones nuevas y comprueban
todos los valores insertados. También invocan el adaptador productivo intacto
y exigen ambos hitos ausentes, incluso para cerrado/asignado/nivel 3.
Autenticación, permisos, selección y persistencia son reales; solo se controlan
el reloj SLA y el de autenticación, separados. Los oráculos usan fechas y
situaciones explícitas; no llaman al evaluador para construir expectativas.

Primera ejecución de las pruebas nuevas: **8 passed**, salida 0, 1.27 s.
No hubo RED funcional ni cambios productivos: se conserva como regresión ya
verde según las condiciones comunes de ejecución. El usuario autorizó al
inicio continuar cuando la pausa fuera solo de aprobación de paso y agregar
los archivos al índice. No se fabricaron fallos ni se editaron tests aprobados.

## T08 · Regresión y cierre autorizado · 30/12/2026

Comandos desde la raíz; en esta lista `python` representa el ejecutable
`/tmp/mda4-t01/venv/bin/python` utilizado. HTTP y herramientas con subprocesos
ejecutados fuera del sandbox:

```bash
python --version
python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 60 python -X utf8 -m pytest tests/mda_4/test_existentes.py -q -o addopts= -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 90 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 90 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
TZ=UTC PYTHONDONTWRITEBYTECODE=1 timeout -k 5 60 python -X utf8 -m pytest tests/mda_4/test_existentes.py -q -o addopts= -p no:cacheprovider -W error --tb=short
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 timeout -k 5 60 python -X utf8 -m pytest tests/mda_4/test_existentes.py -q -o addopts= -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 python -B gates/trazabilidad.py
git diff --check
git diff --no-index --check -- /dev/null tests/mda_4/test_existentes.py
```

| Validación | Resultado observado |
| --- | --- |
| Nuevas T08 | **8 passed**, salida 0, 1.27 s |
| Regresión SQLite completa | **1412 passed, 174 deselected**, salida 0, 21.72 s |
| Harness, gates, evals y trazabilidad | **200 passed, 42 subtests passed**, salida 0, 19.25 s |
| T08 con `TZ=UTC` | **8 passed**, salida 0, 1.23 s |
| T08 con `TZ=America/Argentina/Buenos_Aires` | **8 passed**, salida 0, 1.17 s |
| Gate de trazabilidad | Salida 0: reconoce R1–R11 y R13 de MDA-4; R12 sigue pendiente. Existencia de nombres no acredita ejecución. |
| Espacios | Sin errores en diff seguido y contraste del archivo nuevo. `diff --no-index` devuelve 1 por existir diferencias. |

No se ejecutaron PostgreSQL, imagen, Compose, Ruff, perfil completo, CI ni PR.
No hay contratos C1 ni cambios productivos afectados; los 174 casos excluidos
no se presentan como aprobados. PostgreSQL propio corresponde a T10;
captura SQL y coste de lecturas, a T09. Esta evidencia no acredita respuesta,
cierre, marcado ni escalamiento reales ni conservación de marcas MDA-6 futuras.

Se marca exclusivamente T08 y se actualizan los resúmenes de `tasks.md`.
T09–T13 y la casilla del backlog siguen pendientes; la fase continúa abierta.
Sin cambios en producción, pruebas aprobadas, constitución, spec, plan,
migraciones ni dependencias; sin decisiones nuevas ni desviaciones.

Archivos para staging conforme al pedido expreso del usuario:

- Nuevo: `tests/mda_4/test_existentes.py`.
- Estado y evidencia: `specs/002-sla-prioridad/tasks.md` y `validation.md`.

El staging autorizado es la única operación Git de escritura de esta tarea;
no se crea commit, push ni PR. Mensaje propuesto:
`MDA-4 T08: verificar SLA de tickets existentes sin reiniciar plazos`.

## T09 · Inspección y estado inicial · 30/12/2026

Rama `MDA-4-prioridad`, HEAD inicial `223f8ab`; árbol e índice limpios.
Se leyeron instrucciones, constitución, README, backlog, spec, plan y tareas.
T07/T08 y sus dependencias T01–T06 comprobadas en evaluador puro, adaptador de
hitos ausentes, middleware, contratos, handlers y pruebas. No se encontraron
dependencias incumplidas, defectos previos ni decisiones nuevas.

Se reutilizó `/tmp/mda4-t01/venv/bin/python`, **CPython 3.14.11**;
`python -m pip check` terminó con salida 0, sin requisitos incompatibles.
No se instalaron dependencias ni se cambiaron versiones. Por los bloqueos de
TestClient documentados en tareas anteriores, las ejecuciones HTTP y las
herramientas con subprocesos se hicieron fuera del sandbox. Suite SQLite
inicial: **1412 passed, 174 deselected**, salida 0, 33.07 s.

## T09 · Pruebas y ausencia de RED funcional · 30/12/2026

Antes de validar se agregó únicamente `tests/mda_4/test_sin_efectos.py`.
La asignación existente de `tests/mda_4` en `specs/trazabilidad.toml` ya incluye
el archivo nuevo y no requiere modificaciones. Tres funciones parametrizadas
por los tres roles aportan **9 casos**:

- `test_r7_r10_r12_detalle_repetido_conserva_todas_las_columnas_sin_escribir`:
  consulta cada ticket dos veces en cuatro referencias, a ambos lados del
  límite de respuesta y del de resolución. Exige los campos previos y SLA
  exactos, una sola sentencia SELECT por GET y snapshots sin cambios.
- `test_r8_r10_r12_listado_repetido_conserva_todas_las_columnas_sin_escribir`:
  repite el listado completo en esas referencias; exige situaciones correctas
  para todos los tickets, sin vencimientos en listado, orden y total exactos,
  dos SELECT por GET y snapshots sin cambios.
- `test_r8_r12_coste_sql_constante_con_paginas_de_distinto_tamano`:
  compara tamaños solicitados 1/5/12/100 y la segunda página de tamaño 5,
  repitiendo antes y después de ambos vencimientos. Devolver 1, 5 o 12 tickets
  mantiene dos SELECT: conteo y selección, sin consultas por fila. Página fuera
  de rango y filtro sin coincidencias requieren solo el conteo. Comprueba IDs,
  contratos, SLA y snapshots también para esas salidas.

La fixture inserta doce P1 sintéticos: niveles 1/2/3, estado abierto/cerrado
y asignación ausente/presente, con creación original a las 10:00. Conserva
también el ticket previo de otra prioridad y cliente para detectar cambios
sobre filas no seleccionadas. Un estado cerrado sintético no acredita un
cierre válido de MDA-3; el adaptador productivo sigue entregando hitos ausentes.
Autenticación, permisos, consultas, sesiones y transacciones son reales.
Se reutilizan únicamente los controles separados de reloj SLA y autenticación.

Los snapshots usan `select(Ticket.__table__)` desde una sesión nueva cada vez,
sin DTO ni caché de identidad HTTP; comparan todas las filas y columnas con
sus valores iniciales. El conjunto de columnas se contrasta con el esquema
SQLite real. Así se conservan también prioridad, nivel, estado, asignación,
creación y textos, después de cada ronda y al finalizar el cliente.
La captura SQL abarca solo cada GET y exige exclusivamente SELECT: detectaría
INSERT/UPDATE/DELETE o DDL incluso si luego se revirtieran. Las consultas de
snapshots y la preparación quedan fuera del conteo del handler.

Primera ejecución: **9 passed**, salida 0, 1.47 s. No hubo RED funcional ni
necesidad de implementación productiva; se registra regresión ya verde según
las condiciones comunes aprobadas de ejecución de tareas de integración.
No se fabricaron fallos ni se editaron pruebas aprobadas. El usuario autorizó
al inicio continuar cuando la pausa fuera solo de aprobación de paso y agregar
los archivos al índice.

## T09 · Regresión y cierre autorizado · 30/12/2026

Desde la raíz; `python` representa `/tmp/mda4-t01/venv/bin/python`:

```bash
python --version
python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 90 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 90 python -X utf8 -m pytest tests/mda_4/test_sin_efectos.py -q -o addopts= -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 90 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
PYTHONDONTWRITEBYTECODE=1 python -B gates/trazabilidad.py
git diff --check
git diff --no-index --check -- /dev/null tests/mda_4/test_sin_efectos.py
```

La suite completa se ejecutó antes y después de agregar las pruebas nuevas.

| Validación | Resultado observado |
| --- | --- |
| Nuevas T09 | **9 passed**, salida 0, 1.47 s |
| Regresión SQLite completa final | **1421 passed, 174 deselected**, salida 0, 22.68 s |
| Harness, gates, evals y trazabilidad | **200 passed, 42 subtests passed**, salida 0, 19.33 s |
| Gate de trazabilidad | Salida 0: reconoce pruebas propias para R1–R13 de MDA-4, incluido R12; no sustituye su ejecución ni revisión. |
| Espacios | Sin errores en diff seguido y contraste del archivo nuevo. |

No se ejecutaron PostgreSQL, imagen, Compose, perfil completo, CI ni PR.
Los 174 contratos excluidos no se presentan como aprobados. No se ejecutó lint:
`python -m ruff --version` devolvió salida 1 por módulo no instalado y no se
agregaron dependencias. No hay cambios productivos ni contratos C1 afectados.
La equivalencia PostgreSQL propia corresponde a T10. Esta evidencia SQLite
comprueba ausencia de escrituras y de cambios de nivel/estado/asignación en las
consultas actuales; no acredita servicios futuros de marcado/escalamiento ni
conservación de marcas MDA-6, que todavía no existen.

Se marca exclusivamente T09 y se actualizan los resúmenes de `tasks.md`.
T10–T13 y el backlog siguen pendientes; la fase permanece abierta.
Sin cambios en producción, pruebas aprobadas, constitución, spec, plan,
migraciones ni dependencias; sin decisiones nuevas ni desviaciones.

Archivos para staging conforme al pedido expreso del usuario:

- Nuevo: `tests/mda_4/test_sin_efectos.py`.
- Estado y evidencia: `specs/002-sla-prioridad/tasks.md` y `validation.md`.

El staging autorizado es la única operación Git de escritura de esta tarea;
sin commit, push ni PR. Mensaje propuesto:
`MDA-4 T09: verificar consultas SLA sin efectos ni accesos por fila`.

## T10 · Inspección y estado inicial · 30/12/2026

Rama `MDA-4-prioridad`, HEAD inicial `6614630`; árbol e índice limpios.
Se leyeron instrucciones, constitución, README, backlog, spec, plan y tareas.
T09 y sus dependencias transitivas T01–T08 comprobadas en implementación,
pruebas y evidencia. Se inspeccionaron también `pg_database`, `Database`,
contratos PostgreSQL vigentes, migración y conversión `TicketDateTime`.
No se encontraron defectos previos, dependencias incumplidas ni decisiones nuevas.

Se reutilizó `/tmp/mda4-t01/venv/bin/python`, **CPython 3.14.11**;
`python -m pip check` terminó con salida 0, sin requisitos incompatibles.
No se instalaron dependencias ni se cambiaron versiones. Suite inicial SQLite:
**1421 passed, 174 deselected**, salida 0, 32.81 s. Antes de agregar pruebas,
la regresión PostgreSQL existente dio **167 passed, 1428 deselected**,
salida 0, 19.53 s.

No había variables de base ni `.env` local. Se preparó únicamente `db-test`
mediante el Compose existente, en el proyecto temporal `mda4-t10-5c6037a6fc`:
imagen PostgreSQL fijada por el repositorio, almacenamiento tmpfs y puerto
aleatorio publicado en loopback. Configuración y credenciales sintéticas
generadas fuera del repositorio, sin imprimir sus valores; base de pruebas
distinta de la de desarrollo. `docker compose config --quiet` y
`docker compose up -d --wait db-test` terminaron con salida 0.
Las fixtures existentes crean y eliminan un esquema temporal por caso a través
de `TEST_DATABASE_URL`. No se modificó ningún servicio ajeno ni configuración
del proyecto. Las pruebas HTTP, PostgreSQL y herramientas con subprocesos se
ejecutaron fuera del sandbox, como en las tareas anteriores.

## T10 · Pruebas y ausencia de RED funcional · 30/12/2026

Se agregó únicamente `tests/mda_4/test_postgres.py`, con marcador `postgres`;
la asignación existente de `tests/mda_4` en `specs/trazabilidad.toml` ya lo incluye.
Cada caso ejecuta el mismo contrato sobre PostgreSQL real y SQLite temporal,
ambos creados con la migración vigente `0001_create_tickets`, sin `create_all`.
Las expectativas usan fechas y situaciones explícitas, sin invocar al evaluador
productivo para construirlas, y se contrastan además las respuestas entre motores.

Cuatro funciones aportan **29 casos**:

- `test_r1_r7_r10_r11_r12_conversion_y_limites_de_tickets_antiguos`
  (**12 casos**): cuatro prioridades por tres roles/niveles; creación anterior
  a MDA-4 a las 10:00:59.999999, expresada en UTC, Buenos Aires o `+05:30`.
  Comprueba truncado a 10:00, representación pública argentina y almacenamiento
  UTC real mediante SQL sin el conversor ORM. Verifica ambos vencimientos exactos,
  minuto límite completo, minuto siguiente y consultas semanas después, incluidos
  nuevos lifespan/conexiones. Estado cerrado y asignación sintéticos no aportan
  hitos ni reinician plazos. Compara todos los campos y snapshots completos.
- `test_r1_r7_r8_r12_r13_post_conservado_y_get_enriquecidos`
  (**8 casos**): cuatro prioridades por ambos roles creadores. Usa POST real,
  UUID v4, creación controlada con segundos y autenticación con su reloj propio;
  exige contrato anterior exacto sin SLA y correspondencia con persistencia.
  GET detalle agrega vencimientos/situaciones y listado solo situaciones;
  enviar `sla` en POST produce 422 y conserva todas las filas. Para comparar
  las creaciones entre motores se sustituye exclusivamente el UUID aleatorio,
  después de verificarlo y contrastar cada respuesta completa con su persistencia.
- `test_r8_r10_r11_r12_filtros_unicode_orden_y_paginacion`
  (**3 casos**): tres roles, nueve coincidencias y seis distractores para los
  filtros combinados de cliente, categoría, prioridad, fechas y búsqueda.
  Comprueba Unicode y caracteres literales, orden descendente con desempate por
  ID, páginas primera/segunda/final/fuera de rango, tamaños 1/4/100, total exacto,
  búsqueda vacía e IDs sin duplicados ni omisiones. Las situaciones difieren
  según creación, conservando el contrato exacto de cada fila.
- `test_r7_r8_r10_r12_referencia_unica_aunque_sql_cruce_el_limite`
  (**6 casos**): detalle/listado por tres roles. La captura SQL avanza el reloj
  desde el último microsegundo del minuto incluido al siguiente, tanto para
  respuesta como resolución. Los dos SLA y ambos elementos del listado conservan
  la referencia de recepción; la siguiente petición informa el vencimiento.

Todos los GET comprueban una lectura del reloj por petición y capturan SQL del
motor real de la API. Exigen exclusivamente SELECT: uno para detalle, dos para
listado con filas y uno para salidas vacías; tamaños distintos no introducen
consultas por fila. Los snapshots usan Core y sesiones independientes para
comparar todas las columnas contra el esquema y todos los valores antes/después,
incluidas filas excluidas por filtros. No se sustituyen permisos, sesiones,
consultas ni transacciones. Solo se controlan los relojes delimitados.

Primera ejecución: **29 passed**, salida 0, 9.66 s. No hubo RED funcional ni
diferencias entre motores que requirieran corregir producción. Se registra
regresión ya verde según las condiciones comunes de las tareas de integración;
no se fabricaron fallos ni se modificaron pruebas aprobadas. El usuario autorizó
desde el inicio continuar las pausas de aprobación de paso, cerrar esta tarea
y agregar sus archivos al índice.

## T10 · Regresión y cierre autorizado · 30/12/2026

Desde la raíz; `python` representa `/tmp/mda4-t01/venv/bin/python`.
El lanzador temporal `/tmp/mda4-t10/run.py` preparó el entorno sintético,
invocó Compose y suministró `TEST_DATABASE_URL` a pytest sin exponerla.
Sus subcomandos `pytest` ejecutaron el mismo intérprete con
`PYTHONDONTWRITEBYTECODE=1` y `-X utf8`. Comandos ejecutados:

```bash
python --version
python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 90 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error --tb=short
python3 /tmp/mda4-t10/run.py prepare
python3 /tmp/mda4-t10/run.py pytest tests -q -o addopts= -m postgres -p no:cacheprovider -W error --tb=short
python3 /tmp/mda4-t10/run.py pytest tests/mda_4/test_postgres.py -q -o addopts= -m postgres -p no:cacheprovider -W error --tb=short
python3 /tmp/mda4-t10/run.py pytest tests -q -o addopts= -m 'not compose' -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 90 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
PYTHONDONTWRITEBYTECODE=1 python -B gates/trazabilidad.py
git diff --check
git diff --no-index --check -- /dev/null tests/mda_4/test_postgres.py
```

Con `TEST_DATABASE_URL` preparada externamente según README, los comandos pytest
anteriores se reproducen sin el lanzador mediante `python -X utf8 -m pytest`
y los mismos argumentos. La prueba nueva requiere ambos motores; el marcador
`postgres` la excluye de perfiles exclusivamente SQLite.

| Validación | Resultado observado |
| --- | --- |
| Nuevas T10, contrastando ambos motores | **29 passed**, salida 0, 9.66 s |
| Regresión de aplicación SQLite + PostgreSQL | **1617 passed, 7 deselected**, salida 0, 46.23 s |
| Harness, gates, evals y trazabilidad | **200 passed, 42 subtests passed**, salida 0, 19.43 s |
| Gate de trazabilidad | Salida 0: reconoce pruebas propias para R1–R13 de MDA-4; no sustituye ejecución ni revisión. |
| Espacios | Sin errores en diff seguido y contraste del archivo nuevo. |

Los siete contratos excluidos son de servidor Compose y no se presentan como
aprobados. No se ejecutaron construcción/recolección de imagen, servidor API
Compose, verificador de cierre, perfil completo, CI ni PR. T11/T12 conservan su
alcance de imagen y despliegue. Ruff no está instalado en el entorno:
`python -m ruff --version` terminó con salida 1; no se agregaron dependencias.
El uso de Compose para levantar únicamente PostgreSQL no acredita el contrato
HTTP del servidor desplegado. Los hitos productivos continúan ausentes: no se
acreditan respuesta/cierre reales, acciones de MDA-5/6 ni conservación de marcas
MDA-6 futuras. No hubo cambios C1 pendientes ni correcciones productivas.

Se marca exclusivamente T10 y se actualizan los resúmenes de `tasks.md`.
T11–T13 y el backlog permanecen pendientes; la fase sigue abierta.
Sin cambios en producción, pruebas aprobadas, constitución, spec, plan,
migraciones o dependencias; sin decisiones nuevas ni desviaciones.

Archivos para staging conforme al pedido expreso del usuario:

- Nuevo: `tests/mda_4/test_postgres.py`.
- Estado y evidencia: `specs/002-sla-prioridad/tasks.md` y `validation.md`.

El staging autorizado es la única operación Git de escritura de esta tarea;
sin commit, push ni PR. Mensaje propuesto:
`MDA-4 T10: verificar contratos SLA y equivalencia PostgreSQL-SQLite`.

Al finalizar, `python3 /tmp/mda4-t10/run.py cleanup` terminó con salida 0:
retiró el contenedor `db-test` y la red del proyecto temporal, y eliminó el
archivo externo con su configuración sintética. No quedaron servicios de T10.

## T11 · Inspección y estado inicial · 30/12/2026

Rama `MDA-4-prioridad`, HEAD inicial `4c51647`; árbol e índice limpios.
Se leyeron instrucciones, constitución, README, backlog, spec, plan y tareas.
T10 y sus dependencias transitivas T01–T09 comprobadas en implementación,
pruebas y evidencia. Se inspeccionaron Dockerfile, `.dockerignore`, el job
`image-tests` de Harness Linux, fixtures compartidas y paquete `tests/mda_4`.
No se encontraron dependencias incumplidas ni decisiones nuevas.

Se reutilizó `/tmp/mda4-t01/venv/bin/python`, **CPython 3.14.11**;
`python -m pip check` dio salida 0. Docker cliente/servidor **29.8.1**.
El sandbox no permite acceder al socket Docker; los comandos Docker y la suite
HTTP del host se ejecutaron con la ampliación de permisos correspondiente,
como en las tareas anteriores. No se instalaron dependencias.

Suite inicial SQLite del host: **1421 passed, 203 deselected**, salida 0,
35.76 s. Las exclusiones son contratos PostgreSQL y Compose, no omisiones.
La evidencia PostgreSQL de T10 se conserva como histórica; no se reejecutó
en T11, que no cambia comportamiento ni contratos de motor/despliegue.

## T11 · Imagen y ausencia de RED funcional · 30/12/2026

Antes de modificar archivos se construyó `mesa-mda4-plan-validation` con el
Dockerfile existente y la base Python fijada por digest. Construcción con
salida 0 y reutilización de capas de dependencias de Docker; no fue una
instalación desde cero sin caché. ID de la imagen validada:
`sha256:0119ed6ff203e4a72c5b71e30addfc8ecf80b379ef8929a1e422a374a37d15e5`.

Comandos desde la raíz; `python` representa el intérprete temporal del host:

```bash
python --version
python -m pip check
docker version --format '{{.Client.Version}} {{.Server.Version}}'
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 120 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error --tb=short
docker build --tag mesa-mda4-plan-validation .
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda4-plan-validation python -m pytest tests --collect-only -q -o addopts= -p no:cacheprovider -W error
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda4-plan-validation python -m pytest tests/mda_4 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
docker image inspect mesa-mda4-plan-validation --format '{{.Id}} {{.Config.WorkingDir}} {{.Config.User}}'
```

La salida completa de recolección se guardó fuera del repositorio en
`/tmp/mda4-t11-collect.log`: **1624 tests collected**, salida 0, 0.38 s.
`rg -c '^tests/mda_4/' /tmp/mda4-t11-collect.log` contó **305** casos propios,
incluidos los 29 PostgreSQL de T10; recolectarlos no acredita su ejecución.
La suite propia SQLite en la imagen dio **276 passed, 29 deselected**,
salida 0, 56.74 s, con advertencias tratadas como errores y sin skips.

Una comprobación adicional mediante `docker run --rm --network none` y
`python -c` importó realmente `app.main`, `app.sla` y `app.sla_http`, y exigió
con aserciones: directorio `/srv/mesa`, UID 10001, presencia de `__init__.py`,
`conftest.py` y los once módulos `test_*.py` de `tests/mda_4`, y ausencia de
`/srv/mesa/.agents` y `/srv/mesa/scripts`. Salida 0; Python interno **3.14.11**,
usuario configurado `10001:10001`. La inspección de `app/` y `tests/mda_4/`
tampoco encontró referencias a `.agents` o `scripts`.

Todos estos contenedores se ejecutaron sin montajes, sin pasar configuración
de bases o credenciales del host y con `--network none`; las pruebas usaron
únicamente datos sintéticos y SQLite temporal de sus fixtures. La recolección
completa acredita importaciones y empaquetado; la ejecución propia acredita
además sus aserciones dentro de la imagen sin depender del harness del host.

No hubo RED funcional ni fallo de empaquetado que corregir. Se conserva la
configuración existente conforme a T11 y las condiciones comunes de integración;
no se fabricaron fallos ni se agregaron pruebas redundantes. La continuidad
entre pasos, el cierre de esta tarea y el staging fueron autorizados por el
usuario desde el inicio. No se modificaron Dockerfile, `.dockerignore`, código,
tests aprobados, migraciones, dependencias, constitución, spec ni plan.

## T11 · Regresión y cierre autorizado · 30/12/2026

Después de la suite propia se ejecutó toda la regresión SQLite dentro de la
misma imagen, también sin red ni montajes:

```bash
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda4-plan-validation python -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
```

Resultado: **1421 passed, 203 deselected**, salida 0, 348.41 s; sin skips.
Incluye las pruebas anteriores y T16 autocontenido, además de MDA-4. Coincide
con la selección y el resultado del host. No se ejecutaron contratos PostgreSQL
ni Compose, verificador de cierre, perfil completo, CI ni PR en esta tarea.
T11 comprueba empaquetado transversal; no acredita por sí sola un R funcional
ni el contrato del servidor desplegado que corresponde a T12. Los hitos siguen
siendo sintéticos: no acredita respuesta/cierre reales ni acciones de MDA-5/6.

Se marca exclusivamente T11 y se actualizan los resúmenes de `tasks.md`.
T12–T13 y el backlog permanecen pendientes; la fase continúa abierta.
No hubo decisiones nuevas ni desviaciones del plan. Los contenedores de
validación se eliminaron con `--rm`; la imagen queda disponible localmente.

Controles finales: `git diff --check`, sin errores; el gate
`python -B gates/trazabilidad.py`, salida 0, reconoce pruebas propias de R1–R13 de MDA-4
sin atribuirle las de MDA-1. El gate no sustituye la ejecución funcional.

Archivos modificados para staging conforme al pedido expreso del usuario:

- `specs/002-sla-prioridad/tasks.md`: estado de T11.
- `specs/002-sla-prioridad/validation.md`: comandos, resultados y límites.

El staging autorizado es la única operación Git de escritura de esta tarea;
sin commit, push ni PR. Mensaje propuesto:
`MDA-4 T11: verificar empaquetado y suite SLA en la imagen`.

## T12 · Inspección y estado inicial · 30/12/2026

Rama `MDA-4-prioridad`, HEAD inicial `8998305`; árbol e índice limpios.
Se leyeron instrucciones, constitución, README, backlog, spec, plan y tareas.
T11 y sus dependencias transitivas T01–T10 comprobadas en implementación,
pruebas y evidencia previa. Se inspeccionaron modelos, contratos HTTP,
fixtures compartidas, Dockerfile y Compose. No surgieron decisiones nuevas
ni dependencias incumplidas.

Se reutilizó `/tmp/mda4-t01/venv/bin/python`, **CPython 3.14.11**;
`python -m pip check` dio salida 0. Docker cliente/servidor **29.8.1**.
El acceso al socket Docker fue rechazado dentro del sandbox; se ejecutaron
Docker y las suites HTTP del host con ampliación de permisos, como en T11.
No se instalaron dependencias ni se modificó configuración del entorno.

Suite inicial SQLite: **1421 passed, 203 deselected**, salida 0, 33.96 s.
Se inició también la regresión de los siete contratos Compose anteriores,
que terminó sin fallos; su resultado figura abajo. Las exclusiones SQLite
corresponden a PostgreSQL y Compose, no a skips. La validación PostgreSQL
de T10 y el empaquetado de T11 se conservan como evidencia histórica.

## T12 · Prueba de integración y ausencia de RED funcional · 30/12/2026

Se agregó exclusivamente `tests/mda_4/test_compose.py`, marcado `compose`,
reutilizando `compose_stack` y su proyecto con UUID, configuración sintética,
puertos efímeros y limpieza mediante `down --volumes --remove-orphans`.
No se crearon fixtures alternativas ni se sustituyeron autenticación,
servidor, transporte HTTP, consultas, persistencia o reloj remoto.

La función `test_r7_r8_r13_contratos_http_y_persistencia_desplegados` comprueba:

- **MDA-4/R13:** POST real con las cuatro prioridades y ambos roles creadores;
  status 201, claves y tipos anteriores exactos, UUID v4, creación con zona
  argentina y precisión de minuto, valores iniciales y ausencia de SLA.
  Después de cada creación, una conexión SQL independiente contrasta todas
  las columnas de PostgreSQL con el cuerpo devuelto, sin usar DTOs como oráculo.
- **MDA-4/R7:** los tres roles consultan los cuatro tickets; igualdad completa
  de campos persistidos más exclusivamente las dos ramas SLA con vencimientos
  exactos desde creación y situaciones `pendiente_en_plazo`.
- **MDA-4/R8:** los tres roles consultan dos páginas de dos elementos y una
  página fuera de rango; sobre, campos previos, orden y total exactos. Cada
  rama SLA contiene solo `situacion`, sin vencimientos siquiera nulos.
- `docker compose config --quiet` con la configuración sintética de la fixture
  y snapshot completo sin cambios después de todas las consultas.

Los vencimientos esperados se calculan en la prueba con las duraciones
explícitas del spec, sin invocar el evaluador productivo. Los tickets se crean
durante la prueba y se consultan de inmediato: el plazo menor es 15 minutos.
No se inyecta hora remota ni se espera un vencimiento; T07 conserva la evidencia
de fronteras exactas. El snapshot lee todas las columnas y normaliza únicamente
la representación de creación UTC de PostgreSQL a Buenos Aires para comparar.

Primera ejecución del contrato nuevo: **1 passed**, salida 0, 38.35 s,
con advertencias como errores y sin skips. No hubo RED funcional ni cambios
productivos justificados; se registra como regresión conforme a las condiciones
comunes de las tareas de integración. No se fabricaron fallos ni se modificaron
pruebas aprobadas. El usuario autorizó continuar las pausas de aprobación de
paso, cerrar T12 y agregar sus archivos al índice desde el pedido inicial.

## T12 · Regresión y cierre autorizado · 30/12/2026

Comandos desde la raíz; `python` representa el intérprete temporal indicado:

```bash
python --version
python -m pip check
docker version --format '{{.Client.Version}} {{.Server.Version}}'
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 120 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 1200 python -X utf8 -m pytest tests -q -o addopts= -m compose -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 timeout -k 5 300 python -X utf8 -m pytest tests/mda_4/test_compose.py -q -o addopts= -m compose -p no:cacheprovider -W error --tb=short
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_compose.py --collect-only -q -o addopts= -m compose -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -B gates/trazabilidad.py
git diff --check
git diff --no-index --check -- /dev/null tests/mda_4/test_compose.py
```

| Validación | Resultado observado |
| --- | --- |
| Siete contratos Compose anteriores, iniciados antes de agregar T12 | **7 passed, 1617 deselected**, salida 0, 162.12 s |
| Contrato propio T12 desplegado | **1 passed**, salida 0, 38.35 s |
| Regresión SQLite posterior a agregar T12 | **1421 passed, 204 deselected**, salida 0, 31.76 s |
| Recolección propia T12 | **1 test collected**, salida 0, 0.01 s |
| Gate de trazabilidad | Salida 0; reconoce pruebas propias para R1–R13 de MDA-4, sin atribuirle las de MDA-1. No sustituye ejecución funcional. |
| Espacios | Sin errores en diff seguido y contraste del archivo nuevo. |

Las dos ejecuciones Compose reúnen los ocho contratos del checkout final.
Cada proyecto de integración construyó y arrancó su API con las migraciones
vigentes sobre PostgreSQL y retiró sus recursos al terminar. La consulta final
de contenedores, volúmenes y redes `mda1-t15-*` no encontró recursos remanentes.
No se modificaron producción,
tests aprobados, Dockerfile, Compose, migraciones, dependencias, constitución,
spec ni plan. No fue necesaria ninguna adaptación C1 adicional.

No se reejecutaron en T12 los contratos `postgres` del host, la suite dentro de
la imagen sin red, herramientas completas, Ruff, verificador de cierre, perfil
completo ni CI. La ejecución desplegada usa PostgreSQL real, pero no sustituye
esas selecciones. No acredita fronteras temporales exactas, respuesta/cierre
reales, acciones MDA-5/6 ni conservación de marcas futuras de MDA-6.

Se marca exclusivamente T12 y se actualizan los resúmenes de `tasks.md`.
T13 y el backlog permanecen pendientes; la fase continúa abierta. No hubo
decisiones nuevas ni desviaciones del plan.

Archivos para staging conforme al pedido expreso del usuario:

- Nuevo: `tests/mda_4/test_compose.py`.
- Estado y evidencia: `specs/002-sla-prioridad/tasks.md` y `validation.md`.

El staging autorizado es la única operación Git de escritura de esta tarea;
sin commit, push ni PR. Mensaje propuesto:
`MDA-4 T12: verificar contratos SLA del servidor Compose`.

## T13 · Auditoría, regresión y entrega · 30/12/2026

### Inspección, RED de lint y corrección autorizada

Rama `MDA-4-prioridad`, HEAD inicial `45c9e7afd2ec779a022a08f42cc79a6e09925c73`;
árbol e índice inicialmente limpios. Se leyeron constitución, backlog, README,
spec R1–R13, plan D1–D10 y tareas completas. Se comprobaron las dependencias
T01–T12 en código, fixtures, aserciones, historial y evidencia anterior.
T13 audita esas garantías y prepara la revisión; no agrega cobertura funcional.

Se reutilizó `/tmp/mda4-t01/venv/bin/python`, **CPython 3.14.11**;
`pip check` aprobó. Se contrastaron las distribuciones instaladas con las
versiones fijadas sin editar requisitos. Se instaló únicamente la herramienta
Ruff **0.17.7**, versión del CI, en ese entorno temporal. Docker cliente/servidor
**29.8.1**. Las pruebas usan exclusivamente datos sintéticos, esquemas
temporales y proyectos Compose aislados; la configuración queda fuera de Git.

Antes de la corrección, Ruff devolvió salida 1 por **dos F811 previos**:
el parámetro `creation_api` sombreaba su import en `tests/mda_4/conftest.py`,
y `log_api` hacía lo mismo en `test_integracion_temporal_seguridad.py`.
Se detuvo el avance y el usuario autorizó expresamente corregir únicamente
esas importaciones y documentarlo. Ahora se importan los módulos y se
reexportan los mismos objetos fixture; pytest conserva nombres e inyección.
No se agregaron excepciones de lint ni se cambiaron funciones o aserciones:
una comparación AST de las definiciones y su texto contra HEAD comprobó
que todas se conservan literalmente. Ruff pasó después, salida 0.
Este es RED/GREEN estático real; no se presenta como RED funcional de SLA.
Las garantías funcionales existentes se comprueban como regresión, conforme a T13.

La suite inicial dentro del sandbox agotó 45 s (salida 124, sin resultado
funcional). Dos solicitudes de ejecución directa fuera del sandbox vencieron
el plazo de revisión automática de permisos; no ejecutaron pruebas ni
constituyen RED. Tras la autorización del cambio y usando el verificador
oficial en el host, SQLite aprobó **1421 casos, 204 deseleccionados,
0 omitidos**, 35.01 s, acreditando R1–R13 propios. Esta comprobación ocurrió
después de corregir las importaciones: no se declara una suite funcional
inicial previa validada. Un primer intento del lanzador externo PostgreSQL
falló por usar `Path.open(opener=...)`; se corrigió solo en `/tmp` antes
de crear servicios. Es un error del lanzador, no del producto ni RED.

### Matriz auditada por historia y criterio

Las rutas de esta tabla son relativas a `tests/mda_4/`; cada función declara
IDs consecutivos tras `test_`. Todas las filas pertenecen a **MDA-4**,
según `[historias."MDA-4"]` de `specs/trazabilidad.toml`. MDA-1 conserva su
lista cerrada de archivos y se ejecuta como regresión; sus IDs homónimos
no acreditan esta tabla. La selección de una función no acredita por sí sola
el criterio: se revisaron las aserciones y sus oráculos explícitos.

| Historia | Criterio | Archivo | Función representativa | Capa y aserción revisada | Resultado / evidencia |
| --- | --- | --- | --- | --- | --- |
| MDA-4 | R1 | `test_plazos.py` | `test_r1_plazos_desde_minuto_persistido_independientes_del_nivel` | SQLite/dominio: cuatro prioridades × niveles 1/2/3, creación persistida al minuto y ambos vencimientos exactos. Casos adicionales cubren noches, feriados, calendarios y offsets. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R2 | `test_hitos.py` | `test_r2_r10_selecciona_respuesta_mas_temprana_y_resolucion_solo_cierre` | Dominio: ausentes, solo uno, ambos órdenes, igualdad, segundos y offsets; respuesta usa el menor y resolución conserva exclusivamente cierre. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R3 | `test_situaciones.py` | `test_r3_r4_minuto_limite_completo_sin_hito_en_cada_sla` | Dominio: ambos plazos pendientes antes y durante todo el minuto límite, incluido `:59.999999`. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R4 | `test_situaciones.py` | `test_r3_r4_minuto_limite_completo_sin_hito_en_cada_sla` | Dominio: sin hito, primer instante del minuto siguiente y consulta posterior vencen cada SLA por separado. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R5 | `test_situaciones.py` | `test_r5_r6_hito_en_frontera_de_cada_sla_conserva_situacion_al_consultar_despues` | Dominio: hitos antes/en el límite completo de cada plazo, con consultas posteriores, conservan cumplimiento a tiempo. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R6 | `test_situaciones.py` | `test_r5_r6_hito_en_frontera_de_cada_sla_conserva_situacion_al_consultar_despues` | Dominio: hito desde el minuto siguiente es tardío en ambos plazos y conserva esa clasificación después. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R7 | `test_consultas.py` | `test_r7_detalle_de_ticket_ajeno_conserva_datos_y_agrega_sla` | HTTP/SQLite: tres roles, cuatro prioridades, cuerpo exacto con campos persistidos, dos vencimientos con zona y situaciones. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R8 | `test_listado.py` | `test_r8_listado_ajeno_conserva_campos_y_solo_agrega_situaciones`; `test_r8_filtros_unicode_orden_y_navegacion_sin_duplicados` | HTTP/SQLite: tres roles, ramas exactas sin vencimientos, filtros conjuntos, Unicode, empate, navegación, total y vacíos sin omitir/duplicar IDs. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R9 | `test_integracion_temporal_seguridad.py` | `test_r9_rechazo_exacto_sin_revelar_tickets_ni_sla` | HTTP: token ausente/inválido/vencido/retirado, detalle/listado y entradas inválidas; error exacto 401, Bearer y ningún SQL. Otro caso verifica expiración al microsegundo. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R10 | `test_integracion_temporal_seguridad.py` | `test_r7_r8_r10_referencia_unica_aunque_el_procesamiento_cambie_de_minuto` | HTTP: ambos límites, detalle/listado, avance en autenticación/selección/presentación, dos P1 y una lectura por petición; la siguiente usa su referencia. Dominio comprueba resolución solo por cierre. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R11 | `test_existentes.py` | `test_r1_r3_r4_r11_existentes_sin_extension_ni_hitos_inferidos` | Alembic/SQLite/HTTP: creación original, ambas fronteras, prioridades, niveles/estados/asignaciones, sesiones nuevas y tickets anteriores/posteriores al lifespan sin inferir hitos. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R12 | `test_sin_efectos.py` | `test_r7_r10_r12_detalle_repetido_conserva_todas_las_columnas_sin_escribir`; `test_r8_r10_r12_listado_repetido_conserva_todas_las_columnas_sin_escribir` | HTTP/SQL: snapshots Core de todas las columnas en sesiones distintas, solo SELECT al repetir lecturas a ambos lados de cada límite. Otro caso exige coste SQL constante por página. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |
| MDA-4 | R13 | `test_contratos.py` | `test_r13_post_conserva_status_campos_tipos_y_persistencia` | HTTP/SQLite: cuatro prioridades × dos creadores, 201, claves/tipos/UUID/fecha y persistencia exactos sin SLA. Casos adicionales rechazan campos SLA y contrastan OpenAPI separado. | **Aprobado**; JUnit xunit1 `/tmp/mda4-t13/propia.xml`, archivo/función de origen comprobados. |

La presentación de hitos sintéticos también se comprueba en `test_consultas.py`
y `test_listado.py`. `test_postgres.py` contrasta resultados explícitos iguales
entre SQLite y PostgreSQL, conversión UTC real, tickets antiguos, GET/POST,
filtros/paginación, referencia única y ausencia de escrituras. El contrato
`test_compose.py::test_r7_r8_r13_contratos_http_y_persistencia_desplegados`
acredita transporte real y persistencia desplegada, sin reloj remoto simulado.
Los resultados de ejecución se consolidan abajo; los nombres de módulo,
los parámetros o las pruebas históricas de MDA-1 no sustituyen esas aserciones.

### Comandos y resultados actuales

Desde la raíz, `python` representa `/tmp/mda4-t01/venv/bin/python`.
Para PostgreSQL se preparó un proyecto exclusivo `mda4-t13-*`, solo `db-test`,
puerto efímero y base separada de desarrollo. El lanzador temporal
`/tmp/mda4-t13/run.py` suministra `TEST_DATABASE_URL` sin imprimir credenciales;
`prepare` valida Compose y prepara la base, `pytest`/`check` conservan ese
entorno y `cleanup` retira únicamente sus recursos. No forma parte del commit.
Con configuración externa equivalente, los comandos públicos son:

```bash
python --version
python -m pip check
python -B gates/trazabilidad.py
python -B evals/eval_spec.py specs/002-sla-prioridad/spec.md
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest scripts/tests/test_trazabilidad_historias.py -q -o addopts= -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
python -m ruff check --select E,F,W --ignore E501 .
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -o junit_family=xunit1 -m 'not compose' -p no:cacheprovider -W error --junitxml=/tmp/mda4-t13/propia.xml
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_plazos.py tests/mda_4/test_situaciones.py tests/mda_4/test_referencia_temporal.py -q -o addopts= -p no:cacheprovider -W error
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_plazos.py tests/mda_4/test_situaciones.py tests/mda_4/test_referencia_temporal.py -q -o addopts= -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
docker compose config --quiet
docker build --tag mesa-mda4-plan-validation .
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda4-plan-validation python -m pytest tests --collect-only -q -o addopts= -p no:cacheprovider -W error
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda4-plan-validation python -m pytest tests/mda_4 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil completo
git diff --check
```

En la ejecución de imagen se sumó `tests/test_t16_traceability.py` a la suite
propia para reproducir también el contrato del job Harness. La recolección
se guardó en `/tmp/mda4-t13/imagen-collect.log`; el build en `imagen-build.log`.
Las ejecuciones PostgreSQL y el perfil completo usaron el lanzador externo:
`python3 /tmp/mda4-t13/run.py pytest ...` y `python3 /tmp/mda4-t13/run.py check completo`.
Los reportes temporales sirven para inspección local, no se versionan.

| Validación ejecutada en T13 | Resultado actual |
| --- | --- |
| Dependencias fijadas y `pip check` | **31 versiones coincidentes**; salida 0, sin requisitos incompatibles. |
| Aislamiento por historia | **45 passed**, 5.28 s: homónimos, fallidas/omitidas, regresión sin asignar y JUnit sin origen. |
| Eval del spec aprobado | **80/100**, salida 0; se conserva la penalización acordada por trece criterios. |
| Gate de trazabilidad | Salida 0; MDA-1/R1–R29 y MDA-4/R1–R13 separados; backlog sin marcar. |
| Herramientas completas, repetidas tras los cambios | **200 passed, 42 subtests passed**, salida 0, 18.84 s. |
| Ruff E/F/W sin E501 | Antes: dos F811, salida 1. Tras la corrección autorizada: **sin hallazgos**, salida 0. |
| Suite propia SQLite + PostgreSQL del host | **305 passed, 1 deselected**, salida 0, 16.13 s: 276 SQLite + 29 PostgreSQL; solo Compose deseleccionado aquí. |
| Origen de JUnit y matrices | **305 casos aprobados**, sin fallos/errores/omitidos, archivo/función válidos; **13/13 filas en cada matriz** contrastadas con funciones propias aprobadas e IDs consecutivos. |
| Zona del host UTC | **123 passed**, salida 0, 0.21 s. |
| Zona del host Buenos Aires | **123 passed**, salida 0, 0.17 s. |
| Verificador oficial SQLite, host | **1421 passed, 204 deselected**, salida 0, 35.01 s; R1–R13 acreditados, **0 omitidos**; perfil parcial. |
| Configuración Compose y PostgreSQL separado | `config --quiet` y preparación de `db-test`: salida 0; solo datos sintéticos. |
| Build de imagen | Salida 0; dependencias e imágenes fijadas conservadas. |
| Recolección completa en imagen sin red/montajes | **1625 tests collected**, salida 0, 0.39 s. |
| Suite propia SQLite + T16 en imagen sin red/montajes | **305 passed, 30 deselected**, salida 0, 59.45 s: 276 propios SQLite + 29 T16; 29 propios PostgreSQL y 1 Compose excluidos aquí. |
| Verificador oficial completo, host | **1625 passed**, salida 0, 240.14 s, **0 omitidos y sin deselecciones**; R1–R13 propios acreditados, backlog sin modificar. |

El perfil completo reúne **1421 SQLite, 196 PostgreSQL y 8 Compose**;
incluye el contrato propio desplegado de T12 y toda la regresión de MDA-1.
Los 306 casos propios totales (276 SQLite, 29 PostgreSQL y 1 Compose) conservan
su recolección después del cambio de imports. Las exclusiones explícitas de
perfiles parciales son deselecciones, no skips, y no se suman como ejecuciones.
El verificador completo exige y comprobó JUnit `xunit1`, origen archivo/función,
resultados aprobados propios y cero omisiones; no acredita por nombres solos.

Se contrastaron también enlaces locales, espacios y la conservación literal
de definiciones de las dos pruebas/fixtures corregidas. No se modificaron
aplicación, constitución, spec, plan, backlog, migraciones, requisitos,
trazabilidad ni configuración de lint. La única corrección adicional al
alcance documental es la de importaciones autorizada por el usuario.

### Publicación y condiciones de cierre de fase

Consulta de solo lectura a la API de GitHub el 30/12/2026: la rama publicada
`origin/MDA-4-prioridad` apunta a `495e6fc88503813f7e5250bc0a3a7c4ab409a114`.
Se comprobó mediante `git merge-base --is-ancestor ad0d46c 495e6fc` (salida 0)
que incluye el ajuste de trazabilidad. Sobre ese SHA aprobaron
[Gates](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52608869180)
y [Harness Linux](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52608869055).
Esto actualiza la comprobación remota histórica del 29/12; no acredita las
tareas locales T01–T13: el HEAD inicial local `45c9e7a` está doce commits
por delante, más el diff de esta entrega. Los workflows actuales corren en PR
y en las ramas push declaradas, no en cada push de esta rama de fase.

Quedan pendientes commit/publicación final, PR a `origin/main`, Gates y Harness
sobre esa revisión, aprobación humana y `$cerrar-fase`. No se autorizó ni se
ejecutó push, creación de PR, merge o modificación de `upstream`/backlog.
El borrador local de entrega está en [merge-request.md](merge-request.md).
La revisión automática de esta entrega debe leerse con su HEAD y diff local;
no es independiente ni sustituye la aprobación humana de la fase.

### Límites conservados

MDA-2/3 siguen diferidas: la API entrega ambos hitos ausentes y los tickets
eventualmente vencen. Los cumplimientos se acreditan solo con hitos sintéticos,
sin validar registro, permisos o circuito real de respuesta/cierre. MDA-4 no
marca ni escala, ni acredita conservación de marcas futuras de MDA-6.
El reloj controlado de T07 acredita fronteras exactas; Compose acredita
servidor/transporte/persistencia lejos del límite. Las dos zonas del host no
son una comprobación exhaustiva de zonas. Los resultados locales no acreditan
CI final ni aprobación humana. Solo se verificó Linux x86_64.

### Revisión automática propia y cierre local de T13

Se aplicó `$revisar-cambios` sobre la fase contra `main`, incluyendo cambios
sin commit y el borrador nuevo. Se revisaron evaluador, frontera de hitos,
middleware y handlers, contratos DTO/POST, adaptación histórica C1, fixtures,
aserciones propias, origen JUnit, aislamiento por historia, Docker y CI.
El código de aplicación y sus pruebas determinan etapa implementación;
los cambios previos del harness se revisaron con sus propios contratos.
Los únicos hallazgos demostrados fueron los F811, corregidos con autorización
y verificados por regresión; no se atribuye independencia a esta revisión.

```text
Base: main (ancestro común 37021f6c0291e7bc4e8c319dff5834c273e062b8)
Etapa: implementación
Bloquea el merge
- nada adicional en el código revisado; CI final y aprobación humana siguen pendientes.
Conviene arreglar
- nada.
Lo que tiene que decidir el equipo
- nada nuevo del diseño aprobado; publicación y cierre humano son pasos posteriores.
Validación realizada y pendiente
- HEAD 45c9e7afd2ec779a022a08f42cc79a6e09925c73 más el diff local de T13 en seis archivos; revisión propia, no independiente.
- verificar_cierre.py --check --perfil completo: 1625 passed, 0 omitidos; --perfil sqlite: 1421 passed, 204 deselected, 0 omitidos.
- Suite propia SQLite/PostgreSQL: 305 passed; origen JUnit xunit1 y 13/13 criterios propios comprobados.
- Herramientas: 200 passed y 42 subtests; Ruff, gate y eval aprobados. Zonas: 123 passed por zona.
- Imagen sin red/montajes: 1625 recolectados, 276 propios SQLite + 29 T16 aprobados.
- Pendientes: publicar revisión final y comprobar Gates/Harness sobre su SHA; revisión humana y cierre de fase mediante cerrar-fase. No se abrió PR ni se presume aprobación.
```

Se marca únicamente T13 y se actualiza el resumen de `tasks.md`; la casilla
de MDA-4 en el backlog conserva sus bytes. **T13 queda completada localmente;
MDA-4 sigue abierta.** No se implementaron otras tareas ni hubo decisiones
nuevas de negocio, cambios de spec/plan o funcionalidades anticipadas.
La modificación de importaciones de T05/T07 fue la excepción autorizada y
documentada; no se alteraron sus funciones, aserciones ni objetos fixture.

`python3 /tmp/mda4-t13/run.py cleanup` terminó con salida 0: retiró `db-test`,
su red y la configuración sintética externa protegida. Las consultas finales
de contenedores, redes y volúmenes `mda4-t13-*`/`mda1-t15-*` no encontraron
recursos remanentes. Se conserva la imagen local de validación.

Archivos de esta tarea preparados para el índice, según autorización expresa:

- `README.md`: contrato, códigos, comandos, resultados y límites de MDA-4.
- `specs/002-sla-prioridad/validation.md`: auditoría, evidencia y revisión propia.
- `specs/002-sla-prioridad/merge-request.md` (nuevo): borrador local a `origin/main`.
- `specs/002-sla-prioridad/tasks.md`: estado exclusivo de T13 y resúmenes.
- `tests/mda_4/conftest.py`: registro de la misma fixture sin F811.
- `tests/mda_4/test_integracion_temporal_seguridad.py`: import de la misma fixture sin F811.

No había cambios preexistentes ni staged. El pedido del usuario autoriza
agregar estos archivos al índice, excepción a la restricción de la skill;
no autoriza commit, push ni PR. El staging es la única escritura Git prevista.
Mensaje propuesto: `MDA-4 T13: auditar evidencia SLA y preparar entrega para revisión`.

## Verificación de cierre · 31/12/2026

Se invocó explícitamente `$cerrar-fase` para MDA-4. Revisión verificada:
`80f0d317196aa683bd4dd72b0cd59ad6f0b04cea`, rama `MDA-4-prioridad`.
El índice y los archivos seguidos estaban limpios; únicamente estaba sin
seguimiento `docs/prueba_hook_extension.md`, ajeno a este cierre y conservado.
Esta sección y la actualización del borrador del PR son posteriores a ese HEAD.

Se releyeron constitución, backlog, spec R1–R13, plan D1–D10, tareas,
trazabilidad, instrucciones de cierre y evidencia existente. Se contrastaron
el evaluador, middleware, handlers, esquemas y aserciones representativas con
los criterios; también la adaptación acotada C1 de las pruebas históricas,
los consumidores Docker/CI y los contratos de trazabilidad. Esta comprobación
automática no sustituye la revisión humana requerida para cerrar la fase.

### Entorno y ejecución actual

Se creó `/tmp/mda4-cierre-20261231-venv` con CPython **3.14.10**, Unicode
**16.0.0**, dentro del rango `>=3.14,<3.15` del proyecto. Se instalaron las
dependencias fijadas y la aplicación editable según README, sin modificar
versiones: **31 distribuciones contrastadas, cero diferencias** y `pip check`
satisfactorio. Docker servidor: **29.5.1**. Esta ejecución tiene un entorno
distinto del registrado históricamente en T13; no se atribuyen sus versiones
a la comprobación actual.

La instalación inicial de dependencias no pudo resolver PyPI dentro del
sandbox; se completó con autorización de acceso externo. GitHub y Docker
también se consultaron fuera del sandbox con autorización. Esos impedimentos
de entorno no fueron fallos funcionales ni RED de la aplicación.

El lanzador externo `/tmp/mda4-cierre-20261231/run.py` preparó un proyecto
Compose propio con UUID, archivo de entorno vacío y credenciales sintéticas
generadas en memoria. Inició exclusivamente `db-test`, suministró su puerto
loopback mediante `TEST_DATABASE_URL` y mantuvo un nombre de base distinto
del de desarrollo. Usó `BUILD_NETWORK=host`, opción documentada en README,
para los builds de las fixtures Compose. No leyó el `.env` local.
Invocó desde la raíz, con `PYTHONDONTWRITEBYTECODE=1`:

```bash
/tmp/mda4-cierre-20261231-venv/bin/python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil completo
/tmp/mda4-cierre-20261231-venv/bin/python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
/tmp/mda4-cierre-20261231-venv/bin/python -B gates/trazabilidad.py
```

Resultados actuales:

| Comprobación | Resultado |
| --- | --- |
| Verificador oficial, perfil completo | **1625 passed**, salida 0, **206.85 s**, cero omitidos y sin deselecciones. Incluye SQLite, PostgreSQL y Compose. |
| Evidencia propia por historia | **MDA-4/R1–R13** con test aprobado; JUnit `xunit1` validado por archivo y función registrados. Ningún criterio faltante. |
| Herramientas del harness y gates | **200 passed, 42 subtests passed**, salida 0, **21.44 s**. Log: `/tmp/mda4-cierre-20261231/herramientas.log`. |
| Gate de trazabilidad | Salida 0; MDA-1 tachada con 29 criterios, MDA-4 sin tachar con R1–R13 y sin faltantes por nombre. |
| Matriz del borrador del PR | 13/13 filas corresponden a archivos y funciones propios registrados; contraste estático adicional, separado de las aserciones y de la ejecución. |
| Espacios del diff inicial | `git diff --check`, salida 0. |

El log completo está en `/tmp/mda4-cierre-20261231/completo.log`.
El verificador informó explícitamente «Verificación satisfactoria (completo)».
El lanzador terminó con salida 0 tras retirar su proyecto temporal propio;
las fixtures Compose limpian sus propios proyectos. Se conserva el entorno
Python temporal y los logs para inspección. El backlog no se modificó.

### PR existente, revisión humana y continuidad

Consulta actual mediante `gh pr view 6 --repo ltorres-ultraip/harness-engineering-danaide-grupo-07`:
[PR #6 abierto](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/6),
destino `main` del fork, HEAD remoto igual al local `80f0d31`, **siete checks
aprobados**, sin revisiones registradas. Aprobaron tres checks de Harness
(Python 3.12, Python 3.14 e imagen) y cuatro de Gates (trazabilidad, eval,
secretos y tests/lint). Evidencia remota:
[Gates](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52971103984)
y [Harness](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52971103992).
Esos checks acreditan `80f0d31`, no las adiciones documentales locales de este cierre.

Se actualiza únicamente el borrador local `merge-request.md` con el resultado,
la trazabilidad ya existente, los límites y los pasos pendientes. No se publica
ni duplica el PR; no se hace stage, commit, push ni merge. **La verificación
es satisfactoria, pero la fase sigue abierta hasta completar la revisión
humana y coordinar el marcado del backlog.** No se presume aprobación humana
de la invocación de la skill ni de los checks remotos.

Se propone conservar **MDA-5 → MDA-6 → MDA-2 → MDA-3 → MDA-7**:
MDA-5 aporta el escalamiento que MDA-6 combinará con SLA. No se propone cambiar
orden ni tamaño. Las decisiones pendientes de permisos/asignación/nivel 3,
vencimientos conjuntos, marcas tardías y recuperación se mantienen en sus
specs futuros. Los hitos sintéticos no acreditan respuesta/cierre reales de
MDA-2/3, y esta fase no acredita marcado ni escalamiento de MDA-5/6.
