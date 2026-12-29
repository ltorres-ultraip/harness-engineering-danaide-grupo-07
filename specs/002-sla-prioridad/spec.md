# MDA-4 — SLA por prioridad

Historia: [MDA-4 — SLA por prioridad](../../README.md#historias-cargadas-en-jira).
Estado: borrador para revisión humana; fase pendiente de implementación y cierre.

Acuerdos aplicables: [constitución](../../constitution.md),
[MDA-1](../001-tickets/spec.md), [backlog](../backlog.md) y entrevista funcional
de MDA-4 acordada con el equipo. La carpeta `002` indica el orden de
implementación; la identidad de la historia y de sus criterios es MDA-4.

## Contexto

MDA-1 permite crear y consultar tickets con prioridad, fecha de creación y nivel
de soporte. MDA-4 incorpora los vencimientos de primera respuesta y resolución
y la situación de cada plazo en las consultas. Prioridad y nivel de soporte
son conceptos independientes.

El orden acordado continúa con MDA-5, para escalamiento manual, y MDA-6, para
marcado persistente y escalamiento automático por SLA vencido. MDA-4 aporta la
evaluación de los plazos que esas fases podrán utilizar; no ejecuta sus acciones.

Se mantienen la autenticación, los permisos de consulta y las reglas de seguridad
vigentes: solo datos sintéticos, sin información confidencial ni descripciones
de tickets o credenciales en logs.

## Objetivos

- Determinar ambos vencimientos según prioridad, desde la creación original.
- Distinguir el cumplimiento y la atención pendiente de cada plazo.
- Ofrecer el detalle de SLA por ticket y un resumen en el listado existente.

## Historias de usuario

- **H1 · Consultar detalle:** como integrante de cualquiera de los tres roles,
  quiero consultar ambos vencimientos y sus situaciones para conocer los plazos
  y el cumplimiento de un ticket.
- **H2 · Consultar listado:** como integrante de cualquiera de los tres roles,
  quiero ver las dos situaciones de SLA por ticket para revisar su atención
  mientras uso los filtros y la paginación existentes.
- **H3 · Evaluar plazos:** como equipo de soporte y operaciones, quiero reglas
  uniformes para tickets nuevos y existentes, incluidos los límites temporales
  y los hitos de atención, para interpretar sus SLA de la misma manera.

Todas estas historias desarrollan exclusivamente MDA-4.

## Reglas de negocio

### Plazos y origen

| Prioridad de MDA-1 | Código | Primera respuesta | Resolución |
| --- | --- | --- | --- |
| crítica | P1 | 15 minutos | 2 horas |
| alta | P2 | 1 hora | 4 horas |
| media | P3 | 4 horas | 24 horas |
| baja | P4 | 8 horas | 72 horas |

Cada vencimiento es la fecha de creación registrada más la duración de su
columna. Ambos parten de la creación; la resolución no comienza con la respuesta.
El tiempo es corrido: incluye noches, fines de semana y feriados.

La regla alcanza a todos los tickets existentes, incluidos los anteriores a
MDA-4. La incorporación de la fase no reinicia sus plazos ni concede un plazo
adicional. El nivel de soporte no interviene en estas duraciones.

### Precisión y límite incluido

Se conserva la fecha de creación de MDA-1, registrada al inicio del minuto y
expresada en `America/Argentina/Buenos_Aires`. Para comparar se llevan también
el momento de consulta y los momentos de respuesta y resolución al inicio de
su minuto, descartando segundos y fracciones, sin redondear al minuto siguiente.
Las fechas se interpretan en la misma zona de referencia de MDA-1.

El minuto límite completo está incluido para ambos SLA. Si el límite es 10:15,
un hito a las 10:15:00 o 10:15:59 cumple. Sin hito, una consulta durante ese
minuto todavía informa pendiente en plazo; desde las 10:16 informa vencido.
Esta regla de minuto corresponde a los SLA y no modifica la vigencia de las
credenciales acordada en MDA-1.

### Hitos que completan los plazos

El hito efectivo de primera respuesta es el momento más temprano entre la
primera respuesta válida registrada y la resolución registrada. Si solo existe
uno de esos momentos se usa ese; si no existe ninguno, falta el hito de respuesta.
Una resolución puede completar el SLA de primera respuesta aunque no se haya
registrado una respuesta separada. Una respuesta posterior a esa resolución
no desplaza el hito efectivo hacia un momento más tardío.

El hito del SLA de resolución es exclusivamente su momento de resolución.
Una respuesta por sí sola no completa ese SLA ni cambia su vencimiento.
Cada hito se compara con el vencimiento de su propio SLA.

MDA-2 definirá qué respuesta califica como válida. MDA-3 definirá las condiciones
de cierre y el registro del momento de resolución. Ambas fases deberán respetar
el uso de la resolución como hito alternativo y del momento más temprano para
primera respuesta, acordados en esta entrevista.

### Situaciones de cada SLA

| Situación | Condición, con momentos llevados al inicio del minuto |
| --- | --- |
| Pendiente en plazo | Falta el hito efectivo y el momento de consulta es menor o igual al vencimiento. |
| Vencido sin completar | Falta el hito efectivo y el momento de consulta es posterior al vencimiento. |
| Completado a tiempo | Existe el hito efectivo y su momento es menor o igual al vencimiento. |
| Completado fuera de plazo | Existe el hito efectivo y su momento es posterior al vencimiento. |

Las situaciones se determinan por separado para respuesta y resolución. Cuando
existe un hito, la clasificación depende de su momento; consultar más tarde no
convierte un cumplimiento en incumplimiento ni borra una atención tardía.
La situación de SLA es distinta del estado del ticket, su nivel y su asignación.

### Consultas y acceso

En cada consulta se evalúan las situaciones según el minuto actual, sin esperar
una verificación posterior ni el procesamiento de MDA-6. Por ello una consulta
puede informar vencimiento antes de que MDA-6 ejecute una marca o un escalamiento.
El resultado de MDA-4 no acredita la ejecución de esas acciones.

- El detalle por identificador incorpora los dos vencimientos y las dos situaciones.
- Cada ticket del listado incorpora únicamente las dos situaciones como información
  adicional de SLA; los vencimientos se consultan en el detalle.
- El listado conserva los datos de ticket, filtros combinables, búsqueda, orden,
  paginación, total y respuestas vacías definidos por MDA-1. No agrega filtros
  ni orden por SLA.
- Soporte y producto, operaciones e ingeniería conservan el acceso autenticado
  a todos los tickets. Se mantienen los rechazos de autenticación de MDA-1.

### Limitación aceptada por respuesta y cierre diferidos

Mientras MDA-2 y MDA-3 estén pendientes, los tickets creados mediante la API no
podrán completar los flujos de respuesta y cierre y eventualmente vencerán.
Los escenarios con respuesta, resolución o ambos hitos se prepararán con datos
sintéticos en las pruebas, incluidos los cumplimientos a tiempo y tardíos.
Esos escenarios validan las reglas de SLA, pero no acreditan que responder o
cerrar estén implementados ni validan el circuito completo de atención.
Esta limitación se conserva para la entrega y para las fases dependientes.

## Criterios de aceptación en EARS

Los IDs R1–R12 pertenecen a MDA-4 y se conservan durante su revisión. Cada criterio
requiere al menos una prueba de su comportamiento antes de implementarlo,
según la constitución; las tablas de reglas y ejemplos forman parte del contrato.

- **R1 — H3:** Cuando se determinen los vencimientos de un ticket, el sistema
  deberá calcular cada uno desde su creación registrada sumando la duración
  correspondiente a su prioridad en la tabla de plazos, en tiempo corrido e
  independientemente del nivel de soporte.
- **R2 — H3:** Cuando se determine el hito efectivo de primera respuesta, el
  sistema deberá seleccionar el momento más temprano entre la primera respuesta
  válida y la resolución registradas, usando el único disponible si existe uno
  o considerando ausente el hito si faltan ambos.
- **R3 — H3:** Mientras falte el hito efectivo del SLA evaluado y el minuto de
  consulta sea menor o igual a su vencimiento, el sistema deberá clasificar ese
  SLA como «Pendiente en plazo».
- **R4 — H3:** Mientras falte el hito efectivo del SLA evaluado y el minuto de
  consulta sea posterior a su vencimiento, el sistema deberá clasificar ese
  SLA como «Vencido sin completar».
- **R5 — H3:** Cuando exista el hito efectivo del SLA evaluado y su momento al
  inicio del minuto sea menor o igual a su vencimiento, el sistema deberá
  clasificar ese SLA como «Completado a tiempo», aunque la consulta sea posterior
  al vencimiento.
- **R6 — H3:** Cuando exista el hito efectivo del SLA evaluado y su momento al
  inicio del minuto sea posterior a su vencimiento, el sistema deberá clasificar
  ese SLA como «Completado fuera de plazo», también en consultas posteriores.
- **R7 — H1:** Cuando un usuario autenticado de cualquiera de los tres roles
  consulte el detalle de un ticket existente, el sistema deberá incluir ambos
  vencimientos y las dos situaciones de SLA junto con los datos de MDA-1.
- **R8 — H2:** Cuando un usuario autenticado de cualquiera de los tres roles
  liste tickets, el sistema deberá devolver el resultado de MDA-1 enriquecido
  únicamente con las dos situaciones de SLA por ticket, conforme a las reglas
  de consultas de este spec.
- **R9 — H1, H2:** Si una consulta de detalle o listado carece de autenticación
  válida, incluido un token ausente, inválido, vencido o revocado, el sistema
  deberá rechazarla con el error de autenticación vigente, sin revelar datos
  de tickets ni de SLA.
- **R10 — H1, H2, H3:** Cuando se consulte el detalle o el listado, el sistema
  deberá evaluar separadamente ambos SLA según el minuto actual de la consulta,
  usando como hito de resolución su momento registrado y sin depender de un
  procesamiento de marcado o escalamiento.
- **R11 — H3:** Cuando se consulte un ticket anterior a la incorporación de
  MDA-4, el sistema deberá aplicarle las mismas reglas de SLA desde su creación
  original, sin reiniciar ni extender sus plazos.
- **R12 — H1, H2, H3:** Cuando se evalúe un SLA al consultar tickets, el sistema
  deberá conservar el estado, el nivel de soporte, la asignación y las marcas
  persistentes de incumplimiento del ticket, sin crear marcas ni ejecutar
  escalamientos como efecto de esa evaluación.

## Ejemplos y casos límite

Los horarios se expresan en Buenos Aires. Salvo indicación contraria, cada fila
es un escenario independiente de un P1 creado el mismo día a las 10:00, con
vencimientos de respuesta a las 10:15 y de resolución a las 12:00. Los hitos de
atención de estos ejemplos se proporcionan mediante datos sintéticos.

| Escenario | Primera respuesta | Resolución | Criterios relacionados |
| --- | --- | --- | --- |
| Consulta a las 10:14:59, sin hitos. | Pendiente en plazo | Pendiente en plazo | R3, R10 |
| Consulta a las 10:15:00, sin hitos. | Pendiente en plazo | Pendiente en plazo | R3, R10 |
| Consulta a las 10:15:59, sin hitos. | Pendiente en plazo | Pendiente en plazo | R3, R10 |
| Consulta a las 10:16:00, sin hitos. | Vencido sin completar | Pendiente en plazo | R4, R10 |
| Respuesta a las 10:15:59; consulta a las 12:01, sin resolución. | Completado a tiempo | Vencido sin completar | R2, R4, R5, R10 |
| Respuesta a las 10:16:00; consulta a las 10:17, sin resolución. | Completado fuera de plazo | Pendiente en plazo | R2, R3, R6 |
| Respuesta a las 10:20 y resolución a las 11:00; consulta a las 12:01. | Completado fuera de plazo | Completado a tiempo | R2, R5, R6, R10 |
| Resolución a las 10:10 sin respuesta; consulta a las 12:01. | Completado a tiempo | Completado a tiempo | R2, R5, R10 |
| Resolución a las 10:10 y respuesta registrada a las 10:20; consulta a las 12:01. | Completado a tiempo, con hito a las 10:10 | Completado a tiempo | R2, R5, R10 |
| Respuesta a las 10:05 y resolución a las 12:00:59; consulta a las 12:01. | Completado a tiempo | Completado a tiempo | R2, R5, R10 |
| Respuesta a las 10:05 y resolución a las 12:01:00; consulta a las 12:02. | Completado a tiempo | Completado fuera de plazo | R2, R5, R6, R10 |
| Consulta a las 12:01 sin hitos ni procesamiento de MDA-6, también para un ticket anterior a MDA-4. | Vencido sin completar | Vencido sin completar | R4, R10, R11, R12 |

Para comprobar todas las duraciones, un ticket creado a las 10:00 del día D
tiene los siguientes vencimientos (R1):

| Prioridad | Primera respuesta | Resolución |
| --- | --- | --- |
| P1 | D, 10:15 | D, 12:00 |
| P2 | D, 11:00 | D, 14:00 |
| P3 | D, 14:00 | Día siguiente, 10:00 |
| P4 | D, 18:00 | Tres días después, 10:00 |

Un P4 creado el viernes a las 18:00 vence para respuesta el sábado a las 02:00
y para resolución el lunes a las 18:00. La presencia de feriados no desplaza
esos vencimientos. Los ejemplos de R1 conservan su resultado en cualquier nivel
de soporte; el ticket sigue sujeto a las mismas reglas de consulta y acceso.

## Fuera de alcance

- Asignar tickets, registrar respuestas y definir cuál califica o sus permisos:
  MDA-2, sujeta al acuerdo de hito efectivo documentado aquí.
- Implementar el cierre, sus condiciones o permisos: MDA-3, sujeta al mismo acuerdo.
- Escalar manualmente y definir sus efectos sobre el nivel y la asignación: MDA-5.
- Marcar incumplimientos de forma persistente, procesar vencimientos para ejecutar
  acciones y escalar automáticamente: MDA-6.
- Reportes, métricas, filtros y orden por SLA: los reportes y métricas pertenecen
  a MDA-7; no se agrega selección ni orden por SLA en MDA-4.
- Incorporar edición de prioridad u otros campos, o funcionalidades nuevas de
  administración, autenticación o creación de tickets.

Las decisiones de ingeniería corresponden al plan posterior a la revisión del
spec. Este documento no selecciona almacenamiento, componentes, mecanismo de
reloj, frecuencia de procesamiento, transacciones ni prevención de duplicados.

## Preguntas abiertas y asuntos diferidos

No quedan preguntas funcionales abiertas para los criterios de MDA-4 acordados
en la entrevista. El spec está pendiente de revisión humana; su preparación no
significa que la fase esté implementada o terminada.

El equipo acordó resolver los siguientes asuntos en sus respectivas fases:

| Fase | Decisiones pendientes e impacto |
| --- | --- |
| MDA-2 | Qué respuesta es válida, permisos y reglas de atención. Proveerá el hito de primera respuesta y respetará su combinación con la resolución. |
| MDA-3 | Condiciones y permisos de cierre y registro del momento de resolución. Ese hito puede completar ambos SLA. |
| MDA-5 | Permisos de escalamiento manual, efecto sobre la asignación y comportamiento al llegar al nivel 3. |
| MDA-6 | Qué sucede al vencer en nivel 3; si cada SLA provoca un escalamiento y cómo tratar vencimientos conjuntos; conservación de marcas tras atención tardía; recuperación e información tras una interrupción; acciones ante un incumplimiento ya completado tarde cuando se detecta. MDA-4 puede informar «Completado fuera de plazo» sin decidir si corresponde marcar o escalar retroactivamente. |
| MDA-7 | Reportes, significado de métricas, períodos de consulta y permisos. |

La frecuencia, las transacciones y la prevención de efectos duplicados del
procesamiento de MDA-6 se justificarán en su plan técnico, una vez acordado
su comportamiento funcional.
