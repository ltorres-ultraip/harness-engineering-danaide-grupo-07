# Plan técnico · MDA-5 — Escalamiento manual

Spec: [MDA-5](spec.md), aprobado por el usuario el 31/12/2026.
Estado del plan: aprobado por el usuario el 31/12/2026, D1–D10 y C1, al solicitar
el [desglose de tareas](tasks.md). Su aprobación no inicia la implementación ni
autoriza stage, commits o publicación.

## Enfoque general y alcance

Usar Python 3.14, FastAPI, SQLAlchemy, Alembic, PostgreSQL y pytest del proyecto,
con SQLite para las pruebas correspondientes. Conservar las versiones fijadas
en `pyproject.toml` y `requirements-test.txt`; no agregar dependencias.
Base inspeccionada: rama `MDA-5-escalamiento`, HEAD `aec1447`, más el spec y
el backlog locales. La implementación de MDA-1 y MDA-4 ya está en esa base.

Separar una regla pura de transición, un repositorio transaccional y un
adaptador manual autenticado. Persistir nivel e historial en la misma
transacción. La entrada identifica la solicitud y el nivel de origen: permite
distinguir un reintento de una nueva escalada y detectar una vista desactualizada.
El registro de éxito sirve también para reconstruir la confirmación original.

Los casos nuevos acreditados corresponden a tickets abiertos del flujo vigente.
No agregar una política de aceptación o rechazo de tickets cerrados, validadores
de cierre, respuestas ni asignaciones automáticas. MDA-3 resolverá el cierre;
las consultas existentes de tickets sintéticos cerrados conservan su regresión.
MDA-6 reutilizará reglas y escritura de nivel, sin incorporar aquí su procesador.

## Tabla de decisiones aprobadas

Todos los R de esta tabla pertenecen a MDA-5. El usuario aprobó D1–D10 y el
tratamiento C1 al aprobar expresamente el plan completo el 31/12/2026.

| ID | Decisión aprobada | Justificación | Alternativa descartada | Criterios cubiertos |
| --- | --- | --- | --- | --- |
| D1 | Regla pura `resolver_transicion(actual, origen)` y escritura de nivel en un repositorio común, sin roles, HTTP, reloj o SLA en la regla. | Una sola definición del siguiente nivel y del máximo, reutilizable por MDA-6. | Calcular `nivel + 1` en cada ruta o duplicarlo en el futuro procesamiento automático. | R3, R4, R5, R7 |
| D2 | `POST /tickets/{id}/escalamientos` con `solicitud_id` y `nivel_origen`; 200 con confirmación inmutable tanto para éxito inicial como para repetición. Entrada cerrada, sin nivel de destino. | Expresa intención y permite repetir exactamente la misma operación sin saltos ni descensos. | Incremento ciego, destino arbitrario, 201 inicial/200 repetido o devolver el ticket completo con datos variables. | R3, R4, R6, R7, R11, R12 |
| D3 | Identidad técnica de solicitud `(ticket_id, solicitud_id)`; comparar persona autenticada y nivel de origen con el registro existente antes de resolver otra transición. Retener éxitos sin caducidad ni caché local. | El reintento sobrevive a reinicios, cambio posterior de nivel y reemplazo de token de la misma identidad. | Token como identidad, deduplicación en memoria, reutilizar una clave con contenido distinto o expirar resultados sin acuerdo funcional. | R1, R2, R6, R8, R11 |
| D4 | Bloqueo de fila en PostgreSQL y `BEGIN IMMEDIATE` en SQLite, adquirido antes de leer ticket e historial; una transacción por comando. | Serializa intentos sobre el mismo ticket entre conexiones e instancias y evita decidir sobre una lectura antigua. | Mutex por proceso, SQLite en memoria para acreditar carreras, leer-modificar-escribir sin exclusión o suponer que `FOR UPDATE` funciona igual en SQLite. | R3, R5, R6, R7, R8, R11 |
| D5 | Tabla aditiva `ticket_escalamientos` y nueva revisión `0002_escalamiento`, sin modificar columnas ni migración inicial de tickets. | Conserva auditoría e idempotencia durables sin contaminar los datos o SLA existentes. | Historial dentro de un campo del ticket, bitácora en logs, alterar `0001_create_tickets` o guardar intentos pendientes visibles. | R5, R6, R8, R9, R10, R11, R12 |
| D6 | Operación de autorización `escalate` en la dependencia común y protección del nuevo POST antes de decodificar el cuerpo; historial con permiso `read`. | Aplica la matriz aprobada, también en reintentos y cuerpos malformados. | Reutilizar el permiso llamado `create`, aceptar roles del cliente, cachear autorización entre solicitudes o permitir lectura anónima del historial. | R1, R2, R6, R10, R11 |
| D7 | Actualizar exclusivamente `nivel_soporte`; reloj de historial inyectable después de adquirir exclusión, UTC persistido y salida Buenos Aires con microsegundos. | Evita cambios accidentales y permite confirmar el mismo evento sin recalcular tiempo o SLA. | Reescribir el ticket completo, usar fecha de recepción como si fuera la escalada, truncar por las reglas de creación o generar hitos de atención. | R5, R6, R8, R9, R11, R12 |
| D8 | Historial separado mediante `GET /tickets/{id}/escalamientos`, con `items`, orden por nivel anterior e ID; DTO nuevos sin ampliar creación, detalle ni listado vigentes. | Mantiene sus contratos exactos y ofrece todas las escaladas manuales, actualmente como máximo dos por ticket. | Inyectar historial en los DTO anteriores, paginación innecesaria o ordenar solo por un reloj que podría retroceder. | R9, R10, R12 |
| D9 | Pruebas propias en `tests/mda_5/`, registro explícito por historia y matriz R1–R12 con aserciones de datos, SQL y resultados. | Acredita comportamiento propio y conserva la identidad de las regresiones de MDA-1/MDA-4. | Contar criterios homónimos de otra fase, rutas ficticias, tests que solo verifiquen status o cambiar los gates. | R1–R12 |
| D10 | Migración probada desde 0001 y desde vacío; regresión completa, PostgreSQL real y servidor Compose. Adaptación histórica limitada al acuerdo C1 aprobado abajo. | El esquema evoluciona y afecta cuatro archivos aprobados; SQLite, recolección y checks del harness tienen alcances diferentes. | Saltar regresiones, quitar aserciones de tickets, modificar versiones o presentar CI de recolección como validación funcional. | R1–R12, especialmente R5, R11, R12 |

