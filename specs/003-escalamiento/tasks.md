# MDA-5 — Tareas: escalamiento manual

Estado: desglose para revisión; **T01–T16 pendientes**. El usuario aprobó el
[spec](spec.md) y el [plan completo](plan.md), D1–D10 y C1, el 31/12/2026 al
solicitar estas tareas. Esto no inicia implementación ni autoriza commits.
Base: `MDA-5-escalamiento`, HEAD `aec1447`, más los documentos locales.

## Condiciones comunes de ejecución

- Seguir la [constitución](../../constitution.md), MDA-5/R1–R12 y D1–D10/C1.
  `003` es el orden de implementación; no renumerar historia, criterios o tareas.
- **En cada tarea:** escribir primero el test del comportamiento → ejecutar y
  comprobar RED por la aserción funcional prevista → implementar el mínimo →
  comprobar GREEN → refactorizar conservando GREEN → correr regresiones →
  mostrar diff y evidencia → preparar un commit por tarea, sujeto a autorización.
  Cada apartado concreta ese ciclo; no se ejecuta durante este desglose.
- Importaciones ausentes, dependencias, Docker o bases indisponibles no son
  RED funcional. Preparar la interfaz mínima importable que permita observar
  la aserción prevista. Si la prueba ya pasa, registrar esa garantía como
  regresión y la ausencia de RED nuevo: no romper código para fabricar TDD.
  En las tareas de verificación se implementan solo correcciones justificadas
  por fallos observados y dentro del alcance aprobado.
- Antes de cada propuesta de commit: pruebas nuevas y toda la suite SQLite
  de aplicación verdes; agregar las pruebas PostgreSQL/Compose afectadas por
  ese cambio. No mantener una regresión conocida en rojo para otra tarea.
  La provisión de esos entornos es prerrequisito cuando resulten afectados.
- Una suite verde durante el desarrollo no significa que R1–R12 estén completos.
  El verificador de cierre puede señalar cobertura propia pendiente hasta T16.
  No omitir pruebas, usar xfail/skips para ocultar fallos ni marcar el backlog.
- Registrar en `validation.md`, al implementar cada tarea: entorno y comandos,
  aserción/causa de RED, GREEN, regresiones, límites, archivos cambiados y diff.
  El registro se inicia en T01; hoy no se crea evidencia de ejecución ficticia.
- Preparar el mensaje `MDA-5 T<k>: <qué>` y la lista exacta de rutas para stage,
  con exclusiones explícitas. Esperar autorización antes de stage o commit;
  push, PR y merge requieren autorización expresa separada. Preservar cambios
  ajenos, incluido `docs/prueba_hook_extension.md`.
- T02 es el único trabajo previsto de creación de migración y aplicación de
  C1: nueva 0002 y cuatro archivos históricos identificados. No modificar 0001,
  ampliar C1 ni alterar migraciones ya creadas sin una tarea explícita acordada.
  No se prevén cambios de versiones o dependencias en ninguna tarea. Si fueran
  necesarios, preguntar y acordar trabajo explícito antes de modificarlas.
- No implementar flujos MDA-2/MDA-3, políticas para escalar tickets cerrados,
  automatización MDA-6, notificaciones, filtros ni reportes nuevos. Las pruebas
  de consulta existentes de estados sintéticos cerrados siguen siendo regresión.

Las estimaciones incluyen TDD, regresión y preparación de diff/commit. Excluyen
instalaciones, descargas, esperas de servicios y revisión humana; no son un plazo
garantizado. **Crítica** identifica impacto especial en reglas, permisos,
integridad, concurrencia o cierre. “No” no significa opcional: todas las tareas
son necesarias. Las dependencias expresan prerrequisitos, no delegación paralela.

## Lista y resultados verificables

Todos los criterios de esta tabla son de **MDA-5**. “Parcial” o “base” no acredita
el criterio completo; la matriz posterior identifica su integración final.

