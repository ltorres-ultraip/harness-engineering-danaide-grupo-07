# Borrador de merge request · MDA-1

Estado: preparado localmente para revisión. La implementación de T16 fue
aprobada y la tarea cerrada el 17/12/2026; la revisión humana de la fase sigue
pendiente. No se publicó un MR.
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
de T09 conservando su contenido íntegro. No cambia comportamiento productivo
durante T16.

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

La evidencia cubre HTTP, persistencia y migración reales, SQLite/PostgreSQL,
arranque y recarga de configuración con Compose, logs y rollback. Los fallos
históricos de importación/entorno están diferenciados de los funcionales;
T13 y los casos ya verdes de otras tareas se registran como regresión.
El check estático de trazabilidad no sustituye las aserciones funcionales.

Se verificó Linux x86_64 con Python 3.14.11 y PostgreSQL 18.7, Unicode 16.0 y
las dependencias fijadas. No se midió rendimiento ni se verificaron otros
sistemas operativos. Solo se usaron datos sintéticos.

## Revisión humana pendiente

- [ ] Publicar el MR contra `main` del fork (`origin`) y enlazarlo aquí.
- [ ] Revisar los contratos R1–R29, la matriz de permisos y las evidencias.
- [ ] Revisar configuración externa, instrucciones de uso y confidencialidad.
- [ ] Registrar la aprobación humana de la fase y resolver sus observaciones.

La publicación, el staging y el commit corresponden al usuario. La aprobación
de implementación de T16 no equivale a la revisión humana del MR completo.
La fase y su casilla del backlog se cierran solo tras esa revisión según la
constitución. Asignación, respuestas, cierre de tickets, SLA, escalamiento y
reportes permanecen fuera del alcance de MDA-1.
