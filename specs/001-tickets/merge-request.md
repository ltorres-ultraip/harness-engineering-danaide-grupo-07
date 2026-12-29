# Borrador de merge request · MDA-1

Estado vigente: fase integrada en `main` mediante el
[PR #2](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/2),
con revisión humana aprobada el 23/12/2026. Este documento conserva el borrador
local previo a la publicación, incluido el checklist y los pendientes de ese
momento. La implementación de T16 fue aprobada y la tarea cerrada el 17/12/2026.

Rama de origen: `MDA-1-tickets`. Rama de destino: `main` del fork (`origin`),
según el flujo acordado en AGENTS y `cerrar-fase`.

## Título propuesto

MDA-1: crear y consultar tickets con acceso por roles y búsqueda paginada

## Descripción propuesta

La API permite registrar solicitudes sintéticas y encontrar tickets mediante
detalle por UUID y listados con filtros combinables, búsqueda textual y
paginación. Las tres operaciones exigen autenticación externa; soporte y
producto e ingeniería pueden crear, y los tres roles pueden consultar todos
los tickets. Operaciones recibe 403 al intentar crear.

`POST /tickets` valida los cinco campos de entrada, confirma una transacción
y devuelve ID, fecha argentina al minuto, estado abierto, nivel 1 y asignación
nula. `GET /tickets/{id}` devuelve los datos persistidos o un error 404 común.
`GET /tickets` combina filtros con Y y búsqueda en título O descripción,
ordena por fecha descendente e ID ascendente y devuelve el total previo a
paginar. Por ejemplo, 45 coincidencias con tamaño 20 producen páginas de
20, 20, 5 y 0 elementos, conservando total 45.

La configuración por entorno asocia identidad, rol y token; cada credencial
conserva su emisión y vencimiento de 24 horas. Su reemplazo/revocación es manual
y se aplica al recrear todas las instancias. Docker Compose separa PostgreSQL
persistente de la base sintética de pruebas y mantiene la migración explícita.
Las consultas parametrizadas usan casefold Unicode 16.0 y búsqueda literal.
Los logs excluyen credenciales y descripciones en éxitos y errores.

La auditoría final incorpora una matriz R1–R29 y 29 checks documentales. Para
identificar R19/R20 en el nombre de archivo se renombra el test de paginación
de T09 conservando su contenido íntegro. Las correcciones de revisión del
23/12/2026 incorporadas en HEAD también cambian el comportamiento productivo:
se rechaza NUL (`U+0000`) con 422 en los campos de creación y los parámetros
de consulta, identificando el campo o parámetro antes de acceder a la
persistencia, sin eliminar ni sustituir el carácter y con la misma regla en
SQLite y PostgreSQL. Esto incluye NUL como separador de fecha y hora.
Una `DATABASE_URL` con puerto no numérico o explícitamente vacío conserva
OpenAPI disponible y produce 503 en las operaciones de tickets, sin exponer
la URL ni sus credenciales.

## Validación para el revisor

Consultar la [matriz y evidencia TDD](validation.md), los
[cierres por tarea](tasks.md) y las
[instrucciones de ejecución sintética](../../README.md#preparar-el-entorno-y-ejecutar-pruebas).

GREEN de T16, **17/12/2026**: **1237 pruebas aprobadas en el host**, sin
exclusiones ni skips, y **1230 dentro de la imagen**, excluyendo allí solo los
siete contratos Compose que requieren el daemon del host. Se conservan todos
los casos anteriores y se agregan los 29 checks documentales. El ejemplo de
creación, detalle y búsqueda combinada también pasó contra la API desplegada.
Las pruebas aprobadas mantienen sus SHA-256, incluido el archivo renombrado.

Las [correcciones de revisión del 23/12/2026](tasks.md#correcciones-de-revisión--23122026)
agregaron 82 casos. Su evidencia registra **1312 aprobadas y 7 deseleccionadas**
con `-W error`; las siete deseleccionadas son los contratos Compose. El
verificador oficial con perfil SQLite registró **1145 aprobadas y 174
deseleccionadas**. En esa corrección no se ejecutaron los contratos Compose
ni se reconstruyó la imagen de la API; los resultados del 17/12 son históricos.

La evidencia cubre HTTP, persistencia y migración reales, SQLite/PostgreSQL,
arranque y recarga de configuración con Compose, logs y rollback. Los fallos
históricos de importación/entorno están diferenciados de los funcionales;
T13 y los casos ya verdes de otras tareas se registran como regresión.
El check estático de trazabilidad no sustituye las aserciones funcionales.

Se verificó Linux x86_64 con Python 3.14.11 y PostgreSQL 18.7, Unicode 16.0 y
las dependencias fijadas. No se midió rendimiento ni se verificaron otros
sistemas operativos. Solo se usaron datos sintéticos.

## Revisión humana

Registro histórico del borrador local del 23/12/2026, anterior a su publicación
e integración mediante el PR #2:

- [ ] Publicar el MR contra `main` del fork (`origin`) y enlazarlo aquí.
- [x] Revisar los contratos R1–R29, la matriz de permisos y las evidencias.
- [x] Revisar configuración externa, instrucciones de uso y confidencialidad.
- [x] Registrar la aprobación humana de la fase y resolver sus observaciones.

El usuario confirmó explícitamente la aprobación humana de la fase el
23/12/2026 y solicitó dejar pendiente la publicación del MR. Se corrigieron
los encabezados de spec y plan y el alcance productivo descrito en este
borrador. Esta aprobación corresponde a HEAD
`2b4e9cfbbbf3f9cbc646805516f8dbb78082f0bd` y las correcciones documentales
locales de esta entrega; no acredita la publicación ni el merge del MR.

La publicación, el staging y el commit corresponden al usuario. El cierre de
la fase y el marcado de su casilla del backlog quedan pendientes del flujo
`cerrar-fase`; esta actualización registra la aprobación humana recibida.
Asignación, respuestas, cierre de tickets, SLA, escalamiento y
reportes permanecen fuera del alcance de MDA-1.