| ID | Objetivo y resultado verificable | Criterios cubiertos | Dependencias | Horas | Crítica |
| --- | --- | --- | --- | ---: | --- |
| T01 | Regla pura reutilizable y primeras pruebas propias: solo 1→2/2→3, origen cambiado antes de máximo y rechazo de niveles inválidos. | R3, R4, R7, parciales | Spec y plan aprobados | 1.5 | Sí |
| T02 | Crear tabla/migración aditiva y aplicar C1 en la misma entrega; datos previos intactos, constraints efectivos y regresiones del esquema verdes. | Base de R5, R6, R8, R10, R11, R12 | T01 | 4 | Sí |
| T03 | DTO nuevos de entrada/confirmación/historial: entrada estricta y salida estable, sin ampliar contratos anteriores. | Base de R3, R4, R6, R8, R10, R11, R12 | T01 | 1.5 | No |
| T04 | Extender autorización con `escalate`: matriz real, identidad vigente y configuración que falla cerrada. | R1, R2 parciales; base de R10 | T01 | 1.5 | Sí |
| T05 | Unidad de trabajo y escritura común: exclusión antes de leer, un solo dueño de commit/rollback y cambio exclusivo de nivel. | Base de R3, R5, R6, R7, R8, R11 | T01, T02 | 2.5 | Sí |
| T06 | Servicio manual secuencial: transición e historial atómicos, replay inmutable y precedencia correcta de conflictos/máximo. | R3–R8, R11, parciales | T03, T05 | 3 | Sí |
| T07 | Fallos operacionales y rollback: nunca queda nivel sin evento o evento sin escalada; siguiente solicitud sana. | R5, R8, R11 | T06 | 2 | Sí |
| T08 | Integrar POST protegido antes de JSON: contratos, códigos y permisos reales, sin modificar creación/GET existentes. | R1–R4, R6, R7, R11; parcial R12 | T04, T07 | 3 | Sí |
| T09 | Integrar consulta de historial: tres roles, orden estable, vacío distinto de inexistente y lecturas sin efectos. | R1, R8, R10; parcial R12 | T08 | 2 | No |
| T10 | Completar reintentos HTTP y ciclo de credenciales: mismo cuerpo tras reinicio, token reemplazado, respuesta perdida y nivel posterior. | R1, R2, R6, R8, R11 | T09 | 2 | Sí |
| T11 | Concurrencia SQLite real: misma clave confirma una vez; claves distintas desde igual origen producen un éxito y un aviso. | R3, R6, R7, R8, R11 | T10 | 3 | Sí |
| T12 | Contratos PostgreSQL de datos, migración y servicio/HTTP, con tipos, zona, constraints y conservación reales. | R3–R6, R8–R12 | T09 | 2.5 | Sí |
| T13 | Concurrencia PostgreSQL entre instancias: exclusión por fila, replay en curso y rollback sin efectos duplicados. | R3, R6, R7, R8, R11 | T11, T12 | 3 | Sí |
| T14 | Conservación integral de ticket/SLA/seguridad: contratos exactos, relojes separados, solo SELECT y sin datos confidenciales en logs. | R1, R2, R5, R9, R10, R11, R12 | T10, T13 | 2.5 | Sí |
| T15 | Imagen y servidor Compose: imports sin checkout, POST/historial desplegados, replay tras reinicio y regresiones relevantes. | Integración de R1–R12; empaquetado no acredita por sí solo un R | T14 | 3 | Sí |
| T16 | Circuito integrado final, auditoría R1–R12, perfil completo sin omisiones y entrega documental para revisión humana. | Auditoría R1–R12; integración R5, R6, R8–R10, R12 | T15 | 2 | Sí |
| **Total** | **16 tareas pendientes; sin implementación ni commits autorizados por este documento.** | | | **39** | |

### T01 — Regla de transición y trazabilidad inicial

- [ ] T01 pendiente.
- **Test/RED:** crear `tests/mda_5/__init__.py` y `test_dominio.py`; comprobar
  1→2, 2→3, actual=origen=3, origen 2/actual 3 y niveles fuera de 1/2/3.
  La falta de módulo no cuenta como RED; observar la aserción de transición
  o resultado tipado correcto sobre una interfaz mínima importable.
- **Implementación:** `app/escalamiento.py`, sin HTTP, roles, reloj, estado o
  prioridad. Al existir paquete y pruebas reales, agregar solo la entrada
  `[historias."MDA-5"]` con `rutas = ["tests/mda_5"]` a la trazabilidad vigente.
- **GREEN/resultado:** oráculos explícitos, regresión SQLite y controles de
  trazabilidad; el dominio no conoce FastAPI, sesiones ni SLA. Iniciar el
  registro de evidencia sin atribuir cobertura HTTP/persistencia a estos tests.
