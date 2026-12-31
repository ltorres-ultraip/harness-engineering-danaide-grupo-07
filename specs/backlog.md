# Backlog · Mesa de Ayuda

Orden de implementación acordado según la [constitución](../constitution.md).
Cada casilla representa una historia completa. MDA-1 está integrada y MDA-4
está implementada y publicada, con verificación completa de cierre satisfactoria;
revisión y aprobación humana, marcado de su casilla e integración pendientes.
Las fases desde MDA-5 siguen pendientes de implementación; sus specs se redactan
al abordar cada fase.

- [x] **001 · MDA-1 — Crear y consultar tickets.**
  [Historia](../README.md#historias-cargadas-en-jira) ·
  [Spec](001-tickets/spec.md).
  Crear tickets con sus campos iniciales; consultar por identificador y listar
  con filtros combinables, búsqueda en título y descripción y paginación.
  Incluir autenticación y los permisos acordados para los tres roles.
  Avance: **T01–T16 completadas y aprobadas; revisión humana de fase
  aprobada e integración en main mediante el PR #2 el 23/12/2026**.
  Evidencias en [tareas](001-tickets/tasks.md).
- [ ] **002 · MDA-4 — SLA por prioridad. Fase actual, pendiente de cierre.**
  [Historia](../README.md#historias-cargadas-en-jira) ·
  [Spec](002-sla-prioridad/spec.md) (aprobado el 29/12/2026) ·
  [Plan técnico](002-sla-prioridad/plan.md) (aprobado el 29/12/2026) ·
  [Tareas](002-sla-prioridad/tasks.md) (T01–T13 completadas y publicadas).
  Calcula los vencimientos y situaciones de primera respuesta y resolución
  desde la creación, en horas corridas; el detalle muestra vencimientos y
  situaciones, y el listado solo situaciones. PR #6 abierto, con siete checks
  de Gates y Harness aprobados sobre `80f0d31`. Verificación completa de cierre:
  1625 casos aprobados, cero omitidos y R1–R13 propios. Revisión y aprobación
  humana, marcado de la casilla e integración pendientes. Esta actualización
  documental permanece local.
  [Estado comprobado al 31/12/2026](002-sla-prioridad/validation.md#estado-de-entrega-al-31122026).
- [ ] **003 · MDA-5 — Escalar de nivel (1, 2 y 3). Siguiente fase.**
  [Historia](../README.md#historias-cargadas-en-jira).
  Incorporar el escalamiento manual entre los niveles de soporte y definir sus
  permisos y el comportamiento al llegar al nivel 3. MDA-6 reutilizará esta lógica.
- [ ] **004 · MDA-6 — SLA vencido: marcar el ticket y escalarlo. Objetivo de entrega.**
  [Historia](../README.md#historias-cargadas-en-jira).
  Integrar los vencimientos con el marcado persistente y el escalamiento automático.
  Evitar efectos repetidos y recuperar vencimientos pendientes tras una interrupción.
  Validar el circuito integrado: crear un ticket, procesar su vencimiento y consultar
  la marca y el nivel resultante. Objetivo: del spec al merge antes del 8/1/2027.
- [ ] **005 · MDA-2 — Asignar y responder tickets. Diferida hasta después de MDA-6.**
  [Historia](../README.md#historias-cargadas-en-jira).
  Asignar tickets y registrar respuestas. Definir permisos y qué respuesta cuenta
  como primera respuesta para el cálculo de SLA. Responder requiere asignación
  previa y no asigna automáticamente.
  Postergación: los casos de primera respuesta a tiempo pueden prepararse con datos
  sintéticos, sin implementar todavía el flujo completo de atención.
- [ ] **006 · MDA-3 — Cerrar tickets. Diferida hasta después de MDA-6.**
  [Historia](../README.md#historias-cargadas-en-jira).
  Resolver equivale a cerrar con confirmación de la persona que creó el ticket;
  registrar el momento de ese cierre válido. Definir el procedimiento de
  confirmación, los permisos y las condiciones restantes. Una propuesta de
  solución sin cierre confirmado no constituye un hito de resolución para SLA.
  Postergación: los casos de resolución a tiempo pueden prepararse con datos
  sintéticos; el cierre y sus permisos se implementarán después.
- [ ] **007 · MDA-7 — Reportes para operaciones. Diferida hasta después de MDA-6.**
  [Historia](../README.md#historias-cargadas-en-jira).
  Consultar tickets abiertos por nivel y cumplimiento de SLA. Definir permisos,
  períodos de consulta y significado de las métricas.
  Postergación: las métricas y reportes exceden la consulta de vencimientos y niveles
  necesaria para MDA-6.

Se conservan las claves MDA. Los prefijos indican el orden de implementación;
este replanning no renombra carpetas ni requisitos. Los nuevos specs se prepararán
al abordar cada fase, según la constitución.

## Reglas acordadas para MDA-4

Ambos plazos se cuentan desde la creación del ticket, en tiempo corrido, incluidos
fines de semana y feriados.

| Prioridad | Primera respuesta | Resolución |
| --- | --- | --- |
| P1 · Crítica | 15 minutos | 2 horas |
| P2 · Alta | 1 hora | 4 horas |
| P3 · Media | 4 horas | 24 horas |
| P4 · Baja | 8 horas | 72 horas |

Estos valores son requisitos de MDA-4 y están incorporados a su spec.
MDA-1 no implementa el cálculo de SLA.

El spec de MDA-4 recoge la inclusión del minuto límite completo atribuida
a la entrevista, cuyas respuestas originales no están disponibles para contraste.
Se llevan los momentos al inicio del minuto para comparar ambos SLA. En la
revisión del 29/12/2026 el usuario aceptó usar un único momento por petición,
el de su recepción, conservar la respuesta de creación sin SLA y explicitar
las reglas sobre hitos, tickets existentes y consultas sin efectos persistentes.
Las reglas, situaciones, consultas y ejemplos están en el
[spec de MDA-4](002-sla-prioridad/spec.md). El usuario aprobó después el spec
completo al solicitar su plan técnico, el 29/12/2026. En la revisión del plan
aprobó explicitar la compatibilidad de las consultas y usar redacción funcional,
conservando los trece criterios y sus IDs. Al solicitar el desglose de tareas,
confirmó la aprobación del spec y del plan completo, D1–D10, el 29/12/2026.
T01–T13 se completaron localmente el 30/12/2026 y están publicadas desde
`e0dcf8a` en el PR #6. La última revisión comprobada es `80f0d31`, con siete
checks aprobados. La verificación completa de cierre fue satisfactoria el
31/12/2026; la fase permanece sin marcar hasta completar la revisión y
aprobación humana y coordinar su cierre. La implementación ya está realizada.

## Limitación aceptada al diferir respuesta y cierre

Mientras MDA-2 y MDA-3 estén pendientes, los tickets creados mediante la API no
podrán completar los flujos de respuesta y cierre y eventualmente vencerán.
Los escenarios de primera respuesta o resolución a tiempo se prepararán con datos
sintéticos en las pruebas. Permiten validar reglas de SLA, pero no acreditan que
responder y cerrar estén implementados ni validan el circuito completo de atención.
Esta limitación deberá conservarse en los specs y en la entrega.

## Pendientes de definición

Las siguientes decisiones de negocio siguen abiertas: el equipo deberá aprobarlas
en el spec correspondiente antes de implementar cada comportamiento:

- Qué sucede al vencer un ticket que ya está en nivel 3.
- Si cada SLA puede provocar un escalamiento y cómo tratar el vencimiento simultáneo.
- Si las marcas se conservan tras una respuesta o cierre tardíos.
- Qué información mostrar si el vencimiento se detecta después de una interrupción.
- Qué roles pueden escalar manualmente y qué ocurre con la asignación.

La frecuencia de ejecución, las transacciones y el mecanismo para evitar duplicados
se justificarán en el plan técnico; este replanning no los define.

## Trazabilidad implementada

La trazabilidad por pareja historia–criterio se implementó en `ad0d46c`, con
validación local registrada en
[la documentación del harness](../docs/harness.md#validación-local-de-trazabilidad-por-historia--29122026).
Está incluida desde la entrega `e0dcf8a` de `origin/MDA-4-prioridad`.
La última revisión comprobada es `80f0d31`, con el PR #6 abierto y siete checks
aprobados; sigue pendiente de integración en `main`.
[Comprobación del 31/12/2026](002-sla-prioridad/validation.md#estado-de-entrega-al-31122026).

La asignación explícita de rutas vive en [trazabilidad.toml](trazabilidad.toml).
MDA-1 conserva sus archivos; las historias nuevas usan `tests/mda_<n>/`.
El gate y el verificador de cierre impiden que una prueba acredite un criterio
homónimo de otra historia.
Cada PR llevará una tabla explícita de historia, criterio y prueba. El contrato
y sus límites están en [la documentación del harness](../docs/harness.md#trazabilidad-por-historia).

## Cierre de una fase

Marcar su casilla después de cumplir los criterios del spec, pasar las pruebas
asociadas y completar la revisión humana del merge request. Revisar el backlog
antes de comenzar la siguiente fase.
