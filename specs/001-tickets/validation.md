# Validación de MDA-1 · T16

Auditoría iniciada el **16/12/2026**; GREEN autorizado el **17/12/2026**.
T01–T16 están aprobadas; T16 quedó cerrada el **17/12/2026** después de la
aprobación de su implementación. El usuario aprobó la revisión humana de la
fase el **23/12/2026** sobre el [borrador local del MR](merge-request.md#revisión-humana).
La fase está integrada en `main` mediante el
[PR #2](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/2)
y figura completa en el [backlog](../backlog.md). Las evidencias siguientes
conservan la fecha y el alcance de cada validación.

## Alcance y trazabilidad

Se contrastaron R1–R29 del [spec](spec.md) con las aserciones y ayudas de las
pruebas, las decisiones D1–D11 del [plan](plan.md) y los cierres de
[tasks.md](tasks.md). La tabla enlaza una prueba principal por criterio;
las suites HTTP, PostgreSQL y Compose completan esa evidencia. Un nombre de
test o el check estático de T16 no demuestran por sí solos cobertura funcional.

| Criterio | Comportamiento comprobado | Prueba principal |
| --- | --- | --- |
| R1 | Acceso autenticado; rechazo antes de SQL | [test_r01_t13_combined_access.py](../../tests/test_r01_t13_combined_access.py#L12) · `test_r01_combined_query_rejects_credentials_before_validation_and_storage` |
| R2 | Operaciones no crea; rol externo | [test_r01_t06_creation_access.py](../../tests/test_r01_t06_creation_access.py#L14) · `test_r01_r02_http_denial_precedes_storage_even_with_invalid_input` |
| R3 | Crean soporte/producto e ingeniería | [test_r05_t06_creation_http.py](../../tests/test_r05_t06_creation_http.py#L12) · `test_r03_r05_r06_r07_http_creation_returns_complete_committed_ticket` |
| R4 | Tres roles leen tickets de otro creador | [test_r11_t07_detail_http.py](../../tests/test_r11_t07_detail_http.py#L13) · `test_r04_r11_all_roles_read_complete_ticket_across_instances` |
| R5 | Campos completos y commit durable | [test_r05_t06_creation_http.py](../../tests/test_r05_t06_creation_http.py#L12) · `test_r03_r05_r06_r07_http_creation_returns_complete_committed_ticket` |
| R6 | UUID y fecha argentina al minuto | [test_r06_identity_and_time.py](../../tests/test_r06_identity_and_time.py#L19) · `test_r06_generates_distinct_uuids_for_identical_input_in_the_same_minute` |
| R7 | Abierto, nivel 1, sin asignar; cuatro prioridades | [test_r07_initial_values.py](../../tests/test_r07_initial_values.py#L10) · `test_r07_all_priorities_start_open_at_level_one_and_unassigned` |
| R8 | Obligatorios, blancos y tipos; rechazo sin insertar | [test_r08_t06_creation_validation.py](../../tests/test_r08_t06_creation_validation.py#L25) · `test_r08_http_missing_required_field_is_identified_without_inserting` |
| R9 | Límites en caracteres, error y cero inserciones | [test_r08_t06_creation_validation.py](../../tests/test_r08_t06_creation_validation.py#L47) · `test_r09_http_maximum_plus_one_identifies_field_and_limit_without_inserting` |
| R10 | Prioridades y error con valores admitidos | [test_r08_t06_creation_validation.py](../../tests/test_r08_t06_creation_validation.py#L61) · `test_r10_http_invalid_priority_lists_allowed_values_without_inserting` |
| R11 | Detalle completo entre sesiones | [test_r11_t07_detail_http.py](../../tests/test_r11_t07_detail_http.py#L13) · `test_r04_r11_all_roles_read_complete_ticket_across_instances` |
| R12 | UUID inexistente: error común 404 | [test_r12_t07_detail_errors.py](../../tests/test_r12_t07_detail_errors.py#L12) · `test_r12_unknown_uuid_returns_clear_common_not_found_error` |
| R13 | Listado y navegación de 125 tickets | [test_r13_r19_r20_t09_pagination.py](../../tests/test_r13_r19_r20_t09_pagination.py#L51) · `test_r13_r18_r21_navigation_keeps_ties_ordered_without_duplicates_or_omissions` |
| R14 | Filtros parciales y prioridad exacta | [test_r14_t10_field_filters.py](../../tests/test_r14_t10_field_filters.py#L24) · `test_r04_r14_individual_filter_selects_only_its_field_for_every_role` |
| R15 | Fechas inclusivas, independientes y normalizadas | [test_r15_t11_date_filters.py](../../tests/test_r15_t11_date_filters.py#L27) · `test_r04_r15_inclusive_range_and_independent_bounds_for_every_role` |
| R16 | Subcadena literal en título O descripción | [test_r16_t12_text_search.py](../../tests/test_r16_t12_text_search.py#L21) · `test_r04_r16_partial_search_uses_title_or_description_for_every_role` |
| R17 | Filtros con Y y texto O agrupado | [test_r17_t13_combined_conditions.py](../../tests/test_r17_t13_combined_conditions.py#L25) · `test_r14_r15_r16_r17_combined_conditions_use_and_with_grouped_text_or` |
| R18 | Fecha descendente; UUID ascendente en empate | [test_r18_t08_list_order.py](../../tests/test_r18_t08_list_order.py#L16) · `test_r18_list_orders_dates_descending_and_tied_ids_ascending` |
| R19 | Defaults independientes page=1/page_size=20 | [test_r13_r19_r20_t09_pagination.py](../../tests/test_r13_r19_r20_t09_pagination.py#L19) · `test_r04_r13_r19_r21_pagination_defaults_apply_to_each_omitted_parameter` |
| R20 | Tamaños 1/100 e intermedio; última página parcial | [test_r13_r19_r20_t09_pagination.py](../../tests/test_r13_r19_r20_t09_pagination.py#L35) · `test_r20_r21_valid_page_sizes_and_partial_last_page_preserve_full_total` |
| R21 | Total filtrado previo a paginar | [test_r21_t13_filtered_pagination.py](../../tests/test_r21_t13_filtered_pagination.py#L20) · `test_r13_r18_r19_r20_r21_filtered_page_uses_full_filtered_total_and_defaults` |
| R22 | Sin coincidencias: items vacíos y total cero | [test_r22_t12_search_no_matches.py](../../tests/test_r22_t12_search_no_matches.py#L12) · `test_r16_r22_nonmatching_search_returns_empty_items_and_zero_total` |
| R23 | Consulta inválida identifica parámetro sin SQL | [test_r23_t13_combined_validation.py](../../tests/test_r23_t13_combined_validation.py#L17) · `test_r23_invalid_parameter_in_combined_query_identifies_field_without_sql` |
| R24 | Logs aplicación/servidor/BD sin marcadores | [test_r24_r29_t15_deployed.py](../../tests/test_r24_r29_t15_deployed.py#L86) · `test_r24_deployed_http_and_postgresql_logs_omit_markers_on_success_and_errors` |
| R25 | Página posterior vacía con total conservado | [test_r25_t09_empty_pages.py](../../tests/test_r25_t09_empty_pages.py#L13) · `test_r21_r25_page_after_last_returns_empty_items_and_preserves_nonzero_total` |
| R26 | Frontera exacta de 24 h; antes/al/después | [test_r26_token_expiration.py](../../tests/test_r26_token_expiration.py#L13) · `test_r26_token_is_valid_one_microsecond_before_24_hours` |
| R27 | Uso y reinicio conservan vigencia original | [test_r27_token_lifetime.py](../../tests/test_r27_token_lifetime.py#L11) · `test_r27_repeated_use_does_not_extend_original_expiry` |
| R28 | Retirar y reiniciar todas las instancias revoca | [test_r28_token_revocation.py](../../tests/test_r28_token_revocation.py#L11) · `test_r28_r01_removed_token_is_rejected_after_all_instances_restart` |
| R29 | Reemplazo: identidad, rol y vencimiento propios | [test_r29_token_replacement.py](../../tests/test_r29_token_replacement.py#L14) · `test_r29_replacement_has_its_own_identity_role_and_lifetime` |

La cobertura de R1–R4 incluye los tres roles, tickets de otro creador y rechazo
antes de acceder a tickets con credenciales ausentes, inválidas, vencidas o
revocadas. R5–R12 combina esquemas, persistencia y HTTP: cuatro prioridades,
límites Unicode, campos completos, UUID, minuto argentino, errores y rollback.
R13–R23/R25 incluye 125 tickets, empates entre páginas, 45 coincidencias filtradas,
distractores para cada condición, extremos inclusivos e independientes, literales
y Unicode, total previo a paginar y páginas posteriores con total conservado.
R6 añade la [recuperación del minuto argentino y persistencia UTC](../../tests/test_r06_identity_and_time.py#L89);
R8 añade [vacíos, nulos y tipos inválidos sin inserción](../../tests/test_r08_t06_creation_validation.py#L35).
Para R26 se verifica también el [rechazo al vencer y después](../../tests/test_r26_token_expiration.py#L25),
y para R27 la [conservación de fechas tras reiniciar](../../tests/test_r27_token_lifetime.py#L27).

Los contratos [PostgreSQL](../../tests/test_r05_r25_t15_postgres.py) repiten
migración desde vacío, persistencia, consultas, fechas, paginación y validación.
Los contratos [Unicode](../../tests/test_r14_r16_t15_unicode.py) cubren los
cuatro campos buscables y ambos sentidos, incluidos U+1C89/U+1C8A y U+A7CB/U+0264,
y comparan las funciones nativas para los escalares admitidos por `text`.
Los contratos [desplegados](../../tests/test_r24_r29_t15_deployed.py) verifican
configuración externa, bases separadas, reinicio sin prórroga, revocación,
reemplazo y logs de API/PostgreSQL, también ante errores y rollback.
Las fronteras exactas de microsegundo de las credenciales se comprueban con
reloj controlado en las pruebas unitarias y HTTP; Compose verifica la recarga
real por recreación de instancias.

## Evidencias TDD conservadas

Los siguientes resultados proceden de los cierres históricos de
[tasks.md](tasks.md). No se volvieron a ejecutar versiones antiguas. Los números
GREEN corresponden a cada etapa y no sustituyen la regresión actual.

| Tarea | RED observado y límite | GREEN histórico |
| --- | --- | --- |
| T01 | Dos ausencias de infraestructura; dos casos SQLite ya verdes. No acredita un R funcional. | 4 aprobadas |
| T02 | Importación ausente; tras el módulo mínimo autorizado, 44 fallos de validación y 79 casos ya verdes. | 127 acumuladas |
| T03 | Modelo/configuración ausentes; luego cinco fallos de zona horaria y nueve casos ya verdes. | 143 acumuladas |
| T04 | Módulo ausente; luego 37 fallos de vigencia/configuración y doce casos ya verdes. | 192 acumuladas |
| T05 | Módulo ausente; luego tres fallos de denegación a operaciones y 16 casos ya verdes. | 211 acumuladas |
| T06 | 107 fallos por ausencia de integración POST; las aserciones posteriores se alcanzaron en GREEN. | 318 acumuladas |
| T07 | 66 fallos por ausencia del detalle, incluido el contrato de error común. | 384 acumuladas |
| T08 | 27 fallos HTTP 405 al faltar GET del listado. | 411 acumuladas |
| T09 | 46 fallos de paginación/validación; 19 casos ya verdes. | 476 acumuladas |
| T10 | 84 fallos de filtros/validación; 27 casos ya verdes. | 587 acumuladas |
| T11 | 65 fallos de fechas/validación; 19 casos ya verdes. | 671 acumuladas |
| T12 | 61 fallos de búsqueda/validación; 18 casos ya verdes. | 750 acumuladas |
| T13 | Los 107 casos nuevos ya pasaban: regresión del comportamiento existente, sin rojo artificial. | 857 acumuladas |
| T14 | Doce fallos por descripciones en filas SQL registradas en DEBUG; 107 casos nuevos ya verdes. | 976 acumuladas |
| T15 | 96 casos SQLite nuevos ya verdes; 129 PostgreSQL y siete Compose bloqueados por entorno antes de GREEN. Esos bloqueos no acreditan criterios. | 1208 host y 1201 imagen |

Los fallos de importación/entorno se distinguen de los fallos de comportamiento.
Los cierres registran las aprobaciones y la ejecución de aserciones tras crear
los componentes mínimos autorizados. Los límites originales, incluidas las
versiones Python 3.12 utilizadas antes de T15, se conservan sin reescribirlos.

## RED y GREEN de T16

Punto inicial: rama `MDA-1-tickets`, HEAD
`627aa08951e8ae24fc385336e247a9e41dca0cb3`, árbol e índice limpios.
La regresión inicial dio **1208 aprobadas en 106,04 s** en el host, sin
exclusiones ni skips, y **1201 aprobadas en 37,98 s** dentro de la imagen.
La selección SQLite independiente dio **1072 aprobadas en 23,65 s** y
136 deseleccionadas, ejecutadas después en la selección completa.

El check nuevo [test_t16_traceability.py](../../tests/test_t16_traceability.py)
parametriza R1–R29 y analiza el AST de las pruebas: exige el ID en el spec,
en un nombre de archivo y en una función test de ese archivo. RED dio
**2 fallos y 27 aprobadas en 0,05 s**: R19/R20 tenían aserciones funcionales
verdes, pero faltaban sus identificadores en los nombres de archivo.

El usuario aprobó GREEN y el renombrado de `test_r13_t09_pagination.py` a
`test_r13_r19_r20_t09_pagination.py`. Su contenido y sus aserciones permanecen
idénticos; SHA-256:
`4641803671a24b324e7ed79cfc424522134f8336318184e4c11c14d57130f571`.
Los comandos de cierres históricos conservan el nombre válido cuando se
ejecutaron. El check nuevo también permanece idéntico a RED.
Después del renombrado, los **29 checks pasaron en 0,05 s**.

La regresión GREEN del **17/12/2026** terminó sin fallos, errores ni skips:

| Ejecución | Resultado | Tiempo XML | Alcance |
| --- | ---: | ---: | --- |
| Check T16 | 29 aprobadas | 0,05 s | Convención documental R1–R29 |
| Imagen Docker, selección `not compose` | 1230 aprobadas | 47,04 s | SQLite/PostgreSQL y T16; siete Compose deseleccionadas |
| Host, selección completa `-o addopts=` | 1237 aprobadas | 111,68 s | 1101 SQLite/checks, 129 PostgreSQL y siete Compose; sin exclusiones |

La comparación de los XML antes/después, normalizando únicamente el nombre del
archivo renombrado, conservó los **1208 casos previos** del host y los **1201
previos** de la imagen, y agregó exactamente los 29 checks. No se suman las
ejecuciones repetidas como casos distintos. El ejemplo HTTP de este documento
también se ejecutó contra la API desplegada: creación 201, detalle 200 y búsqueda
combinada 200, con contenido y pertenencia esperados. Esta comprobación
complementaria no agrega casos al conteo pytest.

Se verificaron Python 3.14.11, Unicode 16.0.0, UID 10001 y las 31 versiones
fijadas dentro de la imagen. El host pasó `pip check`. Los proyectos temporales
limpiaron sus recursos; los archivos del checkout permanecieron íntegros durante
las pruebas. La actualización posterior de resultados es exclusivamente
documental y no requiere repetir la suite.

OpenAPI se revisó desde la API desplegada: `POST /tickets`, `GET /tickets` y
`GET /tickets/{id}`; `/docs` respondió 200. Los esquemas de creación, detalle,
listado y error, las cuatro prioridades, límites, UUID, fechas y defaults de
paginación corresponden a los contratos aprobados. La autenticación aparece
como cabecera `Authorization`; OpenAPI no declara un esquema de seguridad
Bearer. La protección efectiva se comprueba por HTTP.

Los artefactos temporales de esta sesión incluyen
`/tmp/mda1-t16-{red,green}-targeted.xml`,
`/tmp/mda1-t16-{baseline,green}/{container,full}.xml`, sus logs y snapshots
OpenAPI, manifiestos SHA-256 e informes/diffs de revisión. Este documento y
los cierres conservan la evidencia textual; las rutas de `/tmp` no estarán
disponibles en otro checkout ni se requieren para ejecutar las pruebas.

## Reproducir las validaciones

Preparar Python 3.14 y las dependencias fijadas según el
[README](../../README.md#preparar-el-entorno-y-ejecutar-pruebas), y comprobar
`python -m pip check`. Para Compose, usar su
[guía de configuración y arranque](../../README.md#ejecutar-con-docker-compose--t15-aprobada):
variables externas sintéticas, bases distintas, imágenes fijadas y migración
explícita. Los contratos Compose crean y limpian proyectos únicos propios.
Los contratos PostgreSQL crean y eliminan solo sus esquemas temporales.

Con el entorno preparado, desde la raíz del checkout:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m pytest tests/test_t16_traceability.py -q -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -m pytest -m 'not postgres and not compose' -q -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -m pytest -m postgres -q -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -m pytest -m compose -q -p no:cacheprovider -W error
# Selección completa: requiere TEST_DATABASE_URL del host y Docker accesible.
PYTHONDONTWRITEBYTECODE=1 python -m pytest -o addopts= -q -p no:cacheprovider -W error --junitxml=/tmp/mda1-full.xml
```

En el host, `TEST_DATABASE_URL` debe usar `127.0.0.1` y el puerto publicado por
`docker compose port db-test 5432`, con las credenciales configuradas externamente.
La URL con host `db-test` se usa dentro de Compose. Debe identificar una base
sintética distinta de `DATABASE_URL`; no mostrar las URLs con credenciales.
La selección por defecto excluye PostgreSQL/Compose; un comando por defecto
verde no acredita la selección completa. Si falta la configuración requerida,
los contratos explícitos fallan y no se cuentan como aprobados mediante skips.

Para validar dentro de la imagen, con las variables internas de Compose:

```bash
docker compose config --quiet
docker compose build api
docker compose up -d --wait db db-test
docker compose run --rm api python -m alembic upgrade head
docker compose run --rm api python -m alembic check
docker compose run --rm api python -m pytest -m 'not postgres and not compose' -q -p no:cacheprovider -W error
docker compose run --rm -e TEST_DATABASE_URL api python -m pytest -m postgres -q -p no:cacheprovider -W error
docker compose up -d --wait api
docker compose ps
docker compose logs --no-color api db
```

La auditoría de esta sesión usó `BUILD_NETWORK=host` por el problema DNS de
construcción ya registrado en T15; el defecto sigue siendo `default`.
El proceso heredó acceso Docker mediante `sg docker`. La ejecución HTTP dentro
del sandbox se bloqueó en TestClient y terminó por timeout a los 45 segundos;
las ejecuciones válidas se hicieron fuera del sandbox con autorización.

## Uso exclusivamente sintético

La matriz de roles y todas las variables están documentadas en el
[README](../../README.md#ejecutar-con-docker-compose--t15-aprobada).
El operador configura `identity`, `role`, `token`, `issued_at` y `expires_at`
por `AUTH_IDENTITIES_JSON`, con fechas zonificadas y 24 horas entre emisión y
vencimiento; establece `AUTH_TOKEN_TTL_HOURS=24` y las URLs externas.
El servicio conserva el vencimiento emitido aunque cambie el TTL. Retirar o
reemplazar un token requiere recrear todas las instancias para recargar el
entorno. Reiniciar un contenedor existente conserva sus variables originales.
No hay login ni administración de identidades en esta fase.

Con una instancia sintética arrancada y una credencial autorizada suministrada
por entorno como `DEMO_TOKEN`, este ejemplo realiza las tres operaciones:

```python
import os
import httpx

with httpx.Client(
    base_url=os.environ.get("DEMO_API_URL", "http://127.0.0.1:8000"),
    headers={"Authorization": "Bearer " + os.environ["DEMO_TOKEN"]},
    timeout=10,
) as client:
    created = client.post("/tickets", json={
        "cliente": "cliente-demo-t16", "categoria": "Red sintética",
        "prioridad": "media", "titulo": "Consulta sintética T16",
        "descripcion": "Contenido generado para la demostración T16.",
    })
    assert created.status_code == 201
    ticket = created.json()
    detail = client.get("/tickets/" + ticket["id"])
    assert detail.status_code == 200 and detail.json() == ticket
    listing = client.get("/tickets", params={
        "cliente": "DEMO-T16", "categoria": "RED", "prioridad": "media",
        "desde": ticket["fecha_creacion"], "hasta": ticket["fecha_creacion"],
        "q": "consulta sintética", "page": 1, "page_size": 20,
    })
    assert listing.status_code == 200
    assert ticket["id"] in {item["id"] for item in listing.json()["items"]}
```

Ejecutar sobre una colección de demostración vacía para que el ticket recién
creado quede en la primera página. Usar soporte y producto o ingeniería para
crear; operaciones puede ejecutar las consultas. No registrar la credencial,
descripciones, cuerpos ni consultas de búsqueda. Uvicorn omite access logs;
el motor de la API deshabilita su logger SQL y PostgreSQL excluye sentencias,
parámetros y contexto. R24 verifica esos límites con marcadores sintéticos en
éxitos, errores, validaciones, accesos denegados y rollback.

## Límites y estado histórico al cierre de T16 · 17/12/2026

La evidencia corresponde a Linux x86_64, Python 3.14.11, PostgreSQL 18.7 con UTF-8
y Unicode 16.0, Docker 29.10.2, Compose 5.8.1 y las 31 versiones fijadas.
No se midió rendimiento ni se verificaron otros sistemas operativos. Los datos
y credenciales fueron exclusivamente sintéticos; no hay pruebas sobre sistemas
reales de clientes. No se modificó código productivo, dependencias, configuración,
spec, plan ni constitución durante T16.

El siguiente registro describe el estado del 17/12/2026, anterior a la aprobación
humana de fase y al PR #2 indicados al inicio de este documento:

Los cierres T01–T16 registran las revisiones por tarea. El usuario aprobó la
implementación de T16 y se completó su cierre documental el 17/12/2026; el
código y las pruebas siguen idénticos a GREEN. La revisión humana del MR de
fase sigue pendiente. El borrador local no representa un MR publicado,
aprobado o fusionado. La casilla MDA-1 del backlog permanece sin marcar.
El estado vigente por tarea se registra en [tasks.md](tasks.md); los encabezados
de spec/plan conservan el estado anterior al cierre, pues no se modificaron
esos documentos sin autorización específica.