- **Commit propuesto:** `MDA-5 T1: definir reglas de escalamiento manual`.

### T02 — Esquema aditivo y evolución histórica C1

- [ ] T02 pendiente.
- **Test/RED:** en `test_migraciones.py`, migrar al head disponible y demostrar
  mediante una aserción de esquema la ausencia de `ticket_escalamientos`.
  No usar el error de “revisión 0002 inexistente” como RED. Agregar oráculos
  fijos para upgrade desde vacío y 0001 con tickets, FK, unicidad, niveles,
  tiempo con zona, upgrade repetido y downgrade en bases temporales.
- **Implementación explícita:** agregar `TicketEscalamiento` al mismo `Base`
  y crear `migrations/versions/0002_escalamiento.py`, dependiente de 0001.
  Crear las constraints/índice del plan, sin columnas nuevas en `tickets`,
  backfill ni cambios en `0001_create_tickets.py` o versiones fijadas.
- **C1 en esta misma entrega:** actualizar únicamente expectativas fijas de
  revisión y conjunto de tablas en `tests/test_r05_r25_t15_postgres.py`,
  `tests/test_r24_r29_t15_deployed.py`, `tests/mda_4/test_existentes.py` y
  `tests/mda_4/test_postgres.py`. No editar otras aserciones, IDs o asignaciones.
  No hay commit intermedio de migración con esas regresiones conocidas en rojo.
- **GREEN/resultado:** SQLite, contratos PostgreSQL/Compose afectados y
  `alembic check` en bases aisladas; esquema exacto nuevo, conservación completa
  de tickets y datos, FK efectivas con conexiones preparadas y sin historia
  inventada. Ningún downgrade toca bases de trabajo.
- **Commit propuesto:** `MDA-5 T2: agregar historial persistente y migracion aditiva`.

### T03 — Contratos nuevos sin alterar las respuestas vigentes

- [ ] T03 pendiente.
- **Test/RED:** en `test_http.py` y `test_historial.py`, probar los DTO sin
  servidor: UUID de solicitud, entero estricto 1/2/3, rechazo de bool/texto/
  decimal y extras, salida de evento y `items`. Comprobar que creación y los
  modelos GET existentes conservan sus campos; el RED debe ser contractual.
- **Implementación:** agregar solo los DTO de D2/D8 en `app/schemas.py`, con
  entrada cerrada. Mantener errores seguros y formato temporal del plan.
- **GREEN/resultado:** serialización estable de un evento fijo, incluidos
  microsegundos/zona, y ningún campo de historial/SLA agregado al POST anterior.
  Reejecutar los contratos de esquemas previos y toda la regresión SQLite.
- **Commit propuesto:** `MDA-5 T3: definir contratos de escalamiento e historial`.

### T04 — Permiso específico de escalamiento

- [ ] T04 pendiente.
- **Test/RED:** en `test_acceso.py`, comprobar la dependencia real con los tres
  roles, tokens ausentes/inválidos/vencidos/revocados, identidad configurada y
  configuración ausente. Sondas de test pueden aislar la dependencia; todavía
  no acreditan la ruta definitiva ni su precedencia frente a JSON roto.
- **Implementación:** agregar `escalate` a `require_permission` y configurarlo
  en lifespan, sin aliasar `create` ni cambiar `create`/`read`. Ningún rol del
  cuerpo o cabecera inventada puede sustituir al de la credencial.
- **GREEN/resultado:** solo soporte/producto e ingeniería superan el permiso;
  lecturas mantienen los tres roles y los errores vigentes, sin SQL de tickets
  para rechazos. Regresión de autenticación, autorización y suite SQLite.
- **Commit propuesto:** `MDA-5 T4: incorporar permiso especifico de escalamiento`.

### T05 — Unidad de trabajo y repositorio común

- [ ] T05 pendiente.
- **Test/RED:** en `test_migraciones.py`, `test_conservacion.py` y casos de
  `test_postgres.py`, comprobar begin/commit/rollback reales, FK SQLite y
  escritura exclusiva de nivel. Detectar una escritura parcial o una conexión
  fuera de la unidad de trabajo mediante snapshots/SQL, sin simular el motor.
