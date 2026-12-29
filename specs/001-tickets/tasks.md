# Tareas · MDA-1

Estado: **T01–T16 completadas y aprobadas; revisión humana de MDA-1 aprobada el 23/12/2026; fase integrada en `main` mediante el PR #2**. Alcance y
decisiones: [spec](spec.md), [plan](plan.md) y
[constitución](../../constitution.md). Los cierres de T01–T14 comprenden la
infraestructura inicial, los esquemas, el modelo, la migración inicial y el
resolvedor de autenticación, la dependencia común de autorización y la creación
HTTP protegida y transaccional, además del detalle protegido por identificador
y el listado protegido con orden, paginación, total previo a paginar y filtros
individuales por cliente, categoría y prioridad, y fechas con extremos inclusivos
normalizados al minuto argentino, y búsqueda parcial sin distinción de
mayúsculas en título o descripción mediante `q`, sin duplicados. La consulta
conjunta, con Y entre filtros y O entre los textos, comparte condiciones entre
conteo y selección y conserva orden y paginación sobre el conjunto filtrado;
T13 completa su verificación sobre SQLite sin cambios productivos.
T14 verifica la confidencialidad de logs en HTTP local y persistencia SQLite,
y deshabilita el logger propio del motor de la API para evitar que SQLAlchemy
emita filas con descripciones en DEBUG. T15 verificó la integración con el servidor
desplegado, Docker y PostgreSQL, con 1208 casos aprobados. Su implementación y
cierre fueron aprobados el 16/12/2026. El detalle de sus etapas se registra antes
de los cierres históricos. T16 completó la auditoría de R1–R29, la regresión
final y el borrador local del MR; su implementación fue aprobada y su cierre
se registra al final de este documento el 17/12/2026.
Las tareas de implementación de MDA-1 están completadas; el usuario aprobó
la revisión humana de la fase el 23/12/2026 sobre el borrador local. La fase se
integró mediante el [PR #2](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/2)
y figura completa en el [backlog](../backlog.md). Los registros fechados conservan
las evidencias y los pendientes de cada momento; no describen el estado vigente.

## Puerta funcional y estimaciones

**P0 — Preparación documental completada:** F1 fue elegido por delegación del
usuario y F2–F6 fueron definidos en la conversación. Los acuerdos ya están
incorporados al spec por autorización del usuario, incluidos los tokens de
24 horas con reemplazo manual y revocación anticipada. El plan y estas tareas
se alinean con R1–R29. P0 acredita solo la resolución de los acuerdos y la
coherencia documental; no sustituye la implementación ni la revisión humana
requeridas para el cierre de fase.

Las horas son estimaciones de trabajo activo para una persona, incluyen escribir
tests, observar rojo, implementar, observar verde y refactorizar. Excluyen espera
de acuerdos, revisión humana y cambios de alcance. T16 quedó completada y
aprobada el 17/12/2026. **Crítica** identifica tareas necesarias para establecer el contrato,
la seguridad o la ruta de integración/cierre; no implica delegación ni trabajo
paralelo. Se ejecuta una fase por vez.

## Secuencia de trabajo

| Tarea | Entrega pequeña y verificable | Criterios cubiertos | Horas | Dependencias | Crítica |
| --- | --- | --- | ---: | --- | --- |
| T01 | Crear configuración mínima Python/FastAPI/pytest y fixtures sintéticas SQLite; primer test de arranque y aislamiento de base, luego entorno mínimo que lo haga pasar. Contrato de versión actualizado a Python 3.14 por autorización del 16/12/2026; el cierre conserva la evidencia original con 3.12. | Infraestructura para R1–R29; no acredita por sí sola ningún R. | 2 | P0 | Sí |
| T02 | Definir esquemas de creación/salida y error común. Tests de campos omitidos, vacíos, espacios, nulos, tipos, prioridad y título en 200/201; cliente/categoría en 255/256 y descripción en 32.767/32.768 caracteres. | R8–R10; soporte de R5, R23 | 3 | T01 | Sí |
| T03 | Crear modelo y migración inicial; tests de persistencia entre sesiones, ID único, reloj/fecha argentina con precisión de minuto y valores iniciales para las cuatro prioridades. | R5–R7; soporte de R11, R18 | 3 | T02 | Sí |
| T04 | Implementar identidades sintéticas, tokens individuales y vigencia por entorno (`AUTH_TOKEN_TTL_HOURS=24`). Tests con reloj controlado de token válido/ausente/inválido, antes/exactamente/después de las 24 horas, sin prórroga por uso o reinicio, reemplazo manual y revocación tras retirar el token y reiniciar; sin acceso anónimo por configuración incompleta. | R1, R26–R29; soporte de R2–R4 | 3 | T01 | Sí |
| T05 | Implementar la política común de roles y dependencia de autorización. Tests de la matriz para creación y lectura, sin acceso a persistencia al denegar. | R2–R4 | 1.5 | T04 | Sí |
| T06 | Integrar creación protegida con validación y transacción. Tests HTTP por roles permitidos/denegados, token vencido o revocado sin efectos, respuesta completa, no inserción ante errores y rollback. | R1–R3, R5–R10, R26, R28; integración de R29 | 3 | T02, T03, T05 | Sí |
| T07 | Integrar detalle protegido. Tests por los tres roles, tickets de otro creador, ID existente/inexistente y formato inválido. | R1, R4, R11, R12 | 1.5 | T06 | No |
| T08 | Agregar listado protegido por fecha descendente e ID ascendente en empate, y total; sin paginar todavía. Tests de todos los roles y colección vacía. Será una entrega interna hasta T09. | R1, R4, R18, R22; cobertura parcial de R13, R21 | 2 | T07 | Sí |
| T09 | Agregar páginas numeradas desde 1 según F5; tests de 125 tickets, primera página y tamaño 20 por defecto, tamaños 1/100, tamaños/páginas inválidos, total previo a paginar, empates y navegación; página fuera de rango con lista vacía y total conservado. | R13, R18–R23, R25 | 2.5 | T08 | Sí |
| T10 | Agregar filtros individuales de cliente/categoría por subcadena sin distinguir mayúsculas, y prioridad por valor admitido; tests de subcadenas, mayúsculas, distractores y prioridad inválida. | R14, R23 | 1.5 | T09 | No |
| T11 | Agregar filtro de fecha argentina a precisión de minuto con extremos inclusivos; tests de ambos extremos, solo desde, solo hasta, cambio de día y rangos inválidos. | R6, R15, R23 | 2 | T10 | No |
| T12 | Agregar búsqueda parcial sin distinción de mayúsculas en título o descripción; tests Unicode, comodines literales y ausencia de duplicados. | R16, R22; R23 para `q` según contrato aprobado | 2 | T11 | No |
| T13 | Integrar todas las condiciones y el conteo común; tests que detecten errores Y/O, filtros más búsqueda, orden y total tras filtrar y paginar, incluida página posterior a la última. | R4, R13–R23, R25 | 2 | T12 | Sí |
| T14 | Completar verificación de confidencialidad de logs en todos los caminos HTTP y de persistencia; tests con marcadores sintéticos en cuerpo, autenticación y búsqueda. | R24; regresión de R1, R2, R8–R10, R23 | 2 | T06–T13 | Sí |
| T15 | Preparar Dockerfile/Compose para API y PostgreSQL, configuración por entorno y base de pruebas separada; probar migración y contratos sobre PostgreSQL, luego corregir diferencias con SQLite. Verificar reinicio sin prórroga, revocación y reemplazo mediante configuración externa. | Integración de R5–R7, R11, R13–R25, R27–R29; arranque seguro para R1 | 3 | T13, T14 | Sí |
| T16 | Auditar trazabilidad R1–R29, ejecutar validaciones del plan y documentar uso sintético, configuración y evidencias TDD. Preparar merge request para revisión humana; cerrar fase/backlog solo después de su aprobación. | R1–R29 y cierre según constitución | 2 | T15 | Sí |
| **Total estimado** | **Trabajo de implementación y validación, posterior a P0.** | | **36** | | |

La protección de logs debe considerarse desde T01: T14 completa la prueba de
extremo a extremo y no habilita registrar cuerpos o credenciales en tareas
anteriores. La matriz HTTP completa de T06–T13 complementa los tests unitarios
de permisos de T05. Las tareas compartidas no justifican postergar seguridad
hasta el final.

## Checklist TDD por tarea

- [x] **P0:** acuerdos funcionales resueltos e incorporados al spec; coherencia documental y plan/tareas ajustados. No acredita implementación ni revisión humana de cierre.
- [x] **T01:** test de arranque/aislamiento rojo → entorno mínimo verde; implementación aprobada por el usuario el 03/12/2026.
- [x] **T02:** validaciones parametrizadas rojas → esquemas verdes; implementación aprobada por el usuario el 04/12/2026.
- [x] **T03:** persistencia/invariantes y migración verificadas; implementación aprobada por el usuario el 04/12/2026. Evidencia y límites de RED registrados en el cierre.
- [x] **T04:** autenticación, vencimiento a las 24 horas y revocación verificados; implementación aprobada por el usuario el 04/12/2026. Contrato y evidencias TDD registrados en el cierre.
- [x] **T05:** matriz de roles y dependencia común de autorización verificadas; implementación aprobada por el usuario el 10/12/2026. Contrato y evidencias TDD registrados en el cierre.
- [x] **T06:** creación HTTP roja → integración transaccional verde; implementación aprobada por el usuario el 10/12/2026. Evidencias TDD y decisiones de integración registradas en el cierre.
- [x] **T07:** detalle/autorización/ausencia rojos → consulta por ID verde; implementación aprobada por el usuario el 10/12/2026. Evidencias TDD y decisiones de integración registradas en el cierre.
- [x] **T08:** listado/orden/vacío rojos → consulta base verde; implementación aprobada y cierre autorizado por el usuario el 10/12/2026. Evidencias TDD y límites registrados en el cierre.
- [x] **T09:** paginación y errores rojos → navegación/total verdes; implementación y cierre aprobados por el usuario el 10/12/2026. Evidencias TDD y límites registrados en el cierre.
- [x] **T10:** filtros de campos rojos → selección de campos verde; implementación y cierre aprobados por el usuario el 10/12/2026. Contrato, ajuste autorizado de D8 y evidencias TDD registrados en el cierre.
- [x] **T11:** rango y fronteras temporales rojos → filtro de fechas verde; implementación aprobada por el usuario el 11/12/2026. Contrato, evidencias TDD y límites registrados en el cierre.
- [x] **T12:** búsqueda y caracteres especiales rojos → coincidencia textual verde; implementación y cierre aprobados por el usuario el 11/12/2026. Contrato y evidencias TDD registrados en el cierre.
- [x] **T13:** combinaciones, conteo común y paginación conjunta verificados sobre el comportamiento existente, sin cambios productivos ni RED funcional nuevo; pruebas y GREEN aprobados, y cierre autorizado por el usuario el 14/12/2026. Evidencias y límites registrados en el cierre.
- [x] **T14:** marcadores en logs rojos por filas sensibles en DEBUG → logger SQL propio deshabilitado y suite verde; pruebas y GREEN aprobados, y cierre autorizado por el usuario el 14/12/2026. Evidencias, sincronización documental y límites registrados en el cierre.
- [x] **T15:** migración autorizada a Python 3.14, contratos PostgreSQL/Docker, migración, logs y ciclo de credenciales verificados; pruebas y GREEN aprobados e implementación aprobada para cierre el 16/12/2026. Evidencias RED/GREEN, decisiones y límites registrados en su cierre.
- [x] **T16:** auditoría R1–R29, regresión final verde y evidencias disponibles; implementación revisada y aprobada por el usuario el 17/12/2026. Revisión humana de fase aprobada el 23/12/2026 sobre el borrador local; fase integrada mediante el PR #2.

En T02–T13, cada comportamiento nuevo comienza con un fallo que demuestre su
ausencia y termina con refactorización manteniendo verde la suite existente.
Un test que ya pasa sobre una conducta existente es regresión; no se presenta
como evidencia de un ciclo rojo/verde nuevo. Los checks documentales y de
entorno de T16 no requieren introducir fallos artificiales.

## Trazabilidad mínima de aceptación

Cada criterio tendrá al menos un test con su identificador en el nombre del
archivo (`tests/test_rNN_*.py`), además de las pruebas complementarias del plan.
Para criterios que aparecen en varias tareas se empieza con la prueba más
pequeña y se completa la cobertura HTTP/integrada en la tarea indicada.

| Criterios | Tareas responsables de completar la evidencia |
| --- | --- |
| R1 | T04, T06, T07, T08/T09; regresión integrada en T13 |
| R2, R3 | T05, T06 |
| R4 | T05, T07, T08/T09, T13 |
| R5–R7 | T03, T06 |
| R8–R10 | T02, T06 |
| R11, R12 | T07 |
| R13 | T09, T13 |
| R14 | T10, T13 |
| R15 | T11, T13 |
| R16 | T12, T13 |
| R17 | T13 |
| R18 | T08, T09, T13 |
| R19, R20 | T09; regresión integrada en T13 |
| R21 | T09, T13 |
| R22 | T08, T12, T13 |
| R23 | T09, T10, T11, T12 (`q`); regresión de consultas conjuntas en T13 |
| R24 | T14, T15 |
| R25 | T09, T13, T15 |
| R26 | T04; integración HTTP con rechazo sin efectos en T06–T09 |
| R27, R28 | T04, T15 |
| R29 | T04, T05, T06, T15 |

T15 verificó las diferencias de motor relevantes y T16 auditó la evidencia de
todos los criterios en [validation.md](validation.md). Ninguna casilla de
planificación sustituye tests ejecutados o la revisión humana del MR de fase.

## Preparación y RED de T15 · 16/12/2026 · aprobado antes de GREEN

- **Punto de partida:** rama `MDA-1-tickets`, HEAD `90bfa27`, árbol e índice
  limpios. Se revisaron
  constitución, backlog, spec, plan, tareas y dependencias T13/T14. La suite
  inicial sobre CPython 3.12.3 dio **976 passed en 22,93 s**. Python usa
  Unicode 15.0.0 y no iguala U+1C89/U+1C8A ni U+A7CB/U+0264. Las fuentes de
  PostgreSQL 18 y CaseFolding 16.0.0 sí contemplan ambos pares. Esto motivó
  acordar la versión Unicode antes de escribir las pruebas nuevas.
- **Migración autorizada:** el usuario aprobó Python 3.14, el ajuste de la
  constitución y D8 y el cambio del contrato de versión de T01. CPython 3.14.11
  usa Unicode 16.0.0 y `str.casefold()` iguala ambos pares. Se conservaron las
  27 versiones de dependencias; su instalación en un entorno nuevo, los
  metadatos y `pip check` son correctos. La instalación editable con el backend
  fijado también funcionó; setuptools emitió su aviso sobre precedencia de
  carpetas en instalaciones editables. La suite previa, con T01 ajustado al
  contrato aprobado, dio **976 passed en 24,90 s**, con advertencias como
  errores. Se conserva íntegro el texto de los cierres T01–T14 y no se modifica
  el código productivo, los esquemas ni las migraciones.
- **Pruebas RED:** 232 casos nuevos en cuatro archivos, con dos módulos de
  ayudas y registro en `conftest.py`. Hay 96 casos Unicode/literales compartidos
  por motor (192 en total): cliente/categoría/título/descripción, ambos sentidos,
  los dos pares Unicode 16 solicitados, expansiones, sigma, eñe, I con punto,
  acentos, ausencia de normalización, %, _ y barra inversa literales por
  separado y texto similar a SQL. Los dos contratos
  técnicos PostgreSQL verifican versión 18, UTF-8, Unicode 16.0, collation
  builtin y equivalencia de casefold para todos los escalares admitidos por
  `text` (sin NUL ni surrogates). Los otros 31 casos PostgreSQL cubren migración
  desde vacío, repetición sin pérdida, Alembic sin diferencias, campos máximos,
  las cuatro prioridades, UTC/minuto argentino, persistencia HTTP entre sesiones
  y lifespans, condiciones Y/O, 45 coincidencias entre 125 tickets, orden,
  paginación, total filtrado, página enorme vacía, fechas independientes y
  validación sin escrituras. Los siete casos Compose cubren configuración,
  separación de bases, credenciales externas, imagen/servidor real, persistencia
  tras recrear, vigencia original con cambio de TTL, revocación/reemplazo,
  configuración incompleta y confidencialidad de logs, incluido rollback tras
  un error PostgreSQL controlado.
- **Resultados y límites:** colección correcta de los 232 casos. SQLite y
  regresión completa dieron **1072 passed, 136 deselected en 27,07 s**, sin
  omisiones por skip ni advertencias. Los 136 casos deseleccionados son los
  129 de PostgreSQL y siete de Compose, ejecutados también explícitamente:
  `-m postgres` dio **129 errores de preparación en 0,65 s** por ausencia de
  `TEST_DATABASE_URL`; `-m compose` dio **7 errores de preparación en 0,34 s**
  por ausencia del archivo Compose. No se atribuye cobertura funcional a
  estos errores ni un ciclo rojo/verde nuevo a los 96 casos SQLite que ya
  pasan. El daemon Docker sigue devolviendo `permission denied`, incluso con
  ejecución escalada; sudo requiere contraseña. El usuario indicó que iba a
  habilitar Docker. Todavía no se verificaron una imagen o servidor PostgreSQL
  reales ni las aserciones bloqueadas. Falta también incorporar el controlador
  y el servidor HTTP durante GREEN; no se introdujeron para superar RED.
- **Estado al presentar RED:** T15 permanece sin marcar. La aprobación de la migración no
  autoriza GREEN. Las pruebas y ayudas quedan para revisión junto con el diff
  completo; no se escribieron Dockerfile/Compose ni correcciones productivas.
  Todo queda sin staging ni commit. No se inicia T16 ni se cierra MDA-1.

Comandos ejecutados (las ejecuciones HTTP válidas y las descargas se realizaron
fuera del sandbox con autorización; el primer intento de la suite 3.12 dentro
del sandbox agotó 45 segundos y no acredita un fallo funcional):

```bash
python3.14 -m venv /tmp/mda1-t15-py314-venv
/tmp/mda1-t15-py314-venv/bin/python -m pip install --no-cache-dir --retries 0 -r requirements-test.txt
/tmp/mda1-t15-py314-venv/bin/python -m pip install --no-cache-dir --retries 0 -c requirements-test.txt -e '.[test]'
/tmp/mda1-t15-py314-venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-py314-baseline.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python -m pytest tests/test_r14_r16_t15_unicode.py tests/test_r05_r25_t15_postgres.py tests/test_t15_infrastructure.py tests/test_r24_r29_t15_deployed.py --collect-only -q -o addopts= -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-red-sqlite.xml
PYTHONDONTWRITEBYTECODE=1 env -u TEST_DATABASE_URL /tmp/mda1-t15-py314-venv/bin/python -m pytest -m postgres -q --tb=no -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-red-postgres-unconfigured.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python -m pytest -m compose -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-red-compose.xml
docker version --format '{{.Client.Version}} {{if .Server}}{{.Server.Version}}{{end}}'
git diff --check
```

Los XML anteriores y el de la base 3.12 (`/tmp/mda1-t15-revision-baseline.xml`),
los manifiestos SHA-256 previo a migrar y de RED, el informe de revisión y el
diff completo (`/tmp/mda1-t15-red.diff`, incluidos archivos nuevos) son artefactos
temporales de esta sesión. Las pruebas y el registro de preparación quedan
en el repositorio. El usuario aprobó posteriormente estas pruebas y autorizó
GREEN; el avance de esa etapa se registra a continuación.

## Primer avance GREEN de T15 · 16/12/2026 · registro del bloqueo inicial

- **Aprobación e integridad:** el usuario aprobó las pruebas y autorizó GREEN.
  Antes de implementar, los 88 archivos del manifiesto RED coincidían con sus
  SHA-256. Las pruebas y ayudas aprobadas permanecen intactas durante GREEN,
  incluidos T01 y `conftest.py`. La autorización sigue vigente al retomar; no
  se debe reiniciar RED ni solicitar nuevamente permiso para implementar estos
  mismos contratos.
- **Implementación:** se añadieron `Dockerfile`, `.dockerignore` y `compose.yaml`.
  La imagen Python 3.14.11-slim-bookworm se fija mediante el índice oficial
  `sha256:b295aff0442bf828c71e01c8e6f4eab2076635fd84acc31099132efda6baffb7`;
  PostgreSQL 18.7-bookworm mediante
  `sha256:d61945156bb80d74caf2b77220d826eca2c1bc4e28fc8d9a4b3b7addd490ad3d`.
  Se consultaron los manifiestos sin usar el daemon. `db` usa un volumen propio
  persistente y `db-test` un tmpfs separado, con puertos de prueba en loopback.
  La API recibe URLs e identidades por entorno, espera a la base disponible,
  corre como UID/GID 10001 y mantiene la migración explícita. Uvicorn omite el
  access log y PostgreSQL excluye sentencias, parámetros y contexto de errores.
  `.gitignore` y `.dockerignore` excluyen archivos de entorno; la imagen copia
  explícitamente solo la aplicación, pruebas y documentación requeridas.
- **Dependencias:** psycopg con extra binary 3.3.10 y Uvicorn 0.58.0 se añaden
  a `pyproject.toml`. `requirements-test.txt` fija psycopg 3.3.10,
  psycopg-binary 3.3.10, Uvicorn 0.58.0 y Click 8.5.1, conservando las 27
  versiones anteriores. Las 31 versiones coinciden con el entorno y
  `pip check` es correcto. Un primer intento de instalación editable rechazó
  el extra en el archivo de constraints; se corrigió a `psycopg==3.3.10`
  en ese archivo, manteniendo `[binary]` en `pyproject.toml`. La instalación
  editable posterior funcionó. No se cambiaron aplicación, filtros, modelo,
  esquemas ni migraciones de tareas anteriores.
- **PostgreSQL real temporal:** dado el bloqueo de Docker, se extrajeron bajo
  `/tmp/mda1-t15-pg18-local` paquetes oficiales PGDG para Ubuntu 24.04 de
  PostgreSQL 18.7, su cliente y libpq, más liburing2 oficial de Ubuntu. Los
  SHA-256 se comprobaron contra sus índices; no se instalaron paquetes en el
  sistema. El cluster sintético privado usa UTF-8, socket Unix en un directorio
  0700, autenticación local trust y ningún listener TCP. Su `io_method=sync`
  permite un entorno de diagnóstico simple; esto no acredita la configuración
  del contenedor Debian. Se creó exclusivamente `t15_contract_test`. La consulta
  real devolvió PostgreSQL 18.7 / UTF8 / Unicode 16.0 y confirmó ambos pares
  solicitados. Se detuvo el servidor propio al terminar; los binarios y los
  artefactos temporales quedan para inspección.
- **Resultados de pytest:** configuración Compose, **2 passed en 0,18 s**;
  SQLite completa, **1072 passed, 136 deselected en 28,19 s**; PostgreSQL,
  **129 passed, 1079 deselected en 10,16 s**; suite conjunta sin Compose,
  **1201 passed, 7 deselected en 34,57 s**. La selección completa de los 1208
  casos dio **1203 passed y 5 errores de preparación en 39,97 s**, sin skips
  ni fallos de aserción. Los cinco errores son los casos desplegados y se
  deben al acceso denegado al socket Docker, tanto al preparar como al intentar
  limpiar sus proyectos. No llegaron a crear recursos. Los casos pasaron por
  configuración real de Compose, no por mocks; las imágenes no se construyeron
  ni ejecutaron. La suite completa aún no está verde.
- **Comprobación complementaria del servidor:** el script temporal
  `/tmp/mda1-t15-live-native.py` reutiliza sin modificar las aserciones aprobadas
  de cuatro casos sobre procesos Uvicorn reales y bases PostgreSQL nativas
  independientes: reinicio sin prórroga, revocación/reemplazo por entorno,
  configuración sin autenticación o base y confidencialidad de logs con rollback.
  Las cuatro comprobaciones finalizaron correctamente; el adaptador inicial
  omitía el marcador `POSTGRES_PASSWORD` y se completó antes de ejecutar su
  aserción de logs. Cada proceso Uvicorn y cada base de ese diagnóstico se
  limpiaron al finalizar. Estos resultados no se suman al conteo pytest ni
  acreditan la imagen o el despliegue Compose.
- **Pendiente y punto de continuación:** falta habilitar Docker para el proceso
  que ejecuta Codex, construir las imágenes y ejecutar los cinco casos de
  despliegue sin modificar sus pruebas. Se indicó al usuario el procedimiento
  de grupo Docker y reinicio de la sesión de Linux; dentro del entorno el
  socket aparece como `nobody:nogroup`, por lo que puede requerir además revisar
  la exposición del daemon al entorno de Codex. README documenta variables,
  arranque, migración, pruebas y recreación para recargar identidades. Una vez
  resuelto el acceso, ejecutar los contratos Compose y completar la regresión
  que corresponda; después presentar la implementación para aprobación antes
  del cierre. T15 sigue sin marcar, T16 no se inicia y MDA-1 continúa pendiente.
  Todos los cambios siguen sin staging ni commit.

Comandos de validación de GREEN (Python del entorno temporal y acceso al socket
PostgreSQL fuera del sandbox con autorización):

```bash
/tmp/mda1-t15-py314-venv/bin/python -m pip install --no-cache-dir -r requirements-test.txt
/tmp/mda1-t15-py314-venv/bin/python -m pip install --no-cache-dir -c requirements-test.txt -e '.[test]'
/tmp/mda1-t15-py314-venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python -m pytest tests/test_t15_infrastructure.py -m compose -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-green-config.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-green-sqlite.xml
env -u DATABASE_URL PYTHONDONTWRITEBYTECODE=1 TEST_DATABASE_URL='postgresql+psycopg://t15_demo@/t15_contract_test?host=/tmp/mda1-t15-pg18-local/socket&port=55432' /tmp/mda1-t15-py314-venv/bin/python -m pytest -m postgres -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-green-postgres-initial.xml
env -u DATABASE_URL PYTHONDONTWRITEBYTECODE=1 TEST_DATABASE_URL='postgresql+psycopg://t15_demo@/t15_contract_test?host=/tmp/mda1-t15-pg18-local/socket&port=55432' /tmp/mda1-t15-py314-venv/bin/python -m pytest -m 'not compose' -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-green-combined.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python -m pytest -m compose -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-green-compose.xml
env -u DATABASE_URL PYTHONDONTWRITEBYTECODE=1 TEST_DATABASE_URL='postgresql+psycopg://t15_demo@/t15_contract_test?host=/tmp/mda1-t15-pg18-local/socket&port=55432' /tmp/mda1-t15-py314-venv/bin/python -m pytest -o addopts= -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-green-full.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python /tmp/mda1-t15-live-native.py
git diff --check
```

Los comandos contra el servidor temporal requieren iniciarlo antes con `pg_ctl`
y las rutas indicadas en el informe de GREEN. El informe
`/tmp/mda1-t15-green-review.md`, el diff completo
`/tmp/mda1-t15-green.diff`, el manifiesto de integridad
`/tmp/mda1-t15-green-sha256.json`, los XML, los manifiestos de imágenes y los
paquetes extraídos son artefactos temporales. Esta sección registra avance y
bloqueos; no constituye cierre ni aprobación de la implementación.

## Continuación GREEN de T15 · 16/12/2026 · estado al presentar la implementación

- **Acceso recuperado:** el usuario incorporó `asuarez` al grupo `docker`.
  El proceso existente conservaba sus grupos anteriores; la consulta con
  `sg docker -c 'docker version ...'` confirmó cliente y servidor **29.10.2**.
  Los 91 archivos del manifiesto previo coincidían al retomar. Se continuó con
  la autorización de GREEN ya otorgada, sin reiniciar RED.
- **Diferencia de entorno y corrección mínima:** las bases Docker arrancaban
  saludables, pero la construcción fallaba al resolver `pypi.org` desde la red
  predeterminada de BuildKit. Se interrumpió ese intento para diagnosticarlo;
  no acredita fallos funcionales. Se añadió solo `build.network` a Compose,
  configurable mediante `BUILD_NETWORK` con defecto `default`, y se validó con
  `BUILD_NETWORK=host` en Linux. La opción afecta únicamente a la construcción:
  las redes de servicios, puertos en loopback, autenticación, persistencia,
  consultas, modelo y migraciones permanecen iguales. Las pruebas y ayudas
  aprobadas conservan íntegros sus SHA-256.
- **Contratos Compose:** los siete casos dieron **7 passed, 1201 deselected
  en 83,36 s**. Se construyeron las imágenes por los digests fijados y se
  ejecutaron API, PostgreSQL persistente y PostgreSQL de pruebas en proyectos
  temporales propios. Se verificaron runtime/Unicode, base separada y migración
  repetible; reinicio sin prórroga, revocación y reemplazo por configuración
  externa; fallos cerrados con configuración incompleta, y ausencia de los
  marcadores sintéticos en logs de API y ambas bases ante éxitos, errores,
  validaciones, accesos denegados y rollback.
- **Suite en la imagen:** el script temporal
  `/tmp/mda1-t15-docker-final.py` creó otro proyecto propio y ejecutó dentro de
  la imagen los 1201 casos SQLite/PostgreSQL: **1201 passed en 47,50 s**, con
  los siete Compose excluidos explícitamente porque requieren Docker en el
  host. Verificó CPython **3.14.11**, Unicode **16.0.0**, UID **10001** y las
  **31 versiones fijadas**. El primer intento del script tenía un error de
  escapado al recolectar el XML; se corrigió exclusivamente en ese artefacto
  temporal y se repitió, sin cambiar las pruebas o el producto.
- **Suite completa del host:** sobre la base de pruebas PostgreSQL Docker del
  proyecto temporal, la selección completa sin exclusiones dio **1208 passed
  en 107,72 s**, con advertencias como errores, cero errores/fallos y cero
  skips. Comprende las 976 pruebas previas, 96 SQLite nuevas, 129 PostgreSQL
  y siete Compose. La evidencia acredita ambos pares solicitados en cliente,
  categoría, título y descripción, en ambos sentidos, y la comparación nativa
  de casefold en lotes del dominio escalar admitido por `text`. No se mantienen
  tablas Unicode propias ni copias derivadas persistidas. Los procesos y las
  bases nativas de la primera etapa no participaron en esta ejecución.
- **Revisión y estado:** se revisaron las rutas, parámetros, esquemas y códigos
  de respuesta de OpenAPI, las variables externas y las instrucciones README.
  Los proyectos de pruebas limpiaron sus contenedores, redes y volúmenes al
  terminar. El código de aplicación, filtros, esquemas y migraciones no cambió
  desde T14. Se conservaron íntegros los cierres históricos T01–T14, los tests
  aprobados, HEAD e índice. Los últimos cambios son documentales y no requieren
  repetir las pruebas funcionales. GREEN está completo y la implementación se
  presenta para revisión; T15 sigue sin marcar hasta recibir su aprobación.
  T16 y el cierre de MDA-1 permanecen pendientes. Todo queda sin staging ni
  commit.

Comandos ejecutados fuera del sandbox con autorización; `sg` permite a los
procesos de validación heredar el grupo Docker actualizado:

```bash
sg docker -c 'docker version --format "{{.Client.Version}} {{if .Server}}{{.Server.Version}}{{end}}"'
sg docker -c 'BUILD_NETWORK=host PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python -m pytest -m compose -q -x --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t15-green-compose-enabled.xml'
sg docker -c 'BUILD_NETWORK=host PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python /tmp/mda1-t15-docker-final.py'
git diff --check
```

El script final ejecuta `docker compose up -d --wait db db-test`, construye `api`,
ejecuta `pytest -m 'not compose'` dentro de la imagen y luego `pytest -o addopts=`
en el host con `TEST_DATABASE_URL` apuntando al puerto loopback de su base de
pruebas. Usa las mismas pruebas aprobadas y ejecuta `down --volumes` solo para su
proyecto generado. Los XML finales están en
`/tmp/mda1-t15-docker-final/{container,full}.xml`; su `results.json` registra los
conteos, tiempos y límites, y sus logs quedan en ese directorio privado.
El XML de los siete contratos está en `/tmp/mda1-t15-green-compose-enabled.xml`.
El informe `/tmp/mda1-t15-green-review.md`, el diff completo
`/tmp/mda1-t15-green.diff` (incluidos los archivos nuevos) y el manifiesto
`/tmp/mda1-t15-green-sha256.json` se actualizan al estado final de GREEN para la
revisión de la implementación. No sustituyen su aprobación ni cierran T15.

## Cierre de T01 · 03/12/2026

- **Alcance:** configuración Python 3.12 en `pyproject.toml`, extra `.[test]`,
  aplicación mínima `app.main:app`, fixtures SQLite temporales por caso y
  exclusión de artefactos locales mediante `.gitignore`. Sin rutas ni modelos
  de tickets; no acredita por sí sola ningún criterio R1–R29.
- **Versionado:** `requirements-test.txt` fija la base compartida de desarrollo
  y pruebas, incluidas sus transitivas. Las dependencias directas de
  `pyproject.toml` coinciden con ese archivo. El backend de construcción se fija
  aparte como `setuptools==80.9.0`. Se incluye HTTPX2 para evitar la deprecación
  del cliente de pruebas de Starlette, conservando los tests aprobados.
- **RED:** dos fallos por ausencia de `pyproject.toml` y del módulo `app`; los
  dos casos de aislamiento SQLite ya pasaban. Los fallos de infraestructura
  no se presentan como fallos de criterios funcionales.
- **GREEN:** con CPython 3.12.3 en Linux x86_64, las pruebas de T01 y la suite
  completa dieron cada una **4 passed**, sin advertencias ni casos omitidos.
  Instalación editable con `.[test]` y restricciones de versiones correcta;
  `pip check` sin incompatibilidades. Tests y fixtures sin cambios respecto
  de RED.
- **Entorno de validación:** `TestClient` quedó bloqueado dentro del sandbox;
  las ejecuciones HTTP se realizaron fuera de él con autorización, usando
  SQLite temporal y datos sintéticos. No se validaron Docker ni PostgreSQL,
  previstos para T15.
- **Revisión:** el usuario aprobó la implementación antes de marcar T01. Sin
  desviaciones funcionales ni cambios a la constitución, el spec o el plan.
  Staging y commit quedan a cargo del usuario.

Comandos ejecutados en el entorno virtual preparado:

```bash
python -m pip install -c requirements-test.txt -e '.[test]'
PYTHONDONTWRITEBYTECODE=1 python -m pytest tests/test_t01_infrastructure.py -v -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -m pytest -v -p no:cacheprovider -W error
python -m pip check
```

## Cierre de T02 · 04/12/2026

- **Alcance:** esquemas Pydantic separados `TicketCreate`, `TicketDetail`,
  `TicketList` y `ErrorResponse` en `app/schemas.py`. Validación de campos
  requeridos, tipos, vacíos y blancos Unicode, prioridades y máximos de
  cliente/categoría (255), título (200) y descripción (32.767). Los textos
  válidos se preservan y los límites se cuentan en caracteres, sin recortar
  ni truncar. El error común contiene `code`, `message` y `field` opcional.
- **Decisión aprobada:** la creación admite únicamente sus cinco campos de
  entrada. Se rechazan los campos generados enviados por el cliente (ID, fecha,
  estado, nivel y asignación), identificando cada campo prohibido; también se
  rechazan si coinciden con los valores iniciales. El usuario aprobó esta
  política antes de incorporar sus pruebas e implementar el contrato.
- **RED:** inicialmente hubo cuatro errores de colección por ausencia de
  `app.schemas`; no acreditan criterios. Tras aprobar los tests y autorizar
  GREEN, los esquemas mínimos permitieron ejecutar las aserciones:
  **44 failed, 79 passed**. Fallaron por aceptar vacíos/blancos (20), textos
  demasiado largos (13), prioridades inválidas (5) y campos generados (6).
  Los 79 casos que ya pasaban no se presentan como nuevos ciclos rojo/verde.
- **GREEN:** las pruebas de T02 dieron **123 passed**; la suite completa,
  incluidas las cuatro pruebas de T01, dio **127 passed en 0,38 s**, sin
  advertencias ni casos omitidos. Se verificó por SHA-256 que los cuatro
  archivos de tests aprobados permanecieran intactos durante la implementación.
- **Entorno y límites:** CPython 3.12.3, pytest 9.2.0 y dependencias ya fijadas,
  sin nuevas dependencias del proyecto. La suite completa se ejecutó fuera del sandbox con
  autorización por el bloqueo de `TestClient` dentro de él. Solo datos
  sintéticos. La cobertura de R8–R10 corresponde a esquemas; la comprobación
  HTTP y de rechazo sin escrituras se completa en T06. No se implementaron
  rutas, persistencia, generación de campos ni autenticación. El modelo y la
  migración corresponden a T03; Docker/PostgreSQL, a T15.
- **Revisión:** el usuario aprobó los tests antes de GREEN y la implementación
  antes de marcar T02. Sin cambios a T01, la constitución, el spec ni el plan.
  Se concretó el contrato previsto por D1, D2 y D5 y la política pendiente de
  campos generados, sin otras desviaciones. T03–T16 y el cierre de MDA-1
  permanecen pendientes. Staging y commit quedan a cargo del usuario.

Comandos ejecutados con el Python del entorno temporal
`/tmp/mda1-t02-venv/bin/python`:

```bash
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t02-venv/bin/python -m pytest tests/test_r08_validation.py tests/test_r09_text_limits.py tests/test_r10_priority.py tests/test_t02_schema_contracts.py -q --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t02-venv/bin/python -m pytest tests/test_r08_validation.py tests/test_r09_text_limits.py tests/test_r10_priority.py tests/test_t02_schema_contracts.py -v -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t02-venv/bin/python -m pytest -v -p no:cacheprovider -W error
```

## Cierre de T03 · 04/12/2026

- **Alcance:** modelo SQLAlchemy `Ticket` en `app/models.py`, configuración
  Alembic y migración inicial `0001_create_tickets`. Conservación de los cinco
  campos de entrada entre sesiones, UUID generado por el sistema y clave
  primaria única, estado abierto, nivel 1 y asignación nula para las cuatro
  prioridades. Cobertura de R5–R7 en persistencia; la integración HTTP queda
  para T06 y las consultas y el orden para sus tareas correspondientes.
- **Decisiones concretadas:** `Ticket.from_create` recibe un `TicketCreate`
  validado y un reloj opcional, construye la instancia y deja el commit al
  llamador. La fecha se normaliza al inicio del minuto en
  `America/Argentina/Buenos_Aires`; un tipo SQLAlchemy conserva el instante UTC
  en almacenamiento y restituye la zona argentina al leer, incluida SQLite.
  Se implementan D3 y D4 sin agregar rutas ni una capa de repositorios.
- **Migración:** crea la tabla desde una base vacía, con clave primaria y
  nulabilidad acordes al modelo. La conexión se proporciona por `DATABASE_URL`
  o configuración externa, sin credenciales por defecto. Se verificaron el
  esquema migrado, la persistencia mediante el modelo y la conservación de
  datos al repetir `upgrade head`. `alembic check` no detectó diferencias.
- **Versionado:** se incorporó `alembic==1.20.1` como dependencia directa y se
  fijaron `Mako==1.4.3` y `MarkupSafe==3.0.4` como transitivas. Instalación
  editable con restricciones correcta, las 27 versiones del archivo de
  requisitos coinciden con el entorno y `pip check` no detectó incompatibilidades.
- **RED y su límite:** las 16 pruebas iniciales fallaron por ausencia del
  modelo (14) y de `alembic.ini` (2); estos fallos no acreditan criterios
  funcionales. Tras la aprobación de los tests y de GREEN, el modelo mínimo
  permitió ejecutar las aserciones: **5 failed, 9 passed**. Los cinco fallos
  temporales mostraron fechas recuperadas desde SQLite sin zona horaria.
  Los nueve casos que ya pasaban no se presentan como nuevos ciclos rojo/verde;
  no se forzaron fallos de persistencia, unicidad ni valores iniciales.
- **GREEN:** T03 dio **16 passed en 0,65 s** y la suite completa de T01–T03,
  **143 passed en 0,91 s**, con advertencias tratadas como errores y sin
  omisiones. SHA-256 confirmó que los 11 archivos de tests y ayudas aprobados
  permanecieron intactos durante GREEN. Se prueban también textos Unicode en
  los máximos admitidos, creaciones paralelas, rechazo de IDs duplicados,
  cambios de día y relojes con distintas zonas.
- **Entorno y límites:** CPython 3.12.3 y pytest 9.2.0; SQLite temporal y datos
  exclusivamente sintéticos. La suite completa se ejecutó fuera del sandbox
  con autorización por el bloqueo de `TestClient` documentado en T01/T02.
  PostgreSQL y Docker siguen previstos para T15.
- **Revisión y documentación:** el usuario aprobó los tests antes de GREEN y
  la implementación antes de marcar T03. Autorizó actualizar el encabezado
  desactualizado del plan y el conteo de tests del README; también se documentó
  el uso de la migración. Sin desviaciones funcionales, cambios a la
  constitución o al spec, ni modificaciones de los tests aprobados o de la
  implementación de T01/T02. T04–T16 y el cierre de MDA-1 permanecen pendientes.
  Staging y commit quedan a cargo del usuario.

Comandos de validación ejecutados con el entorno temporal
`/tmp/mda1-t03-venv`; los comandos Alembic usaron una `DATABASE_URL` SQLite
temporal y sintética:

```bash
/tmp/mda1-t03-venv/bin/python -m pip install --no-cache-dir -c requirements-test.txt -e '.[test]'
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t03-venv/bin/python -m pytest tests/test_r05_persistence.py tests/test_r06_identity_and_time.py tests/test_r07_initial_values.py tests/test_t03_migration.py -v --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t03-venv/bin/python -m pytest -v --tb=short -p no:cacheprovider -W error
/tmp/mda1-t03-venv/bin/python -m alembic upgrade head
/tmp/mda1-t03-venv/bin/python -m alembic check
/tmp/mda1-t03-venv/bin/python -m pip check
```

## Cierre de T04 · 04/12/2026

- **Alcance:** resolvedor `Authenticator` en `app/auth.py`, identidad inmutable
  sin credencial en los datos devueltos y reloj inyectable. Resuelve la identidad
  y el rol configurados, rechaza credenciales ausentes, inválidas o vencidas con
  401 y un detalle compatible con `ErrorResponse`. No accede a persistencia ni
  agrega rutas, política de permisos, login o renovación automática.
- **Contrato técnico aprobado:** `AUTH_IDENTITIES_JSON` contiene registros con
  `identity`, `role`, `token`, `issued_at` y `expires_at`; las fechas incluyen
  zona horaria. `AUTH_TOKEN_TTL_HOURS` debe estar configurado con un entero
  positivo; en esta fase se usa 24. La emisión es externa y fija `expires_at`
  según el TTL de ese momento. El resolvedor conserva ese vencimiento aunque
  cambie el TTL al reiniciar; no emite tokens ni recalcula su vigencia.
- **Configuración segura:** una configuración ausente, incompleta o inválida
  produce `AuthConfigurationError`, sin valores recibidos ni credenciales en
  el mensaje o en la traza visible. La carga valida los tres roles, los campos
  requeridos, fechas con zona y vencimiento posterior a emisión; rechaza tokens
  compartidos entre registros o con espacios. No hay credenciales por defecto
  ni alternativa de acceso anónimo. Cada instancia carga su propia instantánea;
  retirar o reemplazar un token se hace efectivo al reconstruir las instancias.
- **RED y su límite:** las 49 pruebas se recolectaron y fallaron por ausencia
  de `app.auth`; esos fallos de importación no acreditan criterios funcionales.
  Después de aprobar los tests y autorizar GREEN, el componente mínimo permitió
  ejecutar las aserciones: **37 failed, 12 passed**. Los fallos correspondieron
  a vencimiento y conservación de vigencia en sus distintos escenarios (11)
  y rechazo seguro de configuración inválida (26). Los 12 casos que ya pasaban
  con ese componente mínimo no se presentan como nuevos ciclos rojo/verde.
- **GREEN:** las pruebas de T04 dieron **49 passed en 0,24 s**; la suite completa
  de T01–T04, **192 passed en 0,98 s**, con advertencias tratadas como errores y
  sin omisiones. SHA-256 confirmó que los 18 archivos de tests y ayudas aprobados
  permanecieron intactos. Se verificaron fronteras de microsegundo antes,
  exactamente al vencer y después, relojes con distinta zona horaria, uso
  repetido, cambio de TTL, recarga, revocación en dos instancias y reemplazo para
  los tres roles. La suite inicial de T01–T03 había dado 143 passed.
- **Entorno y límites:** CPython 3.12.3, pytest 9.2.0 y dependencias ya fijadas,
  sin nuevas dependencias. Solo datos y credenciales sintéticos generados por
  los tests. La suite completa se ejecutó fuera del sandbox con autorización
  por el bloqueo de `TestClient` previamente documentado. La cobertura de R1 y
  R26–R29 corresponde al resolvedor; la política de roles queda para T05, la
  integración HTTP y la verificación de rechazo sin efectos sobre tickets para
  T06–T09, y Docker/PostgreSQL y el ciclo de credenciales en servicio para T15.
- **Revisión:** el usuario aprobó el contrato antes de escribir RED, las pruebas
  antes de GREEN y la implementación antes de marcar T04. Se concretó D6 con el
  contrato aprobado, sin desviaciones funcionales ni cambios a la constitución,
  el spec, el plan, las pruebas aprobadas o la implementación de T01–T03.
  T05–T16 y el cierre de MDA-1 siguen pendientes. Todos los cambios quedan sin
  staging ni commit, a cargo del usuario.

Comandos de validación ejecutados con el entorno temporal ya disponible
`/tmp/mda1-t03-venv`:

```bash
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t03-venv/bin/python -m pytest tests/test_r01_authentication.py tests/test_r26_token_expiration.py tests/test_r27_token_lifetime.py tests/test_r28_token_revocation.py tests/test_r29_token_replacement.py tests/test_t04_auth_configuration.py -v --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t03-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error
```

## Cierre de T05 · 10/12/2026

- **Alcance y contrato aprobado:** `require_permission(authenticator, operation)`
  en `app/authorization.py` devuelve una dependencia FastAPI para `create` o
  `read`. Lee la cabecera `Authorization`, autentica mediante T04 y aplica el
  rol configurado. Soporte y producto e ingeniería pueden crear; operaciones
  recibe 403. Los tres roles pueden leer. Devuelve la identidad sin credencial
  o un error compatible con `ErrorResponse`; no consulta persistencia.
- **Trazabilidad:** pruebas de R2–R4, con comprobaciones complementarias de R1
  y R29. La sonda FastAPI aislada verifica cero sentencias SQL al denegar,
  acceso real a SQLite al permitir y rechazo de permisos elegidos mediante
  cabecera, cuerpo o consulta. El reemplazo de token conserva los permisos
  asociados al rol configurado. La integración en endpoints de tickets queda
  para T06–T13.
- **RED y su límite:** las 19 pruebas se recolectaron y fallaron por ausencia de
  `app.authorization`; esos fallos de importación no acreditan criterios.
  Después de aprobar las pruebas y el contrato y autorizar GREEN, la conexión
  mínima con T04 permitió ejecutar las aserciones: **3 failed, 16 passed**.
  Los fallos demostraron la ausencia del rechazo de creación para operaciones
  en llamada directa, vía HTTP y tras reemplazo del token. Los 16 casos que ya
  pasaban no se presentan como nuevos ciclos rojo/verde.
- **GREEN:** T05 dio **19 passed en 0,59 s**; la suite completa T01–T05 dio
  **211 passed en 0,98 s**, con advertencias tratadas como errores y sin
  omisiones. La suite inicial T01–T04 dio **192 passed en 0,92 s**. SHA-256
  confirmó que todos los tests aprobados y la implementación de T01–T04
  permanecieron intactos durante GREEN.
- **Entorno y decisiones:** CPython 3.12.12, pytest 9.2.0 y las 27 dependencias
  fijadas, instaladas en un entorno temporal en `/tmp`; sin dependencias nuevas
  del proyecto. Se concretan D2 y D6 sin desviaciones funcionales. Las pruebas
  HTTP se ejecutaron fuera del sandbox con autorización por el bloqueo de
  `TestClient` previamente documentado. Solo SQLite temporal y datos sintéticos;
  Docker y PostgreSQL siguen previstos para T15.
- **Revisión y cierre:** el usuario aprobó las pruebas y el contrato antes de
  GREEN y la implementación antes de marcar T05. Autorizó corregir las
  referencias desactualizadas del plan y del README; sus estados y conteos se
  mantienen al día en este cierre. Sin cambios a la constitución, al spec, a
  las decisiones técnicas del plan ni a las tareas anteriores. T06–T16 y el
  cierre de MDA-1 siguen pendientes. Todo queda sin staging ni commit.

Comandos ejecutados con el entorno temporal `/tmp/mda1-t05-venv`:

```bash
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t05-venv/bin/python -m pytest tests/test_r02_role_denial.py tests/test_r03_creation_permission.py tests/test_r04_read_permission.py tests/test_t05_authorization_dependency.py -v --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t05-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error
```

## Cierre de T06 · 10/12/2026

- **Alcance:** `POST /tickets` en `app/tickets.py`, conectado desde
  `app/main.py`. Reutiliza los esquemas, el modelo, el resolvedor de identidad
  y la política de roles aprobados. Soporte y producto e ingeniería pueden
  crear; operaciones recibe 403 y las credenciales ausentes, inválidas,
  vencidas o revocadas reciben 401, sin ejecutar SQL sobre tickets.
  Integra R1–R3, R5–R10, R26 y R28, además de R29.
- **Transacción y contrato:** una sesión/transacción por creación; validación
  antes de persistir, flush para obtener los campos generados y construcción
  de la respuesta completa dentro de la transacción. El 201 se devuelve
  después del commit. Un fallo SQLAlchemy produce rollback y un error 500
  compatible con `ErrorResponse`, sin valores de entrada ni detalles internos.
  Las pruebas observan un INSERT real antes del fallo, el rollback, la
  conservación del ticket previo y una siguiente creación exitosa.
- **Configuración e integración:** cada lifespan carga su instantánea de
  identidades y permisos desde `AUTH_IDENTITIES_JSON` y
  `AUTH_TOKEN_TTL_HOURS`, y configura el motor desde `DATABASE_URL`, sin
  credenciales por defecto. No crea tablas; se conserva la migración de T03.
  El motor se libera al terminar la instancia. Una configuración ausente o
  inválida mantiene OpenAPI disponible, pero impide crear tickets con un
  error común 503. Se desactiva echo y se ocultan parámetros SQL.
- **Errores y precedencia de acceso:** la validación devuelve una colección
  de errores comunes con código, mensaje y campo, sin copiar input, cuerpo
  ni contexto de excepciones; OpenAPI describe los contratos de salida.
  `ProtectedCreationRoute` aplica la autorización antes de decodificar el
  cuerpo y la dependencia reutiliza la identidad de esa solicitud. Este
  adaptador evita que el parser de FastAPI adelante un 422/400 a los 401/403;
  los cuerpos no decodificables de usuarios autorizados devuelven 422.
- **RED y su límite:** la suite inicial de T01–T05 dio **211 passed en
  1,02 s**. Los **107 casos nuevos fallaron en 1,95 s**, todos por el 404 de
  la ruta aún ausente, sin errores de colección, sintaxis o entorno. La suite
  completa en RED dio **107 failed, 211 passed en 2,52 s**. Estos fallos
  demuestran la ausencia de la integración; las aserciones posteriores de
  persistencia, vencimiento y rollback solo se alcanzaron en GREEN.
- **GREEN:** la verificación final de T06 dio **107 passed en 2,53 s** y
  la suite completa T01–T06 dio **318 passed en 2,70 s**, con advertencias
  tratadas como errores y sin omisiones. Cubre las cuatro prioridades, los
  dos roles creadores, límites Unicode, creaciones consecutivas y paralelas,
  errores sin inserción, frontera exacta de vencimiento, revocación y permisos
  y vigencia propios del reemplazo. SHA-256 confirmó que todas las pruebas
  aprobadas y los componentes de T02–T05 permanecieron intactos durante GREEN.
- **Comprobaciones complementarias:** ocho solicitudes con credenciales
  ausentes, inválidas, de ingeniería y de operaciones, cruzadas con JSON
  malformado y UTF-8 inválido. Detectaron y permitieron corregir la precedencia
  de validación del código nuevo. Las ocho quedaron verificadas mediante un
  script temporal; no forman parte del conteo de 318 casos versionados.
- **Entorno y límites:** CPython 3.12.12 y el entorno temporal ya disponible
  `/tmp/mda1-t05-venv`, sin dependencias nuevas. Solo SQLite temporal y datos
  y credenciales sintéticos. Las pruebas HTTP se ejecutaron fuera del sandbox
  con autorización por el bloqueo de `TestClient` previamente documentado.
  PostgreSQL y Docker siguen previstos para T15; la verificación integral
  de confidencialidad de logs sigue pendiente de T14.
- **Revisión y cierre:** el usuario aprobó RED antes de GREEN y la
  implementación antes de marcar T06. Se concretan las decisiones del plan
  para esta integración, sin desviaciones funcionales ni cambios a la
  constitución, al spec, al plan, a los esquemas, al modelo, a la migración,
  a la autenticación o a la política de roles aprobados. En el cierre solo
  se actualiza este listado de tareas; T07–T16 y MDA-1 siguen pendientes.
  Todo queda sin staging ni commit.

Comandos de validación ejecutados con el entorno temporal existente:

```bash
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t05-venv/bin/python -m pytest tests/test_r01_t06_creation_access.py tests/test_r05_t06_creation_http.py tests/test_r08_t06_creation_validation.py tests/test_t06_creation_transaction.py -q --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t05-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. timeout 15s /tmp/mda1-t05-venv/bin/python /tmp/mda1-t06-http-precedence.py --verify
```

El último comando refiere al script temporal usado en esta sesión; los dos
comandos pytest ejecutan las pruebas conservadas en el repositorio.

## Cierre de T07 · 10/12/2026

- **Alcance:** `GET /tickets/{id}` en `app/tickets.py`, conectado desde
  `app/main.py`. Los tres roles pueden consultar tickets, incluidos los de
  otro creador. Reutiliza la autenticación, la política común de lectura,
  el modelo y `TicketDetail`; devuelve todos los campos registrados desde
  una sesión/transacción SQLAlchemy por solicitud, sin modificar tickets.
  Integra R1, R4, R11 y R12, con comprobaciones HTTP de R26 y R28.
- **Acceso y errores:** el lifespan configura el permiso de lectura con la
  misma instantánea de identidades. Una dependencia lo aplica antes de validar
  el UUID o consultar persistencia. Credenciales ausentes, inválidas, vencidas
  o revocadas reciben 401 sin ejecutar SQL sobre tickets. Un UUID válido sin
  coincidencia recibe 404 con `ticket_not_found`; un formato inválido recibe
  422 identificando `id`. Se conservan los contratos comunes de errores y
  se declaran en OpenAPI los errores 500 de persistencia y 503 de configuración.
  El router de detalle aplica lectura sin alterar el adaptador de creación
  aprobado en T06. Se concretan las decisiones del plan sin desviaciones
  funcionales ni dependencias nuevas.
- **Estado inicial y documentación:** rama `MDA-1-tickets`, sin cambios
  preexistentes. La suite T01–T06 dio **318 passed en 2,66 s**. Se detectaron
  referencias desactualizadas a T06 en el plan y el README; el usuario autorizó
  actualizarlas para reflejar T06 y continuar tomando este archivo como estado
  vigente. Esa corrección documental se realizó antes de RED de T07 y no
  modificó las decisiones técnicas del plan.
- **RED y su límite:** los **66 casos nuevos fallaron en 1,77 s** por ausencia
  de la ruta: 24 lecturas completas, 3 errores comunes de ausencia, 12 formatos
  inválidos y 27 casos de autenticación, frontera de vencimiento y revocación.
  El 404 genérico no satisface el contrato de error común de R12. La suite
  completa dio **66 failed, 318 passed en 4,25 s**, sin errores de colección,
  sintaxis o entorno. Estos fallos demostraron la ausencia de la integración;
  las aserciones posteriores de persistencia y rechazo sin SQL se alcanzaron
  en GREEN.
- **GREEN:** T07 dio **66 passed en 2,70 s** y la suite completa T01–T07 dio
  **384 passed en 5,02 s**, con advertencias tratadas como errores y sin
  omisiones. Cubre tres roles, dos roles creadores, cuatro prioridades,
  lectura desde otra instancia y sesión, campos completos y fecha argentina,
  ausencia, formato inválido, precedencia de autenticación, microsegundo
  anterior/al/posterior al vencimiento y revocación en dos instancias
  reiniciadas. SHA-256 confirmó que todas las pruebas aprobadas y los
  componentes anteriores de autenticación, permisos, esquemas y modelo
  permanecieron intactos durante GREEN. Se verificaron estáticamente en
  OpenAPI el UUID, `TicketDetail` y los modelos comunes de errores; esa
  comprobación no agrega casos al conteo de pytest ni acredita la ejecución
  HTTP de las ramas 500 y 503 del detalle.
- **Entorno y límites:** CPython 3.12.12 y el entorno temporal existente
  `/tmp/mda1-t05-venv`. Solo SQLite temporal y datos y credenciales sintéticos.
  Las pruebas HTTP se ejecutaron fuera del sandbox con autorización por el
  bloqueo conocido de `TestClient`; el intento inicial dentro del sandbox
  terminó por timeout y no se utilizó como evidencia de RED. PostgreSQL y
  Docker siguen previstos para T15; la verificación integral de logs para T14.
- **Revisión y cierre:** el usuario aprobó RED antes de GREEN y la
  implementación antes de marcar T07. Durante GREEN solo se modificaron
  `app/main.py` y `app/tickets.py`; en este cierre solo se actualiza este
  archivo. No se modifican constitución, spec, decisiones del plan, pruebas
  aprobadas ni componentes anteriores. T08–T16 y el cierre de MDA-1 siguen
  pendientes. No se ejecutaron operaciones de staging ni commit. Durante la
  verificación final aparecieron cambios staged en `README.md`,
  `app/main.py` y `app/tickets.py`, aunque el índice estaba vacío al comenzar
  este cierre. Se preserva el índice; solo se realizaron operaciones Git de
  lectura.

Comandos de validación ejecutados con el entorno temporal existente:

```bash
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t05-venv/bin/python -m pytest tests/test_r11_t07_detail_http.py tests/test_r12_t07_detail_errors.py tests/test_r01_t07_detail_access.py -q --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t05-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error
sha256sum -c /tmp/mda1-t07-green-approved.sha256
```

La verificación de huellas se realizó antes del cierre documental. Las pruebas
pytest se conservan en el repositorio; las huellas y el diff de revisión son
artefactos temporales de esta sesión.

## Cierre de T08 · 10/12/2026

- **Alcance:** `GET /tickets` en `app/tickets.py`, conectado desde `app/main.py`.
  Reutiliza la autenticación y el permiso común de lectura: los tres roles
  pueden listar todos los tickets, incluidos los de otro creador. Devuelve
  `TicketList` con los campos persistidos completos, fecha descendente, UUID
  ascendente en empate y total. Una colección vacía devuelve 200 con
  `items: []` y `total: 0`. Es una entrega interna sin paginación hasta T09.
  Integra R1, R4, R18 y R22, con cobertura parcial de R13/R21 y comprobaciones
  HTTP complementarias de R26 y R28.
- **Persistencia y seguridad:** una sesión/transacción SQLAlchemy por solicitud;
  conteo y selección ordenada reales, sin escrituras. Autoriza antes de consultar
  tanto tickets como total. Credenciales ausentes, inválidas, malformadas,
  vencidas o revocadas reciben 401 sin ejecutar SQL sobre tickets ni revelar
  sus datos. Se conservan los errores comunes 503 de configuración y 500 de
  persistencia, sin exponer valores ni detalles SQL. Se concretan D1–D4, D6,
  la parte de orden/conteo de D7 y D10–D11, sin anticipar filtros ni paginación.
- **Inspección y preparación:** rama `MDA-1-tickets`; P0 y T01–T07 verificadas
  contra sus cierres, código y pruebas. Había nueve archivos staged del harness
  y documentación, ajenos a T08; se preservaron. El usuario autorizó corregir
  las referencias de estado del README y del plan antes de continuar. Se creó
  `/tmp/mda1-t08-venv` con CPython 3.12.3, las 27 dependencias fijadas y el
  proyecto editable; `pip check` no detectó incompatibilidades. No se añadieron
  dependencias ni se modificaron versiones.
- **Estado inicial:** la suite T01–T07 dio **384 passed en 4,80 s**. La ausencia
  inicial de pytest y los fallos DNS del sandbox fueron bloqueos del entorno,
  resueltos antes de RED mediante el entorno aislado y descargas autorizadas.
  El intento de la suite dentro del sandbox terminó por timeout; no acredita
  validación funcional. Las ejecuciones HTTP exitosas se hicieron fuera de él
  con autorización, por el bloqueo conocido de `TestClient`.
- **RED y su límite:** los **27 casos nuevos fallaron en 0,78 s** por HTTP 405:
  existía POST, pero faltaba GET en `/tickets`. Comprenden 15 casos de acceso,
  frontera de vencimiento y revocación, 6 de roles/creadores, 3 de colección
  vacía y 3 de orden. La suite completa dio **27 failed, 384 passed en 4,91 s**.
  Sin errores de colección ni omisiones. El rojo demuestra la ausencia de la
  integración; las aserciones posteriores de contenido, orden y rechazo sin SQL
  se alcanzaron en GREEN.
- **GREEN:** T08 dio **27 passed en 1,60 s** y la suite completa T01–T08 dio
  **411 passed en 5,83 s**, con advertencias tratadas como errores y sin
  omisiones. SHA-256 confirmó que las pruebas aprobadas se conservaron.
  Solo `app/main.py` y `app/tickets.py` cambiaron entre los 40 archivos previos
  de aplicación, migraciones y pruebas; los componentes anteriores permanecen
  intactos. `git diff --check` no detectó errores de formato.
- **Comprobaciones complementarias:** un script temporal verificó por HTTP
  503 sin configuración de autenticación, 503 sin configuración de persistencia
  y 500 por una base SQLite sintética sin esquema, sin mocks de persistencia.
  También verificó OpenAPI: `TicketList`, errores comunes y ausencia de parámetros
  de paginación/filtros. Esos tres casos no se suman al conteo de pytest.
- **Revisión y cierre:** el usuario aprobó RED antes de GREEN y, tras revisar
  GREEN, pidió que T08 quedara completada en toda la documentación. Este cierre
  actualiza tasks.md, el estado y avance del plan, README, spec y backlog, sin
  cambiar requisitos funcionales ni decisiones técnicas. Se conservan los cierres
  históricos. T09–T16 y el cierre completo de MDA-1 siguen pendientes; no se
  marca la casilla de la fase. No se repitió pytest por cambios exclusivamente
  documentales. No se ejecutaron operaciones de staging ni commit.
- **Límites:** SQLite temporal y datos/credenciales sintéticos. Paginación en
  T09; filtros, búsqueda y combinaciones en T10–T13; verificación integral de
  logs en T14; PostgreSQL/Docker y sus diferencias reales en T15.

Comandos ejecutados para preparar el entorno y validar T08:

```bash
python3.12 -m venv /tmp/mda1-t08-venv
/tmp/mda1-t08-venv/bin/python -m pip install --no-cache-dir -r requirements-test.txt
/tmp/mda1-t08-venv/bin/python -m pip install --no-cache-dir -c requirements-test.txt -e '.[test]'
/tmp/mda1-t08-venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t08-venv/bin/python -m pytest tests/test_r01_t08_list_access.py tests/test_r04_t08_list_http.py tests/test_r18_t08_list_order.py -q --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t08-venv/bin/python -m pytest -q --tb=no -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t08-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 15s /tmp/mda1-t08-venv/bin/python /tmp/mda1-t08-extra-checks.py
sha256sum -c /tmp/mda1-t08-red-tests.sha256
sha256sum -c /tmp/mda1-t08-green.sha256
```

Las pruebas pytest quedan en el repositorio. El script complementario, las
huellas y los diffs de revisión son artefactos temporales de esta sesión.

## Cierre de T09 · 10/12/2026

- **Alcance:** paginación de `GET /tickets` mediante `page` entero desde 1 y
  `page_size` entero de 1 a 100, con defaults independientes 1 y 20. Conserva
  fecha descendente e ID ascendente en empate, el total previo a paginar y los
  campos completos. Una página posterior a la última devuelve 200, lista vacía
  y total conservado; una colección vacía conserva total cero. Integra la parte
  sin filtros de R13 y R18–R23/R25; la integración con filtros y búsqueda sigue
  prevista en T10–T13. Incluye regresión de R1 y R4 sobre solicitudes paginadas.
- **Implementación:** solo `app/tickets.py` entre los archivos previos.
  FastAPI valida los parámetros y usa el error común 422 identificando cada
  parámetro inválido; la autenticación sigue precediendo a esa validación y a
  cualquier SQL. SQLAlchemy cuenta antes de paginar y aplica `OFFSET`/`LIMIT`
  después del orden estable. Si el desplazamiento alcanza o supera el total,
  devuelve la página vacía sin enviarlo al motor; así admite páginas enteras
  positivas muy grandes sin desbordar el rango entero de SQLite. Reutiliza
  autenticación, permisos, modelo, esquemas y manejo de errores aprobados.
  Concreta D1–D3, D6, la paginación de D7 y D10–D11, sin dependencias nuevas.
- **Estado inicial:** rama `MDA-1-tickets`, HEAD `a851277`, árbol limpio e índice
  sin cambios preparados. P0 y T01–T08 verificadas mediante cierres, código y
  pruebas. Se verificó la disponibilidad del entorno `/tmp/mda1-t08-venv`,
  CPython 3.12.3; `pip check` no detectó incompatibilidades. La suite inicial
  dio **411 passed en 5,64 s**. Se registraron huellas de los 53 archivos
  versionados y del índice para controlar el alcance y preservar cambios ajenos.
- **RED:** 65 casos nuevos en cuatro archivos de pruebas y una ayuda sintética
  de T09. Dataset aislado de 125 tickets, cinco minutos con 25 tickets cada uno,
  IDs insertados en orden inverso y empates que cruzan páginas. Resultado:
  **46 failed, 19 passed en 2,34 s**. Fallaron 26 casos de defaults, tamaños y
  navegación porque el listado devolvía los 125 tickets; 16 casos de parámetros
  inválidos porque recibían 200 en lugar de 422; y 4 páginas posteriores porque
  recibían tickets. Los 16 casos de autenticación y los 3 de colección vacía ya
  pasaban y se conservan como regresión. La suite completa dio
  **46 failed, 430 passed en 7,13 s**, sin errores de colección ni omisiones;
  los 411 casos anteriores permanecieron verdes.
- **GREEN:** T09 dio **65 passed en 2,03 s** y la suite completa T01–T09,
  **476 passed en 7,09 s**, con advertencias tratadas como errores y sin
  omisiones. Se verificaron tamaños 1/100 e intermedio, defaults independientes,
  navegación de las siete páginas del conjunto de 125, orden estable sin
  repeticiones ni omisiones, última página parcial, página posterior y número
  de página muy grande, total conservado, errores comunes sin SQL y precedencia
  de autenticación con tokens ausentes, inválidos, vencidos y revocados.
- **Validaciones complementarias:** OpenAPI verificado estáticamente con
  parámetros de tipo entero, defaults 1/20, mínimo de página 1, tamaño de 1 a
  100 y modelos `TicketList`/`ValidationErrors`. SHA-256 confirmó que los cinco
  archivos de pruebas y ayudas aprobados se conservaron durante GREEN. Los
  demás archivos previos permanecen intactos. `git diff --check` sin errores.
- **Revisión y cierre:** el usuario aprobó RED antes de GREEN, luego la
  implementación y la actualización documental. Se marca exclusivamente T09
  y se sincroniza su avance en README, plan, estado del spec y backlog, sin
  modificar requisitos funcionales ni decisiones técnicas. T10–T16 y el cierre
  de MDA-1 siguen pendientes; la casilla de la fase permanece abierta. El índice
  se conserva vacío y no se ejecutaron staging, commit ni push. No se repitieron
  pruebas por cambios exclusivamente documentales.
- **Entorno y límites:** HTTP real, SQLite temporal y datos/credenciales
  sintéticos, con relojes controlados. Las pruebas HTTP se ejecutaron fuera del
  sandbox con autorización por el bloqueo conocido de `TestClient`. No se
  validaron PostgreSQL ni Docker, previstos en T15. R23 sigue pendiente de sus
  integraciones de prioridad y fechas en T10/T11, y el total con filtros y
  búsqueda se verifica en T13; la verificación integral de logs sigue en T14.

Comandos ejecutados con el entorno temporal verificado:

```bash
/tmp/mda1-t08-venv/bin/python --version
/tmp/mda1-t08-venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t08-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t08-venv/bin/python -m pytest tests/test_r01_t09_pagination_access.py tests/test_r13_t09_pagination.py tests/test_r23_t09_pagination_validation.py tests/test_r25_t09_empty_pages.py -q --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t08-venv/bin/python -m pytest -q --tb=no -p no:cacheprovider -W error --junitxml=/tmp/mda1-t09-red-suite.xml
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t08-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t09-green-suite.xml
sha256sum -c /tmp/mda1-t09-red-tests.sha256
sha256sum -c /tmp/mda1-t09-green.sha256
```

Las pruebas quedan en el repositorio. Los informes XML, las huellas y los diffs
de revisión son artefactos temporales de esta sesión.

## Cierre de T10 · 10/12/2026

- **Alcance:** filtros individuales opcionales de `GET /tickets`: `cliente` y
  `categoria` por subcadena sin distinguir mayúsculas Unicode, y `prioridad`
  por uno de los cuatro valores exactos admitidos. Integra R14 y la parte de
  R23 correspondiente a filtros vacíos y prioridad inválida. Incluye regresión
  de acceso para los tres roles, autenticación antes de validar o consultar,
  orden, paginación y total previo a paginar sobre cada filtro individual.
  Las fechas, la búsqueda en título/descripción y las combinaciones de filtros
  siguen previstas en T11–T13.
- **Contrato y ajuste aprobados:** omitir cualquiera de los tres filtros no
  aplica esa condición; enviarlo vacío o compuesto solo por espacios produce
  422 con el parámetro identificado. Los textos no vacíos se conservan sin
  recortar. El usuario aprobó reemplazar las columnas auxiliares de D8 por
  transformación durante la consulta mediante `casefold()`, sin quitar acentos
  ni duplicar datos. Antes de RED se actualizaron D8 y el contrato del plan,
  las reglas de filtros y R23 del spec con estos acuerdos. Esa aprobación no
  se tomó como autorización de GREEN; el usuario aprobó RED por separado.
- **Implementación:** nuevo `app/filters.py` para registrar `unicode_casefold`
  en cada conexión SQLite y construir las condiciones parametrizadas de los
  campos. `app/main.py` registra la función al crear el motor de la instancia.
  `app/tickets.py` valida los filtros, aplica las mismas condiciones SQL al
  conteo y a la selección, y conserva el orden y la paginación de T09. SQLite
  usa `instr` sobre los dos operandos transformados; PostgreSQL compila
  `strpos` con `casefold` y collation `pg_unicode_fast`, según D8 actualizado.
  Por eso `%`, `_`, barras y texto similar a SQL se buscan literalmente.
  Sin dependencias nuevas ni cambios al modelo, las migraciones, los esquemas,
  la autenticación o la política de permisos.
- **Estado inicial:** rama `MDA-1-tickets`, HEAD `2ffef2b`. Había nueve archivos
  ajenos en staging del harness y documentación; se preservaron íntegros.
  T09 verificada en el checklist, su cierre y el código. Se reutilizó el
  entorno `/tmp/mda1-t03-venv`, CPython 3.12.3, con dependencias fijadas y
  `pip check` sin incompatibilidades. La suite inicial dio **476 passed en
  10,22 s**. El intento dentro del sandbox terminó por timeout en `TestClient`;
  fue un bloqueo de entorno y no se usó como evidencia funcional.
- **RED:** 111 casos nuevos en tres archivos de pruebas y una ayuda sintética.
  Resultado de T10: **84 failed, 27 passed en 5,14 s**. Fallaron 30 casos de
  selección por campos y roles, 20 de Unicode/caracteres literales, 3 de
  consultas sin coincidencias y 9 de paginación filtrada por recibir el total
  sin filtrar; 22 de validación recibían 200 en lugar de 422. Los 24 casos de
  autenticación y los 3 de filtros omitidos ya pasaban y se conservan como
  regresión. La suite completa dio **84 failed, 503 passed en 11,73 s**, con
  las 476 pruebas anteriores verdes y sin errores de colección ni omisiones.
  Las aserciones posteriores a cada fallo de total o estado HTTP se alcanzaron
  en GREEN; no se presentaron como verificadas durante RED.
- **GREEN:** T10 dio **111 passed en 5,08 s** y la suite completa T01–T10,
  **587 passed en 11,68 s**, con advertencias tratadas como errores y sin
  omisiones. Comprueba subcadenas, igualdad exacta de prioridad, distractores
  en otros campos, Unicode (`Ñ`, acentos, `ß`, sigma), caracteres literales,
  espacios significativos, originales intactos, reinicio de la aplicación,
  resultados vacíos, orden, total filtrado y páginas posteriores. Los filtros
  inválidos se rechazan sin SQL incluso sobre una colección vacía; tokens
  ausentes, inválidos, vencidos o revocados reciben 401 antes de validar filtros.
- **Comprobaciones complementarias:** OpenAPI declara los tres filtros como
  opcionales y las cuatro prioridades admitidas. Se verificó la función SQLite
  en dos conexiones distintas y al reconectar después de descartar el pool.
  Conteo y selección se compilaron para PostgreSQL con la misma condición y
  valores enlazados, sin conexión real al motor. Un primer check temporal de
  compilación no contemplaba el cast `::VARCHAR` de SQLAlchemy; se corrigió
  ese check tras inspeccionar el SQL, sin alterar aplicación ni tests aprobados.
  Estas comprobaciones no agregan casos al conteo de pytest.
- **Integridad y revisión:** SHA-256 confirmó que los cuatro archivos de
  pruebas y ayudas permanecieron idénticos a RED. Durante GREEN solo cambiaron
  `app/main.py` y `app/tickets.py` entre los archivos previos y se agregó
  `app/filters.py`. El usuario aprobó la implementación antes de este cierre;
  se verificó nuevamente que código, pruebas y contrato documental coincidieran
  con lo aprobado. `git diff --check` sin errores. En el cierre solo cambia
  este archivo: estado actual, casilla T10 y evidencia, conservando todos los
  cierres anteriores. No se repitieron tests por estos cambios documentales.
- **Entorno y límites:** HTTP local y SQLite temporal, datos y credenciales
  exclusivamente sintéticos, relojes controlados. Las ejecuciones HTTP se
  realizaron fuera del sandbox con autorización por el bloqueo de `TestClient`.
  PostgreSQL y Docker no se ejecutaron: su validación real sigue en T15,
  incluida la versión compatible (18 o posterior, UTF-8) y las diferencias de
  versiones Unicode entre Python y PostgreSQL. No se midió rendimiento. R23
  conserva pendiente su parte de fechas en T11; combinaciones y búsqueda en
  T12/T13, y verificación integral de logs en T14. T11–T16 y el cierre de MDA-1
  permanecen pendientes; no se marca la casilla de la fase ni se inicia T11.
  Los cambios propios quedan sin staging ni commit, preservando el índice ajeno.

Comandos ejecutados en la sesión; las pruebas HTTP completas se corrieron
fuera del sandbox con autorización:

```bash
/tmp/mda1-t03-venv/bin/python --version
/tmp/mda1-t03-venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t03-venv/bin/python -m pytest tests/test_r14_t10_field_filters.py tests/test_r23_t10_filter_validation.py tests/test_r01_t10_filter_access.py --collect-only -q -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest tests/test_r14_t10_field_filters.py tests/test_r23_t10_filter_validation.py tests/test_r01_t10_filter_access.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t10-red-targeted.xml
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest -q --tb=no -p no:cacheprovider -W error --junitxml=/tmp/mda1-t10-red-suite.xml
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest tests/test_r14_t10_field_filters.py tests/test_r23_t10_filter_validation.py tests/test_r01_t10_filter_access.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t10-green-targeted.xml
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t10-green-suite.xml
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /tmp/mda1-t03-venv/bin/python /tmp/mda1-t10-extra-checks.py
git diff --check
```

Los cuatro comandos pytest con informe XML guardaron también su salida en
`/tmp/mda1-t10-{red,green}-{targeted,suite}.log`. Las pruebas quedan en el
repositorio; el script complementario, los informes, las huellas SHA-256 y los
diffs de revisión son artefactos temporales de esta sesión. Los manifiestos
`/tmp/mda1-t10-initial-sha256.json`, `/tmp/mda1-t10-red-tests-sha256.json` y
`/tmp/mda1-t10-green-sha256.json` se verificaron mediante scripts Python que
compararon archivos y la huella del diff staged, usando Git solo de lectura.

## Cierre de T11 · 11/12/2026

- **Alcance y contrato aprobados:** filtros opcionales `desde` y `hasta` de
  `GET /tickets`, en fecha y hora ISO 8601 con zona explícita. Se convierten a
  `America/Argentina/Buenos_Aires` y se normalizan al inicio del minuto antes
  de comparar y filtrar. Extremos inclusivos e independientes; omitir ambos
  conserva el listado sin restricción temporal. Vacíos, solo espacios, fechas
  inválidas o sin zona producen 422 identificando el parámetro; el rango
  invertido después de normalizar identifica `hasta`. Segundos invertidos
  dentro del mismo minuto normalizado constituyen un rango válido. Integra
  R15 y la parte de fechas de R23, con regresión de R6, acceso, orden,
  paginación y total sobre el filtro temporal.
- **Implementación:** solo `app/tickets.py` entre los archivos previos de
  aplicación. Valida y normaliza los extremos con Pydantic antes de consultar
  persistencia y después de autenticar. Agrega comparaciones SQL parametrizadas
  `>=` y `<=` a la lista de condiciones compartida por conteo y selección.
  Reutiliza `TicketDateTime` para enlazar los instantes en UTC, el orden estable,
  la paginación y los errores comunes. Sin dependencias nuevas ni cambios al
  modelo, migraciones, esquemas, autenticación, permisos o filtros de T10.
- **Estado inicial:** rama `MDA-1-tickets`, HEAD `c158a6b`, índice vacío y
  archivos ajenos sin seguimiento en `.cursor/` y `docs/`, preservados.
  T10 verificada en su cierre, checklist y código. Entorno reutilizado
  `/tmp/mda1-t03-venv`, CPython 3.12.3; `pip check` sin incompatibilidades.
  Suite inicial: **587 passed en 9,51 s**. El intento dentro del sandbox
  agotó 30 segundos por el bloqueo conocido de `TestClient`; fue un problema
  de entorno y no evidencia funcional. Las ejecuciones HTTP exitosas se
  realizaron fuera del sandbox con autorización.
- **RED:** 84 casos nuevos en tres archivos de pruebas y una ayuda sintética.
  Resultado T11: **65 failed, 19 passed en 3,61 s**. Fallaron 34 casos de
  selección temporal por recibir el total sin filtrar y 31 de validación por
  recibir 200 en lugar de 422. Los 16 casos de autenticación y los 3 de fechas
  omitidas ya pasaban y se conservaron como regresión. Suite completa:
  **65 failed, 606 passed en 12,94 s**, con las 587 pruebas anteriores verdes,
  sin errores de colección ni omisiones. Las aserciones posteriores al primer
  fallo de total o estado HTTP se alcanzaron en GREEN; no se atribuyen a RED.
- **GREEN:** T11 dio **84 passed en 2,89 s**; suite completa T01–T11,
  **671 passed en 12,13 s**, con advertencias tratadas como errores y sin
  omisiones. Verifica ambos límites, límites independientes, igualdad de
  extremos, cambios de día, UTC y otros offsets, segundos/microsegundos y
  normalización anterior a comparar el rango. Incluye creación HTTP en
  medianoche argentina y comprobación del almacenamiento UTC equivalente,
  empates por ID, paginación y páginas posteriores, total filtrado, consultas
  sin coincidencias, errores sin SQL incluso sobre colección vacía y
  autenticación previa con tokens ausentes, inválidos, vencidos y revocados.
- **Comprobaciones complementarias:** OpenAPI declara `desde` y `hasta`
  opcionales como strings `date-time`, conservando `TicketList` y
  `ValidationErrors`. Un script por stdin comprobó compilación de conteo y
  selección con condiciones inclusivas comunes y parámetros enlazados para
  SQLite y PostgreSQL, además de la conversión UTC del tipo existente, sin
  conexión real a PostgreSQL. No agrega casos al conteo de pytest.
- **Integridad, revisión y documentación:** SHA-256 confirmó que los cuatro
  archivos de pruebas y ayudas aprobados permanecieron intactos desde RED.
  El usuario aprobó el contrato antes de RED, luego GREEN y finalmente la
  implementación. Antes del cierre se verificó nuevamente la integridad del
  código y las pruebas aprobados. El único cambio posterior a GREEN fue la
  limpieza autorizada de dos frases de aprobación de etapas en `plan.md`;
  los contratos técnicos se conservaron. El spec y el plan contienen el
  contrato de fechas aprobado. Este cierre solo modifica `tasks.md`: avance,
  casilla T11 y evidencia, preservando los cierres históricos. `git diff --check`
  sin errores. No se repiten tests por cambios exclusivamente documentales.
- **Límites y estado final:** HTTP local, SQLite temporal, datos y credenciales
  sintéticos y relojes controlados. PostgreSQL y Docker siguen pendientes de
  ejecución real en T15; combinaciones de fechas con filtros de campos y
  búsqueda, en T13; confidencialidad integral de logs, en T14. Se detectaron
  referencias de avance anteriores a T10 en README, encabezados de spec/plan
  y backlog; no se modifican en este cierre. T12–T16 y el cierre de MDA-1
  permanecen pendientes; no se inicia T12 ni se marca la casilla del backlog.
  Cambios propios sin staging ni commit, con índice y archivos ajenos intactos.

Comandos ejecutados para preparar y validar T11; las ejecuciones HTTP se
hicieron fuera del sandbox con autorización tras el timeout inicial:

```bash
/tmp/mda1-t03-venv/bin/python --version
/tmp/mda1-t03-venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t11-baseline.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t03-venv/bin/python -m pytest tests/test_r15_t11_date_filters.py tests/test_r23_t11_date_validation.py tests/test_r01_t11_date_access.py --collect-only -q -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest tests/test_r15_t11_date_filters.py tests/test_r23_t11_date_validation.py tests/test_r01_t11_date_access.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t11-red-targeted.xml
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest -q --tb=no -p no:cacheprovider -W error --junitxml=/tmp/mda1-t11-red-suite.xml
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest tests/test_r15_t11_date_filters.py tests/test_r23_t11_date_validation.py tests/test_r01_t11_date_access.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t11-green-targeted.xml
PYTHONDONTWRITEBYTECODE=1 timeout 30s /tmp/mda1-t03-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t11-green-suite.xml
git diff --check
```

Las cuatro ejecuciones RED/GREEN guardaron su salida en
`/tmp/mda1-t11-{red,green}-{targeted,suite}.log`. Las pruebas permanecen en el
repositorio. Los informes XML, las huellas SHA-256 y los diffs de revisión son
artefactos temporales de esta sesión; sus manifiestos se verificaron mediante
scripts Python y Git de solo lectura. Los comandos anteriores omiten únicamente
la redirección de salida a esos logs para facilitar su lectura.

## Cierre de T12 · 11/12/2026

- **Alcance y contrato aprobados:** búsqueda parcial sin distinguir mayúsculas
  en título o descripción mediante el parámetro opcional `q` de `GET /tickets`.
  Omitirlo no restringe por texto; vacío o compuesto solo por espacios produce
  422 indicando `q`, después de autenticar y antes de consultar persistencia.
  El texto válido conserva sus espacios. El usuario acordó aplicar la misma
  regla de cliente/categoría antes de RED; el contrato se incorporó al spec,
  incluido R23, y al plan. Cubre R16, R22 y la validación de `q` de R23, con
  regresión de acceso para los tres roles y credenciales rechazadas.
- **Implementación:** agrega `text_search_condition` en `app/filters.py` y
  conecta `q` en `app/tickets.py`, reutilizando la validación `FilterText`.
  Aplica D8 a ambos operandos: `unicode_casefold`/`instr` en SQLite y
  `casefold`/`strpos` con `pg_unicode_fast` en PostgreSQL. Una condición O
  sobre título y descripción conserva una sola fila por ticket y se agrega
  a las condiciones compartidas por conteo y selección. Los caracteres `%`,
  `_`, barra inversa y texto similar a SQL se buscan literalmente mediante
  parámetros enlazados. Sin dependencias nuevas, cambios de modelo o migración,
  ni modificaciones al comportamiento previo de filtros o autenticación.
- **Estado inicial y entorno:** rama `MDA-1-tickets`, árbol limpio e índice
  vacío. T11 y su cadena de dependencias comprobadas contra cierres, código y
  pruebas. Los entornos temporales anteriores ya no existían; solo había
  Python 3.10 sin pip/pytest. El usuario autorizó preparar `/tmp`: se creó
  `/tmp/mda1-t12-venv` con CPython 3.12.16 y las 27 versiones fijadas en
  `requirements-test.txt`, verificadas por metadatos y `pip check` sin
  incompatibilidades. Suite inicial: **671 passed en 13,82 s**. El intento
  dentro del sandbox agotó 30 segundos por el bloqueo conocido de `TestClient`;
  ese timeout no se usó como evidencia funcional. Las ejecuciones HTTP
  exitosas se realizaron fuera del sandbox con autorización.
- **RED:** 79 casos nuevos en cuatro archivos de pruebas y una ayuda sintética.
  Resultado T12: **61 failed, 18 passed en 2,52 s**. Fallaron 51 casos por
  recibir el total sin filtrar al ignorarse `q` y 10 de validación por recibir
  200 en lugar de 422. Los 12 casos de autenticación, tres de búsqueda omitida
  y tres de colección vacía ya pasaban y se conservaron como regresión. Suite
  completa: **61 failed, 689 passed en 15,66 s**, con los 671 casos anteriores
  verdes y sin errores de colección ni omisiones. Las aserciones posteriores
  al primer fallo de total o estado HTTP se alcanzaron en GREEN.
- **GREEN:** T12 dio **79 passed en 3,00 s**; suite completa T01–T12,
  **750 passed en 15,22 s**, con advertencias tratadas como errores y sin
  omisiones. Verifica coincidencias solo en título, solo en descripción y en
  ambos sin duplicados, distractores en cliente/categoría, Unicode y acentos,
  `ß`/`SS`, sigma, emoji, caracteres literales y espacios significativos.
  Incluye búsqueda al final de una descripción de 32.767 caracteres, reinicio
  de aplicación, ausencia de coincidencias, colección vacía, validación sin
  SQL y autenticación previa con tokens ausentes, inválidos, vencidos o revocados.
- **Comprobaciones complementarias e integridad:** OpenAPI declara `q`
  opcional y textual, conservando `TicketList` y `ValidationErrors`. Un script
  por stdin verificó compilación de conteo y selección con condiciones O
  idénticas y valores enlazados para SQLite y PostgreSQL, sin conexión real
  a PostgreSQL. SHA-256 confirmó que los cinco archivos de pruebas y ayudas
  permanecieron intactos desde RED; una comparación AST confirmó que las
  funciones previas de filtros y los demás handlers se conservaron. Estas
  comprobaciones no agregan casos al conteo de pytest.
- **Revisión, cierre y límites:** el usuario aprobó el contrato, RED antes de
  GREEN y la implementación antes de este cierre. Se verificaron nuevamente
  las huellas de código, pruebas y documentos aprobados. Este cierre modifica
  solo `tasks.md`: avance, casilla T12, trazabilidad de R23 y evidencias.
  `git diff --check` sin errores; no se repiten tests por cambios exclusivamente
  documentales. Solo datos sintéticos, HTTP local y SQLite temporal. Las
  combinaciones de filtros y búsqueda y la paginación conjunta quedan en T13;
  logs integrales en T14 y ejecución real de PostgreSQL/Docker en T15.
  Las referencias de avance antiguas de README, encabezados de spec/plan y
  backlog siguen pendientes de sincronización, como se registró en T11.
  T13–T16 y el cierre de MDA-1 permanecen pendientes. Cambios sin staging ni
  commit y con el índice vacío; solo se ejecutaron operaciones Git de lectura.

Comandos de pruebas ejecutados con el entorno temporal de T12; las ejecuciones
HTTP se realizaron fuera del sandbox con autorización:

```bash
/tmp/mda1-t12-venv/bin/python --version
/tmp/mda1-t12-venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 45s /tmp/mda1-t12-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t12-baseline.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t12-venv/bin/python -m pytest tests/test_r16_t12_text_search.py tests/test_r22_t12_search_no_matches.py tests/test_r23_t12_search_validation.py tests/test_r01_t12_search_access.py --collect-only -q -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 timeout 45s /tmp/mda1-t12-venv/bin/python -m pytest tests/test_r16_t12_text_search.py tests/test_r22_t12_search_no_matches.py tests/test_r23_t12_search_validation.py tests/test_r01_t12_search_access.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t12-red-targeted.xml
PYTHONDONTWRITEBYTECODE=1 timeout 45s /tmp/mda1-t12-venv/bin/python -m pytest -q --tb=no -p no:cacheprovider -W error --junitxml=/tmp/mda1-t12-red-suite.xml
PYTHONDONTWRITEBYTECODE=1 timeout 45s /tmp/mda1-t12-venv/bin/python -m pytest tests/test_r16_t12_text_search.py tests/test_r22_t12_search_no_matches.py tests/test_r23_t12_search_validation.py tests/test_r01_t12_search_access.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t12-green-targeted.xml
PYTHONDONTWRITEBYTECODE=1 timeout 45s /tmp/mda1-t12-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t12-green-suite.xml
git diff --check
```

Las cuatro ejecuciones RED/GREEN guardaron su salida en
`/tmp/mda1-t12-{red,green}-{targeted,suite}.log`. Las pruebas permanecen en el
repositorio. Los informes XML, las huellas SHA-256 y los diffs son artefactos
temporales; los manifiestos `/tmp/mda1-t12-red-tests-sha256.json` y
`/tmp/mda1-t12-green-sha256.json` se verificaron mediante Python y Git de solo
lectura. Los comandos anteriores omiten la redirección de salida a los logs.

## Cierre de T13 · 14/12/2026

- **Alcance:** verificación conjunta de los filtros de cliente, categoría,
  prioridad y extremos de fecha con la búsqueda `q` de `GET /tickets`.
  Completa la evidencia de R4, R13–R23 y R25 sobre SQLite, con regresión de
  autenticación R1. Los filtros se combinan con Y y la coincidencia en título
  o descripción conserva su O agrupado; conteo y selección usan las mismas
  condiciones. Orden y paginación se aplican al conjunto filtrado.
- **Implementación existente:** el código aprobado de T10–T12 ya satisface
  esta integración. `app/tickets.py` construye una única lista `conditions`,
  compartida por las dos consultas SQL; `app/filters.py` agrupa los textos
  mediante O. El total se calcula antes de paginar, el orden es fecha
  descendente e ID ascendente en empate y una página posterior conserva el
  total filtrado, incluso con un número de página muy grande. No fue necesario
  modificar producción, migraciones, dependencias ni pruebas anteriores.
- **Inspección, dependencias y entorno:** rama `MDA-1-tickets`, HEAD
  `29b55f9`, árbol inicialmente limpio e índice vacío. P0 y T01–T12 se
  verificaron contra checklist, cierres aprobados, implementación y pruebas.
  Se preparó `/tmp/mda1-t13-venv` con CPython 3.12.3; las 27 versiones de
  `requirements-test.txt` coinciden con sus metadatos y `pip check` no detectó
  incompatibilidades. La descarga requirió autorización tras el fallo DNS del
  sandbox. La suite inicial dio **750 passed en 23,14 s**. El intento dentro
  del sandbox agotó 30 segundos por el bloqueo de `TestClient`; ese timeout
  no acredita un fallo funcional. Las ejecuciones HTTP válidas se realizaron
  fuera del sandbox con autorización, usando SQLite temporal y datos sintéticos.
- **Sincronización documental autorizada:** antes de escribir las pruebas,
  el usuario autorizó actualizar a T01–T12 las referencias de avance de README,
  backlog y encabezados de spec/plan que aún indicaban T01–T09. Se ajustaron
  también el resumen de funcionalidades y el conteo del README a los 750
  casos aprobados. No se cambiaron requisitos funcionales ni decisiones técnicas.
  Esos cuatro documentos conservan ese estado previo a este cierre; la
  actualización a T01–T13 de este cierre se limita a `tasks.md`.
- **Fase inicial de pruebas y límite de RED:** se agregaron **107 casos** en
  cuatro archivos `tests/test_rNN_t13_*.py` y la ayuda `tests/t13_support.py`.
  La colección dio **107 tests collected en 0,92 s**. La primera ejecución
  dio **107 passed en 5,91 s** y la suite completa, **857 passed en 29,74 s**.
  No apareció un fallo funcional válido para RED: los casos se registran como
  regresión del comportamiento existente, sin fabricar un fallo ni atribuir
  un ciclo rojo/verde nuevo a esta tarea. El usuario aprobó las pruebas antes
  de avanzar a GREEN según la excepción prevista por la skill para conductas
  que ya funcionan.
- **Cobertura de las pruebas nuevas:** 57 combinaciones de dos a seis
  parámetros con pertenencias y orden esperados independientes de los filtros
  productivos. Incluyen distractores que incumplen cada condición, texto solo
  en título, solo en descripción y en ambos sin duplicados. Se verifican los
  tres roles, incluido un ticket creado por otro usuario; fechas inclusivas,
  equivalencia de zonas y normalización al minuto; Unicode, espacios
  significativos y caracteres literales. Un conjunto de 125 tickets tiene
  45 coincidencias, con empates entre páginas: comprueba defaults, tamaños
  1/100 e intermedio, última página parcial, navegación sin duplicados u
  omisiones, reinicio de aplicación y total filtrado en páginas posteriores.
  Incluye consultas conjuntas sin coincidencias y colección vacía, errores
  de uno o varios parámetros sin SQL y credenciales ausentes, inválidas,
  vencidas o revocadas antes de validar o consultar persistencia.
- **GREEN:** tras la aprobación, T13 dio **107 passed en 5,50 s** y la suite
  completa T01–T13, **857 passed en 29,35 s**, con advertencias tratadas como
  errores y sin omisiones ni errores de colección. Se contrastó la integración
  con D7, D8 y D10: HTTP y SQLite reales, sin bypass de autorización ni mocks
  de persistencia; solo relojes y configuración sintéticos/controlados.
- **Integridad, revisión y cierre:** las huellas SHA-256 confirmaron que los
  cinco archivos nuevos y los cuatro documentos autorizados permanecieron
  intactos entre la revisión de pruebas y GREEN; el diff de ambas fases fue
  idéntico. Antes del cierre se verificaron nuevamente los 75 archivos del
  manifiesto GREEN, incluidos aplicación, migraciones, dependencias y pruebas
  previas. El usuario aprobó GREEN y autorizó continuar con el cierre. Este
  cierre solo modifica `tasks.md`: estado, casilla T13, trazabilidad y evidencia,
  conservando los cierres históricos. No se repiten tests por cambios
  exclusivamente documentales. `git diff --check` sin errores; HEAD e índice
  permanecen intactos y los cambios propios quedan sin staging ni commit.
- **Límites y estado final:** la evidencia corresponde a HTTP local y SQLite
  temporal con datos y credenciales sintéticos. Logs integrales siguen en T14;
  PostgreSQL y Docker, incluidas diferencias reales de motor, en T15.
  T14–T16, la revisión humana de fase y el cierre de MDA-1 permanecen pendientes.
  No se inicia otra tarea ni se marca la casilla de la historia en el backlog.

Comandos de validación ejecutados con el entorno temporal de T13. Las pruebas
HTTP válidas se ejecutaron fuera del sandbox con autorización; el primer timeout
dentro del sandbox queda documentado como bloqueo de entorno:

```bash
python3.12 -m venv /tmp/mda1-t13-venv
/tmp/mda1-t13-venv/bin/python -m pip install --no-cache-dir -r requirements-test.txt
/tmp/mda1-t13-venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 timeout 45s /tmp/mda1-t13-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t13-baseline.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest tests/test_r17_t13_combined_conditions.py tests/test_r21_t13_filtered_pagination.py tests/test_r23_t13_combined_validation.py tests/test_r01_t13_combined_access.py --collect-only -q -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest tests/test_r17_t13_combined_conditions.py tests/test_r21_t13_filtered_pagination.py tests/test_r23_t13_combined_validation.py tests/test_r01_t13_combined_access.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t13-red-targeted.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t13-red-suite.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest tests/test_r17_t13_combined_conditions.py tests/test_r21_t13_filtered_pagination.py tests/test_r23_t13_combined_validation.py tests/test_r01_t13_combined_access.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t13-green-targeted.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t13-green-suite.xml
git diff --check
```

Las ejecuciones de las fases inicial y GREEN guardaron su salida en
`/tmp/mda1-t13-{red,green}-{targeted,suite}.log`; `red` identifica la fase
inicial y no implica que sus casos hayan fallado. Los comandos anteriores
omiten las redirecciones a esos logs y al de colección para facilitar su lectura.
Los manifiestos `/tmp/mda1-t13-red-sha256.json` y
`/tmp/mda1-t13-green-sha256.json`, los XML, los diffs y los informes de evidencia
son artefactos temporales de esta sesión. Las pruebas y este cierre permanecen
en el repositorio.

## Cierre de T14 · 14/12/2026

- **Alcance:** verificación de confidencialidad de logs de aplicación y
  persistencia en creación, detalle, listado y búsqueda sobre HTTP local y
  SQLite. Cubre R24 en esa integración, con regresión de R1, R2, R8–R10 y R23
  y comprobaciones complementarias de 404, resultados vacíos y página posterior.
  Se usan únicamente datos y credenciales sintéticos, con marcadores en
  descripción, autenticación, búsqueda y fallo controlado de persistencia.
- **Estado inicial y dependencias:** rama `MDA-1-tickets`, HEAD `c3b935c`,
  árbol limpio e índice vacío tras el commit de T13 realizado por el usuario.
  P0 y T01–T13 se comprobaron contra checklist, cierres, código y pruebas.
  Se reutilizó `/tmp/mda1-t13-venv` con CPython 3.12.3; las 27 versiones
  fijadas coinciden con sus metadatos y `pip check` no detectó incompatibilidades.
  Suite inicial: **857 passed en 30,59 s**. Las ejecuciones HTTP se realizaron
  fuera del sandbox con autorización por el bloqueo de `TestClient` constatado
  en tareas anteriores. Sin dependencias nuevas.
- **Documentación y flujo autorizados:** se sincronizaron inicialmente README,
  backlog y encabezados de spec/plan a T13, resolviendo el desfase registrado
  en su cierre. El usuario también solicitó actualizar la skill personal
  `implementar-tarea-mda1` para que cada cierre incluya toda la documentación
  del proyecto antes de proponer el commit. La copia instalada pasó
  `quick_validate.py`; conserva las aprobaciones de RED, GREEN y cierre y el
  uso de Git solo para inspección. Esa skill está fuera del repositorio y no
  forma parte del manifiesto Git de esta tarea.
- **Pruebas nuevas:** 119 casos en cuatro archivos `tests/test_r24_t14_*.py`
  y la ayuda `tests/t14_support.py`: 34 de éxitos/resultados vacíos, 34 de
  acceso denegado, 23 de validación y 28 de fallos/configuración/ausencia.
  Capturan logs durante cada operación, incluyendo mensajes, argumentos y
  excepciones formateadas. INFO y DEBUG se observan sin cambiar `echo` ni
  `hide_parameters`; los eventos SQL comprueban ejecución real sin exigir
  que la solución continúe emitiendo logs SQL. No se sustituyen permisos,
  handlers ni persistencia por mocks. El fallo controlado después del INSERT
  verifica rollback y conservación de los datos previos.
- **RED:** T14 dio **12 failed, 107 passed en 6,07 s**. Los doce fallos
  corresponden a detalle, listado, búsqueda y consulta conjunta para los tres
  roles cuando el logger de SQLAlchemy está en DEBUG. Las respuestas eran 200,
  el contenido era correcto y la base permanecía intacta; fallaba la aserción
  de confidencialidad porque un registro `Row (...)` contenía el marcador de
  descripción. `hide_parameters=True` ocultaba parámetros enlazados, pero no
  valores de filas leídas. No se introdujo una fuga artificial. Suite completa:
  **12 failed, 964 passed en 34,43 s**. Los XML confirmaron que los 857 casos
  anteriores seguían pasando, sin errores de colección ni casos omitidos.
- **Corrección mínima:** solo cambia `app/main.py` como código productivo.
  El motor usa `logging_name="mesa_de_ayuda"` y, antes de crearlo, se
  deshabilita el logger exacto `sqlalchemy.engine.Engine.mesa_de_ayuda`.
  Esto evita emitir consultas, parámetros y filas del motor de la API incluso
  cuando su logger padre está en DEBUG. Se conservan `echo=False` e
  `hide_parameters=True`; no se cambian handlers, consultas, autenticación,
  dependencias ni la configuración de los loggers padres u otros motores.
- **GREEN:** después de aprobar RED, T14 dio **119 passed en 4,93 s** y la
  suite completa T01–T14, **976 passed en 36,02 s**, con advertencias tratadas
  como errores y sin omisiones. Verifica éxitos 200/201, 401/403, 404, errores
  422 de cuerpo/ID/consulta, errores SQLite 500, rollback y configuración 503.
  Incluye JSON malformado, UTF-8 inválido, límites de texto, tokens ausentes,
  inválidos, vencidos o revocados, consultas sin coincidencias y página vacía
  con total conservado. Se preservan el contrato HTTP y los efectos esperados
  de cada operación mientras se comprueba la ausencia de marcadores en logs.
- **Comprobación complementaria de aislamiento:** un script temporal ejecutó
  dos lifespans reales y consultas SQLite con resultados correctos y sin
  registros del motor de la API. Un motor independiente mantuvo sus logs
  DEBUG, incluido su marcador sintético; el logger padre conservó su
  configuración. Esta comprobación no agrega casos a los 976 de pytest.
- **Integridad, aprobación y cierre:** las pruebas y los cuatro documentos
  autorizados permanecieron intactos por SHA-256 durante GREEN; entre los
  71 archivos previos del manifiesto base solo cambió `app/main.py`. El usuario
  aprobó las pruebas antes de GREEN y la implementación antes del cierre.
  Se verificaron los 80 archivos del manifiesto GREEN antes de editar.
  Este cierre marca solo T14, registra su evidencia y sincroniza README,
  backlog y resúmenes de spec/plan a T01–T14 y 976 pruebas. Los requisitos
  funcionales, las decisiones técnicas y los cierres históricos se conservan.
  No se repiten tests por cambios exclusivamente documentales.
  `git diff --check` sin errores; cambios sin staging ni commit, con HEAD e
  índice intactos. La documentación queda incluida en el manifiesto para el
  commit y la publicación que realiza el usuario.
- **Límites y estado final:** la evidencia corresponde a `TestClient`/ASGI,
  SQLite temporal y datos sintéticos. Los logs HTTPX/HTTPX2 pertenecen al
  cliente de pruebas y no se atribuyen al servidor. No se afirma ejecución
  del servidor desplegado, Docker ni PostgreSQL: su integración y verificación
  de logs siguen en T15. T15–T16, la revisión humana y el cierre de MDA-1
  siguen pendientes. No se inicia T15 ni se marca la casilla de la historia
  en el backlog.

Comandos ejecutados con el entorno temporal existente. Las pruebas HTTP se
realizaron fuera del sandbox con autorización:

```bash
/tmp/mda1-t13-venv/bin/python --version
/tmp/mda1-t13-venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t14-baseline.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest tests/test_r24_t14_success_logs.py tests/test_r24_t14_denial_logs.py tests/test_r24_t14_validation_logs.py tests/test_r24_t14_failure_logs.py --collect-only -q -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest tests/test_r24_t14_success_logs.py tests/test_r24_t14_denial_logs.py tests/test_r24_t14_validation_logs.py tests/test_r24_t14_failure_logs.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t14-red-targeted.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest -q --tb=no -p no:cacheprovider -W error --junitxml=/tmp/mda1-t14-red-suite.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest tests/test_r24_t14_success_logs.py tests/test_r24_t14_denial_logs.py tests/test_r24_t14_validation_logs.py tests/test_r24_t14_failure_logs.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t14-green-targeted.xml
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t13-venv/bin/python -m pytest -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t14-green-suite.xml
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /tmp/mda1-t13-venv/bin/python /tmp/mda1-t14-logger-isolation.py
git diff --check
```

Los comandos anteriores omiten la redirección de salida a los logs temporales.
Las ejecuciones finales RED/GREEN se conservan en
`/tmp/mda1-t14-{red,green}-{targeted,suite}.{log,xml}`. Los manifiestos
`/tmp/mda1-t14-baseline-sha256.json`, `/tmp/mda1-t14-red-sha256.json` y
`/tmp/mda1-t14-green-sha256.json`, el script de aislamiento y los diffs e
informes de evidencia son artefactos temporales de esta sesión. Los tests,
la corrección y la documentación de cierre permanecen en el repositorio.

## Cierre de T15 · 16/12/2026

- **Aprobación y alcance:** el usuario aprobó explícitamente la implementación
  presentada y su cierre después de aprobar RED y autorizar GREEN. Se marca
  únicamente T15. Quedan implementados Dockerfile/Compose para API/PostgreSQL,
  configuración externa, base sintética de pruebas separada, migración explícita
  y los contratos reales de persistencia, consultas, logs y credenciales.
  T16, la revisión humana de la fase y la casilla MDA-1 del backlog permanecen
  pendientes; este cierre no inicia otra tarea.
- **Punto de partida y decisiones autorizadas:** se partió del cierre de
  T14, HEAD `90bfa27`. La inspección
  previa a las pruebas detectó Unicode 15.0 en Python 3.12 frente a Unicode
  16.0 de PostgreSQL 18. El usuario autorizó Python 3.14, la constitución,
  D8, la configuración y el contrato de versión de T01. Se usan las funciones
  nativas de Python 3.14.11 y PostgreSQL 18.7 con `pg_unicode_fast`, sin tablas
  Unicode propias ni copias derivadas persistidas. Los pares U+1C89/U+1C8A y
  U+A7CB/U+0264 se verificaron en ambos sentidos y los cuatro campos buscables.
- **RED y su límite:** las 976 pruebas previas pasaron con Python 3.14 antes
  de escribir los 232 casos nuevos. Los 96 casos SQLite ya pasaban: son
  regresión, sin rojo artificial. Los 129 PostgreSQL se bloquearon por falta
  de conexión y los siete Compose por ausencia de sus archivos; esos errores
  de preparación no acreditaban criterios funcionales. Los contratos se
  ejecutaron después de autorizar GREEN. No hizo falta corregir lógica de
  filtros, esquemas, modelos, aplicación o migraciones de tareas anteriores.
- **Implementación aprobada:** imágenes oficiales por los digests registrados,
  API con UID 10001, `db` persistente, `db-test` en tmpfs independiente y puertos
  en loopback. Se añadieron psycopg/psycopg-binary 3.3.10, Uvicorn 0.58.0 y
  Click 8.5.1; las 27 versiones anteriores se conservaron y las 31 se
  comprobaron en host e imagen. Uvicorn omite el access log; PostgreSQL excluye
  sentencias, parámetros y contexto de error. Se conserva la protección del
  logger SQL de T14. El acceso al daemon se recuperó al usar el grupo Docker
  actualizado; `BUILD_NETWORK=host` resolvió el DNS de construcción en este
  entorno, con defecto `default` y sin alterar las redes de los servicios.
- **GREEN aprobado:** siete contratos Compose aprobados en **83,36 s**;
  **1201 casos SQLite/PostgreSQL aprobados dentro de la imagen en 47,50 s**;
  **1208 casos aprobados en el host contra PostgreSQL Docker en 107,72 s**,
  sin exclusiones, skips, errores ni fallos de aserción en la selección
  completa. Se verificaron Unicode 16.0, UTF-8, migración desde vacío y
  repetición sin pérdida, consultas y paginación, persistencia tras reinicio,
  conservación de vigencia, revocación/reemplazo, fallos cerrados y logs con
  rollback. Las cuatro comprobaciones nativas complementarias no se suman a
  pytest. Los contenedores, redes y volúmenes temporales se limpiaron; el
  PostgreSQL nativo de diagnóstico quedó detenido.
- **Integridad y documentación:** los 91 archivos del manifiesto GREEN
  coincidían al recibir la aprobación. Este cierre solo cambia documentación:
  estado y casilla T15, este registro y referencias vigentes de README,
  backlog y encabezados/estado del spec y plan. No altera requisitos
  funcionales, decisiones técnicas, pruebas, implementación ni cierres
  históricos T01–T14. Los comandos, resultados y límites detallados de RED y
  GREEN permanecen en sus secciones anteriores. No se repiten pruebas por
  estas actualizaciones documentales. `git diff --check` correcto, HEAD e
  índice intactos y cambios propios sin staging ni commit.
- **Límites:** evidencia de Linux x86_64, Docker 29.10.2, Compose 5.8.1,
  datos y credenciales exclusivamente sintéticos y el conjunto de versiones
  fijado. No se afirma compatibilidad con otros sistemas ni rendimiento de
  búsquedas. La revisión de trazabilidad y el cierre de la fase corresponden
  a T16 y a la posterior revisión humana.
- **Archivos nuevos (9):** `Dockerfile`, `compose.yaml`, `.dockerignore`,
  `tests/t15_support.py`, `tests/t15_compose_support.py`,
  `tests/test_r05_r25_t15_postgres.py`, `tests/test_r14_r16_t15_unicode.py`,
  `tests/test_r24_r29_t15_deployed.py`, `tests/test_t15_infrastructure.py`.
- **Archivos modificados (11):** `.gitignore`, `README.md`, `constitution.md`,
  `pyproject.toml`, `requirements-test.txt`, `specs/backlog.md`,
  `specs/001-tickets/spec.md`, `specs/001-tickets/plan.md`,
  `specs/001-tickets/tasks.md`, `tests/conftest.py`,
  `tests/test_t01_infrastructure.py`.

Comandos finales de comprobación documental y estado:

```bash
git branch --show-current
git rev-parse HEAD
git diff --cached
git diff --check
git status --short
```

Las ejecuciones y comandos reproducibles están en las secciones RED/GREEN.
Los XML finales son `/tmp/mda1-t15-green-compose-enabled.xml` y
`/tmp/mda1-t15-docker-final/{container,full}.xml`. El manifiesto GREEN aprobado,
su informe y su diff se conservan como evidencia anterior al cierre.
`/tmp/mda1-t15-close-sha256.json`, `/tmp/mda1-t15-close.diff` y
`/tmp/mda1-t15-close-review.md` registran el estado documental final y el listado
completo de cambios, incluidos archivos nuevos. Esos artefactos son temporales;
la implementación, los tests y este cierre permanecen en el repositorio.

Mensaje de commit propuesto para el usuario:
`MDA-1 T15: integrar Docker y PostgreSQL con Unicode 16`.

## GREEN de T16 · 17/12/2026 · implementación pendiente de aprobación

- **Autorización y continuidad:** el usuario aprobó avanzar a GREEN después de
  revisar RED y su límite documental. Se retomó la misma tarea y el alcance
  presentado, incluido el renombrado del archivo de T09. Los 92 archivos del
  manifiesto RED coincidían por SHA-256. Rama `MDA-1-tickets`, HEAD
  `627aa08951e8ae24fc385336e247a9e41dca0cb3`; índice vacío. El único archivo
  sin seguimiento al retomar era el check nuevo de T16, propio de RED.
- **Auditoría y RED del 16/12/2026:** dependencias P0/T01–T15 revisadas,
  configuración y OpenAPI contrastados con spec/plan. La regresión inicial
  completa dio **1208 aprobadas en 106,04 s** en el host y **1201 en 37,98 s**
  en la imagen. Los 29 casos nuevos de `tests/test_t16_traceability.py` dieron
  **2 fallos y 27 aprobadas en 0,05 s**: faltaban R19/R20 en los nombres de
  archivo, aunque sus pruebas funcionales ya pasaban. Es un incumplimiento
  de la convención documental; el check no acredita criterios funcionales.
- **Corrección mínima autorizada:** se renombró
  `tests/test_r13_t09_pagination.py` a
  `tests/test_r13_r19_r20_t09_pagination.py`, con contenido idéntico y SHA-256
  `4641803671a24b324e7ed79cfc424522134f8336318184e4c11c14d57130f571`.
  Todas las pruebas aprobadas, incluido el nuevo check de RED, conservan sus
  bytes y aserciones. No hay cambios productivos, de dependencias, configuración,
  constitución, spec o plan. Los cierres históricos y sus comandos conservan
  el nombre de archivo utilizado entonces.
- **Entrega documental:** [validation.md](validation.md) enlaza R1–R29 con
  funciones de prueba concretas, diferencia fallos funcionales de bloqueos
  de entorno y casos ya verdes, resume los cierres TDD y documenta comandos,
  configuración externa y ejemplos sintéticos. [merge-request.md](merge-request.md)
  prepara título/cuerpo y la revisión pendiente de MDA-1. README enlaza ambos
  documentos y registra GREEN pendiente de aprobación. El MR es un borrador
  local; no se publicó ni se efectuaron staging, commit o push.
- **GREEN ejecutado:** **29 checks aprobados en 0,05 s**; imagen Docker,
  **1230 casos aprobados en 47,04 s**; host con PostgreSQL Docker,
  **1237 casos aprobados en 111,68 s**, sin exclusiones, fallos, errores ni
  skips en la selección completa. La imagen excluye únicamente los siete
  contratos Compose que requieren Docker en el host. La comparación de XML
  normaliza solo el nombre renombrado: conserva exactamente los 1208 casos
  anteriores del host y los 1201 de la imagen, con 29 adiciones en ambos.
  Los conteos incluyen checks de infraestructura/documentación y no equivalen
  a 1237 criterios funcionales.
- **Comprobaciones del plan:** las pruebas ejecutan migración desde vacío y
  repetición sin pérdida, persistencia, validación, consultas y paginación
  reales, Unicode, credenciales, logs y rollback. El ejemplo documentado se
  extrajo del Markdown y se ejecutó contra la API desplegada: creación 201,
  detalle 200 y consulta conjunta 200, con aserciones correctas. No suma casos
  pytest. OpenAPI servido y `/docs` 200 revisados; campos, parámetros, límites y
  errores corresponden al contrato. Se verificaron enlaces locales y anclas
  a funciones. Imagen con Python 3.14.11, Unicode 16.0.0, UID 10001 y las 31
  versiones fijadas; host con `pip check` correcto.
- **Entorno y límites:** Linux x86_64, PostgreSQL 18.7, Docker 29.10.2 y
  Compose 5.8.1. Solo datos/credenciales sintéticos y recursos temporales
  propios, limpiados al terminar. Se usó `BUILD_NETWORK=host` por el DNS de
  construcción ya registrado en T15. El intento inicial de SQLite en sandbox
  agotó 45 segundos en TestClient; las ejecuciones HTTP/Docker válidas fueron
  fuera del sandbox con autorización. No se mide rendimiento, compatibilidad
  con otros sistemas ni se atribuye esta evidencia a una ejecución de CI.
- **Estado de revisión:** implementación presentada para aprobación. T16 sigue
  sin marcar y la revisión humana del MR de fase sigue pendiente. La aprobación
  de GREEN no autoriza cerrar T16, MDA-1 ni su casilla del backlog. Los cambios
  permanecen sin staging ni commit; no se inicia otra tarea.

Comandos de GREEN ejecutados desde la raíz del repositorio:

```bash
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python -m pytest tests/test_t16_traceability.py -q --tb=short -p no:cacheprovider -W error --junitxml=/tmp/mda1-t16-green-targeted.xml
sg docker -c 'BUILD_NETWORK=host PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python /tmp/mda1-t16-green-validate.py'
PYTHONDONTWRITEBYTECODE=1 /tmp/mda1-t15-py314-venv/bin/python /tmp/mda1-t16-check-results.py
/tmp/mda1-t15-py314-venv/bin/python -m pip check
git diff --check
git status --short
git diff --cached
```

El validador temporal reutilizó las fixtures sintéticas de T15 sin modificarlas.
Ejecutó Compose config, arranque, build, migración, OpenAPI/Docs y el ejemplo
HTTP; después ejecutó `pytest -m 'not compose'` dentro de la imagen y
`pytest -o addopts=` en el host con una URL loopback de la base separada.
El bloque de limpieza eliminó solo su proyecto propio. Los comandos generales
reproducibles están en [validation.md](validation.md) y README; no dependen de
conservar los scripts de `/tmp`.

Artefactos temporales: `/tmp/mda1-t16-green/{container,full}.xml`, logs,
`results.json`, snapshot OpenAPI y manifiesto anterior a la actualización final
de resultados; `/tmp/mda1-t16-green-targeted.xml`,
`/tmp/mda1-t16-green-sha256.json`, `/tmp/mda1-t16-green-review.md` y
`/tmp/mda1-t16-green.diff`. El diff consolidado incluye los archivos nuevos y el
renombrado verificado; la documentación y las pruebas permanecen en el repositorio
como cambios de trabajo para revisión. Los últimos cambios son documentales y no
requieren repetir las pruebas funcionales. Este registro no es el cierre de T16.

## Cierre de T16 · 17/12/2026

- **Aprobación y alcance:** el usuario aprobó explícitamente la implementación
  presentada después de aprobar RED y autorizar GREEN. Se marca únicamente
  T16 como completada. Esa aprobación se registra como revisión de la
  implementación de esta tarea; no se atribuye a un MR de fase publicado ni
  revisado. MDA-1 y su casilla del backlog permanecen abiertas y no se inicia
  otra historia.
- **Integridad previa al cierre:** los 94 archivos del manifiesto GREEN
  coincidían por SHA-256 al recibir la aprobación. HEAD
  `627aa08951e8ae24fc385336e247a9e41dca0cb3` e índice permanecían intactos.
  Todas las pruebas, incluidas las de RED y el archivo de T09 renombrado con
  autorización, conservan sus bytes y aserciones.
- **Implementación aprobada:** 29 checks documentales, renombrado íntegro para
  identificar R19/R20, matriz de R1–R29 con funciones concretas, resumen de
  evidencias TDD históricas, configuración y ejemplo HTTP sintéticos,
  instrucciones de validación y título/cuerpo del MR preparados localmente.
  No cambia código productivo, migraciones, dependencias o infraestructura.
- **Evidencia RED/GREEN:** RED de T16 dio **2 fallos y 27 aprobadas** por los
  nombres de archivo de R19/R20; sus aserciones funcionales ya pasaban. GREEN
  dio **29 checks aprobados**, **1230 casos aprobados en la imagen en 47,04 s**
  y **1237 en el host en 111,68 s**, sin exclusiones ni skips en la selección
  completa. Se conservaron los 1208 casos previos del host y los 1201 de la
  imagen, con 29 adiciones exactas. El ejemplo del Markdown completó creación,
  detalle y búsqueda contra la API desplegada. Los comandos y límites se
  conservan en el registro GREEN anterior y en [validation.md](validation.md).
- **Actualización de cierre:** solo documentación: estado y casilla T16, este
  registro, estado vigente del README, avance textual del backlog, auditoría
  y borrador del MR. Se preservan las casillas de las fases, los requisitos y
  los cierres históricos. Constitución, spec y plan no se editan sin la
  autorización específica requerida por la skill; sus encabezados conservan
  el estado anterior a este cierre. El estado vigente por tarea es este archivo.
- **Verificación final y límites:** enlaces locales y anclas revisados;
  `git diff --check` correcto. No se repiten pruebas por cambios exclusivamente
  documentales después de verificar las huellas. La evidencia aprobada sigue
  limitada a Linux x86_64, versiones fijadas y datos/credenciales sintéticos;
  no se afirma ejecución de CI, rendimiento u otros sistemas. Los recursos
  temporales propios se limpiaron en GREEN. Cambios sin staging ni commit,
  con HEAD e índice conservados.
- **Archivos nuevos (3):** `tests/test_t16_traceability.py`,
  `specs/001-tickets/validation.md`, `specs/001-tickets/merge-request.md`.
- **Archivo renombrado (contenido idéntico):**
  `tests/test_r13_t09_pagination.py` →
  `tests/test_r13_r19_r20_t09_pagination.py`.
- **Archivos modificados (3):** `README.md`, `specs/backlog.md`,
  `specs/001-tickets/tasks.md`.

Comprobaciones de cierre, con Git exclusivamente de lectura:

```bash
git branch --show-current
git rev-parse HEAD
git diff --cached
git diff --check
git status --short
```

`/tmp/mda1-t16-close-sha256.json`, `/tmp/mda1-t16-close.diff` y
`/tmp/mda1-t16-close-review.md` registran el manifiesto, el diff completo y la
revisión documental de cierre. Son artefactos temporales; las pruebas y la
documentación permanecen en el repositorio. El MR local sigue pendiente de
publicación y revisión humana de la fase por parte del usuario.

Mensaje de commit propuesto para el usuario:
`MDA-1 T16: auditar trazabilidad y documentar validación final`.

## Correcciones de revisión · 23/12/2026

El usuario acordó rechazar NUL (`U+0000`) y autorizó documentarlo en el spec e
implementar la validación, además de corregir el arranque ante un puerto no
numérico en `DATABASE_URL`. R8 y R23 incorporan el rechazo con 422 y campo o
parámetro identificado, antes de SQL y sin modificar datos. D5 documenta la
validación compartida de textos y fechas; prioridad conserva su enum estricto.
Se rechaza también NUL como separador entre fecha y hora, que
`datetime.fromisoformat()` aceptaba. Un puerto no numérico o explícitamente
vacío conserva OpenAPI disponible y produce 503 en las operaciones de tickets,
sin exponer la URL ni sus credenciales.

- **RED:** las primeras pruebas dieron **34 fallos y 8 aprobadas** en SQLite:
  creación/filtros aceptaban NUL y el puerto inválido abortaba el lifespan.
  Los ocho casos ya aprobados corresponden al rechazo de prioridades inválidas.
  Dos pruebas adicionales reprodujeron la aceptación de NUL en `desde` y
  `hasta` como separador de fecha y hora (**2 fallos**).
- **GREEN:** se agregaron **82 casos**, sin modificar las pruebas aprobadas:
  `tests/test_r08_r23_nul_validation.py` cubre creación y consultas sobre ambos
  motores, error sin copiar entradas, ausencia de SQL y conservación de datos;
  `tests/test_r24_database_url_configuration.py` cubre OpenAPI, 503 en creación,
  detalle, listado y búsqueda y logs INFO/DEBUG sin credenciales ni excepciones.
- **Regresión actual:** sobre HEAD `2c7cc82e8acd3119a14ee3cec321f6271a1c7c7b`
  más estos cambios locales, Python **3.14.11** y PostgreSQL **18.7** temporal
  en Docker, **1312 aprobadas y 7 deseleccionadas en 60,80 s** con `-W error`.
  Las siete deseleccionadas son los contratos Compose. El contenedor PostgreSQL
  y sus datos sintéticos temporales se eliminaron al terminar.
- **Verificador oficial:** perfil SQLite, **1145 aprobadas y 174
  deseleccionadas en 44,68 s**; R1–R29 con pruebas aprobadas y cero casos
  omitidos dentro del perfil. Backlog sin modificar. `git diff --check` correcto.
- **Límites:** no se ejecutaron contratos Compose ni se reconstruyó la imagen
  de la API en esta corrección. No cambia la aprobación humana pendiente de la
  fase ni se alteran migraciones, dependencias o evidencias históricas.

Comandos de validación, con Python 3.14 activo y `TEST_DATABASE_URL` apuntando
a la base PostgreSQL sintética temporal para el primer comando:

```bash
python -B -X utf8 -m pytest tests -m 'not compose' -q -p no:cacheprovider -W error --tb=short
python -B -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
git diff --check
```

## Aprobación humana de la fase · 23/12/2026

El usuario confirmó explícitamente: «Registrar mi aprobación humana de la fase;
dejar pendiente la publicación del MR». Se registran como completadas las tres
casillas de revisión del [borrador del MR](merge-request.md#revisión-humana),
conservando pendiente su publicación. La aprobación corresponde a HEAD
`2b4e9cfbbbf3f9cbc646805516f8dbb78082f0bd` y las correcciones documentales
locales de esta entrega: estado de T16 en spec/plan, alcance del rechazo de NUL
y manejo de puertos inválidos, y resúmenes de estado coherentes.

Los registros anteriores conservan el estado y las evidencias de cada fecha.
Esta actualización solo modifica documentación: no vuelve a ejecutar la suite
funcional ni acredita publicación o merge del MR. El cierre mediante
`cerrar-fase` y la casilla del backlog permanecen pendientes; no se inicia otra
fase ni se realiza staging o commit.