## Componentes e interfaces

| Componente | Interfaz o cambio previsto | Límite |
| --- | --- | --- |
| `app/escalamiento.py` nuevo | `resolver_transicion(nivel_actual, nivel_origen) -> Transicion` o resultado tipado de cambio/máximo/invariante inválida. | Regla pura; entradas 1/2/3, sin permisos, estado de cierre o prioridades. |
| `app/escalamiento_store.py` nuevo | Unidad de trabajo sobre `sqlalchemy.Connection`; lectura con exclusión, búsqueda de solicitud, actualización de nivel, inserción y consulta del historial. | Usa Core y tablas del mismo `Base`; el dueño de la unidad de trabajo hace commit/rollback. |
| `app/escalamiento_service.py` nuevo | `escalar_manual(engine, ticket_id, identidad_autorizada, solicitud, clock)`; `consultar_historial(engine, ticket_id)`. | Orquesta idempotencia y resultados manuales; no contiene una copia de la regla de niveles. |
| `app/escalamiento_http.py` nuevo | Rutas, autorización temprana, DTO de confirmación/historial y traducción de errores tipados. | No calcula niveles ni ejecuta reglas SLA. |
| `app/models.py` | Agregar `TicketEscalamiento` al `Base` existente. | Mantener `Ticket`, `from_create` y sus campos. Importar el modelo al cargar `Base` permite incluirlo en metadata/Alembic. |
| `app/schemas.py` | Nuevos DTO `EscalamientoCreate`, `EscalamientoConfirmado`, `HistorialEscalamientos`. | No modificar `TicketCreate`, `TicketDetail`, `TicketDetailSLA`, `TicketListItemSLA` ni sus respuestas. |
| `app/authorization.py`, `app/main.py` | Declarar/configurar `escalate_permission`, registrar las nuevas rutas y preparación de conexiones SQLite. | Mantener `create` y `read`, fallos cerrados, middleware SLA y protección del logger SQL. |
| `migrations/versions/0002_escalamiento.py` nueva | `down_revision = "0001_create_tickets"`. | Su creación corresponde a una futura tarea explícita; no se crea con este plan. |

El repositorio nuevo usa Core para controlar explícitamente el comienzo de
transacción por dialecto; no cambia los handlers existentes que usan `Session`.
No introducir un framework genérico de repositorios ni refactorizar toda la API.

### Regla reutilizable y frontera de MDA-6

