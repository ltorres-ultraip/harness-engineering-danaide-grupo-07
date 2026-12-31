# MDA-5 — Escalamiento manual entre niveles de soporte

Historia: [MDA-5 — Escalar de nivel (1, 2 y 3)](../../README.md#funcionalidades-previstas).
Estado: spec y plan aprobados por el usuario el 31/12/2026; tareas para revisión.
La aprobación del spec no implica implementación ni cierre de fase.

## Contexto

MDA-1 permite crear y consultar tickets; todos nacen abiertos, en nivel de
soporte 1 y sin asignar. MDA-4 evalúa sus SLA por prioridad en las consultas.
MDA-5 incorpora la decisión humana de derivar un ticket al nivel siguiente y
permite consultar el resultado y su historial.

Los niveles 1, 2 y 3 son niveles de soporte, independientes de la prioridad,
el estado, la asignación y las situaciones de SLA. No representan roles de
usuario. Escalar no implica responder, resolver, cerrar ni cumplir un SLA.

Rigen la [constitución](../../constitution.md), los contratos de
[MDA-1](../001-tickets/spec.md) y [MDA-4](../002-sla-prioridad/spec.md).
El orden de implementación está en el [backlog](../backlog.md). La carpeta
`003` expresa ese orden; la historia y sus criterios pertenecen a MDA-5.

## Objetivos

- Permitir el avance manual de un nivel con permisos explícitos.
- Conservar los demás datos del ticket y sus reglas de SLA.
- Evitar escaladas adicionales por reintentos o solicitudes simultáneas.
- Hacer consultables el nivel resultante y cada escalada realizada.
- Aportar reglas de transición reutilizables por MDA-6, sin automatizar acciones.

## Historias de usuario

- **H1 · Escalar:** como integrante de soporte y producto o ingeniería, quiero
  derivar un ticket al nivel siguiente cuando necesite su intervención.
- **H2 · Conocer el resultado:** como solicitante autorizado, quiero conocer
  si mi escalada se realizó, se rechazó o encontró un cambio previo de nivel,
  sin que un reintento produzca otra escalada.
- **H3 · Consultar:** como integrante de cualquiera de los tres roles, quiero
  consultar el nivel actual y el historial para conocer las derivaciones.
- **H4 · Preservar contratos:** como equipo, quiero incorporar el escalamiento
  conservando la seguridad y los comportamientos de creación, consulta y SLA.

## Reglas de negocio

### Acceso y condiciones

Toda solicitud, incluidos los reintentos y la consulta del historial, requiere
autenticación vigente conforme a MDA-1. La identidad y el rol se obtienen de
las credenciales configuradas; no los elige quien solicita la operación.

| Rol autenticado | Escalar cualquier ticket dentro del alcance | Consultar ticket e historial |
| --- | --- | --- |
| Soporte y producto | Sí | Sí |
| Operaciones | No | Sí |
| Ingeniería | Sí | Sí |

No hace falta ser creador o responsable del ticket. Se permite escalar sin
asignación y sin esperar que venza ninguno de los SLA. No se exige un motivo;
esto no incorpora una funcionalidad de comentarios o respuestas.

Los casos de escalamiento de esta fase corresponden a tickets abiertos del
flujo vigente. La interacción con el futuro cierre corresponde a MDA-3:
este spec no autoriza ni prohíbe escalar tickets cerrados, ni los reabre.

### Transiciones y resultados

Una nueva solicitud expresa la intención de avanzar un nivel desde el nivel
que la persona está considerando. No es una orden de avanzar desde cualquier
nivel que pudiera encontrar después de que otra solicitud lo cambie.

| Nivel de origen | Transición manual permitida | Resultado |
| --- | --- | --- |
| 1 | 1→2 | Escalada confirmada; nivel resultante 2. |
| 2 | 2→3 | Escalada confirmada; nivel resultante 3. |
| 3 | Ninguna | Rechazo claro por máximo alcanzado; permanece en 3. |

No se permite 1→3, bajar de nivel ni superar el nivel 3. Pasar de 1 a 3
requiere dos escaladas distintas, con una nueva intención desde el nivel 2.
Una solicitud sobre un ticket inexistente se rechaza indicando que no existe,
sin crear un ticket. Los errores conservan el formato seguro de MDA-1.
Los resultados sobre existencia y transición se comunican solo después de
superar los controles de autenticación y permisos.

La confirmación permite identificar el ticket y la transición realizada.
Un rechazo o un fallo no deja una escalada parcial ni un registro de escalada
realizada. Los rechazos de autenticación o permisos no revelan datos del ticket
ni su historial.
La pérdida de una respuesta no significa que la escalada haya fallado: si ya
se completó, su reintento confirma el resultado original.

### Efectos sobre los datos y los SLA

La escalada cambia el nivel de soporte y agrega su registro al historial.
Conserva identificador, cliente, categoría, prioridad, título, descripción,
fecha de creación, estado y asignación. Si tenía una persona asignada, la
conserva; si estaba sin asignar, continúa así. No crea hitos de atención.

Ambos SLA siguen partiendo de la creación original en tiempo corrido, con los
plazos de MDA-4, sin reinicio ni extensión por cambio de nivel:

| Prioridad | Primera respuesta | Resolución |
| --- | --- | --- |
| crítica (P1) | 15 minutos | 2 horas |
| alta (P2) | 1 hora | 4 horas |
| media (P3) | 4 horas | 24 horas |
| baja (P4) | 8 horas | 72 horas |

Se conservan el minuto límite completo, el momento único de recepción por
petición de consulta y las reglas de hitos y situaciones de MDA-4. Para los
mismos hitos y momento de referencia, cambiar de nivel no altera el resultado
de SLA. Consultar más tarde puede cambiar una situación por el tiempo
transcurrido, sin que ese cambio sea efecto del escalamiento.

### Solicitudes repetidas y simultáneas

- Reintentar la misma solicitud ya completada devuelve la confirmación de la
  escalada original, sin nuevo avance ni otra entrada de historial.
- Si el reintento llega mientras la solicitud original sigue en curso y esta
  se completa con éxito, ambos intentos reciben la misma confirmación. Se
  realiza una sola escalada y se conserva una sola entrada de historial.
- Una nueva escalada deliberada es una solicitud distinta. No se confunde con
  el reintento de una anterior, aunque la realice la misma persona.
- Dos solicitudes distintas que parten del mismo nivel y compiten por
  escalarlo producen un único avance. Una recibe confirmación; la otra recibe
  un aviso de que el nivel cambió y debe revisar el ticket antes de solicitar
  otra escalada. La segunda no se transforma automáticamente en otro avance.
- Las mismas reglas rigen desde nivel 2: dos solicitudes concurrentes desde
  ese nivel producen como máximo una escalada a 3.
- Una nueva solicitud basada en un nivel de origen 1 o 2 que ya cambió recibe
  el mismo aviso de cambio de nivel, aunque llegue después de completarse
  la otra escalada y las solicitudes no se superpongan. No cambia el ticket
  ni agrega una escalada al historial.
- Si la solicitud consideraba nivel 2 y el ticket ya pasó a 3, corresponde
  el aviso de cambio de nivel. El rechazo por máximo alcanzado corresponde
  a una nueva solicitud que parte del nivel 3, no a aquella basada en 2.
- Reintentar una escalada completada hacia nivel 3 confirma esa escalada;
  no constituye una nueva solicitud rechazada por máximo alcanzado.

El resultado original de una solicitud y el nivel actual del ticket son datos
distintos: si hubo después otra escalada, el reintento confirma la anterior y
la consulta del ticket muestra su nivel actual. Los mecanismos para distinguir
solicitudes y garantizar estos resultados se decidirán en el plan técnico.

### Consulta e historial

El detalle y los elementos del listado existente reflejan el nivel actual.
El historial de cada ticket conserva las escaladas efectivamente realizadas,
cada una con identidad de la persona, momento, nivel anterior y nivel nuevo.
Los tres roles pueden consultarlo sobre cualquier ticket, sin modificarlo.
Un ticket sin escaladas tiene un historial vacío; no se inventan escaladas
anteriores a MDA-5 a partir de su nivel actual. Reintentos y rechazos no
agregan escaladas realizadas ni modifican las entradas existentes.

El historial es información funcional nueva de MDA-5. Su forma de acceso y
representación se definirán en el plan conservando los contratos existentes;
este spec no fija rutas ni campos de transporte para esa consulta.
La consulta del historial no agrega campos ni cambia las estructuras de las
respuestas vigentes de creación, detalle o listado. Estas conservan los campos
y tipos actuales; el nivel de soporte refleja las escaladas realizadas.

### Contratos existentes que se conservan

- **Creación de MDA-1:** campos admitidos, validaciones, persistencia, valores
  iniciales y respuesta vigente sin información de SLA ni historial agregado.
- **Consultas de MDA-1/MDA-4:** campos y permisos vigentes, filtros combinables,
  búsqueda, orden, paginación, total y respuestas vacías. El detalle mantiene
  ambos vencimientos y situaciones; el listado mantiene solo las situaciones
  como información de SLA. MDA-5 no agrega filtros ni orden por nivel o SLA.
- **Lecturas sin efectos:** consultar tickets, SLA o historial no escala,
  modifica ni marca tickets, ni crea o altera entradas del historial.
- **Seguridad:** autenticación, vigencia, revocación y reemplazo de credenciales
  de MDA-1; solo datos sintéticos, sin credenciales ni descripciones de tickets
  en logs o errores. El historial registra identidad, nunca credenciales.
- **Atención diferida:** MDA-2 y MDA-3 todavía no registran respuestas o cierres.
  Sin esos hitos los tickets eventualmente vencen. Los hitos sintéticos
  verifican reglas de SLA, sin acreditar flujos reales de respuesta o cierre.

### Aporte para MDA-6

MDA-5 aporta el avance de un nivel, el máximo de 3 y la conservación de los
demás datos y plazos. MDA-6 podrá reutilizar esas reglas de transición al
definir sus acciones automáticas; MDA-5 no detecta ni procesa vencimientos.

La política automática al vencer en nivel 3, la cantidad de escaladas por SLA,
los vencimientos conjuntos, las marcas persistentes y la interacción entre
acciones manuales y automáticas se resolverán en MDA-6. El rechazo manual en
nivel 3 no decide qué otra acción automática corresponderá en ese nivel.
Tampoco se trasladan a la automatización los roles humanos de esta fase ni
se define aquí cómo se identificará en el historial una acción automática.

## Criterios de aceptación en EARS

Los IDs R1–R12 son propios de MDA-5 y se conservarán durante su revisión.
Las tablas, reglas y ejemplos precisan los resultados verificables de estos
criterios. Cada criterio requiere pruebas antes de implementar su comportamiento.
Las pruebas propias usarán `tests/mda_5/` y su asignación por historia cuando
se incorporen; preparar el spec no crea pruebas ni acredita implementación.

- **R1 — H1, H2, H3, H4:** Si una solicitud de escalamiento, reintento o
  consulta del historial carece de autenticación vigente, el sistema deberá
  rechazarla conforme al contrato de autenticación de MDA-1, sin ejecutar la
  operación ni revelar datos de tickets o historial.
- **R2 — H1, H4:** Cuando una persona autenticada solicite escalar un ticket,
  el sistema deberá aplicar la matriz de permisos de esta fase, permitiendo
  continuar a soporte y producto e ingeniería y rechazando a operaciones
  sin ejecutar la escalada ni revelar datos del ticket o historial.
- **R3 — H1, H2:** Cuando una persona autorizada solicite una nueva escalada
  de un ticket abierto existente en nivel 1 o 2 cuyo nivel de origen no haya
  cambiado, el sistema deberá confirmar el avance de exactamente un nivel
  conforme a la tabla de transiciones, sin exigir asignación, SLA vencido
  ni motivo.
- **R4 — H1, H2:** Si una persona autorizada presenta una nueva solicitud para
  escalar desde nivel 3 o realizar un salto o descenso no permitido, el sistema
  deberá rechazarla indicando la limitación correspondiente, sin modificar el
  ticket ni su historial de escaladas realizadas.
- **R5 — H1, H4:** Cuando se realice una escalada, el sistema deberá conservar
  los demás datos del ticket y las reglas de SLA descritos en esta fase,
  sin crear hitos de atención, reiniciar plazos ni cambiar la asignación.
- **R6 — H2:** Cuando una persona autorizada reintente la misma solicitud de
  escalamiento que se complete con éxito, el sistema deberá devolver la misma
  confirmación original sin otra escalada ni entrada de historial, incluso
  si el reintento llega mientras la original sigue en curso o si el ticket
  ha alcanzado después otro nivel.
- **R7 — H2:** Si una nueva solicitud autorizada para escalar un ticket abierto
  desde nivel de origen 1 o 2 encuentra ese nivel ya cambiado, el sistema
  deberá devolver el aviso de cambio de nivel sin modificar ticket ni
  historial, haya o no superposición temporal con la otra escalada e incluso
  si el nivel actual es 3.
- **R8 — H3:** Cuando se realice una escalada, el sistema deberá conservar
  una única entrada de historial de esa escalada con identidad autenticada,
  momento, nivel anterior y nivel nuevo.
- **R9 — H3:** Cuando un usuario autenticado de cualquiera de los tres roles
  consulte el detalle o un listado que incluya un ticket escalado, el sistema
  deberá mostrar el nivel actual persistido de ese ticket.
- **R10 — H3:** Cuando un usuario autenticado de cualquiera de los tres roles
  consulte el historial de un ticket existente, el sistema deberá devolver
  sus escaladas registradas con los datos definidos, sin modificar ticket
  ni historial y sin inferir entradas si no existen.
- **R11 — H1, H2, H3, H4:** Si una operación de MDA-5 se rechaza o falla,
  incluido el acceso a un ticket inexistente, el sistema deberá devolver un
  error claro conforme al formato seguro vigente, sin dejar cambios parciales
  en el ticket ni registros de escaladas que no se hayan realizado.
- **R12 — H4:** Cuando se cree o consulte un ticket tras incorporar MDA-5,
  el sistema deberá conservar los contratos de MDA-1 y MDA-4 enumerados en
  esta fase, incluidas las consultas sin efectos persistentes.

## Ejemplos y casos límite

Salvo indicación contraria, los tickets están abiertos; cada fila es un caso
independiente. Las asignaciones preparadas para comprobar conservación son
datos sintéticos y no acreditan el flujo de asignación de MDA-2.

| Escenario | Resultado esperado | Criterios |
| --- | --- | --- |
| Soporte y producto escala desde 1, sin asignación, sin motivo y con SLA en plazo. | Nivel 2, confirmación y una entrada de historial; continúa sin asignar. | R2, R3, R5, R8 |
| Ingeniería escala desde 2 con una persona asignada y SLA vencido. | Nivel 3; conserva responsable, prioridad y vencimientos. | R2, R3, R5, R8 |
| Operaciones intenta escalar desde 1. | Rechazo de permisos, sin escalada ni divulgación de datos. | R2, R11 |
| Solicitud sin token, con token inválido, vencido o revocado. | Rechazo de autenticación, también para historial y reintentos. | R1, R11 |
| Se intenta 1→3, 2→1 o 3→2. | Rechazo de la transición, sin cambios ni entrada de escalada. | R4, R11 |
| Nueva escalada desde 3. | Rechazo por máximo alcanzado; permanece en 3. | R4, R11 |
| Se solicita escalar un ticket inexistente. | Error de inexistencia; no crea ticket ni historial. | R11 |
| Se completa 1→2 y se pierde la respuesta; se reintenta la misma solicitud. | Confirmación original 1→2; sigue en 2 y hay una sola escalada registrada. | R6, R8 |
| El reintento de una solicitud 1→2 llega mientras la original sigue procesándose y esta termina con éxito. | Ambos intentos reciben la misma confirmación 1→2; un solo avance y una sola entrada de historial. | R6, R8 |
| Después de 1→2 se inicia una nueva escalada deliberada desde 2. | Nivel 3 y dos escaladas registradas: 1→2 y 2→3. | R3, R8 |
| Ya en 3, se reintenta la solicitud original 1→2. | Confirma 1→2 sin cambios; consultar el ticket sigue mostrando 3. | R6, R9 |
| Dos personas solicitan escalar desde el mismo nivel 1. | Un solo 1→2; una confirmación y un aviso de cambio de nivel. | R7, R8 |
| Dos solicitudes distintas compiten desde nivel 2. | Un solo 2→3; la segunda recibe aviso de cambio, sin otro avance. | R7, R8 |
| Una persona considera nivel 1; otra completa 1→2 y después llega la solicitud de la primera, todavía basada en 1. | Aviso de cambio de nivel; permanece en 2, sin otra escalada ni entrada de historial. | R7 |
| Una solicitud nueva basada en nivel 2 llega cuando otra escalada ya llevó el ticket a 3. | Aviso de cambio de nivel, aunque no haya simultaneidad; no es el rechazo de una solicitud que parte de 3. | R7 |
| Cualquiera de los tres roles consulta ticket e historial después de 1→2. | Ve nivel 2 y una entrada con persona, momento y transición; no hay escrituras. | R9, R10, R12 |
| Se consulta un ticket sin escaladas registradas. | Historial vacío, sin inventar entradas por el nivel del ticket. | R10 |
| Una escalada falla antes de completarse. | Sin cambio parcial de nivel ni entrada de escalada realizada. | R11 |

Un P1 creado a las 10:00 conserva vencimientos 10:15 y 12:00 tras escalar a
las 10:10. Sin hitos, una consulta a las 10:15:59 sigue informando respuesta
pendiente en plazo y otra a las 10:16 informa respuesta vencida. El nivel no
completa ni reinicia ningún SLA y la consulta no provoca otra escalada (R5, R12).

## Fuera de alcance

- Saltar niveles, descender, editar la prioridad u otros datos del ticket.
- Asignar o reasignar responsables y registrar respuestas: MDA-2.
  La escalada no actúa como una respuesta válida.
- Implementar funcionalidades de comentarios.
- Cerrar, reabrir y decidir la relación entre cierre y escalamiento: MDA-3.
- Procesar SLA vencidos, marcar incumplimientos, escalar automáticamente,
  recuperar procesamiento interrumpido y coordinarlo con escaladas manuales:
  MDA-6. No se incorporan marcas futuras para anticipar esa integración.
- Reportes, métricas y nuevos filtros u órdenes por nivel o SLA: MDA-7.
- Envíos de correo u otras notificaciones externas de escalamiento.
- Nuevos roles, niveles asociados a usuarios o administración de credenciales.

## Preguntas abiertas y asuntos diferidos

El alcance manual incluye el resultado de los reintentos mientras la solicitud
original sigue en curso y el de las solicitudes basadas en niveles de origen
desactualizados, según las reglas y ejemplos anteriores. No quedan preguntas
funcionales identificadas para ese alcance. El usuario aprobó expresamente el
spec el 31/12/2026 al solicitar su plan técnico y aprobó después el plan completo
al solicitar el desglose de tareas. La implementación todavía no se inició.
Si aparece otra ambigüedad necesaria, se retoma la entrevista antes de completar
o implementar el comportamiento afectado.

- **MDA-2:** asignación y respuesta, con sus permisos y condiciones propias.
  Conservar una asignación sintética en MDA-5 no implementa ese flujo.
- **MDA-3:** cierre y su interacción con el escalamiento, incluida la conducta
  ante tickets cerrados. No se anticipa aquí una aceptación ni un rechazo.
- **MDA-6:** política automática en nivel 3; escaladas por ambos SLA y
  vencimientos conjuntos; marcas y atención tardía; recuperación; interacción
  entre acciones manuales y automáticas y su identificación en el historial.
- **Plan técnico aprobado:** el [plan](plan.md) define los contratos de transporte,
  representación temporal del historial, reconocimiento de la misma solicitud,
  control de simultaneidad y persistencia coherente de nivel, resultado e
  historial. Su implementación debe satisfacer este comportamiento observable;
  no puede convertir un reintento en otra escalada ni perder el historial.