- **Implementación:** `app/escalamiento_store.py`, usando una `Connection`
  propiedad de la unidad de trabajo. SQLite inicia `BEGIN IMMEDIATE` antes
  de leer; PostgreSQL usa transacción y bloqueo de fila. Agregar preparación
  de FK por conexión SQLite en la API y fixtures nuevas. La escritura común
  recibe la transición ya resuelta y verifica origen/una fila afectada.
- **GREEN/resultado:** no hay doble BEGIN ni commits internos; el llamador
  controla la transacción y solo cambia `nivel_soporte`. Regresión SQLite y
  pruebas PostgreSQL afectadas; la carrera entre instancias se completa en
  T11/T13, sin atribuirla a estos casos secuenciales.
- **Commit propuesto:** `MDA-5 T5: implementar unidad de trabajo de escalamiento`.

### T06 — Servicio manual atómico e idempotente

- [ ] T06 pendiente.
- **Test/RED:** en `test_reintentos.py` y `test_historial.py`, ejercitar el
  servicio sobre base real con identidad interna autorizada: transición,
  evento, replay exacto, nueva intención, cambio de origen, máximo, ticket
  inexistente y misma clave con otra persona/origen. No atribuir autorización
  HTTP a una prueba del servicio.
- **Implementación:** `app/escalamiento_service.py`; bloquear, buscar solicitud
  antes de evaluar nivel, reutilizar la regla/escritura comunes y guardar evento
  junto al cambio. Reconstruir la misma confirmación del registro durable;
  obtener el reloj una vez solo para una escalada nueva, después del bloqueo.
- **GREEN/resultado:** una entrada por éxito, ningún efecto por rechazo o replay,
  prioridad de origen cambiado sobre máximo y mismo evento aunque el nivel
  actual sea posterior. Regresión SQLite y contratos de persistencia afectados.
- **Commit propuesto:** `MDA-5 T6: orquestar escalamiento manual e idempotencia`.

### T07 — Fallos, rollback y recuperación de la operación

- [ ] T07 pendiente.
- **Test/RED:** en `test_conservacion.py`, inyectar fallos antes/después del
  UPDATE y del INSERT, y antes de completar commit. Observar rollback y leer
  ticket/historial desde otra conexión. Separar del fallo de transporte que
  ocurre después de un commit exitoso y corresponde a replay.
- **Implementación:** completar limpieza de conexión/transacción y errores
  tipados del servicio/repositorio. Clasificar indisponibilidad/timeout de
  bloqueo sin confundirlo con origen cambiado o replay; no ocultar cualquier
  IntegrityError como éxito ni compensar con una segunda transacción.
- **GREEN/resultado:** cero cambios parciales, error sin SQL/credenciales y
  siguiente solicitud sana. Si los casos ya pasan con T05/T06, registrar esa
  regresión sin alterar comportamiento correcto ni fabricar un RED nuevo.
- **Commit propuesto:** `MDA-5 T7: verificar atomicidad y errores de persistencia`.

### T08 — POST integrado y protegido antes del cuerpo

- [ ] T08 pendiente.
- **Test/RED:** en `test_http.py`/`test_acceso.py`, peticiones reales al POST
  nuevo con matriz de roles, JSON roto, UUID/campos inválidos, extras, nivel 3,
  solicitud en origen cambiado, inexistente y configuración/fallos SQL. Probar
  todos los códigos/cuerpos de D2/D6, especialmente 401/403 antes de JSON/SQL.
- **Implementación:** `app/escalamiento_http.py` y registro en `app/main.py`;
  protección temprana con permiso `escalate`, traducción segura 400→422 y
  errores del servicio. Confirmar con 200 solo después del commit; no usar
  `ProtectedCreationRoute` como si autorizara la operación nueva.
- **GREEN/resultado:** 1→2/2→3 con ambos roles autorizados y prioridades;
  sin asignación/motivo/SLA vencido como requisitos. Contrato exacto, sin token,
  sin escrituras en rechazos y sin cambios en rutas/modelos anteriores.
- **Commit propuesto:** `MDA-5 T8: integrar endpoint protegido de escalamiento`.

### T09 — Historial protegido y lecturas sin efectos

- [ ] T09 pendiente.
- **Test/RED:** en `test_historial.py`, usar autenticación y SQL reales para
  eventos propios/ajenos, tres roles, 401, 404 frente a `items` vacío, orden
  determinista con horas iguales o reloj retrocedido, e historial preexistente.
