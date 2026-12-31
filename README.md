# Mesa de Ayuda

API interna para gestionar tickets de soporte. Su alcance previsto incluye
creación y consulta de tickets, asignación, respuestas, cierre, escalamiento
entre tres niveles de soporte y seguimiento de SLA por prioridad.

El proyecto tiene implementadas y aprobadas T01–T16 de MDA-1: el entorno de
pruebas, los esquemas, el modelo y la migración inicial, la autenticación y los
permisos, la creación protegida y transaccional mediante `POST /tickets`,
el detalle protegido mediante `GET /tickets/{id}` y el listado protegido mediante
`GET /tickets`, con orden por fecha descendente e ID ascendente en empate,
paginación y total previo a paginar. `page` comienza en 1 y `page_size` admite
de 1 a 100, con valores por defecto 1 y 20. Una página posterior a la última
devuelve una lista vacía y conserva el total. Están incorporados los filtros
individuales por cliente, categoría y prioridad, los extremos de fecha inclusivos
normalizados al minuto argentino y la búsqueda parcial en título o descripción.
T13 verificó la consulta conjunta, el conteo filtrado y la paginación.
T14 verificó la confidencialidad de logs sobre HTTP local y SQLite y corrigió
la emisión de descripciones en las filas SQL registradas en DEBUG.
El usuario aprobó la revisión humana de MDA-1 el 23/12/2026; el estado y las
evidencias por tarea se registran en [tasks.md](specs/001-tickets/tasks.md).
T15 quedó completada y aprobada el 16/12/2026: Dockerfile/Compose y dependencias de ejecución
verificados, con 1208 pruebas aprobadas en el host y 1201 en la imagen.
GREEN de T16 se verificó el 17/12/2026 con 1237 pruebas aprobadas en el host
y 1230 en la imagen. La [auditoría](specs/001-tickets/validation.md) y el
[borrador del MR](specs/001-tickets/merge-request.md) están preparados.
El usuario aprobó la implementación y se cerró T16 el 17/12/2026;
la revisión humana de fase fue aprobada el 23/12/2026 sobre el borrador local.
MDA-1 está integrada en `main` mediante el [PR #2](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/2).
El Harness está integrado mediante el [PR #4](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/4)
y Gates mediante el [PR #3](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/3).
Las verificaciones de Gates y Harness Linux aprobaron sobre el merge `ec3bfac`;
las evidencias anteriores conservan el alcance y la fecha de cada validación.

La trazabilidad por historia y criterio se implementó en `ad0d46c`, con
validación local registrada en
[la documentación del harness](docs/harness.md#validación-local-de-trazabilidad-por-historia--29122026).
Está incluida desde la entrega `e0dcf8a` de `origin/MDA-4-prioridad`, junto con
T01–T13 de MDA-4. Última revisión comprobada: `80f0d31`, con el PR #6 abierto
y siete checks aprobados. La verificación completa de cierre fue satisfactoria;
revisión y aprobación humana, marcado del backlog e integración en `main` pendientes.
[Estado comprobado al 31/12/2026](specs/002-sla-prioridad/validation.md#estado-de-entrega-al-31122026).

## Stack previsto

- Python 3.14 y FastAPI.
- PostgreSQL para persistencia y SQLite para pruebas.
- SQLAlchemy y migraciones con Alembic.
- pytest para las pruebas automatizadas.
- Docker Compose para ejecutar los servicios.

## Roles y alcance

La aplicación contempla tres roles: **soporte y producto** (un único rol),
**operaciones** e **ingeniería**. Sus necesidades orientan el alcance del proyecto:

- **Ingeniería:** contar con un servicio confiable y fácil de mantener, basado en
  un stack popular: Python con FastAPI, PostgreSQL, pruebas con pytest y ejecución
  reproducible mediante Docker Compose.
- **Soporte y producto:** gestionar tickets con cliente, categoría, prioridad,
  título y descripción; crearlos, consultarlos, asignarlos, responderlos,
  escalarlos entre los niveles de soporte 1, 2 y 3 y cerrarlos. El alcance incluye
  SLA de primera respuesta y resolución por prioridad, con marcado del ticket
  y escalamiento automático cuando se produzca un vencimiento.
- **Operaciones:** consultar tickets abiertos por nivel de soporte y reportes
  de cumplimiento de SLA para seguir el estado de la atención.

### Permisos acordados para MDA-1

Toda operación sobre tickets requiere autenticación. La primera fase define
los siguientes permisos, según la [especificación de tickets](specs/001-tickets/spec.md):

| Rol | Crear tickets | Consultar por identificador, listar y buscar todos los tickets |
| --- | --- | --- |
| Soporte y producto | Sí | Sí |
| Operaciones | No | Sí |
| Ingeniería | Sí | Sí |

Los permisos de asignación, respuesta, cierre, escalamiento y reportes se
definirán en las especificaciones de sus respectivas fases. Las necesidades
descritas arriba expresan el alcance previsto del proyecto; las funcionalidades
se incorporarán según el backlog.

## Funcionalidades previstas

<a id="historias-cargadas-en-jira"></a>

Las historias identifican el alcance funcional. El orden de implementación y
su estado se consultan en el [backlog](specs/backlog.md).

El replanning continúa desde MDA-1 integrada con MDA-4 → MDA-5 → MDA-6;
MDA-2, MDA-3 y MDA-7 quedan diferidas hasta después de MDA-6. Los escenarios
sintéticos de SLA no acreditan los flujos de respuesta y cierre; el backlog
detalla esta [limitación aceptada](specs/backlog.md#limitación-aceptada-al-diferir-respuesta-y-cierre).

- **MDA-1** Crear y consultar tickets.
- **MDA-2** Asignar y responder tickets.
- **MDA-3** Cerrar tickets.
- **MDA-4** SLA por prioridad: vencimientos de primera respuesta y de resolución.
- **MDA-5** Escalar de nivel (1, 2 y 3).
- **MDA-6** SLA vencido: marcar el ticket y escalarlo.
- **MDA-7** Reportes para operaciones: abiertos por nivel y cumplimiento de SLA.

## Documentación

- [Constitución](constitution.md): stack, calidad, seguridad y acuerdos de trabajo.
- [Backlog](specs/backlog.md): secuencia y estado de las historias.
- [Especificación de tickets](specs/001-tickets/spec.md): comportamiento y criterios de aceptación.
- [Plan técnico de tickets](specs/001-tickets/plan.md): diseño y estrategia de validación.
- [Tareas de tickets](specs/001-tickets/tasks.md): desglose y seguimiento de implementación.
- [Validación de MDA-1](specs/001-tickets/validation.md): auditoría R1–R29, evidencias TDD, comandos y uso sintético de T16.
- [Borrador del MR de MDA-1](specs/001-tickets/merge-request.md): documento histórico de alcance y aprobación humana, previo al PR #2 integrado.
- [Spec de SLA por prioridad](specs/002-sla-prioridad/spec.md),
  [plan](specs/002-sla-prioridad/plan.md) y [tareas de MDA-4](specs/002-sla-prioridad/tasks.md).
- [Auditoría R1–R13 y validación de MDA-4](specs/002-sla-prioridad/validation.md#t13--auditoría-regresión-y-entrega--30122026)
  y [documento de entrega del PR #6](specs/002-sla-prioridad/merge-request.md).

El proyecto utiliza exclusivamente datos sintéticos. Las credenciales se
proporcionan mediante configuración externa y no se incluyen en el repositorio.

## SLA por prioridad · MDA-4

La rama `MDA-4-prioridad` tiene T01–T13 implementadas y publicadas desde `e0dcf8a`.
La última revisión comprobada es `80f0d31`, incluida la corrección documental posterior.
El [PR #6](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/6)
está abierto hacia `origin/main`, con
[Gates aprobado](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52971103984)
y [Harness aprobado](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52971103992):
siete checks sobre `80f0d31`, comprobados el 31/12/2026.

La [verificación de cierre](specs/002-sla-prioridad/validation.md#verificación-de-cierre--31122026)
mediante `$cerrar-fase` aprobó **1625 pruebas, cero omitidas y R1–R13 propios**
en el perfil completo, con SQLite, PostgreSQL y Compose. Las herramientas
aprobaron **200 pruebas y 42 subtests**. La fase sigue abierta: faltan revisión
y aprobación humana, marcado del backlog e integración en `main`.
Esta nueva actualización documental permanece local; los checks citados
acreditan `80f0d31`. La auditoría registra la evidencia y sus límites.

Evidencia histórica de T13 (30/12/2026): **1625 pruebas aprobadas** en el perfil
completo, sin omisiones; **200 pruebas y 42 subtests** de herramientas,
Ruff y trazabilidad aprobados. La imagen recolectó 1625 casos y ejecutó
276 pruebas propias SQLite y 29 de T16 sin red ni checkout montado.

Ambos vencimientos parten de la creación persistida, en horas corridas,
incluyendo noches, fines de semana y feriados, independientemente del nivel:

| Prioridad | Primera respuesta | Resolución |
| --- | --- | --- |
| crítica (P1) | 15 minutos | 2 horas |
| alta (P2) | 1 hora | 4 horas |
| media (P3) | 4 horas | 24 horas |
| baja (P4) | 8 horas | 72 horas |

`GET /tickets/{id}` conserva todos los campos anteriores y agrega `sla`, con
las ramas `primera_respuesta` y `resolucion`, cada una con `vencimiento` ISO 8601
con zona argentina y `situacion`. `GET /tickets` conserva `items`, `total`, los
campos anteriores, filtros, búsqueda, orden y paginación; cada elemento agrega
las dos ramas con **solo `situacion`**, sin vencimientos siquiera nulos.
`POST /tickets` conserva su respuesta 201 anterior, sin SLA, y rechaza campos
SLA enviados con 422. Clientes con esquemas cerrados deben admitir el nuevo
campo de los GET. Los tres roles conservan acceso autenticado a todos los
tickets; permisos, errores y expiración de credenciales siguen vigentes.

| Código de `situacion` | Significado |
| --- | --- |
| `pendiente_en_plazo` | Sin hito; el minuto de consulta no supera el vencimiento. |
| `vencido_sin_completar` | Sin hito; el minuto de consulta supera el vencimiento. |
| `completado_a_tiempo` | Hito efectivo dentro del minuto límite o antes. |
| `completado_fuera_de_plazo` | Hito efectivo desde el minuto siguiente al límite. |

Por ejemplo, un P1 creado a las 10:00 vence a las 10:15 y a las 12:00.
Una consulta sin hitos a las 10:15:59 aún informa ambos pendientes; a las
10:16 informa primera respuesta vencida y resolución pendiente. Se usa un
único instante de recepción por petición para todos los tickets y ambos SLA,
aunque el procesamiento cruce de minuto. El minuto límite completo está
incluido; la vigencia de credenciales mantiene su precisión independiente.
Las consultas no escriben ni marcan o escalan tickets; los anteriores a MDA-4
se evalúan desde su creación original, sin extensión ni inferencia de hitos.

El hito efectivo de respuesta es el menor entre respuesta válida y cierre
válido; resolución usa exclusivamente el cierre confirmado por el creador.
**MDA-2 y MDA-3 siguen diferidas:** la API todavía no registra esos eventos,
el adaptador entrega ambos hitos ausentes y los tickets eventualmente vencen.
Los cumplimientos a tiempo/tardíos se prueban con hitos sintéticos y no
acreditan los flujos reales de atención. Tampoco se implementan acciones de
MDA-5/6 ni conservación de marcas futuras de MDA-6.

Desde la raíz, con Python 3.14 y las versiones fijadas instaladas como se indica
abajo, ejecutar las comprobaciones de la entrega:

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_plazos.py tests/mda_4/test_situaciones.py tests/mda_4/test_referencia_temporal.py -q -o addopts= -p no:cacheprovider -W error
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_plazos.py tests/mda_4/test_situaciones.py tests/mda_4/test_referencia_temporal.py -q -o addopts= -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
python -B gates/trazabilidad.py
python -m ruff check --select E,F,W --ignore E501 .
# Requiere TEST_DATABASE_URL de PostgreSQL sintético separado y Docker operativo.
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -m postgres -p no:cacheprovider -W error
docker build --tag mesa-mda4-plan-validation .
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda4-plan-validation python -m pytest tests --collect-only -q -o addopts= -p no:cacheprovider -W error
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda4-plan-validation python -m pytest tests/mda_4 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil completo
```

El perfil SQLite es parcial. El completo corre desde el host e incluye todos
los contratos PostgreSQL y Compose, sin omisiones permitidas. La imagen no
incluye el verificador del harness. Ruff se instala como herramienta de
desarrollo; el CI fija `ruff==0.17.7`, sin cambiar dependencias de la API.

## Dependencias y versiones

[requirements-test.txt](requirements-test.txt) fija las versiones directas y
transitivas del entorno de desarrollo y pruebas. Incluye bibliotecas de la API
y herramientas de pruebas; estas últimas se utilizan durante el desarrollo.
Las versiones constituyen una base compartida para el proyecto y sus siguientes
etapas. T03 incorpora Alembic para la migración inicial. T15 añade
`psycopg[binary]` para PostgreSQL y Uvicorn para ejecutar el servidor ASGI.

[pyproject.toml](pyproject.toml) declara las dependencias directas y el extra
de pruebas `.[test]`. También fija `setuptools==80.9.0` como backend de
empaquetado, instalado en el entorno aislado de construcción.

El proyecto requiere Python **3.14**. La migración desde 3.12 fue autorizada
el 16/12/2026 para usar Unicode 16.0 nativo, igual que PostgreSQL 18 con
`pg_unicode_fast`. Se verificaron CPython **3.14.11** en Linux x86_64, las mismas
27 versiones fijadas, la instalación editable, `pip check` y los **976 casos**
de T01–T14 con advertencias como errores. Los cierres históricos conservan la
evidencia obtenida con Python 3.12. La compatibilidad con otros sistemas
operativos aún no se ha validado.
GREEN de T15 amplía el conjunto a **31 versiones**: conserva esas 27 y añade
psycopg, psycopg-binary, Uvicorn y Click. Se verificaron instalación editable,
metadatos y `pip check` con el conjunto ampliado. Los requisitos fijan psycopg
sin extras para poder usar el mismo archivo como constraints; `pyproject.toml`
solicita el extra `binary` y fija también la versión del adaptador.

| Paquete | Versión | Uso |
| --- | --- | --- |
| FastAPI | 0.165.0 | Framework de la API. |
| Starlette | 1.10.0 | Dependencia de FastAPI y proveedor de `TestClient`. |
| Pydantic | 2.14.4 | Validación de datos e integración con FastAPI. |
| SQLAlchemy | 2.1.9 | Modelo de tickets y fixtures SQLite. |
| Alembic | 1.20.1 | Migración inicial del esquema de tickets. |
| psycopg / psycopg-binary | 3.3.10 | Controlador PostgreSQL con implementación binaria para Python 3.14. |
| Uvicorn | 0.58.0 | Servidor ASGI. |
| Click | 8.5.1 | Dependencia de Uvicorn. |
| pytest | 9.2.0 | Ejecución de pruebas. |
| packaging | 26.4 | Lectura de restricciones de Python y dependencias en el test de configuración. |
| HTTPX | 0.28.1 | Cliente HTTP incluido en las dependencias de prueba. |
| HTTPX2 | 2.17.0 | Cliente HTTP que selecciona el `TestClient` de Starlette. |

Starlette es una dependencia de FastAPI. Su versión y las demás transitivas se
fijan para reproducir el entorno.
Starlette 1.10.0 intenta usar `httpx2` y, si no está instalado, recurre a `httpx`
con una advertencia de deprecación. Se incluye HTTPX2 para utilizar la integración
vigente de `TestClient`. HTTPX 0.28.1 también cumple el rango
`>=0.27.0,<0.29.0` declarado por el extra `full` de esta versión de Starlette;
no se instala ese extra completo.

Referencias: [cliente de pruebas de Starlette](https://starlette.dev/testclient/)
y [versionado de FastAPI](https://fastapi.tiangolo.com/deployment/versions/).

## Preparar el entorno y ejecutar pruebas

Desde la raíz del repositorio, crear un entorno virtual nuevo. Este ejemplo
lo ubica en `/tmp`, fuera del checkout; su contenido es temporal:

```bash
python3.14 -m venv /tmp/mesa-de-ayuda-venv
source /tmp/mesa-de-ayuda-venv/bin/activate
python -m pip install -r requirements-test.txt
python -m pip install -c requirements-test.txt -e '.[test]'
python -m pip check
PYTHONDONTWRITEBYTECODE=1 python -m pytest -v -p no:cacheprovider -W error
```

Desde RED de T15, pytest selecciona por defecto SQLite y excluye los marcadores
`postgres` y `compose`. La selección completa es explícita:

```bash
python -m pytest -m 'not postgres and not compose' -q -p no:cacheprovider -W error
# TEST_DATABASE_URL debe identificar una base sintética separada de DATABASE_URL.
python -m pytest -m postgres -q -p no:cacheprovider -W error
# Ejecutar en el host con Docker/Compose accesibles.
python -m pytest -m compose -q -p no:cacheprovider -W error
```

Los contratos PostgreSQL usan un esquema temporal propio por caso y lo eliminan
al terminar; nunca borran tablas de un esquema existente. Las pruebas Compose
crean un proyecto único con credenciales sintéticas y limpian solo sus recursos.
En GREEN de T15, la suite completa del host dio **1208 passed**, sin exclusiones
ni skips: 1072 casos SQLite (976 anteriores y 96 nuevos), 129 PostgreSQL y siete
Compose. Dentro de la imagen pasaron también los **1201 casos SQLite/PostgreSQL**
con el UID 10001 y las 31 versiones fijadas. Las pruebas usan PostgreSQL **18.7**,
UTF-8 y Unicode **16.0**. Se verificaron ambos pares U+1C89/U+1C8A y U+A7CB/U+0264
en ambos sentidos, además del casefold en lotes de todos los escalares admitidos
por `text`. Los contratos desplegados verifican versiones, bases separadas,
reinicios, revocación/reemplazo, errores seguros y logs con rollback. Los
proyectos temporales se limpiaron al terminar. El usuario aprobó la implementación
y se cerró T15 el 16/12/2026. T16 se cerró el 17/12/2026; la revisión humana
de MDA-1 fue aprobada por el usuario el 23/12/2026 y la fase está integrada
mediante el PR #2.

La instalación de las versiones fijadas y `pip check` se verificaron en un
entorno limpio. También se comprobó la integración de FastAPI, `TestClient` y
HTTPX2 mediante una solicitud local, sin advertencias.

La suite aprobada de T01–T14 reúne 976 casos: los 127 de configuración del
proyecto, arranque de `app.main:app`, aislamiento SQLite y esquemas, más los 16
de persistencia, UUID, fechas, valores iniciales y migración, y los 49 de
autenticación, vencimiento, conservación de vigencia, revocación, reemplazo y
configuración segura, más los 19 de matriz de roles y dependencia común de
autorización, los 107 de creación HTTP, validación, acceso y rollback de T06,
los 66 de detalle protegido, ausencia, formato de ID y acceso de T07,
los 27 de listado protegido, orden, total, colección vacía y acceso de T08,
y los 65 de paginación, tamaños, navegación, errores, páginas vacías y acceso de T09,
más los 111 de filtros de campos de T10, los 84 de fechas de T11 y los 79 de
búsqueda textual de T12, los 107 de consultas conjuntas de T13 y los 119 de
confidencialidad de logs de T14.
Todos pasan con
advertencias tratadas como errores y sin omisiones, también dentro de la imagen
de T15. Docker Compose y los contratos desplegados están verificados en Linux
x86_64; la implementación de T15 está aprobada y cerrada.

La migración inicial crea la tabla `tickets` en una base vacía. La conexión se
provee mediante `DATABASE_URL`, sin credenciales por defecto. Por ejemplo, para
una base SQLite local con datos exclusivamente sintéticos:

```bash
DATABASE_URL=sqlite+pysqlite:////tmp/mesa-de-ayuda-demo.sqlite3 python -m alembic upgrade head
```

La fecha de creación se normaliza al inicio del minuto, se almacena en UTC y
se recupera en `America/Argentina/Buenos_Aires`. La creación HTTP protegida
está integrada desde T06 y requiere configuración externa mediante
`AUTH_IDENTITIES_JSON`, `AUTH_TOKEN_TTL_HOURS` y `DATABASE_URL`, además de la
migración previa. Una configuración ausente o inválida impide crear tickets
con un error 503. Una `DATABASE_URL` con puerto no numérico o vacío también
se considera configuración inválida: OpenAPI sigue disponible y las operaciones
de tickets devuelven 503, sin exponer la URL ni sus credenciales.
T03 incorpora el modelo y su migración; la consulta HTTP
por identificador está integrada desde T07, el listado base desde T08 y la
paginación desde T09. Los filtros de campos, fechas y búsqueda están integrados
desde T10–T12; su verificación conjunta se completó en T13.

El motor de la API usa el nombre de logging `mesa_de_ayuda` y deshabilita su
logger `sqlalchemy.engine.Engine.mesa_de_ayuda` al iniciar. Esto evita emitir
consultas, parámetros y filas, incluso si el logger padre está en DEBUG:
`hide_parameters=True` por sí solo no oculta los valores de las filas leídas.
Se conservan `echo=False` y `hide_parameters=True`, sin cambiar los loggers
padres ni los de otros motores. T14 lo verificó con datos sintéticos en éxitos,
rechazos de acceso, validaciones y errores de persistencia/configuración.
Los logs de HTTPX/HTTPX2 de `TestClient` pertenecen al cliente de pruebas;
T15 añade evidencia PostgreSQL real, una comprobación complementaria de Uvicorn
nativo y los contratos del servidor desplegado en Compose con esas restricciones
de logs. Los detalles y límites están en [tasks.md](specs/001-tickets/tasks.md).

## Ejecutar con Docker Compose · T15 aprobada

Se requiere acceso del usuario al daemon Docker y Docker Compose. Las imágenes
oficiales están fijadas por versión y digest: Python `3.14.11-slim-bookworm` y
PostgreSQL `18.7-bookworm`. La API incluye las dependencias de pruebas para los
comandos del plan y corre como UID/GID 10001. La migración es un paso explícito.

Configurar estas variables externamente, por ejemplo en un `.env` local excluido
de Git y del contexto Docker. No imprimir ni versionar su contenido:

| Variable | Contenido |
| --- | --- |
| `POSTGRES_USER` | Usuario sintético de las bases; obligatorio. |
| `POSTGRES_PASSWORD` | Contraseña generada externamente; obligatoria, sin valor predeterminado. |
| `POSTGRES_DB` | Nombre de la base de desarrollo sintética. |
| `POSTGRES_TEST_DB` | Nombre distinto para la base sintética de pruebas. |
| `DATABASE_URL` | URL `postgresql+psycopg` de desarrollo, con host `db` dentro de Compose y credenciales codificadas para URL. |
| `TEST_DATABASE_URL` | URL `postgresql+psycopg` con host `db-test` dentro de Compose y la base separada. |
| `AUTH_IDENTITIES_JSON` | Lista JSON de identidades sintéticas emitidas externamente, con los cinco campos indicados abajo. |
| `AUTH_TOKEN_TTL_HOURS` | 24 para esta fase; los registros emitidos conservan su vencimiento original. |
| `API_PORT` | Puerto local de la API; 8000 por defecto, 0 para uno disponible. |
| `TEST_DB_PORT` | Puerto local de la base de pruebas; 0 por defecto. |
| `BUILD_NETWORK` | Red de construcción de la imagen; `default` por defecto. En Linux puede usarse `host` si el DNS de BuildKit no alcanza el índice de paquetes. |

Cada registro de autenticación contiene `identity`, `role`, `token`, `issued_at`
y `expires_at`. El rol pertenece a la matriz del spec. Las fechas incluyen zona
horaria y el operador fija el vencimiento a 24 horas de la emisión. Emitir,
entregar, reemplazar y retirar tokens son operaciones externas; no hay login ni
administración de usuarios en esta API. Dejar vacíos `AUTH_IDENTITIES_JSON` o
`DATABASE_URL` mantiene OpenAPI disponible y las operaciones afectadas fallan
cerradas. Eso no equivale a un servicio funcionalmente configurado.

Con las variables preparadas:

`BUILD_NETWORK` solo afecta la construcción. Los servicios conservan la red
Compose y sus puertos publicados en loopback. En esta validación se utilizó
`BUILD_NETWORK=host` después de comprobar un fallo de resolución de `pypi.org`
en la red de construcción predeterminada.

```bash
docker compose config --quiet
docker compose build api
docker compose up -d --wait db
docker compose run --rm api python -m alembic upgrade head
docker compose up -d --wait api
docker compose ps
docker compose logs --no-color api db
```

La API se publica en `127.0.0.1` (OpenAPI en `/docs` y `/openapi.json`). `db`
conserva sus datos en el volumen propio del proyecto; `db-test` usa un tmpfs
independiente y publica PostgreSQL solo en loopback. Sus datos se pierden al
recrear el contenedor. Iniciar la base separada y ejecutar las pruebas:

```bash
docker compose up -d --wait db-test
docker compose run --rm api python -m pytest -m 'not postgres and not compose' -q -p no:cacheprovider -W error
docker compose run --rm -e TEST_DATABASE_URL api python -m pytest -m postgres -q -p no:cacheprovider -W error
# Los contratos Compose se ejecutan desde el entorno Python 3.14 del host.
python -m pytest -m compose -q -p no:cacheprovider -W error
```

Al cambiar identidades o retirar un token, recrear las instancias del servicio
para que reciban el nuevo entorno. Un reinicio del contenedor existente conserva
las variables con las que se creó:

```bash
docker compose up -d --no-deps --force-recreate api
```

Uvicorn arranca con `--no-access-log` para impedir que la búsqueda termine en
el log de URL. PostgreSQL mantiene los mensajes de operación y error, con
`log_statement=none`, `log_min_error_statement=panic`, parámetros de log en cero
y `log_error_verbosity=terse` para excluir SQL, parámetros y contexto. La API
conserva la protección de su logger SQL incorporada en T14.

## Actualizar dependencias

Para actualizar versiones, resolver el conjunto en un entorno limpio con
Python 3.14, actualizar también las transitivas fijadas, ejecutar `pip check`
y las pruebas con advertencias tratadas como errores, y registrar los resultados
y motivos del cambio. Las actualizaciones deben conservar la compatibilidad de
las bibliotecas y las pruebas de los componentes implementados.