`resolver_transicion` comprueba que los niveles son válidos, distingue origen
desactualizado antes del máximo y devuelve únicamente la transición 1→2 o 2→3.
Si origen y actual coinciden en 3, devuelve máximo alcanzado. Un dato persistido
fuera de 1/2/3 es un fallo de integridad, no un nuevo nivel válido.

La escritura común `aplicar_transicion(conexion, ticket_id, transicion)` solo
actualiza nivel, verificando origen y cantidad de filas afectadas. No hace
commit ni vuelve a calcular el siguiente nivel. La operación manual bloquea
primero el ticket y la invoca dentro de su transacción de nivel e historial.

MDA-6 podrá tomar el mismo bloqueo, invocar la regla y la escritura dentro de
su propia unidad de trabajo. Definirá cuándo hacerlo, sus marcas, identidad
automática, registro y coordinación con operaciones manuales. No deberá llamar
al endpoint ni fingir una identidad humana para reutilizar la regla. Este plan
no diseña esas políticas ni agrega campos para anticiparlas.

## Contratos HTTP propuestos

### Escalar

`POST /tickets/{id}/escalamientos`, autenticación Bearer vigente.
Identificador de ticket UUID. Cuerpo JSON exacto:

```json
{
  "solicitud_id": "11111111-1111-4111-8111-111111111111",
  "nivel_origen": 1
}
```

`solicitud_id` es un UUID generado por el cliente para una intención concreta.
Conservarlo al reintentar, también después de una respuesta perdida; generar
otro para una nueva escalada deliberada. `nivel_origen` es entero estricto
1/2/3: no admitir booleanos, cadenas o decimales por coerción. Los campos
adicionales, incluidos `nivel_destino`, rol, responsable o SLA, producen 422.
Por esa entrada cerrada, intentar un salto/descenso mediante un destino no
admitido se rechaza sin incorporar una operación de edición de nivel.

Respuesta 200 inicial y repetida, con los mismos campos y valores del evento:

```text
id: UUID de la escalada
ticket_id: UUID
solicitud_id: UUID
realizado_por: identidad sintética autenticada
fecha_escalamiento: datetime ISO 8601 con zona Buenos Aires y microsegundos
nivel_anterior: 1 o 2
nivel_nuevo: nivel_anterior + 1
```

No incluye el ticket completo, SLA actual ni una bandera distinta para el
reintento: un replay de 1→2 devuelve ese evento aunque el ticket ya esté en 3.
La credencial nunca se almacena ni aparece en la salida. Serializar el mismo
registro mediante un único DTO en el éxito inicial y el reintento.

La clave se limita al ticket, no es una credencial. Si ya existe con persona
o `nivel_origen` distintos, responder 409 `escalation_request_conflict` sin
modificar ni devolver el evento ajeno como si fuera propio. Dos personas con
UUID distintos realizan solicitudes distintas. Un token reemplazado conserva
el replay si resuelve la misma identidad y el permiso actual sigue vigente.

### Consultar historial

`GET /tickets/{id}/escalamientos`, permiso `read` para los tres roles.
Respuesta 200 `{"items": [...]}` con los mismos DTO de evento; sin escaladas,
`{"items": []}`. Orden `nivel_anterior ASC, id ASC`, que conserva la progresión
aunque dos momentos coincidan o el reloj retroceda. No agregar filtros ni
paginación: el alcance actual solo permite dos avances de nivel por ticket.
Un ticket inexistente devuelve 404, diferente del historial vacío.

Los POST/GET anteriores de tickets mantienen exactamente sus estructuras y
tipos actuales. El único valor del ticket que cambia al escalar es su nivel.
La consulta del historial hace solo lecturas, sin bloquear para actualizar,
crear registros, extender autenticación o disparar otra escalada.

### Errores y precedencia

Reutilizar `ErrorResponse`, `OperationError`, `ValidationErrors` y el handler
seguro existente, sin copiar cuerpos, SQL, URLs de base o credenciales al error.

| Caso | HTTP / código propuesto | Resultado |
| --- | --- | --- |
| Credencial ausente, inválida, vencida o revocada | 401 y códigos/`WWW-Authenticate` de MDA-1 | Sin consulta ni modificación del ticket o historial. |
| Operaciones intenta POST | 403 `permission_denied` | No revelar existencia ni contenido, incluso con cuerpo inválido. |
| JSON, ID o campos inválidos/adicionales | 422, formato de validación vigente | Indicar campo; sin escrituras. |
| Ticket inexistente después de autorizar | 404 `ticket_not_found` | Sin crear ticket o historial. |
| Reutilización incompatible de `solicitud_id` | 409 `escalation_request_conflict` | Sin cambios. |
| Origen distinto del nivel actual | 409 `support_level_changed`, campo `nivel_origen` | Indicar que debe revisar el ticket; también si ahora está en 3. |
| Nueva intención desde nivel actual 3 | 409 `support_level_limit`, campo `nivel_origen` | Máximo alcanzado; sin cambios. |
| Configuración ausente/invalidada | 503 `configuration_error` | Reutilizar el fallo cerrado de la aplicación. |
| Indisponibilidad o espera de bloqueo agotada | 503 `persistence_unavailable` | No tratarla como máximo ni como origen desactualizado; rollback y permitir reintento con la misma clave. |
| Otro fallo SQL/integridad o de persistencia | 500 `persistence_error` | Rollback completo; mensaje sin detalles internos. |