- **Implementación:** consulta del repositorio y GET nuevo con permiso `read`;
  DTO de eventos, orden por nivel anterior/ID, sin paginación, backfill ni
  ampliaciones de las respuestas de creación/detalle/listado anteriores.
- **GREEN/resultado:** lectura solo SELECT, sin bloqueo de actualización,
  escrituras, nuevo reloj de evento o disparo de escalada. Snapshots antes y
  después desde otras conexiones; suite SQLite anterior conservada.
- **Commit propuesto:** `MDA-5 T9: exponer historial de escalamiento protegido`.

### T10 — Reintentos a través de HTTP y reinicios

- [ ] T10 pendiente.
- **Test/RED:** en `test_reintentos.py`, repetir el mismo ID/cuerpo tras perder
  una respuesta ya confirmada, reconstruir API/engine y avanzar luego a nivel 3.
  Reemplazar token manteniendo identidad; probar también token vencido/revocado,
  permiso actual y conflicto por clave con persona/origen distintos.
- **Implementación:** corregir exclusivamente persistencia/reconstrucción del
  resultado o integración de credenciales si aparece un fallo; no agregar
  caché por proceso, TTL de resultados, bandera de replay o excepción de acceso.
- **GREEN/resultado:** mismo 200/cuerpo original, una entrada y ausencia de nuevo
  avance; la consulta del ticket informa el nivel actual. Registrar casos que
  ya pasan como regresión; no depender de tokens reales ni reiniciar Docker.
- **Commit propuesto:** `MDA-5 T10: verificar reintentos durables y credenciales`.

### T11 — Concurrencia SQLite sobre archivo

- [ ] T11 pendiente.
- **Test/RED:** en `test_concurrencia.py`, dos instancias/conexiones comparten
  archivo temporal. Coordinar con eventos el primer bloqueo y la llegada del
  segundo intento: misma clave en curso y claves distintas desde nivel 1/2.
  Agregar llegada tardía sin superposición y rollback del primero.
- **Implementación:** corregir el protocolo de exclusión/orden de lectura si
  el oráculo de carrera falla. No sustituirlo por locks Python ni cambiar GET
  para iniciar transacciones de escritura. No usar SQLite en memoria.
- **GREEN/resultado:** con misma solicitud exitosa, dos confirmaciones iguales y
  un evento; con distintas desde igual origen, un éxito y un aviso. Liberar al
  primero sin esperar que el segundo adquiera su bloqueo; usar timeouts de test,
  no sleeps. Un fallo operacional se comprueba como R11, no como éxito de R6.
- **Commit propuesto:** `MDA-5 T11: comprobar concurrencia real en SQLite`.

### T12 — Contratos PostgreSQL de datos y servicio

- [ ] T12 pendiente.
- **Test/RED:** en `test_postgres.py`, ampliar contratos sobre el esquema
  temporal de las fixtures existentes: tipos/UTC/Buenos Aires, constraints,
  migración 0001→0002 con datos, roles HTTP, evento, replay, 404 y rollback.
  Comprobar historial vacío de tickets anteriores y lecturas solo SELECT.
- **Implementación:** correcciones acotadas por fallos del motor real, sin
  sustituirlo por SQLite, recrear bases de trabajo o cambiar migraciones ya
  creadas sin trabajo explícito. Mantener C1 dentro de sus cuatro archivos.
- **GREEN/resultado:** mismos resultados funcionales y contratos en PostgreSQL;
  regresión PostgreSQL de MDA-1/MDA-4 además de SQLite. No acreditar todavía
  carreras PostgreSQL con una prueba secuencial: corresponden a T13.
- **Commit propuesto:** `MDA-5 T12: verificar contratos de escalamiento en PostgreSQL`.

### T13 — Concurrencia PostgreSQL entre instancias

- [ ] T13 pendiente.
- **Test/RED:** en `test_postgres.py`, dos API/engine y conexiones independientes:
  duplicado en curso, claves distintas desde 1/2, origen antiguo con actual 3,
  commit/rollback del primero y tickets diferentes. Coordinar adquisición y
  espera reales de bloqueo, con límites de test y sin barreras imposibles.
- **Implementación:** corregir exclusión por fila y lectura posterior al bloqueo
  si falla algún caso, manteniendo `READ COMMITTED`, regla y escritura comunes.
  No usar NOWAIT/SKIP LOCKED ni serialización global en memoria como sustituto.
