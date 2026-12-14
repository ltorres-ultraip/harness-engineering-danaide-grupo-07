# Mesa de Ayuda

API interna para gestionar tickets de soporte. Su alcance previsto incluye
creación y consulta de tickets, asignación, respuestas, cierre, escalamiento
entre tres niveles de soporte y seguimiento de SLA por prioridad.

El proyecto tiene implementadas y aprobadas T01–T14 de MDA-1: el entorno de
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
Las tareas T15–T16 siguen pendientes; el estado y las
evidencias por tarea se registran en [tasks.md](specs/001-tickets/tasks.md).

## Stack previsto

- Python 3.12 y FastAPI.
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

El proyecto utiliza exclusivamente datos sintéticos. Las credenciales se
proporcionan mediante configuración externa y no se incluyen en el repositorio.

## Dependencias y versiones

[requirements-test.txt](requirements-test.txt) fija las versiones directas y
transitivas del entorno de desarrollo y pruebas. Incluye bibliotecas de la API
y herramientas de pruebas; estas últimas se utilizan durante el desarrollo.
Las versiones constituyen una base compartida para el proyecto y sus siguientes
etapas. T03 incorpora Alembic para la migración inicial. El controlador de
PostgreSQL se incorporará al preparar los servicios en T15.

[pyproject.toml](pyproject.toml) declara las dependencias directas y el extra
de pruebas `.[test]`. También fija `setuptools==80.9.0` como backend de
empaquetado, instalado en el entorno aislado de construcción.

El conjunto actual se verificó con CPython **3.12.3** en Linux x86_64. El proyecto
requiere Python **3.12**; la compatibilidad con otros sistemas operativos aún
no se ha validado.

| Paquete | Versión | Uso |
| --- | --- | --- |
| FastAPI | 0.165.0 | Framework de la API. |
| Starlette | 1.10.0 | Dependencia de FastAPI y proveedor de `TestClient`. |
| Pydantic | 2.14.4 | Validación de datos e integración con FastAPI. |
| SQLAlchemy | 2.1.9 | Modelo de tickets y fixtures SQLite. |
| Alembic | 1.20.1 | Migración inicial del esquema de tickets. |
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
python3.12 -m venv /tmp/mesa-de-ayuda-venv
source /tmp/mesa-de-ayuda-venv/bin/activate
python -m pip install -r requirements-test.txt
python -m pip install -c requirements-test.txt -e '.[test]'
python -m pip check
PYTHONDONTWRITEBYTECODE=1 python -m pytest -v -p no:cacheprovider -W error
```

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
advertencias tratadas como errores y sin omisiones. La ejecución con Docker
Compose se incorporará al preparar la infraestructura de servicios.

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
con un error 503. T03 incorpora el modelo y su migración; la consulta HTTP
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
la verificación del servidor desplegado, Docker y PostgreSQL sigue en T15.

## Actualizar dependencias

Para actualizar versiones, resolver el conjunto en un entorno limpio con
Python 3.12, actualizar también las transitivas fijadas, ejecutar `pip check`
y las pruebas con advertencias tratadas como errores, y registrar los resultados
y motivos del cambio. Las actualizaciones deben conservar la compatibilidad de
las bibliotecas y las pruebas de los componentes implementados.
