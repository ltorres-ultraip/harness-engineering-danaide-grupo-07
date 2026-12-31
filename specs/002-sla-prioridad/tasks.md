# MDA-4 — Tareas: SLA por prioridad

Estado actual: **T01–T04 completadas y aprobadas por el usuario el 30/12/2026**.
**T05–T13 completadas localmente el 30/12/2026**, con continuidad entre fases y
cierre de tarea autorizados de antemano por el usuario. T13 incorpora la
corrección de dos importaciones de fixtures autorizada expresamente durante
su auditoría. T01–T13 están publicadas desde `e0dcf8a`. Última revisión
comprobada: `80f0d31`, con el PR #6 abierto y siete checks aprobados.
La verificación completa de cierre aprobó 1625 casos, cero omitidos y R1–R13
propios. Revisión y aprobación humana, marcado del backlog e integración en
`main` pendientes; la fase sigue abierta. Esta actualización documental permanece local.
[Estado comprobado al 31/12/2026](validation.md#estado-de-entrega-al-31122026).
Evidencia histórica de RED, GREEN y cierre de tareas en [validation.md](validation.md).

Estado del desglose inicial: para revisión, 29/12/2026. El usuario confirmó la aprobación
del [spec](spec.md) y del [plan](plan.md) al solicitar estas tareas. Esa
aprobación abarca D1–D10; no significa aprobación de este desglose,
implementación ni cierre de fase.

Base del desglose inicial: rama `MDA-4-prioridad`, HEAD `a596af9`. Al redactarlo,
todas las tareas estaban pendientes. Esa entrega solo creó este documento;
no creó pruebas, paquetes, registro de trazabilidad ni código. Se preservó el
archivo previo sin seguimiento `docs/prueba_hook_extension.md`.

## Condiciones comunes de ejecución

- Seguir la [constitución](../../constitution.md), R1–R13 de **MDA-4** y D1–D10
  del plan. Los IDs no se renumeran y `002` no es el número de la historia.
- Por tarea: escribir primero la prueba del comportamiento → ejecutarla y
  comprobar RED por la razón funcional prevista → implementar el mínimo →
  comprobar GREEN y refactorizar conservándolo → ejecutar regresión → mostrar
  diff y evidencia → preparar un commit `MDA-4 T<k>: <qué>`, sujeto a autorización
  expresa antes de stage/commit. Push y PR requieren su autorización separada.
- Un error de importación, dependencias o infraestructura no es RED funcional.
  Preparar la interfaz mínima necesaria para observar la aserción pertinente.
  Si una prueba ya pasa, registrar regresión y ausencia de RED nuevo; no romper
  comportamiento deliberadamente. En tareas de integración, implementar solo
  las correcciones justificadas por fallos observados, dentro del alcance.
  T13 aplica esta regla a las comprobaciones existentes y a la documentación:
  no se fabrican fallos para aparentar TDD.
- Antes de cada commit propuesto deben pasar las pruebas nuevas y toda la suite
  SQLite de aplicación; sumar contratos de motor/despliegue afectados según el
  inventario C1. No mantener fallos conocidos de contratos PostgreSQL/Compose
  para resolverlos en otra tarea. El verificador de cierre puede señalar criterios
  aún pendientes durante el desarrollo: suite verde no equivale a fase completa.
- Evidencia por tarea: comandos, entorno, prueba/aserción y causa de RED, cambios,
  GREEN, regresión, omisiones y límites, en `validation.md` al implementar.
  No presentar estimaciones o casillas como evidencia ejecutada.
- Solo datos sintéticos. Conservar permisos, errores y confidencialidad de logs
  desde la primera tarea; no sustituir autorización ni persistencia en pruebas
  que pretendan acreditarlas. Relojes y fuentes internas de hitos sí son
  controlables en los casos delimitados por el plan.

Las horas estiman trabajo activo de una persona, incluido TDD, regresión y
preparación del diff/commit. Excluyen esperas de revisión, acuerdos, descargas
y disponibilidad de servicios. **Crítica** señala una tarea necesaria para el
núcleo, seguridad o integración/cierre; todas son necesarias para completar el
alcance. Las dependencias permiten revisar cada entrega por separado sobre sus
prerrequisitos, sin implicar trabajo con agentes paralelos.

## Secuencia por dependencia

En esta tabla todos los R pertenecen a MDA-4; las regresiones MDA-1 se identifican
aparte. Los detalles siguientes delimitan el resultado verificable de cada tarea.

| ID | Objetivo y resultado verificable | Criterios cubiertos | Dependencias | Horas | Crítica |
| --- | --- | --- | --- | ---: | --- |
| T01 | Calcular ambos vencimientos y registrar las primeras pruebas propias; fechas exactas sin depender del host ni del nivel. | R1; base de R11 | Spec y plan aprobados | 2.5 | Sí |
| T02 | Seleccionar hitos explícitos; respuesta usa el menor disponible y resolución solo cierre. | R2; parte de R10 | T01 | 1.5 | Sí |
| T03 | Completar evaluador puro e inmutable; cuatro situaciones y límites de ambos SLA. | R3–R6; parte de R10 | T01, T02 | 2.5 | Sí |
| T04 | Capturar una referencia por petición ASGI antes de procesarla, sin alterar el reloj de autenticación. | Infraestructura de R10 | T03 | 2 | Sí |
| T05 | Enriquecer detalle protegido, conservando creación y adaptando comparaciones de detalle según C1. | R7, R13; integración parcial de R10 | T03, T04 | 3 | Sí |
| T06 | Enriquecer listado solo con situaciones; conservar selección, orden, total y paginación. | R8; integración parcial de R10 | T05 | 3 | Sí |
| T07 | Verificar tiempo único durante HTTP, acceso y separación de expiración de tokens. | R9, R10; regresión de R7, R8, R13 | T05, T06 | 2.5 | Sí |
| T08 | Comprobar tickets anteriores con la migración vigente, sin reiniciar plazos ni inferir hitos. | R11; integración de R1–R4 | T05, T06 | 1.5 | No |
| T09 | Comprobar lecturas sin efectos y sin consultas por fila, con snapshots y captura SQL. | R12; regresión de R7, R8, R10 | T07, T08 | 2 | Sí |
| T10 | Comprobar contratos propios sobre PostgreSQL y equivalencia temporal con SQLite. | Integración de R1, R7, R8, R10–R13 | T09 | 2.5 | Sí |
| T11 | Construir imagen y comprobar recolección y suite propia sin montar el checkout. | Empaquetado transversal; no acredita un R por sí solo | T10 | 1 | No |
| T12 | Agregar contrato contra el servidor Compose: GET enriquecidos y POST conservado. | Integración desplegada de R7, R8, R13 | T11 | 2 | Sí |
| T13 | Auditar evidencia por historia, regresión final y entrega para revisión humana. | Auditoría R1–R13, sin cobertura funcional nueva por sí sola | T01–T12 | 2 | Sí |
| **Total** | **T01–T13 completadas y publicadas; PR #6 con siete checks aprobados en `80f0d31`. Verificación completa de cierre satisfactoria; aprobación humana, marcado del backlog e integración pendientes.** | | | **28** | |

### T01 — Vencimientos y primeras pruebas propias

- [x] **T01 completada:** implementación GREEN y cierre aprobados por el usuario
  el 30/12/2026. Evidencia y límites en [validation.md](validation.md).

Crear `tests/mda_4/__init__.py` y `test_plazos.py` al comenzar TDD; entonces
agregar únicamente `[historias."MDA-4"]` con `rutas = ["tests/mda_4"]` a
`specs/trazabilidad.toml`, conservando `version = 1` y la lista cerrada de MDA-1.
No registrar anticipadamente una ruta inexistente ni reimplementar los gates.

Probar las cuatro prioridades y ambos plazos con fechas esperadas explícitas:
minuto de creación persistido, noches, fin de semana, feriado, cambios de día,
mes y año; P4 viernes 18:00 → sábado 02:00/lunes 18:00. Implementar en
`app/sla.py` la tabla fija y el cálculo UTC con representación Buenos Aires.
Comprobar equivalencia de offsets, rechazo de fechas sin zona y cambio histórico
de offset argentino. El nivel no es entrada del evaluador: variar niveles 1/2/3
en los tickets de prueba confirma que no altera el resultado. Reejecutar las
pruebas existentes de aislamiento de trazabilidad; solo acreditan el harness.

### T02 — Hitos de atención explícitos

- [x] **T02 completada:** implementación GREEN y cierre aprobados por el usuario
  el 30/12/2026. Evidencia y límites en [validation.md](validation.md).

En `test_hitos.py`, probar ninguno, solo respuesta, solo cierre, ambos órdenes,
igualdad y diferencia solo en segundos. Implementar `HitosSLA` y selección del
menor instante disponible para respuesta; resolución conserva exclusivamente su
hito. No filtrar hitos según fecha de consulta. Los hitos representan eventos
válidos sintéticos; una propuesta sin cierre confirmado ni respuesta válida
aporta ambos ausentes. No agregar columnas ni validadores de flujos MDA-2/3.

### T03 — Situaciones y frontera temporal

- [x] **T03 completada:** implementación GREEN y cierre aprobados por el usuario
  el 30/12/2026. Evidencia y límites en [validation.md](validation.md).

En `test_situaciones.py`, cubrir todos los ejemplos del spec para cada SLA:
minuto anterior, límite `:00`, `:59`, `:59.999999`, minuto siguiente y consultas
posteriores. Probar con/sin hitos, combinaciones de atención a tiempo/tardía,
cierre sin respuesta y estabilidad del cumplimiento al consultar más tarde.
Completar `evaluar_sla` y resultados inmutables sin ORM, reloj global ni acciones.
Normalizar referencia e hitos al inicio del minuto argentino; comparar en UTC.
Los resultados esperados no se calculan con el propio evaluador.

### T04 — Referencia de recepción

- [x] **T04 completada:** implementación GREEN y cierre aprobados por el usuario
  el 30/12/2026. Evidencia y límites en [validation.md](validation.md).

En `test_referencia_temporal.py`, probar un middleware ASGI con reloj secuencial:
una lectura por petición HTTP al recibir el scope, referencia propia para la
siguiente y sin intervención en lifespan/WebSocket. Implementar `app/sla_http.py`
y registro en `app/main.py`, guardando el instante en `request.state`.
El reloj se inyecta al construir; no se ofrece control al cliente. Conservar
lifespan, manejo de errores y configuración. T07 completa la prueba HTTP de
que ambos handlers usan esa referencia incluso si se cruza de minuto.

### T05 — Detalle y protección del POST

- [x] **T05 completada:** RED, GREEN y cierre ejecutados el 30/12/2026,
  conforme a la autorización inicial del usuario para continuar sin pausas
  de aprobación de paso. Evidencia y límites en [validation.md](validation.md).

Antes de editar comparaciones históricas, inventariar **todas** las afectadas
por C1: tests, utilidades compartidas, PostgreSQL y Compose; asignar las de
detalle a esta tarea y las de listado a T06. Adaptar cada comparación junto al
cambio del handler correspondiente, sin dejar contratos afectados en rojo.

Escribir pruebas propias en `test_consultas.py` y `test_contratos.py` para los
tres roles leyendo ticket ajeno, ambos vencimientos/situaciones y conservación
exacta de campos anteriores. Añadir modelos de lectura separados en
`app/schemas.py`, adaptador explícito `(None, None)` y detalle enriquecido en
`app/tickets.py`. No usar `getattr` para esconder cambios futuros del modelo.
Con fuente interna de hitos sintéticos comprobar también la presentación de
cumplimientos a tiempo/tardíos; la API real sigue sin registrar esos eventos.

Verificar POST con claves/tipos/status anteriores, sin `sla`, validación vigente
y rechazo de campos SLA enviados; contrastar OpenAPI y mantener los modelos
base. C1 permite exclusivamente agregar `sla` en GET: comparar todos los campos
anteriores contra persistencia y exigir claves exactas, sin descartar campos
arbitrarios ni relajar permisos, errores o expectativas del POST. Las pruebas
históricas adaptadas siguen acreditando MDA-1, nunca MDA-4.

### T06 — Listado enriquecido

- [x] **T06 completada:** RED, GREEN y cierre ejecutados el 30/12/2026,
  con continuidad de pasos y staging autorizados de antemano por el usuario.
  Evidencia y límites en [validation.md](validation.md).

Probar tres roles, contrato exacto `items`/`total` y solo `situacion` en cada
rama SLA, sin vencimientos siquiera nulos. Cubrir filtros combinados con
distractores, búsqueda Unicode, orden con empates, páginas primera/segunda/final,
fuera de rango y colección vacía; comprobar IDs sin duplicados ni omisiones.
Enriquecer después de seleccionar la página, compartiendo la referencia y sin
cambiar SQL, conteo ni orden. Completar las adaptaciones C1 de listado y
utilidades inventariadas en T05 con las mismas restricciones. Los fallos de
filtros/orden/paginación se corrigen en código, no relajando pruebas aprobadas.

### T07 — Integración temporal y seguridad

- [x] **T07 completada:** garantías comprobadas como regresión el 30/12/2026,
  sin fallos funcionales nuevos ni cambios productivos; continuidad de pasos,
  cierre y staging autorizados de antemano por el usuario. Evidencia y límites
  en [validation.md](validation.md).

Completar pruebas HTTP con reloj controlado: recepción 10:15:59, avance durante
autenticación y durante selección/presentación hasta 10:16:01; ambos SLA de dos
P1 conservan la referencia inicial, y la siguiente petición ya informa respuesta
vencida. Comprobar una lectura por petición, detalle y listado; no dormir.

Usar autenticación real para token ausente, inválido, vencido y retirado tras
reinicio; mismo error sin revelar ticket/SLA, también con parámetros inválidos.
Controlar el reloj de autenticación por separado: un token puede expirar dentro
del minuto SLA incluido, sin prórroga ni truncado de su vigencia. Mantener
regresión de permisos y logs sintéticos en éxito, validación y rechazo. Si estas
garantías ya pasan, registrarlas como regresión y corregir solo fallos nuevos.

### T08 — Tickets existentes

- [x] **T08 completada:** garantías comprobadas como regresión el 30/12/2026,
  sin fallos funcionales nuevos ni cambios productivos; continuidad de pasos,
  cierre y staging autorizados de antemano por el usuario. Evidencia y límites
  en [validation.md](validation.md).

En `test_existentes.py`, crear la base con la migración vigente de MDA-1 e
insertar tickets sintéticos anteriores a MDA-4. Consultar detalle/listado antes
y después del límite, variando nivel/asignación/estado sin inferir hitos.
Comparar una misma creación/prioridad independientemente del despliegue: plazos
desde la creación original, sin backfill ni extensión. El adaptador productivo
sigue devolviendo hitos ausentes. Verificar lectura desde sesiones nuevas.

### T09 — Ausencia de efectos y coste de lectura

- [x] **T09 completada:** garantías comprobadas como regresión el 30/12/2026,
  sin fallos funcionales nuevos ni cambios productivos; continuidad de pasos,
  cierre y staging autorizados de antemano por el usuario. Evidencia y límites
  en [validation.md](validation.md).

En `test_sin_efectos.py`, comparar todas las columnas antes/después desde sesiones
distintas y capturar SQL durante detalle/listado repetidos a ambos lados del
límite: ningún INSERT/UPDATE/DELETE ni acción de marcado/escalamiento.
Comparar páginas de distintos tamaños para detectar consultas por fila; el
enriquecimiento no debe añadir accesos por ticket. Conservar prioridad, nivel,
estado, asignación y creación. Esto no prueba conservación de marcas MDA-6,
porque todavía no existen.

### T10 — PostgreSQL

- [x] **T10 completada:** contratos propios sobre PostgreSQL y equivalencia con
  SQLite comprobados como regresión el 30/12/2026, sin fallos funcionales nuevos
  ni cambios productivos; continuidad de pasos, cierre y staging autorizados
  de antemano por el usuario. Evidencia y límites en [validation.md](validation.md).

En `test_postgres.py`, con marcador `postgres` y base sintética separada mediante
`TEST_DATABASE_URL`, usar migraciones vigentes y esquema temporal de las fixtures.
Probar conversión real de creación, precisión de minuto, vencimientos exactos,
tickets antiguos, contratos GET/POST, filtros/orden/paginación, snapshots y SQL
sin escrituras. Contrastar expectativas explícitas con SQLite; corregir cualquier
diferencia observada dentro del alcance y repetir la regresión de ambos motores.
No cambiar migraciones ni versiones para conseguir verde.

### T11 — Imagen reproducible

- [x] **T11 completada:** imagen construida, recolección completa y suite propia
  SQLite ejecutadas el 30/12/2026, sin red ni checkout montado; empaquetado
  existente conservado sin fallos funcionales nuevos. Continuidad de pasos,
  cierre y staging autorizados de antemano por el usuario.
  Evidencia y límites en [validation.md](validation.md).

Construir y ejecutar los comandos de imagen del plan: recolección completa de
`tests/` y suite propia SQLite, sin montar checkout y con `--network none`.
Comprobar inclusión del paquete MDA-4 y ausencia de dependencias productivas o
de sus tests respecto de `.agents/` y `scripts/`. Registrar un fallo real antes
de cualquier corrección de empaquetado; si todo pasa, conservar configuración.
Recolección sola no prueba ejecución; ejecutar la suite propia en la imagen.

### T12 — Contrato desplegado

- [x] **T12 completada:** contrato propio por HTTP real y contratos Compose
  anteriores comprobados como regresión el 30/12/2026, sin fallos funcionales
  nuevos ni cambios productivos. Continuidad de pasos, cierre y staging
  autorizados de antemano por el usuario.
  Evidencia y límites en [validation.md](validation.md).

Agregar `tests/mda_4/test_compose.py` con marcador `compose`, reutilizando el
aislamiento y limpieza del proyecto Compose sintético existente. Verificar por
transporte real ambos GET, campos previos persistidos y POST sin SLA, con tickets
lejos del límite. Comprobar `docker compose config --quiet` y contratos existentes.
No inyectar hora remota ni esperar vencimientos: T07 acredita fronteras exactas;
esta tarea acredita servidor, transporte, esquema y persistencia del despliegue.

### T13 — Auditoría, regresión y entrega

- [x] **T13 completada localmente:** auditoría R1–R13, documentación de contratos,
  borrador de entrega y revisión automática propia ejecutados el 30/12/2026.
  Perfil completo: **1625 passed, cero omitidos**; herramientas, Ruff, zonas e
  imagen aprobados. Se corrigieron únicamente dos importaciones de fixtures
  previas, con autorización expresa, conservando funciones y aserciones.
  El usuario autorizó continuidad entre pasos, cierre de tarea y staging.
  Evidencia y revisión en [validation.md](validation.md#t13--auditoría-regresión-y-entrega--30122026).
  Publicada originalmente en `e0dcf8a`. Última revisión comprobada el
  31/12/2026: `80f0d31`, con PR #6 abierto y siete checks aprobados.
  La [verificación de cierre posterior](validation.md#verificación-de-cierre--31122026)
  aprobó 1625 casos, cero omitidos y R1–R13 propios. Aprobación humana y
  cierre de fase pendientes; no se marca el backlog.
  [Documento de entrega del PR](merge-request.md).

Completar `validation.md`, README y borrador local de entrega con contratos,
códigos, comandos, resultados y limitaciones. Tabla por cada R1–R13:
historia, criterio, archivo, función, capa, resultado y evidencia. Revisar
aserciones; los prefijos consecutivos `test_r1_r2_...` son necesarios pero no
suficientes. El módulo o sus parámetros no acreditan criterios.

Reejecutar gate y pruebas de trazabilidad: MDA-1 homónima no acredita MDA-4;
propia aprobada sí; propia fallida/omitida o JUnit sin origen no se compensan
con otra historia. El verificador exige origen archivo/función (`xunit1`) y
ejecuta toda la regresión, incluso sin asignación. Comprobar publicación del
ajuste local de trazabilidad y CI del cambio final antes de usarlo para cierre;
la publicación requiere autorización y no se presume de evidencia histórica.

Ejecutar los comandos del apartado de validación del plan: suite propia, dos
zonas del host (`UTC` y `America/Argentina/Buenos_Aires`), verificador SQLite
(parcial), herramientas completas, Ruff, PostgreSQL, imagen y perfil completo
desde el host. Este último incluye contratos Compose y no permite omisiones;
la imagen no contiene el verificador. Si no están disponibles Python 3.14,
dependencias fijadas, Docker o base separada, registrar bloqueo y mantener la
validación afectada pendiente; no declarar cierre completo.

Preparar revisión con `$revisar-cambios` antes del PR a `origin/main`; distinguir
revisión automática de aprobación humana. Gates y Harness deben aprobar sobre
el cambio final publicado, después de la autorización correspondiente. No tocar
`upstream`, no marcar backlog ni mergear. El cierre humano y la coordinación del
backlog corresponden a `$cerrar-fase`, cuando se solicite.

## Trabajo protegido y decisiones nuevas

No se prevén cambios en `app/models.py`, migraciones existentes, versiones
fijadas de `requirements-test.txt`/`pyproject.toml` ni imágenes. Ejecutar las
migraciones existentes en bases sintéticas no implica modificarlas. Si aparece
una necesidad real de cambiar esquema, migración o versiones, detener la tarea
afectada y proponer una tarea explícita con motivo, alcance, impacto, validación
y autorización antes de cambiar esos archivos; no absorberla en T10/T11/T12.

No surgieron decisiones nuevas pendientes al descomponer el plan aprobado.
Toda ambigüedad posterior se consulta antes de cerrar la tarea afectada; el tiempo
transcurrido no implica aprobación y el resto solo avanza si es independiente.

MDA-2/3 definirán validez/permisos de respuesta y procedimiento/permisos del cierre
con confirmación del creador, además de su persistencia e integración del adaptador.
Los hitos sintéticos prueban cálculo/presentación de SLA, nunca registro real ni
circuito completo de atención. Los tickets de la API actual eventualmente vencen.
MDA-5/6 conservan sus decisiones pendientes sobre escalamiento, nivel 3,
simultaneidad, marcas tardías y recuperación; sus acciones no están validadas por
MDA-4. Al existir marcas MDA-6 deberá probar su conservación durante consultas.
Frecuencia, transacciones y deduplicación quedan para su plan. MDA-7 sigue diferida.