- **GREEN/resultado:** replay exitoso idéntico, una sola escalada/evento,
  conflictos correctos y tickets distintos sin bloqueo global del servicio.
  Capturar SQL y leer estado final desde otra conexión; conservar T11 y la
  regresión PostgreSQL/SQLite relevante.
- **Commit propuesto:** `MDA-5 T13: comprobar concurrencia entre instancias en PostgreSQL`.

### T14 — Conservación y regresión contractual integral

- [ ] T14 pendiente.
- **Test/RED:** en `test_conservacion.py` y casos de motor, snapshots completos
  antes/después: solo nivel y nuevo evento cambian. Preparar asignaciones
  sintéticas; comparar SLA con igual referencia/hitos y cruzar minuto durante
  GET, sin marcar ni escalar. Capturar logs en éxitos, rechazos y errores.
- **Implementación:** corregir únicamente las regresiones observadas. No tocar
  duraciones, creación, middleware/reloj de autenticación, hitos ausentes,
  schemas previos o tests aprobados fuera de C1 para obtener verde.
- **GREEN/resultado:** tres roles ven nivel actualizado, filtros/búsqueda/orden/
  paginación/total y respuestas exactas conservados; historial y GET sin DML;
  sin descripciones ni credenciales en logs/errores. Asignación, respuesta y
  cierre no quedan acreditados por sus datos sintéticos.
- **Commit propuesto:** `MDA-5 T14: verificar conservacion de contratos y SLA`.

### T15 — Empaquetado y contrato desplegado en Compose

- [ ] T15 pendiente.
- **Test/RED:** en `test_compose.py`, contratos HTTP contra el servidor real:
  crear, escalar, consultar historial/nivel, reintentar y reiniciar/recrear API
  con la misma base. Cubrir permisos y errores seguros, sin hitos ficticios ni
  inyección de reloj remoto para simular límites temporales.
- **Implementación:** solo correcciones justificadas de integración/empaquetado
  si las pruebas fallan. El Dockerfile ya copia módulos, migraciones, specs y
  tests: no modificarlo sin necesidad observada ni cambiar imágenes/versiones.
- **GREEN/resultado:** construir y recolectar toda la suite en imagen sin montar
  checkout, ejecutar pruebas propias SQLite bajo UID 10001 y pasar el contrato
  Compose. Esto acredita despliegue para esos casos; recolección/T16 o CI del
  harness por sí solos no prueban concurrencia ni la suite funcional completa.
- **Commit propuesto:** `MDA-5 T15: validar escalamiento desplegado en Compose`.

### T16 — Circuito final, auditoría y entrega revisable

- [ ] T16 pendiente.
- **Test/RED:** agregar/completar en `test_conservacion.py` el circuito integrado
  con oráculos explícitos: crear → escalar 1→2 → consultar nivel/historial/SLA →
  repetir → nueva escalada 2→3 → rechazar otra → reconsultar. Probar que no
  aparece un evento adicional por replay/rechazo ni efectos en lecturas.
- **Implementación:** solo corregir defectos observados dentro del plan. Si el
  circuito ya es GREEN, registrarlo como integración/regresión; no inventar RED.
  Completar `validation.md`, tabla de evidencia por historia/R/función y borrador
  de entrega, diferenciando casos ejecutados, pendientes y evidencia histórica.
- **GREEN/resultado:** verificador completo en rama MDA-5, R1–R12 propios
  aprobados, cero omisiones, toda regresión SQLite/PostgreSQL/Compose, lint y
  herramientas pertinentes. Revisor antes de proponer PR; revisión propia no
  equivale a independiente ni a aprobación humana. No marcar backlog, publicar
  o cerrar fase automáticamente, ni atribuir atención/automatización a MDA-5.
- **Commit propuesto:** `MDA-5 T16: auditar trazabilidad y preparar entrega manual`.

## Matriz de trazabilidad de diseño

La cobertura es una previsión de tareas, no tests ejecutados. Las regresiones
históricas, incluso adaptadas por C1, conservan su identidad original y no
acreditan MDA-5. La tabla de evidencia real se construye al implementar.

