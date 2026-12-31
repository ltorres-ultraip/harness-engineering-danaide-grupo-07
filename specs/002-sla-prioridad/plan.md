# MDA-4 — Plan técnico aprobado: SLA por prioridad

Estado: aprobado por el usuario el 29/12/2026 al solicitar el desglose de
[tareas](tasks.md), incluida la totalidad de D1–D10. El [spec](spec.md) ya
estaba aprobado; los tratamientos C1/D9 y C2/D10 se aprobaron en la revisión
previa del plan. T01–T13 están implementadas y publicadas desde `e0dcf8a`.
Última revisión comprobada: `80f0d31`, PR #6 abierto y siete checks aprobados.
La verificación completa de cierre aprobó 1625 casos, cero omitidos y R1–R13
propios. Revisión y aprobación humana, marcado del backlog e integración en
`main` pendientes. Esta actualización documental permanece local.
[Estado comprobado al 31/12/2026](validation.md#estado-de-entrega-al-31122026).

Las decisiones y matrices siguientes conservan el diseño aprobado antes de
implementar. La evidencia ejecutada, incluidas las adaptaciones C1 y la
regresión final, está en [validation.md](validation.md); la sección histórica
del final describe únicamente la preparación del plan.

Base inspeccionada al preparar el plan: rama `MDA-4-prioridad`, HEAD `27ea09b`, más las modificaciones
locales existentes de `spec.md` y `specs/backlog.md`. `docs/prueba_hook_extension.md`
ya estaba sin seguimiento. Es el contexto histórico de aquella preparación.

## Enfoque general

Mantener el stack de la [constitución](../../constitution.md) y del checkout:
Python 3.14, FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL, SQLite para
pruebas y Docker Compose. Conservar las versiones de `pyproject.toml`,
`requirements-test.txt` y las imágenes fijadas; no hacen falta dependencias nuevas.

Agregar un evaluador de SLA puro, con entradas temporales explícitas y sin acceso
a base de datos, red, reloj global ni acciones. Las consultas existentes lo usan
para enriquecer sus salidas después de autenticar y seleccionar los tickets.
El cálculo se hace sobre los elementos de la página seleccionada, sin cambiar
condiciones SQL, conteo, orden, búsqueda ni paginación; no genera consultas por fila.

Capturar un instante al entrar la petición al servicio ASGI y reutilizarlo para
ambos SLA y toda la página. Calcular los vencimientos desde la creación persistida
y las duraciones aprobadas. Evaluar por separado respuesta y resolución, sin
esperar un proceso periódico ni persistir situaciones derivadas.

MDA-2/3 siguen diferidas: el modelo actual no registra respuestas ni cierres.
En esta fase el adaptador de tickets entrega ambos hitos ausentes. El evaluador
acepta hitos explícitos para pruebas sintéticas y para su futura integración;
esto no implementa ni valida los flujos de atención. MDA-5/6 podrán consumir el
evaluador, pero sus acciones, frecuencia, deduplicación y permisos quedan fuera.

La cobertura de diseño abarca R1–R13. El tratamiento contractual de C1 fue
aprobado y su adaptación acotada de pruebas se ejecutó durante la implementación;
la auditoría T13 registra la cobertura y la regresión resultantes.

## Tabla de decisiones aprobadas

Todos los criterios de esta tabla son de **MDA-4**. D1–D10 fueron aprobadas
por el usuario el 29/12/2026 al solicitar el desglose de tareas.
Las reglas funcionales citadas provienen del spec aprobado.

| ID | Decisión aprobada | Justificación | Alternativa descartada | Criterios cubiertos |
| --- | --- | --- | --- | --- |
| D1 | Evaluador puro en `app/sla.py`; tabla fija de duraciones indexada por los valores actuales de prioridad. Resultado inmutable con vencimientos y situaciones de ambos SLA. | Una única implementación de las reglas, reutilizable y comprobable sin infraestructura. El nivel no es entrada del cálculo. | Calcular en SQL, duplicar reglas entre detalle/listado o crear un servicio externo. | R1–R6, R10–R12 |
| D2 | Usar `datetime` con zona, `zoneinfo`, `timedelta` y UTC para aritmética de tiempo transcurrido y comparaciones; convertir a Buenos Aires para normalizar al minuto y representar vencimientos. | Respeta horas corridas, la precisión y la fecha original de MDA-1; evita depender de la zona del host y sumar horas de calendario local. | Fechas sin zona, reloj local del sistema, días hábiles o redondeo al minuto siguiente. | R1, R3–R6, R10–R11 |
| D3 | Middleware ASGI de entrada con reloj inyectable: una lectura por petición HTTP, guardada en `request.state`; las consultas reciben esa referencia normalizada. | Una dependencia o un reloj dentro del handler se ejecutaría después de parte del procesamiento. Capturar al entrar evita resultados distintos por cambio de minuto. | Leer `now()` por ticket/SLA, usar `CURRENT_TIMESTAMP` del motor o cachear un instante entre peticiones. | R3–R6, R10 |
| D4 | DTO interno `HitosSLA(primera_respuesta, resolucion)` y adaptador actual que devuelve explícitamente `(None, None)`. Seleccionar el menor instante disponible para respuesta; resolución usa solo su propio hito. | Separa evaluación de la futura captura de eventos válidos; no inventa hitos ni anticipa el esquema de MDA-2/3. | Agregar endpoints, columnas o cierres ficticios; inferir hitos de estado, nivel o asignación. | R2, R5–R6, R10–R11 |
| D5 | Evaluar al consultar, sin nuevas tablas, columnas, migraciones, índices, backfill ni caché de estados SLA. | Todos los tickets ya tienen prioridad y creación; un estado derivado persistido envejecería y se superpondría con MDA-6. | Guardar vencimientos/situaciones o reiniciar plazos de tickets antiguos al desplegar. | R1, R3–R8, R10–R12 |
| D6 | Incorporar un objeto `sla` con dos ramas, `primera_respuesta` y `resolucion`; detalle incluye `vencimiento` y `situacion` en cada rama; listado solo `situacion`. Códigos estables en español, definidos abajo. | Agrupa datos derivados y permite contratos distintos sin exponer vencimientos en el listado. Conserva todos los campos previos. | Campos de SLA en creación, vencimientos nulos en listado o un único estado que mezcle los dos plazos. | R7–R8, R10, R13 |
| D7 | Mantener `TicketDetail` y `TicketList` actuales como contratos base; agregar modelos de lectura con SLA y cambiar solo los `response_model` de los GET. Conservar autorización, errores y contrato POST. | `TicketDetail` hoy se comparte entre POST, GET y snapshots de pruebas. Ampliarlo directamente contaminaría creación y persistencia. La adaptación de comparaciones HTTP seguirá el acuerdo C1. | Agregar campos opcionales al modelo compartido o variar la respuesta por cliente, cabecera o modo de prueba. | R7–R9, R13 |
| D8 | Pruebas propias bajo `tests/mda_4/`, con `__init__.py`; registrar esa ruta al crear las primeras pruebas y conservar el registro cerrado de MDA-1. | El aislamiento historia–criterio ya existe localmente: corresponde adoptarlo y comprobarlo, sin rehacer los gates. | Acreditar por IDs globales, asignar todo `tests/`, renumerar criterios o mover pruebas históricas. | R1–R13; garantía transversal de evidencia |
| D9 | **Tratamiento aprobado:** conservar campos y comportamientos de MDA-1; agregar SLA solo en GET. Durante la implementación adaptar únicamente las comparaciones históricas incompatibles con esa evolución, según C1, manteniendo POST y las demás garantías. | MDA-1 exige devolver los campos registrados, sin fijar igualdad total perpetua entre GET y POST. El acuerdo explícito delimita la adaptación de pruebas aprobadas por evolución del contrato. | Omitir regresiones, marcar fallos esperados, alterar fixtures para esconder campos o prometer compatibilidad total. | R7–R8, R13; regresión MDA-1 |
| D10 | **Tratamiento aprobado:** expresar creación, detalle y listado en términos funcionales en el spec; conservar rutas concretas en este plan y mantener R1–R13 sin renumerar ni dividir. | Los trece criterios desarrollan una única capacidad y R13 protege la creación. La corrección editorial elimina la penalización por rutas; se conserva la de tamaño y la rúbrica actual. | Bajar el umbral, relajar el gate, eliminar R13 o dividir la fase solo para ajustar el puntaje. | R1–R13; validación formal |

## Tiempo y resultados reproducibles

Interfaces internas previstas por el diseño aprobado, sin constituir endpoints nuevos:

```text
evaluar_sla(*, prioridad, fecha_creacion, hitos: HitosSLA,
            referencia: datetime) -> ResultadoSLA
leer_hitos_sla(ticket: Ticket) -> HitosSLA
reloj_sla() -> datetime con zona
```

`ResultadoSLA` contiene un resultado por plazo con `vencimiento` y `situacion`.
El evaluador no consulta el reloj. La política es:

1. Tomar `fecha_creacion` tal como fue registrada por MDA-1, ya al inicio del
   minuto. No recuperar segundos ni sustituirla por la fecha de despliegue.
2. Convertir esa creación a UTC, sumar la duración de cada prioridad/plazo y
   representar cada vencimiento en `America/Argentina/Buenos_Aires`.
3. Convertir referencia e hitos a Buenos Aires y descartar segundos y
   microsegundos; comparar sus instantes en UTC. Fechas sin zona se rechazan
   como error de programación en esta interfaz interna; no son entradas HTTP
   nuevas ni se interpretan usando la zona del host.
4. Primera respuesta usa el menor instante de respuesta válida y cierre válido
   disponible; resolución usa exclusivamente cierre válido. No filtrar ni
   sustituir hitos basándose en la fecha de consulta, el estado o el nivel.
5. Con hito: `<= vencimiento` es completado a tiempo y `>` es completado fuera
   de plazo. Sin hito: `referencia <= vencimiento` es pendiente en plazo y `>`
   es vencido sin completar. La consulta posterior no reclasifica un hito.

El reloj predeterminado devuelve UTC con zona. Un middleware ASGI puro registra
el instante al recibir el scope HTTP, antes de autenticación, validación y SQL;
no interviene en lifespan ni WebSocket. Ese es el punto observable de recepción
por la aplicación; no pretende medir llegada al proxy o al socket del servidor.
Se conserva en el estado de esa petición, sin variables globales mutables ni
otro reloj dentro de la serialización. Una nueva petición toma otro instante.
Capturar una referencia no autoriza a revelar datos: la autenticación existente
sigue precediendo a consulta y construcción de las salidas de tickets.

El reloj de SLA es independiente del reloj de autenticación. No truncar ni
extender la expiración de tokens. En pruebas se inyecta un callable controlado
en la construcción del middleware; no se expone una cabecera, parámetro o
variable de entorno para que el cliente elija la hora.

Códigos de salida aprobados en D6:

| Código técnico | Situación del spec |
| --- | --- |
| `pendiente_en_plazo` | Pendiente en plazo |
| `vencido_sin_completar` | Vencido sin completar |
| `completado_a_tiempo` | Completado a tiempo |
| `completado_fuera_de_plazo` | Completado fuera de plazo |

Fragmento adicional de un detalle P1 creado a las 10:00, consultado a las
10:16 sin hitos; los demás campos del ticket se conservan:

```json
{
  "sla": {
    "primera_respuesta": {
      "vencimiento": "2026-12-29T10:15:00-03:00",
      "situacion": "vencido_sin_completar"
    },
    "resolucion": {
      "vencimiento": "2026-12-29T12:00:00-03:00",
      "situacion": "pendiente_en_plazo"
    }
  }
}
```

En el listado cada rama contiene únicamente `situacion`; no se serializa
`vencimiento`, ni siquiera como nulo. El sobre sigue siendo `items` y `total`.
POST no contiene `sla`. No se agrega un campo público para el reloj de referencia
ni para hitos, ni filtros, orden o edición por SLA.

## Componentes e interfaces afectados

| Componente | Cambio previsto y límite |
| --- | --- |
| `app/sla.py` (nuevo) | Duraciones, DTO de hitos, resultados inmutables y evaluador puro. Sin ORM ni importación de routers. |
| `app/sla_http.py` (nuevo) | Middleware de recepción y reloj inyectable. Acceso del GET a la referencia de `request.state`; sin decisiones de negocio. |
| `app/main.py` | Registrar middleware; conservar lifespan, motor, credenciales y manejador de errores existentes. |
| `app/tickets.py` | Adaptador explícito de hitos ausentes y presentación enriquecida en `get_ticket`/`list_tickets`. Reutilizar selección, condiciones y permisos actuales. No mutar objetos ORM ni hacer flush de cambios SLA. |
| `app/schemas.py` | Nuevos esquemas para ramas de SLA, detalle, elemento de listado y sobre de listado enriquecidos. POST conserva `TicketCreate` y `TicketDetail`; los modelos base mantienen sus campos. |
| `app/models.py`, `migrations/`, base existente | Sin cambios previstos; reutilizar creación y conversión temporal de `TicketDateTime`. No hacer que el dominio importe el ORM solo para obtener la zona. |
| `app/auth.py`, `app/authorization.py`, `app/filters.py` | Sin cambios funcionales previstos; verificar acceso, errores y consultas como regresión. |
| `tests/mda_4/` y `specs/trazabilidad.toml` | Pruebas propias, paquete y registro incorporados desde T01; la matriz de abajo conserva el diseño de cobertura. |
| `README.md` y documentación de entrega | Contratos GET, códigos, limitación de hitos y comandos documentados en T13. Sin marcar backlog ni atribuir flujos de respuesta/cierre. |
| Docker/CI/harness | Reutilizar copia recursiva de `app/`, `tests/` y `specs/` y jobs existentes. Ningún módulo productivo ni test nuevo debe depender de `.agents/` o `scripts/` dentro de la imagen. Verificar recolección real tras construir. |

## Persistencia, datos existentes y compatibilidad

No se necesita migración ni escritura para MDA-4. PostgreSQL conserva UTC y
`TicketDateTime` restituye Buenos Aires también sobre SQLite. Las prioridades
existentes corresponden directamente a la tabla aprobada; se usan las cuatro
duraciones exactas del spec, sin hacerlas configurables en esta fase.

Los tickets anteriores se evalúan desde su creación original en cada consulta.
La ausencia actual de campos de hitos significa ausencia de hitos, no fechas
inventadas ni deducciones de estado/asignación. El adaptador está explícitamente
limitado al esquema actual: MDA-2/3 deberán conectarlo a su persistencia de eventos
válidos mediante su propio diseño y pruebas de integración. No se oculta esta
deuda con un `getattr` que ignore futuras modificaciones del modelo.

Las consultas no actualizan estado, prioridad, nivel, asignación, creación ni
otras columnas. Capturar SQL y comparar snapshots de todas las columnas antes
y después, en sesiones diferentes, para probarlo. Las marcas futuras de MDA-6
no existen todavía: su conservación será una comprobación de integración de
esa fase, no una capacidad acreditada por estas pruebas.

El POST conserva claves y tipos, status, validación y persistencia. Los GET
agregan `sla`; clientes que ignoran campos adicionales conservan los datos
previos, pero consumidores con igualdad exacta o esquemas cerrados necesitan
adaptación. No prometer compatibilidad estricta para todos los consumidores.

### C1 — Evolución contractual y adaptación acotada de pruebas: tratamiento aprobado

`tests/test_r11_t07_detail_http.py:35` exige las claves de `TicketDetail` y en
la línea 36 exige `GET == POST`. `tests/test_r04_t08_list_http.py:39` compara
cada elemento completo con el snapshot sin SLA. Los contratos PostgreSQL de
`tests/test_r05_r25_t15_postgres.py` y utilidades como `tests/t15_support.py`
también comparan cuerpos completos. No es un fallo observado ejecutando MDA-4,
sino una incompatibilidad demostrable leyendo las aserciones y R7/R8/R13.

La revisión de MDA-1/R11 confirmó que exige devolver los campos registrados,
sin exigir igualdad total perpetua entre las respuestas de creación y consulta.
No hay una regla de SLA pendiente de definición por este punto. El usuario
aprobó explicitar en el spec de MDA-4 que se conservan todos los campos y
comportamientos de MDA-1, agregando exclusivamente el SLA previsto en las
consultas y conservando el contrato anterior de creación. No se reescribe el
spec histórico de MDA-1.

La estructura aprobada en D7 protege el POST y los esquemas base, pero requiere
adaptar las comparaciones HTTP que presuponen un cuerpo idéntico al de creación.
El acuerdo aprobado el 29/12/2026 delimita esa adaptación para la implementación:

- Comparar exactamente todos los campos anteriores con lo persistido.
- Admitir únicamente el nuevo campo `sla` en las consultas; seguir detectando
  campos faltantes e inesperados. No eliminar indiscriminadamente campos antes
  de comparar, porque ocultaría regresiones.
- Mantener las aserciones de permisos, errores, filtros, orden, paginación y
  ausencia de escrituras, y todas las expectativas del POST.
- Verificar el contenido nuevo de SLA mediante pruebas propias de MDA-4.
  Las pruebas de MDA-1 conservan su identidad y no acreditan criterios de MDA-4.

Es un acuerdo específico por evolución del contrato frente a la regla de
`AGENTS.md` que protege tests aprobados; no autoriza a relajar otras aserciones
para obtener verde. Antes de adaptar, inventariar todas las comparaciones
afectadas, incluidas utilidades y contratos PostgreSQL/Compose; no alcanza con
los ejemplos anteriores. Esta entrega solo documenta el acuerdo: no cambia
tests ni inicia la implementación.

### C2 — Redacción funcional y trece criterios: tratamiento aprobado

La versión inicial del spec obtuvo 65/100: 13 criterios descontaban 20 puntos
y las menciones de rutas HTTP descontaban 15. El usuario aprobó reemplazar
esas menciones por creación, detalle por identificador y listado de tickets,
dejando las rutas concretas en este plan. Se conserva el comportamiento y los
IDs R1–R13; R13 protege expresamente el contrato de creación.

También aprobó conservar los trece criterios: desarrollan una única capacidad
y dividir la fase por el criterio adicional aportaría poca separación funcional.
La corrección editorial permite 80/100 con la rúbrica actual y su umbral 70;
se mantiene la penalización de tamaño. No se cambia el gate, el umbral ni sus
pesos, ni se interpreta el puntaje como validación funcional.

## Casos borde y cobertura de todos los criterios

El diseño propuso dentro de `tests/mda_4/`: `test_plazos.py`, `test_hitos.py`,
`test_situaciones.py`, `test_consultas.py`, `test_referencia_temporal.py`,
`test_existentes.py`, `test_sin_efectos.py`, `test_contratos.py` y
`test_postgres.py`. Todos existen; la implementación también incorporó
`test_listado.py`, `test_integracion_temporal_seguridad.py` y `test_compose.py`.
La auditoría T13 registra archivos, funciones y resultados por criterio.
Cada función declara sus criterios inmediatamente tras
`test_`, por ejemplo `test_r3_r4_r10_limite_incluido`; el nombre de módulo y
los parámetros no acreditan cobertura por sí mismos.

| Criterio | Casos y aserciones previstas | Capa / módulo propuesto |
| --- | --- | --- |
| R1 | Cuatro prioridades × niveles 1/2/3; ambos vencimientos exactos desde creación; P4 viernes 18:00 → sábado 02:00/lunes 18:00; cruces de día, mes, año y un feriado sin desplazar plazos. Creación registrada 10:00 aunque ocurrió 10:00:59. | Dominio, `test_plazos.py`; conversión real de creación en SQLite/PostgreSQL. |
| R2 | Ambos hitos ausentes, solo respuesta, solo cierre, respuesta anterior/posterior al cierre e igualdad. Verificar el hito más temprano, también si difieren solo en segundos. Una propuesta sin cierre confirmado no se suministra como resolución ni respuesta válida. | Dominio, `test_hitos.py`; frontera del adaptador. No acredita validez de respuesta/cierre de MDA-2/3. |
| R3 | Para ambos plazos sin hito: minuto anterior, límite `:00`, `:59` y `:59.999999` siguen pendientes. | Dominio, `test_situaciones.py`; consultas HTTP representativas. |
| R4 | Sin hito a `límite + 1 minuto` y más tarde: vencido. Primera respuesta vencida mientras resolución sigue pendiente; luego ambas vencidas, sin ejecutar MDA-6. | Dominio/HTTP, `test_situaciones.py` y `test_consultas.py`. |
| R5 | Hito anterior, en el límite y en su último microsegundo; sigue a tiempo en consultas posteriores. Cierre sin respuesta completa ambos SLA, comparando contra cada vencimiento. | Dominio, `test_hitos.py` y `test_situaciones.py`; presentación con hitos sintéticos. |
| R6 | Hito desde el primer instante del minuto siguiente es tardío y continúa así al consultar más tarde. Combinación respuesta tardía/resolución a tiempo y respuesta a tiempo/resolución tardía. | Dominio, `test_situaciones.py`; presentación con hitos sintéticos. |
| R7 | Tres roles leen ticket ajeno: datos previos más dos vencimientos ISO con zona y dos situaciones correctas; no modificar errores de ID inválido/inexistente. Probar contrato exacto del objeto `sla`. | HTTP SQLite, `test_consultas.py` y `test_contratos.py`; adaptación acotada según C1. |
| R8 | Tres roles; solo dos situaciones adicionales por elemento, sin vencimientos; filtros combinados y distractores, Unicode/búsqueda, orden con empate de creación, páginas 1/2/final/fuera de rango, total conservado y conjunto vacío. No duplicar ni omitir IDs. | HTTP SQLite y contratos PostgreSQL, `test_consultas.py`, `test_contratos.py`, `test_postgres.py`; adaptación acotada según C1. |
| R9 | Detalle/listado con token ausente, inválido, vencido y retirado tras reinicio: mismo error de autenticación, sin campos de ticket/SLA. Mantener autorización real, incluidos parámetros inválidos. Token expira con su precisión original, incluso dentro del minuto SLA incluido. | HTTP, `test_consultas.py`; regresión de autenticación sin bypass. |
| R10 | Reloj de secuencia controlado: entrada 10:15:59, procesamiento simulado 10:16:01, dos tickets P1 y ambos SLA usan la primera referencia; siguiente petición a 10:16:01 cambia a vencido para respuesta. Contar una lectura por petición y adelantar reloj durante autenticación y durante selección/presentación, sin dormir. Con cierre sintético comprobar independencia de los dos plazos. | Middleware + HTTP, `test_referencia_temporal.py`; dominio con hitos. |
| R11 | Base creada con migración vigente de MDA-1 y tickets antiguos; consultar sin recargar creación ni extender vencimientos. Combinar fechas en/fuera de plazo y niveles/asignaciones diferentes sin inferir hitos; mismo resultado para una creación igual posterior al despliegue. | Integración SQLite/PostgreSQL, `test_existentes.py`, `test_postgres.py`. |
| R12 | Snapshots completos antes/después en sesiones distintas y captura SQL sin INSERT/UPDATE/DELETE; repetir lecturas antes/después del límite sin acciones. No hay llamada a servicios de marcado/escalamiento. No afirmar que se conservaron marcas MDA-6 aún inexistentes. | Integración, `test_sin_efectos.py` y contratos PostgreSQL. |
| R13 | POST exitoso mantiene exactamente las claves/tipos anteriores y ausencia de `sla`; DTO de creación y validación de campos generados no cambian. Intentar enviar campos SLA continúa siendo rechazado por la entrada cerrada vigente. | HTTP/OpenAPI, `test_contratos.py`; regresión MDA-1. |

Parametrizar fronteras para **cada** SLA y todos los ejemplos temporales del
spec; no inferir la corrección de resolución de una prueba exclusiva de respuesta.
Los oráculos contienen fechas y situaciones esperadas explícitas, sin invocar
al propio evaluador para construir el resultado esperado. Instantes UTC y con
offset equivalente deben producir lo mismo; ejecutar casos con distinta zona
del host para detectar dependencias accidentales. La suma UTC también se prueba
con un cambio histórico de offset de Buenos Aires usando `ZoneInfo`.

Las pruebas nuevas controlan únicamente el reloj y, en pruebas específicas de
presentación, la fuente interna de hitos sintéticos. No sustituyen permisos,
sesiones ni consultas para acreditar acceso/persistencia. Las pruebas con hitos
no acreditan su registro productivo. El reloj de autenticación se controla por
separado con credenciales sintéticas; no se cambia su regla temporal.

## Tratamiento acotado de trazabilidad por historia

El pendiente histórico de IDs globales ya tiene implementación en este
checkout: `scripts/trazabilidad_historias.py`, `specs/trazabilidad.toml`, el gate
y el verificador de cierre. El ajuste de `ad0d46c` está incluido desde `e0dcf8a`;
la última revisión comprobada de `origin/MDA-4-prioridad` es `80f0d31`, con
PR #6 abierto y siete checks aprobados. Su integración en `main` sigue pendiente.
La [comprobación del 31/12/2026](validation.md#estado-de-entrega-al-31122026)
registra la evidencia. No se propone reimplementarlo ni ampliar la plataforma.

T01 incorporó las primeras pruebas de MDA-4 y esta asignación:

```toml
[historias."MDA-4"]
rutas = ["tests/mda_4"]
```

Conservar la lista original de MDA-1 y `version = 1`; no registrar rutas
inexistentes. Mantener los controles de rutas superpuestas,
criterios inexistentes y resultados JUnit con archivo y función de origen.
El cierre debe seguir ejecutando toda la regresión del perfil, incluidas pruebas
sin asignación; solo las propias acreditan MDA-4.

Reejecutar `scripts/tests/test_trazabilidad_historias.py`: prueba homónima de
MDA-1 no acredita MDA-4, prueba propia aprobada sí, propia fallida/omitida no se
compensa con otra historia, y JUnit sin origen no acredita. La publicación del
ajuste y su CI deben comprobarse antes de usarlo como evidencia de cierre.
La tabla de entrega incluirá historia, criterio, archivo/función y resultado;
la revisión humana comprueba aserciones, no solo coincidencias de nombres.

## Estrategia de validación y alcance

Todos los comandos compartidos parten de la raíz, en Bash. Para la aplicación
se requiere un entorno Python 3.14 activo con las dependencias fijadas instaladas
según README. No cambiar versiones para completar este plan.

### Documentación y controles de trazabilidad

```bash
git diff --check
python -B gates/trazabilidad.py
python -B evals/eval_spec.py specs/002-sla-prioridad/spec.md
python -B -X utf8 -m pytest -q -o addopts= -p no:cacheprovider scripts/tests/test_trazabilidad_historias.py
```

`diff --check` controla espacios, no comportamiento, y no incluye archivos sin
seguimiento salvo que se contrasten explícitamente. El gate controla existencia
por historia, no ejecuta pruebas: reconoce las pruebas propias de MDA-4 para R1–R13.
La eval mide forma del spec, no aprobación humana ni calidad del plan; tras C2
se conserva la penalización por tamaño. La suite acotada del harness acredita
aislamiento de evidencia, no SLA.

### Contratos propios y comprobaciones temporales

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
TZ=UTC PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_plazos.py tests/mda_4/test_situaciones.py tests/mda_4/test_referencia_temporal.py -q -o addopts= -p no:cacheprovider -W error
TZ=America/Argentina/Buenos_Aires PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4/test_plazos.py tests/mda_4/test_situaciones.py tests/mda_4/test_referencia_temporal.py -q -o addopts= -p no:cacheprovider -W error
```

Estas rutas existen y se ejecutaron durante la implementación. La evidencia
RED/GREEN o de regresión está registrada por tarea en `validation.md`; errores
de entorno o importación no son RED funcional. Las dos zonas son una comprobación
dirigida de independencia del host, no prueba exhaustiva de todas las zonas del mundo.

### Regresión completa, historia y herramientas

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
python -m ruff check --select E,F,W --ignore E501 .
```

El verificador en la rama actual exige R1–R13 **de MDA-4**, usa JUnit `xunit1`
y ejecuta además toda la regresión SQLite de `tests/`; informa verificación
parcial. La suite de herramientas comprueba gate/cierre y demás contratos del
harness. Ruff solo acredita sus reglas estáticas. La adaptación C1 y la regresión
se ejecutaron; sus resultados y límites están registrados por tarea y en T13.

### PostgreSQL, contenedor y perfil completo

Preparar Docker, variables sintéticas y `TEST_DATABASE_URL` de una base separada
de `DATABASE_URL` según README. No colocar credenciales en estos comandos ni usar
datos reales. Las fixtures PostgreSQL preparan y limpian su esquema temporal.

```bash
docker compose config --quiet
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest tests/mda_4 -q -o addopts= -m postgres -p no:cacheprovider -W error
docker build --tag mesa-mda4-plan-validation .
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda4-plan-validation python -m pytest tests --collect-only -q -o addopts= -p no:cacheprovider -W error
docker run --rm --network none -e PYTEST_ADDOPTS= mesa-mda4-plan-validation python -m pytest tests/mda_4 -q -o addopts= -m 'not postgres and not compose' -p no:cacheprovider -W error
PYTHONDONTWRITEBYTECODE=1 python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil completo
```

La configuración Compose solo valida interpolación/sintaxis. PostgreSQL ejecuta
los contratos seleccionados sobre el motor real; SQLite no acredita equivalencia
de conversiones entre motores. La construcción y recolección sin montar checkout
comprueban empaquetado/importaciones; ejecutar la suite propia dentro de la imagen
acredita esos casos, no el servidor desplegado.

El perfil completo ejecuta SQLite, PostgreSQL y contratos `compose` existentes,
sin omisiones permitidas; requiere Docker operativo y base separada ya preparada.
T12 agregó `test_compose.py`, con marcador `compose`, para validar GET enriquecidos
contra el servidor desplegado y POST sin SLA; no inyecta una hora remota ni
usa esperas reales para probar límites. Los límites exactos corresponden al
middleware/HTTP con reloj controlado; el contrato desplegado comprueba transporte,
esquema y persistencia con tickets sintéticos lejos del límite.

El verificador corre desde el checkout del host: la imagen actual no incluye
`.agents/skills/cerrar-fase/` ni `scripts/`. No intentar ejecutarlo dentro de ella.
Gates y Harness aprobaron sus siete checks sobre `80f0d31`, publicado en el
PR #6 e incluyendo la corrección documental posterior a T13. El verificador
local completo aprobó 1625 casos sin omisiones y acreditó R1–R13 propios
sobre esa revisión. La [verificación de cierre](validation.md#verificación-de-cierre--31122026)
registra los comandos y resultados. Los checks remotos no incluyen esta nueva
actualización documental local. T13 registra la revisión automática propia;
la aprobación humana y el cierre siguen pendientes y son pasos distintos.

## Comprobaciones históricas realizadas al preparar el plan

- Inspección de constitución, spec aprobado R1–R13, plan/contratos de MDA-1,
  modelos, rutas, autenticación, fixtures, trazabilidad, Docker, CI y comandos.
- Matriz anterior revisada criterio por criterio: **13/13 con comprobación
  propuesta**. Es cobertura de diseño, no pruebas implementadas ni aprobadas.
- En la preparación inicial, `git diff --check` y contraste explícito del archivo
  nuevo con `/dev/null` sin errores de espacios; enlaces locales válidos y huellas
  de los 74 archivos previos examinados conservadas. Tras aprobar C1/C2, se
  actualizan únicamente este plan, el spec de MDA-4 y el backlog. Los tests y
  demás archivos conservan sus bytes; se mantienen los enlaces y R1–R13.
- `python3 -B gates/trazabilidad.py`: salida 0; reconoce MDA-1 con 29 criterios
  y MDA-4 sin pruebas propias para R1–R13. No atribuye las de MDA-1 a MDA-4.
- `python3 -B evals/eval_spec.py specs/002-sla-prioridad/spec.md`: la versión
  inicial dio salida 1 y **65/100**. Tras la corrección editorial aprobada de C2,
  da salida 0 y **80/100**; solo permanece la penalización por trece criterios.
  No se cambió la rúbrica.
- En la preparación inicial no había `python` en PATH. `python3` era 3.12.3 y
  `python3.14` era 3.14.10; ambos carecían de pytest. No se ejecutaron pytest,
  regresión funcional, PostgreSQL, Docker, lint ni CI para este plan. No se
  instalaron dependencias ni se tomó la evidencia histórica como resultado actual.
- La revisión posterior confirmó que C1 corresponde a evolución contractual y
  adaptación acotada de pruebas, sin una nueva regla funcional de SLA. C1 y C2
  tienen tratamiento aprobado y registrado. Los asuntos diferidos de
  MDA-2/3/5/6/7 siguen en sus fases.

## Implementación y próximos pasos

El spec y el plan completo, D1–D10, están aprobados. T01–T13 están completadas
y publicadas desde `e0dcf8a`; [tasks.md](tasks.md) registra el avance y
[validation.md](validation.md) conserva la evidencia. No quedan tareas de
implementación ni decisiones del diseño general pendientes para MDA-4.

El PR #6 tiene siete checks aprobados sobre `80f0d31`. Se ejecutó `$cerrar-fase`
con perfil completo satisfactorio: 1625 casos, cero omitidos y R1–R13 propios.
Faltan revisión y aprobación humana, coordinación del marcado del backlog e
integración en `main`. La fase permanece sin marcar; los flujos de MDA-2/3 y
las acciones de MDA-5/6 siguen fuera de su alcance. Esta nueva actualización
documental permanece local y deberá publicarse con autorización y validarse
en CI como nueva revisión.