Autorizar antes de decodificar el cuerpo del POST, igual que la protección
temprana de creación, pero usando su propio permiso y estado de petición.
No reutilizar directamente `ProtectedCreationRoute`, que invoca `create`.
El adaptador de escalamiento conserva 401/403 ante JSON roto y reutiliza la
traducción segura 400→422 de los cuerpos no decodificables. Las lecturas usan
la dependencia común `read` antes de SQL. La autorización se resuelve en cada
petición, incluido el reintento; no se comparte entre peticiones ni procesos.

## Persistencia y evolución del esquema

Agregar únicamente `ticket_escalamientos`:

| Columna / restricción | Propuesta |
| --- | --- |
| `id` | UUID, clave primaria generada por el servicio. |
| `ticket_id` | UUID no nulo; FK a `tickets.id`, sin borrado en cascada. |
| `solicitud_id` | UUID no nulo, proporcionado por el cliente. |
| `realizado_por` | Texto no nulo con la identidad configurada; no token ni rol elegido por el cliente. |
| `fecha_escalamiento` | Fecha con zona; reutilizar la conversión UTC/Buenos Aires de `TicketDateTime`, sin truncar al minuto. |
| `nivel_anterior`, `nivel_nuevo` | Enteros no nulos; checks de origen 1/2 y destino igual a origen + 1. |
| Unicidad | `(ticket_id, solicitud_id)`; respalda una confirmación por solicitud en ese ticket. |
| Índice de consulta | `(ticket_id, nivel_anterior, id)`. |

No persistir rechazos, solicitudes en curso visibles, motivos, cuerpos HTTP
completos ni situaciones/vencimientos SLA. No purgar éxitos o perderlos al
reiniciar. Persona y nivel anterior completan la comparación de la solicitud,
sin indexar una identidad de longitud no limitada por el contrato actual.

La nueva migración crea tabla, restricciones e índice. No modifica 0001 ni los
campos o datos de tickets; no inventa historia para tickets existentes.
Probar upgrade desde vacío, upgrade 0001→0002 con tickets preexistentes y
repetición de `upgrade head`; `alembic check` debe concordar con metadata.
Probar downgrade solo en bases temporales: elimina la tabla nueva y conserva
tickets, con pérdida explícita del historial eliminado. No ejecutarlo sobre
datos de trabajo como parte del flujo de entrega.