| Criterio MDA-5 | Decisiones del plan | Tareas de comprobación principal | Evidencia funcional esperada |
| --- | --- | --- | --- |
| R1 | D3, D6, D9, D10 | T04, T08, T09, T10, T14, T15 | Rechazos reales de acceso en nuevas operaciones y replay, antes de SQL/datos. |
| R2 | D6, D9, D10 | T04, T08, T14, T15 | Matriz de roles sin bypass y permisos vigentes conservados. |
| R3 | D1, D2, D4, D9 | T01, T06, T08, T11, T12, T13 | Avance único correcto, sin requisitos de asignación/motivo/vencimiento. |
| R4 | D1, D2, D9 | T01, T03, T06, T08 | Máximo y entradas no admitidas rechazados sin efectos. |
| R5 | D1, D4, D5, D7, D10 | T02, T05, T07, T12, T14, T16 | Preservación real de columnas, asignación, tiempos e hitos/SLA. |
| R6 | D2, D3, D4, D5, D7, D9 | T06, T08, T10, T11, T12, T13, T15, T16 | Mismo evento/confirmación tras concurrencia, reinicio, pérdida de respuesta y nivel posterior. |
| R7 | D1, D2, D4, D9 | T01, T06, T08, T11, T13 | Aviso por origen cambiado con y sin simultaneidad, incluso actual 3. |
| R8 | D3, D4, D5, D7, D9 | T02, T06, T07, T09, T11, T12, T13 | Una entrada íntegra por escalada y ninguna por replay/rechazo/fallo. |
| R9 | D5, D7, D8, D9 | T12, T14, T15, T16 | Nivel persistido visible para los tres roles y otras instancias. |
| R10 | D5, D6, D8, D9 | T09, T12, T14, T15, T16 | Historial íntegro/ordenado, vacío frente a inexistente y sin escrituras. |
| R11 | D2, D3, D4, D5, D6, D9, D10 | T07, T08, T10, T11, T12, T13, T14, T15 | Errores seguros y rollback real; siguiente operación funcional. |
| R12 | D2, D5, D7, D8, D9, D10 | T02, T03, T08, T09, T12, T14, T15, T16 | Contratos anteriores y toda su regresión conservados, sin efectos de consultas. |

Los tests nuevos usarán prefijos consecutivos, por ejemplo
`test_r6_r8_reintento_en_curso_confirma_un_evento`. No nombrarlos
`test_reintento_r6_r8`, que no acredita esos IDs. Conservar el registro cerrado
de MDA-1, `tests/mda_4/` y los controles existentes de rutas/JUnit; no crear un
mecanismo paralelo ni registrar directorios todavía inexistentes.

## Validación prevista y límites

Usar los [comandos y prerrequisitos del plan](plan.md#comandos-de-validación-y-alcance).
Para GREEN de cada tarea, con Python 3.14 y entorno fijo activo desde la raíz:

```bash
env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_5 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
git diff --check
PYTHONDONTWRITEBYTECODE=1 python3 -B gates/trazabilidad.py
```

Agregar selección PostgreSQL/Compose cuando el cambio afecte esos contratos,
obligatoriamente en T02 para C1, además de las tareas específicas T12/T13/T15.
No confundir exclusión declarada de marcadores con casos omitidos dentro del
perfil completo. Herramientas y lint se ejecutan conforme al alcance del plan;
tras T01 verificar especialmente la asignación historia–criterio.

En T16 ejecutar el verificador `--check --perfil completo` del host. El perfil
SQLite es parcial; el completo exige Docker/base sintética separados y toda la
regresión, con JUnit xunit1 y archivo/función de origen. El gate de nombres no
ejecuta aserciones; la eval del spec no valida las tareas; la recolección de
imagen no prueba el servidor. No cambiar las herramientas para obtener verde.

## Pendientes y límites de esta entrega

No quedan decisiones identificadas que impidan este desglose: D1–D10 y C1
forman parte del plan aprobado. La migración nueva y la adaptación acotada de
tests están identificadas en T02; no se prevé modificar dependencias fijadas.
Si surge una nueva decisión funcional, volver al spec antes de cerrar la tarea
afectada; si cambia el diseño aprobado o el alcance de C1, consultarlo primero.

Este documento y sus estimaciones no equivalen a tareas implementadas ni a
autorización de ejecución. El usuario revisará el desglose antes de comenzar.
Se conserva la separación de aprobación de spec/plan, implementación, revisión
de cada tarea, autorización de commits y cierre humano de la fase.
