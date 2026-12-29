# Plan técnico · MDA-1

Estado: **T01–T16 completadas y aprobadas; revisión humana de la fase aprobada el 23/12/2026; fase integrada en `main` mediante el PR #2**.
Este documento registra el plan de MDA-1. El orden vigente está en el [backlog](../backlog.md),
de acuerdo con la [constitución](../../constitution.md) y el [spec](spec.md).
El repositorio contiene la aplicación FastAPI mínima, el entorno de pruebas y
los esquemas de tickets, el modelo, la migración inicial y el resolvedor de
autenticación, la dependencia común de autorización y la creación HTTP protegida
y transaccional (`POST /tickets`), además del detalle protegido (`GET /tickets/{id}`)
y el listado protegido con orden, paginación y total previo a paginar
(`GET /tickets`), ya validados y aprobados. La paginación de T09 aplica F5;
los filtros de campos, fechas y búsqueda están integrados desde T10–T12;
su verificación conjunta se completó en T13. T14 verificó confidencialidad de
logs con HTTP local y SQLite y deshabilitó el logger propio del motor de la API
para impedir la emisión de filas sensibles en DEBUG. T15 verificó la ejecución
del servidor desplegado, Docker y PostgreSQL. T16 completó la auditoría R1–R29,
la regresión final y la documentación de uso y evidencias. El estado y las
evidencias por tarea se registran en [tasks.md](tasks.md). El usuario aprobó la
[revisión humana de la fase](merge-request.md#revisión-humana) el 23/12/2026;
la fase se integró mediante el
[PR #2](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/2)
y figura completa en el backlog. Los apartados fechados conservan la evidencia
y los pendientes de cada momento.

## Enfoque técnico

Construir una API con Python 3.14 y FastAPI, con esquemas de entrada/salida
separados, dependencias de autenticación y autorización compartidas por las tres
operaciones de tickets, y una capa pequeña de persistencia con SQLAlchemy y
migraciones Alembic sobre PostgreSQL. Usar SQLite para las pruebas automatizadas
con pytest, una sesión/transacción por solicitud y consultas parametrizadas que
compartan las condiciones de selección entre el listado y su conteo. Separar la
consulta de tickets de la resolución de identidades sintéticas, con tokens
individuales configurados fuera del repositorio y vigencia de 24 horas desde
su emisión, sin administración de usuarios en esta fase.
Ejecutar el servicio con Docker Compose, configuración por entorno y datos
exclusivamente sintéticos. Desarrollar cada comportamiento con el ciclo TDD
test fallido → implementación mínima → refactorización, trazando los tests a
R1–R29, con los acuerdos funcionales F1–F6 incorporados al spec. Este plan describe
el alcance completo; el estado vigente se registra en su encabezado y en tasks.md.

## Decisiones técnicas por defecto

Son propuestas técnicas para revisión; los acuerdos funcionales de la
conversación están incorporados al spec y se trazan por separado más abajo.
No fijar versiones de dependencias hasta preparar el entorno y comprobar
su compatibilidad con Python 3.14; entonces registrar versiones reproducibles.

| ID | Decisión por defecto | Justificación | Alternativa descartada | Criterios asociados |
| --- | --- | --- | --- | --- |
| D1 | FastAPI y esquemas Pydantic distintos para creación, detalle y listado. Proponer `POST /tickets`, `GET /tickets/{id}` y `GET /tickets`. | Centralizar validación y publicar un contrato OpenAPI revisable. | Un esquema único que permita escribir campos generados por el servidor. | R5–R23, R25 |
| D2 | Responder creación con 201, consultas con 200, falta de autenticación con 401, falta de permiso con 403, ausencia con 404 y validación con 422; errores con código, mensaje y campo/parámetro cuando corresponda. | Distinguir errores y mantener un formato común sin copiar valores de entrada. | Responder todos los errores con 400 o exponer excepciones internas. | R1, R2, R8–R12, R23–R26, R28 |
| D3 | SQLAlchemy, migración inicial Alembic y restricciones de integridad; SQLite aislado por test y PostgreSQL en Compose. | Persistencia durable y evolución del esquema con el stack acordado. | Almacenamiento en memoria o SQL específico de un solo motor. | R5–R7, R11, R13–R23, R25 |
| D4 | UUID generado por el servidor, clave primaria única, reloj inyectable; estado `abierto`, nivel 1 y asignación nula generados por el servidor. Representar fechas en `America/Argentina/Buenos_Aires` a precisión de minuto; proponer normalizar el reloj al inicio del minuto y persistir el instante equivalente en UTC. | Evitar colisiones y hacer deterministas las pruebas de creación y fechas; atender el acuerdo F3 sin depender de la zona del host. | ID elegido por el cliente, fecha local sin zona o campos iniciales tomados del cuerpo de entrada. | R5–R7, R11, R18 |
| D5 | Validar tipos y campos requeridos antes de persistir; usar una comprobación de espacios para detectar texto vacío, preservando el texto válido y contando el título recibido sin recortarlo. Rechazar NUL (`U+0000`) con 422 en los campos de creación y los parámetros de consulta, identificando el campo/parámetro antes de SQL en ambos motores; compartir la validación de NUL de los textos libres y las fechas (antes de normalizarlas) y conservar los tipos estrictos de prioridad y paginación. Máximos elegidos por delegación: cliente 255, categoría 255 y descripción 32.767 caracteres; título sigue en 200. | Cumplir la validación sin truncar contenido, mantener el mismo dominio de entradas en SQLite y PostgreSQL y establecer límites explícitos basados en referencias de campos de tickets, detalladas en F1. | Convertir entradas inválidas, eliminar NUL, recortar textos para que pasen el límite o aceptar textos sin máximo. | R8–R10, R23 |
| D6 | Dependencias comunes de identidad y permisos; verificar acceso antes de consultar o escribir tickets. Identidades sintéticas y tokens individuales mediante configuración externa por entorno; vigencia configurable con `AUTH_TOKEN_TTL_HOURS=24` según F6. Conservar emisión y vencimiento originales, sin prórroga por uso o reinicio; reemplazo manual y revocación al retirar el token y reiniciar todas las instancias. Sin secretos reales ni credenciales por defecto utilizables. | Aplicar la misma matriz de roles a todos los endpoints y limitar la vigencia de cada token sin agregar login ni renovación automática al MVP. Las 24 horas son una decisión del proyecto. | Tokens sin vencimiento automático, endpoints sin protección temporal o permisos repetidos en cada handler. | R1–R4, R26–R29 |
| D7 | Un constructor de condiciones para el conteo y el listado: filtros con Y y texto con `(título O descripción)`; cliente/categoría con coincidencia parcial sin distinción de mayúsculas y fechas con extremos inclusivos, ambos opcionales por separado. Orden por fecha descendente e ID ascendente en empate; páginas numeradas desde 1. Aplicar orden y paginación solo al listado. | Mantener la semántica y el total previo a paginar consistentes e incorporar los acuerdos F2–F5 al diseño. | Contar la página devuelta, dejar empates sin resolver, exigir igualdad exacta de cliente/categoría o combinar el texto con O respecto de los filtros. | R13–R23, R25 |
| D8 | Consultas parametrizadas y subcadenas literales, incluidos los comodines. Transformar ambos operandos durante la consulta mediante `casefold()`, sin quitar acentos ni guardar copias derivadas. Fijar Unicode 16.0 con Python 3.14 y PostgreSQL 18 en UTF-8. SQLite registra `str.casefold()` de Python en cada conexión; PostgreSQL usa `casefold()` con la collation Unicode `pg_unicode_fast`. Usar búsqueda de posición literal (`instr`/`strpos`) sobre los operandos transformados. Conteo y selección aplican la misma condición en SQL. | Evitar duplicar datos y modificar el modelo o las migraciones. La transformación se calcula al consultar; no se presupone una mejora de rendimiento. Comprobar versiones Unicode y contratos de ambos motores en T15, incluidos U+1C89/U+1C8A y U+A7CB/U+0264 en ambos sentidos; una coincidencia de versiones no sustituye los contratos ejecutados. | Columnas auxiliares persistidas, SQL interpolado, filtrar todos los tickets en Python, mantener tablas Unicode propias o asumir equivalencia de `lower`/`ILIKE` entre motores. | R14, R16, R17, R24 |
| D9 | Logs permitidos por lista explícita: método, plantilla de ruta, estado y correlación; excluir cuerpos, cabeceras de autenticación, parámetros de búsqueda y SQL con valores. Sanitizar también los errores de validación. | Una descripción o credencial puede aparecer en una solicitud inválida o en la búsqueda. | Registrar solicitudes/respuestas completas y ocultar secretos después. | R1, R2, R24 |
| D10 | pytest con fixtures sintéticas, cliente HTTP de pruebas, base limpia por test y reloj controlado; pruebas de contrato equivalentes sobre PostgreSQL. | Aislar casos y verificar diferencias reales del motor sin depender de datos externos. | Validar solamente rutas felices o reemplazar toda la persistencia por mocks. | R1–R29 |
| D11 | Transacción por creación, rollback ante error; una consulta sin coincidencias produce lista vacía y total 0. Una página posterior a la última devuelve 200, lista vacía y el total real previo a paginar. | Evitar registros parciales y respetar R21, R22 y R25. | Persistir antes de completar validación o tratar toda lista vacía como 404. | R5, R8–R10, R21, R22, R25 |

Los nombres de los campos HTTP se fijarán en los esquemas y OpenAPI al implementar;
deben representar todos los campos del spec. El listado incluirá al menos los
elementos y el total. Según F5, la página se indica mediante `page` (defecto 1)
y su tamaño mediante `page_size` (defecto 20, máximo 100). Ningún endpoint de
asignación, respuesta, cierre, escalamiento, SLA,
reportes, edición, eliminación o gestión de identidades entra en MDA-1.

### Migración aprobada antes de RED de T15 · 16/12/2026

El usuario autorizó migrar de Python 3.12 a 3.14 y actualizar constitución,
configuración, documentación vigente y contrato de versión de T01. Python 3.12
usa Unicode 15.0; sus reglas nativas no igualan U+1C89/U+1C8A ni U+A7CB/U+0264,
mientras que Unicode 16.0 de Python 3.14 y PostgreSQL 18 sí lo hace. D8 conserva
las funciones nativas y fija ambas versiones mayores para evitar mantener una
tabla propia. Las versiones de parche y de dependencias se registrarán después
de validar el entorno. Se verificaron CPython 3.14.11 en Linux x86_64, las mismas
27 versiones fijadas, instalación editable, `pip check` y los 976 casos previos
con advertencias como errores. Los cierres históricos mantienen su evidencia original.
Esta aprobación permite preparar el entorno y RED; GREEN y el cierre de T15
conservan sus aprobaciones separadas. PostgreSQL real y Docker siguen pendientes
de ejecución; la inspección de fuentes no los acredita.

### GREEN y cierre de T15 aprobados · 16/12/2026

El usuario aprobó las pruebas RED y autorizó GREEN. La implementación incorpora
psycopg con extra binary 3.3.10, Uvicorn 0.58.0, psycopg-binary 3.3.10 y Click
8.5.1; conserva las 27 versiones anteriores. Las imágenes oficiales Python
3.14.11-slim-bookworm y PostgreSQL 18.7-bookworm se fijan por digest en los archivos
de infraestructura. Compose separa `db` persistente de `db-test` en tmpfs y
mantiene la migración explícita. La API recibe autenticación y URLs por entorno,
conserva errores cerrados al faltar configuración y arranca sin access log de
Uvicorn; PostgreSQL excluye sentencias, parámetros y contexto de sus logs.

Los 129 contratos PostgreSQL pasaron primero en un servidor 18.7 temporal nativo
con UTF-8 y Unicode 16.0. Después de habilitar el grupo Docker, los siete contratos
Compose pasaron y la suite completa del host dio 1208 aprobadas contra PostgreSQL
Docker, sin exclusiones ni skips. Dentro de la imagen pasaron los 1201 casos
SQLite/PostgreSQL con UID 10001 y las 31 versiones fijadas. La red de construcción
predeterminada no resolvía `pypi.org`; se añadió `BUILD_NETWORK` (defecto `default`)
y se validó con `host` en Linux. Esta opción solo afecta a la construcción;
los servicios conservan la red Compose y sus puertos en loopback.
La comprobación complementaria de Uvicorn nativo queda como evidencia adicional,
sin sumarse al conteo pytest. El usuario aprobó la implementación y se cerró
T15; en aquel cierre, T16 y el cierre de MDA-1 seguían pendientes. No se modifican
requisitos funcionales, pruebas aprobadas ni cierres históricos.

### Ajuste aprobado para T10 · 10/12/2026

El usuario aprobó sustituir las columnas auxiliares propuestas en D8 por la
transformación durante la consulta. T10 aplica ese diseño solo a cliente y
categoría; la búsqueda en título y descripción sigue en T12. No requiere
cambiar el modelo ni agregar una migración. La configuración de conexiones
SQLite debe registrar la función también después de reiniciar la aplicación.
La versión exacta de PostgreSQL y sus contratos reales se verificarán en T15;
la prueba exploratoria SQLite no acredita equivalencia entre motores.

Contrato HTTP acordado: `cliente`, `categoria` y `prioridad` son filtros
opcionales e independientes. Omitirlos no aplica la condición correspondiente.
Enviarlos vacíos o con solo espacios produce 422 con el parámetro identificado,
antes de consultar persistencia y después de autenticar. Los textos no vacíos
se conservan sin recortar. La prioridad exige exactamente uno de sus valores
admitidos.

### Contrato aprobado para T11 · 11/12/2026

El usuario aprobó concretar F3 mediante parámetros opcionales `desde` y `hasta`
en fecha y hora ISO 8601 con zona explícita. Convertir a
`America/Argentina/Buenos_Aires` y normalizar al inicio del minuto, igual que
la creación, antes de comparar o filtrar. Usar extremos inclusivos e
independientes y las mismas condiciones SQL en conteo y selección según D7.
La ausencia de ambos parámetros conserva el listado sin restricción temporal.

Un extremo vacío, con solo espacios, inválido o sin zona produce el error común
422 con su parámetro identificado; un rango invertido después de normalizar
identifica `hasta`. Validar después de autenticar y antes de consultar
persistencia. Dos extremos del mismo minuto son válidos aunque los segundos
originales estén invertidos. No modificar el modelo ni la persistencia UTC de D4.
Las combinaciones con filtros de campos y búsqueda siguen previstas en T13.

### Contrato aprobado para T12 · 11/12/2026

La búsqueda textual usa el parámetro opcional `q` de `GET /tickets`. Omitirlo
no restringe por texto; enviarlo vacío o compuesto solo por espacios produce
el error común 422 identificando `q`, después de autenticar y antes de consultar
persistencia. El texto válido conserva sus espacios, igual que los filtros de
cliente y categoría. Aplicar D8 a título y descripción unidos por O, sin
duplicar tickets que coincidan en ambos campos. Las combinaciones con otros
filtros siguen previstas en T13.

## Acuerdos funcionales incorporados al spec

El usuario delegó F1 y definió F2–F6, incluida la vigencia de tokens de 24 horas.
Tras autorizar la actualización del spec, los seis acuerdos se incorporaron a
sus reglas funcionales y criterios de aceptación. Se preservaron los IDs R1–R24
y se añadieron R25–R29 para la página fuera de rango y el ciclo de credenciales.
La siguiente tabla conserva la trazabilidad de los acuerdos, sin preguntas
funcionales pendientes entre estos seis puntos.

| ID | Acuerdo registrado | Comportamientos afectados | Tests previstos |
| --- | --- | --- | --- |
| F1 | **Elegido por delegación:** cliente 255, categoría 255 y descripción 32.767 caracteres. El título conserva 200. | R8, R9; validación y tipos/tamaños de persistencia. | Cliente/categoría: 255 aceptados y 256 rechazados; descripción: 32.767 aceptados y 32.768 rechazados; error del campo y cero escrituras. |
| F2 | **Definido por el usuario:** cliente/categoría por coincidencia parcial, sin distinguir mayúsculas. | R14 y combinaciones de R17. | `DEMO` encuentra `cliente-demo-01`; `RED` encuentra categoría `Problemas de red`; coincidencia total también válida; no devolver distractores sin subcadena. |
| F3 | **Definido por el usuario:** zona argentina, precisión de minuto, extremos inclusivos y posibilidad de usar desde/hasta por separado. Zona técnica elegida: `America/Argentina/Buenos_Aires`. | R6, R15, R18, R23. | Rango 10:30–11:00 incluye ambos minutos y excluye 10:29/11:01; solo desde incluye desde ese minuto y solo hasta incluye hasta ese minuto. Rango invertido/fecha inválida rechazados; probar cambio de día y persistencia UTC equivalente. |
| F4 | **Confirmado por el usuario:** fecha descendente y, en empate, identificador ascendente (UUID según D4). | R13, R18 y navegación estable. | Tickets del mismo minuto distribuidos entre páginas: orden por ID determinista, sin repeticiones ni omisiones sobre un conjunto fijo. |
| F5 | **Confirmado por el usuario:** `page` desde 1, defecto 1, y `page_size` de 20 por defecto, máximo 100. Página posterior a la última: 200 con lista vacía y total conservado. | R13, R19–R23, R25 y contrato del listado. | Primera página implícita/explícita, página menor que 1/no entera inválida y ejemplo de 45 resultados abajo. No confundir página vacía con consulta sin coincidencias de R22. |
| F6 | **Confirmado por el usuario:** identidades sintéticas con rol y token individual por configuración externa, sin login ni administración de usuarios. Vencimiento a las **24 horas desde emisión**, configurable; reemplazo manual sin renovación automática. Revocación anticipada al retirar el token y reiniciar todas las instancias. | R1–R4, R26–R29 y ejecución reproducible del servicio. | Token válido/ausente/inválido, matriz de roles, instante inmediatamente anterior/al/posterior al vencimiento; vencido devuelve 401 sin crear ni revelar tickets. Uso y reinicio no prorrogan vigencia; revocación efectiva tras reinicio. Configuración incompleta sin acceso anónimo. |

### Referencia para F1

No se encontró un límite universal aplicable a todas las mesas de ayuda. Se
adoptan como referencia los 255 caracteres de los campos cortos documentados por
[Atlassian](https://support.atlassian.com/jira-cloud-administration/docs/field-types-you-can-create-as-a-jira-admin/)
y los 32.767 de campos largos documentados para
[Jira Service Management](https://support.atlassian.com/jira/kb/users-unable-to-create-tickets-through-slack-teams-integrations-in-jsm-cloud/).
Son límites elegidos para este MVP mediante la delegación del usuario, no una
exigencia de FastAPI, PostgreSQL ni un estándar normativo. Se cuentan caracteres
del texto, no bytes; no se trunca automáticamente el contenido.

### Ejemplos de los acuerdos F4–F6

**F4 — Desempate confirmado:** si dos tickets se registran a las 10:30, el acuerdo los
ordena siempre por su identificador ascendente. Eso evita alternancias del motor
al repetir la misma consulta sobre un conjunto fijo. Como el identificador es
UUID, no indica cuál nació primero dentro de ese minuto. El usuario confirmó
explícitamente el identificador ascendente como desempate.

**F5 — Paginación confirmada:** para una consulta con 45 coincidencias y páginas
de 20, el contrato acordado queda así:

| Solicitud | Elementos devueltos | Total | Resultado acordado |
| --- | ---: | ---: | --- |
| `GET /tickets` | 20 | 45 | 200; página 1 por defecto |
| `GET /tickets?page=2&page_size=20` | 20 | 45 | 200; posiciones 21–40 |
| `GET /tickets?page=3&page_size=20` | 5 | 45 | 200; posiciones 41–45 |
| `GET /tickets?page=4&page_size=20` | 0 | 45 | 200; lista vacía, total conservado |
| `GET /tickets?page=0` | — | — | 422; número de página inválido |
| Consulta sin coincidencias en su primera página | 0 | 0 | 200; comportamiento ya exigido por R22 |

Los números de posición son ilustrativos, no nuevos campos de respuesta. La
misma regla se aplica al conjunto filtrado. La estabilidad del desempate no
garantiza una fotografía inmutable si se crean tickets entre solicitudes; eso
requeriría otro acuerdo y no se promete aquí.

**F6 — Identidades y credenciales confirmadas:** `soporte-demo-01`,
`operaciones-demo-01` e `ingenieria-demo-01` son ejemplos de identidades
sintéticas, cada una con su rol y su propio token opaco. Son ejemplos de usuarios,
no cuentas creadas por esta planificación. Cada solicitud presentará
`Authorization: Bearer <token-sintetico>`; el rol se obtiene de la configuración
del servidor, nunca de un rol declarado por el cliente. Soporte e ingeniería
pueden crear; operaciones recibe 403 al crear, y los tres pueden consultar.

Los tokens se entregarán fuera del repositorio y se configurarán por entorno;
los tests generarán sus propias credenciales sintéticas. El token es una llave
digital que se envía en cada solicitud; los permisos dependen del rol asociado.
Ejemplo: se emite un token el 02/12/2026 a las 09:00, hora argentina.

| Situación | Comportamiento acordado |
| --- | --- |
| Solicitud el 02/12 a las 15:00 | Token válido; se aplican los permisos del rol. |
| Solicitud inmediatamente antes del 03/12 a las 09:00 | Token todavía válido si no fue revocado. |
| Solicitud exactamente el 03/12 a las 09:00 o después | Token vencido: 401, sin crear ni revelar tickets. |
| Reinicio del servicio antes del vencimiento | Conserva la emisión y el vencimiento originales; no inicia otras 24 horas. |
| Reemplazo | Emitir y entregar otro token manualmente; actualizar la configuración y reiniciar las instancias. |
| Revocación anticipada | Retirar el token de la configuración y reiniciar todas las instancias. |

Las 24 horas se cuentan desde la emisión original: el uso tampoco prorroga el
vencimiento. Como convención técnica, el entorno tendrá
`AUTH_TOKEN_TTL_HOURS=24`; al emitir se fija el vencimiento del token y un cambio
posterior de configuración no debe recalcularlo al reiniciar. La precisión de
minuto acordada en F3 aplica a las fechas de tickets y filtros, no autoriza
redondear el vencimiento de credenciales para extender su validez.
No hay renovación automática ni endpoint de login. Reiniciar el servicio
conservando el mismo token en la configuración no lo revoca: es necesario
retirarlo. La revocación es efectiva después del reinicio de todas las instancias,
no desde que se edita la configuración externa. La opción sin vencimiento
automático queda descartada para este MVP.

## Casos límite y casos complementarios al spec, con tests previstos

Estos casos incluyen fronteras de las reglas del spec y casos complementarios
de validación técnica. Si al concretarlos fuera necesario agregar otra regla
funcional, debe acordarse y actualizarse primero el spec. Los casos ligados a
F1–F6 ya están cubiertos por los acuerdos incorporados al spec.

| Caso | Prueba prevista y resultado a verificar | Referencia |
| --- | --- | --- |
| Límites del título y entradas JSON inválidas | Títulos de 1 y 200 caracteres válidos; 201 inválido. Parametrizar cada campo omitido, nulo, vacío, solo espacios y tipo incorrecto; error claro sin insertar. Incluir cuerpo malformado. | R8–R10; D2, D5 |
| Espacios alrededor de texto no vacío | Preservar el texto válido y aplicar el límite de 200 al título recibido; probar también blancos Unicode. | R5, R8, R9; D5 |
| Campos generados enviados por el cliente | Intentar fijar ID, fecha, estado, nivel y asignación. Verificar que nunca gobiernen el registro persistido. El contrato de esquema deberá hacer explícito el tratamiento de esos campos. | R6, R7; D1, D4 |
| Rechazo sin efectos laterales | Comprobar conteo antes/después de cada entrada inválida y acceso denegado; fallo de persistencia controlado deja rollback y no devuelve éxito. | R1, R2, R8–R10; D11 |
| Matriz completa de acceso | Parametrizar los tres roles sobre creación, detalle, listado y búsqueda, incluidos tickets creados por otro usuario. Probar credencial ausente/inválida también con un cuerpo o consulta inválidos; completar con vencimiento, revocación y reemplazo de token. | R1–R4, R26–R29; F6 |
| Ciclo de credenciales | Reloj controlado inmediatamente antes, exactamente al cumplir 24 horas y después; la última solicitud válida y un reinicio no extienden la fecha de vencimiento. Retirar token y reiniciar: acceso rechazado; nuevo token: identidad y rol correctos, con su propia emisión y vencimiento. | R26–R29 |
| Creaciones consecutivas y paralelas | Obtener IDs distintos y exactamente un registro por creación exitosa; no exigir idempotencia de reintentos, que no está especificada. | R5, R6 |
| Persistencia entre sesiones | Crear, cerrar la sesión de persistencia y consultar desde otra; conservar todos los campos y valores iniciales para las cuatro prioridades. | R5–R7, R11 |
| Identificador con formato inválido e inexistente | Proponer 422 para formato UUID inválido y 404 para UUID válido inexistente; no revelar datos a solicitantes sin acceso. | R1, R11, R12; D2, D4 |
| Búsqueda en ambos textos y caracteres especiales | Coincidencias parciales solo en título, solo en descripción y en ambos sin duplicados; mayúsculas con caracteres acentuados. `%`, `_`, barra inversa y texto similar a SQL se tratan como texto literal. | R16, R17; D8 |
| Agrupación lógica de condiciones | Datos distractores que coincidan con el texto pero incumplan un filtro, y viceversa; incluir los cuatro filtros junto con búsqueda. | R14–R17 |
| Fechas y filtros vacíos | Verificar los extremos inclusivos y consultas con un solo extremo según F3; filtros parciales sin distinción de mayúsculas según F2. Para T10, cliente/categoría/prioridad omitidos no filtran; vacíos o solo espacios se rechazan con 422 identificando el parámetro. Los textos no vacíos no se recortan. Para T11, desde/hasta omitidos no restringen su extremo; vacíos, solo espacios, inválidos o sin zona producen 422 indicando el parámetro; rango invertido después de normalizar identifica hasta, según el contrato aprobado. | R14, R15, R23; F2, F3 |
| Fronteras de paginación | Dataset de 125 tickets: primera página por defecto, tamaño 20, tamaños 1 y 100, total 125; rechazar tamaños 0, 101 y no enteros, y páginas menores que 1/no enteras. Página posterior a la última: lista vacía y total 125. Repetir con filtros, empate por ID ascendente y conjunto vacío total 0. | R13, R18–R23, R25; F4, F5 |
| Confidencialidad en errores y accesos | Usar marcadores sintéticos únicos en descripción y credencial; capturar logs de aplicación, servidor y persistencia en éxitos, errores de validación, 401/403 y fallo controlado. Ningún marcador debe aparecer. | R24; D9 |
| Diferencias entre motores | Repetir sobre PostgreSQL los contratos de persistencia, Unicode/comodines, fechas, orden, conteo y página fuera de rango ya probados en SQLite. | R5, R6, R11, R13–R23, R25; D3, D8 |

## Estrategia de validación

1. Mantener la coherencia del spec, este plan y [tasks.md](tasks.md) con los
   acuerdos F1–F6 ya incorporados. La verificación documental de esta entrega no
   sustituye pruebas ejecutadas ni la revisión humana requerida para cerrar la fase.
2. Para cada tarea funcional escribir primero el test parametrizado pertinente
   y observar su fallo por el comportamiento faltante; un fallo de instalación
   o importación no acredita un criterio de aceptación. Implementar lo mínimo,
   observar verde y refactorizar conservando la suite verde.
3. Usar archivos `tests/test_rNN_*.py` para que cada R1–R29 tenga al menos un
   test identificable. Los tests complementarios pueden vivir en otros archivos.
   Probar HTTP y persistencia real en las integraciones; el reloj y las
   identidades son sintéticos/controlados, sin sustituir la autorización del
   endpoint por un bypass en las pruebas de acceso.
4. Ejecutar la suite SQLite completa y los contratos PostgreSQL; comprobar la
   migración desde una base vacía, arranque de Compose, validación y ausencia de
   datos sensibles en logs. Revisar manualmente OpenAPI, variables de entorno e
   instrucciones de uso con datos sintéticos.
5. Entregar evidencias de tests, fallos iniciales TDD y revisión humana en el
   merge request. Solo entonces se puede cerrar la fase y marcar el backlog;
   estos documentos por sí solos no completan MDA-1.

### Comandos propuestos para la implementación futura

Los nombres `api`/`db`, el extra `.[test]`, el marcador `postgres` y
`TEST_DATABASE_URL` son convenciones que las tareas de entorno deben crear y
documentar. SQLite será el motor por defecto de pytest; los contratos PostgreSQL
usarán una **base de pruebas separada** mediante `TEST_DATABASE_URL`. Si falta
esa configuración, la ejecución explícita de `-m postgres` debe fallar con un
mensaje claro, no informar una validación exitosa mediante tests omitidos. Las
credenciales sintéticas requeridas por F6 se proveerán por entorno, sin valores
reales en comandos o archivos versionados.

RED de T15 añade `db-test` para la base separada y el marcador `compose` para
los contratos que necesitan Docker en el host. Los proyectos de esas pruebas
son temporales y distintos del de desarrollo. `API_PORT=0` y `TEST_DB_PORT=0`
permiten asignar puertos disponibles a esos proyectos; las credenciales y URLs
se generan por caso. La selección por defecto excluye ambos marcadores; las
selecciones explícitas deben fallar ante configuración/infraestructura ausente.
Los contratos PostgreSQL usan `postgresql+psycopg` y un esquema temporal propio
por caso, sin borrar esquemas ajenos. La implementación de servicios, controlador
y servidor HTTP queda para GREEN tras revisar las pruebas.

```bash
# Entorno local de pruebas; se ejecutará una vez creados los archivos de proyecto.
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'

# Ejemplo de ciclo TDD por criterio: observar rojo antes de implementar y verde después.
python -m pytest tests/test_r08_validation.py -q
python -m pytest tests/test_r08_validation.py -q

# Regresión completa sobre SQLite y tests complementarios.
python -m pytest -m 'not postgres and not compose' -q

# Entorno reproducible; api debe incluir las dependencias de test para esta validación.
docker compose config --quiet
docker compose up -d --build db
docker compose run --rm api python -m alembic upgrade head
docker compose run --rm api python -m pytest -m 'not postgres and not compose' -q
# Con TEST_DATABASE_URL apuntando exclusivamente a la base sintética de pruebas.
docker compose run --rm -e TEST_DATABASE_URL api python -m pytest -m postgres -q
docker compose up -d api
docker compose ps
docker compose logs --no-color api
# Contratos del servidor desplegado: ejecutar en el host, con Docker accesible.
python -m pytest -m compose -q
```

La migración y el arranque anteriores usarán una base de desarrollo sintética;
los tests PostgreSQL deberán crear/limpiar su esquema solo en la base de pruebas.
El control de logs manual complementa las aserciones automáticas de R24.
No se ejecutó ninguno de estos comandos de aplicación durante esta planificación.