Activar `PRAGMA foreign_keys=ON` en las conexiones SQLite de la API y de las
fixtures nuevas antes de iniciar transacciones. La migración declara la FK y
las pruebas comprueban su efectividad, no solo su existencia en metadata.
[SQLite requiere habilitar las FK por conexión](https://www.sqlite.org/foreignkeys.html).

## Unidad de trabajo y concurrencia

### Propiedad de la transacción

El adaptador de unidad de trabajo abre una conexión y posee exclusivamente
begin/commit/rollback. Los repositorios reciben esa `Connection`; no abren
sesiones independientes ni confirman por su cuenta. Usar consultas Core del
modelo existente y del nuevo registro para evitar mezclar transacciones
implícitas de `Session` con el inicio específico de SQLite.

- **PostgreSQL:** transacción `READ COMMITTED`, `SELECT ... FOR UPDATE` sobre
  el ticket antes de leer su nivel y las solicitudes registradas. Una segunda
  conexión espera el bloqueo y después observa la fila actualizada; conservar
  la exclusión hasta commit/rollback. No usar `NOWAIT` o `SKIP LOCKED` para
  convertir un reintento en otro resultado funcional.
  [Semántica de bloqueos de fila de PostgreSQL 18](https://www.postgresql.org/docs/18/explicit-locking.html).
- **SQLite:** comenzar con `BEGIN IMMEDIATE` como primer acceso de la unidad
  de trabajo, antes de cualquier SELECT, y finalizar explícitamente con
  commit/rollback. No hacer previamente un `Session.begin()` o un BEGIN
  adicional sobre esa conexión. La exclusión es por escritor de base, no por
  fila; las pruebas usan archivo y conexiones distintas. No cambiar el modo
  de diario ni aplicar este inicio a los GET.
  [Transacciones y único escritor en SQLite](https://www.sqlite.org/lang_transaction.html).

La espera permite que el original termine y que el reintento obtenga su
confirmación. Un timeout real o caída de base es un fallo operacional de R11,
no una alternativa de éxito para R6 ni evidencia de que se cumplió ese criterio.
No agregar un 202, un éxito provisional o un conflicto de nivel para la misma
solicitud en curso. Las pruebas de éxito liberan el bloqueo de manera controlada
antes del timeout del driver; las de indisponibilidad verifican el error y la
ausencia de efectos parciales, separadamente. No prometer éxito si falla el
transporte o la base; repetir la clave recupera un éxito que ya se confirmó.

### Secuencia de una operación manual

1. Resolver autenticación y permiso; validar ID/cuerpo sin acceder a datos.
2. Abrir unidad de trabajo y adquirir exclusión. Si no existe el ticket,
   terminar con 404 sin registro de escalada.
3. Consultar `(ticket_id, solicitud_id)` dentro de esa transacción. Si existe y
   coincide persona/origen, reconstruir el DTO original; no consultar la regla
   de nivel ni el reloj. Si no coincide, terminar con conflicto de solicitud.
4. Para una solicitud nueva, invocar la regla pura con actual/origen. Origen
   cambiado devuelve el aviso incluso si actual es 3; actual=origen=3 devuelve
   máximo. Los casos rechazados no actualizan tablas.
5. Para una transición válida, obtener una vez el momento de realización y
   actualizar solo nivel mediante la escritura común; insertar su registro
   con identidad autenticada. Verificar que se afectó una sola fila del ticket.
6. Construir y validar el DTO dentro del alcance de la transacción y confirmar
   ambos cambios. Enviar la respuesta solo después de commit exitoso.
7. Ante un fallo, rollback de toda la operación y traducción segura del error.
   Nunca confirmar nivel antes que historial o compensar con otra transacción.

La misma solicitud que llega por otra instancia espera el bloqueo y encuentra
el registro del primer éxito: ambas respuestas coinciden. Dos claves distintas
con el mismo origen se serializan: la segunda encuentra un origen cambiado y
no avanza. Si la segunda petición llega después del commit, ocurre lo mismo.
Una nueva solicitud desde el nuevo nivel sí puede avanzar. No se decide sobre
una instancia ORM cacheada antes de adquirir el bloqueo.

Las restricciones son una defensa adicional. Una violación inesperada no se
convierte genéricamente en un replay ni en éxito; hace rollback y falla de forma
segura. Todas las escrituras del nuevo nivel pasan por este protocolo. MDA-6
deberá integrarse con él, no escribir por fuera duplicando las reglas.

## C1 — Evolución de pruebas aprobadas: tratamiento aprobado

El esquema actual solo tiene revisión 0001. La migración aditiva propuesta es
incompatible con estas expectativas históricas leídas, no con el contrato de
campos del ticket:

| Archivo aprobado | Expectativa afectada | Adaptación propuesta |
| --- | --- | --- |
| `tests/test_r05_r25_t15_postgres.py` | Líneas 23 y 39: tablas exactas `alembic_version`/`tickets` y revisión 0001 tras `upgrade head`. | Exigir además `ticket_escalamientos` y la revisión fija 0002 propuesta. Conservar todos los checks de columnas, datos, tiempos, consultas y `alembic check`. |
| `tests/test_r24_r29_t15_deployed.py` | Línea 30: revisión 0001 del servidor desplegado migrado a head. | Exigir 0002 sin cambiar las pruebas de versiones, aislamiento, reinicios, credenciales o logs. |
| `tests/mda_4/test_existentes.py` | Línea 42: revisión 0001 tras migrar a head. | Exigir 0002, conservando íntegros los oráculos de tickets existentes, hitos ausentes y SLA. |
| `tests/mda_4/test_postgres.py` | Línea 144: revisión 0001 tras migrar a head. | Exigir 0002, conservando conversiones, cantidad/tipo de consultas, contratos y SLA. |

No sustituir las aserciones por “alguna revisión” o por un subconjunto de
tablas, ni deducir el esperado de la propia migración ejecutada. Se mantienen
IDs, asignación de historia y toda aserción ajena a esa evolución del esquema.
Las nuevas pruebas de MDA-5 deben verificar explícitamente tanto 0001 como
0002 y la preservación al migrar entre ellas.

El usuario aprobó este tratamiento acotado al aprobar el plan completo el
31/12/2026. La futura T02 identifica explícitamente la migración nueva y la
adaptación de estos cuatro archivos; este desglose no inicia su implementación.
No ampliar la lista durante la implementación sin mostrar el nuevo caso.
No modificar la migración inicial, omitir estos tests ni ocultar fallos mediante
skips, xfail o filtros. No se detectó un vacío funcional por este punto.

## Estrategia de pruebas y cobertura por criterio

Crear `tests/mda_5/__init__.py` y fixtures propias con identidades sintéticas,
autorización real, migraciones y sesiones/conexiones independientes. Los nombres
de módulos siguientes son propuestas y todavía no existen; su incorporación
se organiza en [tasks.md](tasks.md).

| Criterio | Decisiones | Comprobación prevista | Módulo propuesto en `tests/mda_5/` |
| --- | --- | --- | --- |
| R1 | D3, D6, D9, D10 | POST, replay e historial con token ausente, malformado, inválido, vencido y revocado; JSON roto; sin SQL de tickets ni datos revelados; precisión de credenciales intacta. | `test_acceso.py`, `test_compose.py` |
| R2 | D6, D9, D10 | Soporte/producto e ingeniería escalan tickets ajenos; operaciones recibe 403 incluso con cuerpos inválidos; no escrituras ni dependencia de creador/asignación. | `test_acceso.py`, `test_http.py` |
| R3 | D1, D2, D4, D9 | 1→2 y 2→3 para ambos roles, todas las prioridades, sin motivo/asignación y antes/después de vencer; respuesta y nivel persistido exactos. | `test_dominio.py`, `test_http.py` |
| R4 | D1, D2, D9 | Actual=origen=3 rechaza; destinos/ediciones adicionales no admitidos producen 422; nunca 1→3, descenso o nivel 4; sin efectos. | `test_dominio.py`, `test_http.py` |
| R5 | D1, D4, D5, D7, D10 | Snapshot de todas las columnas en otra conexión: cambia solo nivel; conservar asignación sintética, fechas, textos y prioridad; sin nuevos hitos y con idéntico SLA para igual referencia. | `test_conservacion.py`, `test_migraciones.py`, `test_postgres.py` |
| R6 | D2, D3, D4, D5, D7, D9 | Mismo 200/cuerpo antes/después de reinicio, token reemplazado con misma identidad, paso posterior a 3 y pérdida simulada de respuesta; duplicado en curso recibe misma confirmación; un evento y un avance. | `test_reintentos.py`, `test_concurrencia.py`, `test_postgres.py`, `test_compose.py` |
| R7 | D1, D2, D4, D9 | Dos claves distintas desde 1 y desde 2: un éxito y un aviso; petición antigua sin superposición también recibe aviso; actual 3 no cambia esa precedencia para origen 2. | `test_concurrencia.py`, `test_http.py`, `test_postgres.py` |
| R8 | D3, D4, D5, D7, D9 | Evento único con persona de credencial, hora controlada y transición; unicidad/checks/FK efectivos; sin entradas por rechazos o replay y sin credenciales guardadas. | `test_historial.py`, `test_migraciones.py`, `test_postgres.py` |
| R9 | D5, D7, D8, D9 | Los tres roles ven el nuevo nivel en detalle/listado después de commit y desde otra instancia; conservar campos y tipos previos más el SLA vigente. | `test_conservacion.py`, `test_postgres.py`, `test_compose.py` |
| R10 | D5, D6, D8, D9 | Tres roles leen eventos ajenos, orden determinista, vacío frente a inexistente, sin backfill ni escrituras; evento previo permanece igual. | `test_historial.py`, `test_postgres.py` |
| R11 | D2, D3, D4, D5, D6, D9, D10 | Fallos antes/después de actualizar nivel e insertar evento, antes del commit; rollback observado y siguiente solicitud sana; JSON/UUID inválidos, 404, conflicto de clave, indisponibilidad y logs seguros. | `test_http.py`, `test_conservacion.py`, `test_postgres.py`, `test_compose.py` |
| R12 | D2, D5, D7, D8, D9, D10 | Igualdad exacta de respuestas previas, filtros, orden, total/paginación, vacíos; todas las lecturas solo SELECT y sin cambios de nivel/historial, también cruzando minuto SLA; regresión completa MDA-1/MDA-4. | `test_conservacion.py`, `test_postgres.py`, `test_compose.py`, suites existentes |

Cobertura de diseño: **12/12 criterios**, no evidencia de pruebas implementadas.
Parametrizar cuando el mismo resultado debe sostenerse para distintos roles,
prioridades o motores, sin usar el propio servicio para fabricar el oráculo.

### Carreras reproducibles y fallos

- SQLite sobre archivo temporal compartido y PostgreSQL sobre esquema temporal
  aislado, con dos conexiones y dos instancias de API/engine. No acreditar
  concurrencia mediante llamadas secuenciales o un único cliente serializado.
- Coordinar con eventos/barreras y límites de espera de pruebas: detener el
  primer comando después del bloqueo y observar que el segundo llega al intento
  de bloqueo antes de liberar al primero. No esperar que el segundo adquiera el
  mismo bloqueo para liberar al primero; eso provocaría un deadlock del test.
- Verificar por separado misma clave, claves distintas, origen 1/2, replay con
  nivel posterior, commit del primero y rollback del primero. El caso original
  fallido acredita R11; no inventa una confirmación exitosa para R6.
- Inyectar fallos SQL y de commit de forma controlada. Una respuesta de transporte
  perdida después de un commit exitoso se trata como replay, no como rollback
  de una operación ya realizada. Leer todos los datos desde otra conexión.
- Comprobar que tickets distintos pueden progresar concurrentemente en PostgreSQL;
  en SQLite la serialización global de escritores es una limitación del motor,
  no un objetivo de rendimiento del servicio productivo.

### Preparación sin otras historias y regresiones

Los niveles 2/3 se obtienen con las propias escaladas o con fixtures sintéticas
para pruebas de dominio. La asignación preexistente se prepara directamente
en la base: no se implementa un endpoint de MDA-2. El SLA vencido se prepara
controlando el reloj, sin dormir ni ejecutar MDA-6. No se registran respuestas
ni cierres reales; los hitos sintéticos conservan el límite probatorio de MDA-4.

Ejecutar toda `tests/`, con especial atención a autenticación/reemplazo de
tokens, rollback y logs de MDA-1; contratos de creación/detalle/listado y
preservación temporal/sin efectos de MDA-4; contratos PostgreSQL y Compose.
Mantener las pruebas actuales de consultas de estados sintéticos cerrados,
sin convertirlas en prueba ni definición del escalamiento tras el cierre.

## Trazabilidad vigente

Reutilizar `scripts/trazabilidad_historias.py`, `gates/trazabilidad.py` y el
verificador existente, sin modificar su interpretación de historia/criterio.
Al crear las primeras pruebas reales y el paquete, agregar a
`specs/trazabilidad.toml`, conservando `version = 1` y las entradas actuales:

```toml
[historias."MDA-5"]
rutas = ["tests/mda_5"]
```

No registrar el directorio mientras no exista. Las funciones comienzan con IDs
consecutivos, por ejemplo `test_r6_r8_reintento_en_curso_confirma_un_evento`.
Las pruebas de otras historias son regresión; incluso adaptadas por C1 siguen
acreditando únicamente su historia original. Un test sin asignación no acredita
MDA-5. Mantener `tests/mda_5/__init__.py` para evitar colisiones entre módulos.

El cierre en esta rama selecciona MDA-5 por las primeras cinco líneas del spec
y por su nombre de rama. Conserva JUnit `xunit1`, origen de archivo/función,
ejecución de toda la regresión del perfil y rechazo de omisiones en el completo.
La entrega futura debe mostrar historia, R, archivo/función, resultado y alcance;
el nombre del test y el gate no sustituyen la revisión de las aserciones.

## Comandos de validación y alcance

Desde la raíz, Bash. Para la aplicación: entorno Python 3.14 activo, dependencias
fijadas instaladas según README y configuración sintética externa. No modificar
versiones ni imprimir variables sensibles. Las rutas `tests/mda_5` son futuras:
los comandos correspondientes se ejecutarán cuando existan y se implemente
el diseño aprobado, no para acreditar el documento actual.

### Documentación y herramientas

```bash
git diff --check
PYTHONDONTWRITEBYTECODE=1 python3 -B gates/trazabilidad.py
PYTHONDONTWRITEBYTECODE=1 python3 -B evals/eval_spec.py specs/003-escalamiento/spec.md
env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider scripts/tests/test_trazabilidad_historias.py .agents/skills/cerrar-fase/tests gates/tests evals/tests
python -m ruff check --select E,F,W --ignore E501 .
```

`diff --check` controla espacios de archivos seguidos; comprobar además el
contenido nuevo sin seguimiento. El gate controla existencia por historia,
no comportamiento ni aprobación; la eval mide forma del spec, no el diseño.
La suite de herramientas protege la trazabilidad y los perfiles; Ruff es lint.
`-o addopts=` no elimina `PYTEST_ADDOPTS`: se retira también esa variable para
evitar selecciones silenciosas. No ampliar ni relajar los gates para pasar.

### Dominio, HTTP SQLite y regresión parcial

```bash
env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_5 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
```

La suite propia verifica sus oráculos y SQLite, incluidos locks reales de ese
motor; no acredita PostgreSQL. El verificador ejecuta además toda la regresión
SQLite de `tests/` y exige R1–R12 aprobados propios: informa verificación parcial.

### PostgreSQL, migraciones y servidor desplegado

Preparar Docker y una base sintética de pruebas separada según README;
`TEST_DATABASE_URL` debe estar configurada para las fixtures PostgreSQL del
host. Estas crean y eliminan su propio esquema temporal, sin borrar esquemas
de trabajo. Las fixtures Compose crean proyectos únicos y limpian sus recursos.

```bash
docker compose config --quiet
env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_5 -q -o addopts= -m postgres -p no:cacheprovider -W error
env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_5 -q -o addopts= -m compose -p no:cacheprovider -W error
env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil completo
```

La configuración Compose no prueba migración ni servicio. PostgreSQL acredita
la exclusión por fila, persistencia y constraints del motor real. Las pruebas
Compose verifican el nuevo HTTP desplegado, reinicio/replay, historial, acceso
y conservación de las consultas anteriores. El perfil completo ejecuta toda
`tests/` sin filtros de marcadores, exige evidencia propia y cero omisiones.
Ninguno de estos resultados se da por ejecutado al preparar el plan.

### Empaquetado e imagen

```bash
docker build --tag mesa-mda5-plan-validation .
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda5-plan-validation python -m pytest tests --collect-only -q -o addopts= -p no:cacheprovider -W error
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda5-plan-validation python -m pytest tests/mda_5 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
```

El Dockerfile ya copia `app`, `migrations`, `specs` y `tests`, y la búsqueda de
paquetes incluye `app.*`; no necesita reglas nuevas para estos módulos.
Verificar imports y recolección sin montar el checkout, bajo UID 10001. La
ejecución SQLite en la imagen no prueba el servidor ni PostgreSQL. El cierre
se ejecuta en el host: la imagen no copia `scripts` o `.agents`.

CI actual: Harness Linux prueba herramientas en 3.12/3.14 y construye la imagen,
recolecta la suite y ejecuta T16; eso no ejecuta toda la aplicación. No atribuir
al CI actual la concurrencia ni el perfil completo. La evidencia funcional de
MDA-5 se generará con los comandos anteriores y se registrará en su entrega.

## Estado de aprobación y desglose

- **D1–D10:** aprobadas por el usuario el 31/12/2026; cobertura de diseño
  R1–R12 completa. [T01–T16](tasks.md) están propuestas para revisión, sin
  pruebas o implementación generadas.
- **Atención al implementar D2/D3:** rutas, DTO, códigos, clave por ticket y comparación
  de persona/origen; una clave reutilizada con otro contenido es error del
  contrato técnico, no una escalada adicional autorizada.
- **Atención al implementar D4/D5:** exclusión distinta por motor, tabla aditiva,
  migración nueva y durabilidad del resultado; validar ambas implementaciones.
- **C1:** tratamiento acotado aprobado para cuatro archivos de pruebas históricas,
  identificado en T02; no habilita cambios generales a pruebas aprobadas.
- **Gate siguiente:** revisar el desglose y esperar autorización para iniciar
  implementación. No se detectaron reglas funcionales nuevas necesarias
  para el alcance actual; cualquier vacío que aparezca vuelve al spec.

Inspección realizada: spec, constitución, contratos y código de autenticación,
autorización, tickets, modelos, fixtures, migración inicial, trazabilidad,
verificador, Docker y CI. El intérprete disponible para herramientas es
Python 3.12.3; `python3.14` informa 3.14.10 y no tiene pytest, SQLAlchemy,
Alembic ni Ruff disponibles en ese intérprete. No se activó ni instaló un
entorno de aplicación, ni se ejecutaron pruebas funcionales, Docker o CI.
Las comprobaciones documentales actuales se informan por separado de los
comandos de validación futura; resultados históricos de MDA-4 no acreditan MDA-5.
