# Entrega del PR #6 · MDA-4

Origen: `MDA-4-prioridad`. Destino: `main` del fork (`origin`).
Estado actualizado mediante `$cerrar-fase` el 31/12/2026:
[PR #6 abierto](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/6),
con HEAD publicado `80f0d317196aa683bd4dd72b0cd59ad6f0b04cea` y sus siete
checks aprobados. El verificador local completo aprobó **1625 casos, cero
omitidos y R1–R13 propios** sobre esa revisión. Sin revisiones humanas
registradas ni merge; aprobación humana, marcado del backlog e integración
pendientes. [Evidencia actual](validation.md#verificación-de-cierre--31122026).
El contenido de entrega se preparó originalmente sobre `45c9e7a` más el diff
de T13, luego registrado en `e0dcf8a`.

## Título propuesto

MDA-4: consultar vencimientos y situaciones de SLA por prioridad

## Descripción propuesta

Detalle y listado ahora muestran el SLA calculado desde la creación original
del ticket, según su prioridad y en tiempo corrido. Por ejemplo, un P1 creado
a las 10:00 informa respuesta pendiente hasta las 10:15:59 y vencida desde las
10:16, con resolución pendiente hasta finalizar el minuto de las 12:00.
Se usa una referencia única de recepción por petición para ambos plazos y
todos los tickets, aunque el procesamiento atraviese un cambio de minuto.

`GET /tickets/{id}` conserva los campos anteriores y agrega dos ramas SLA
con `vencimiento` y `situacion`. `GET /tickets` agrega únicamente las situaciones
por ticket y mantiene filtros, búsqueda Unicode, orden, paginación y total.
`POST /tickets` conserva 201, campos, tipos y persistencia anteriores, sin SLA.
Los códigos son `pendiente_en_plazo`, `vencido_sin_completar`,
`completado_a_tiempo` y `completado_fuera_de_plazo`. Se mantienen autenticación,
permisos, errores y logs seguros; las consultas no escriben ni ejecutan acciones.
Clientes con esquemas cerrados necesitan admitir el campo adicional de los GET.

La fase incorpora un evaluador puro, resultados inmutables, middleware ASGI,
modelos de lectura separados y pruebas propias en `tests/mda_4/`. No modifica
el esquema, las migraciones ni las versiones fijadas. Las comparaciones
históricas de MDA-1 se adaptaron únicamente según C1/D9, conservando todos los
campos previos y las expectativas del POST; no acreditan criterios de MDA-4.
T13 corrige dos importaciones de fixtures que Ruff señalaba como F811, con
autorización expresa del usuario y sin modificar funciones ni aserciones.

## Evidencia para revisión

La [auditoría completa](validation.md#t13--auditoría-regresión-y-entrega--30122026)
registra comandos, entorno, RED/GREEN de lint, resultados y límites actuales.
La [guía de ejecución](../../README.md#sla-por-prioridad--mda-4) conserva los
contratos y comandos públicos. La matriz siguiente usa solo pruebas propias,
con archivo y función de origen; todas las rutas parten de `tests/mda_4/`.

| Historia | Criterio | Archivo | Función representativa | Capa | Resultado / evidencia |
| --- | --- | --- | --- | --- | --- |
| MDA-4 | R1 | `test_plazos.py` | `test_r1_plazos_desde_minuto_persistido_independientes_del_nivel` | SQLite/dominio | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R2 | `test_hitos.py` | `test_r2_r10_selecciona_respuesta_mas_temprana_y_resolucion_solo_cierre` | Dominio | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R3 | `test_situaciones.py` | `test_r3_r4_minuto_limite_completo_sin_hito_en_cada_sla` | Dominio | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R4 | `test_situaciones.py` | `test_r3_r4_minuto_limite_completo_sin_hito_en_cada_sla` | Dominio | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R5 | `test_situaciones.py` | `test_r5_r6_hito_en_frontera_de_cada_sla_conserva_situacion_al_consultar_despues` | Dominio | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R6 | `test_situaciones.py` | `test_r5_r6_hito_en_frontera_de_cada_sla_conserva_situacion_al_consultar_despues` | Dominio | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R7 | `test_consultas.py` | `test_r7_detalle_de_ticket_ajeno_conserva_datos_y_agrega_sla` | HTTP/SQLite | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R8 | `test_listado.py` | `test_r8_filtros_unicode_orden_y_navegacion_sin_duplicados` | HTTP/SQLite | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R9 | `test_integracion_temporal_seguridad.py` | `test_r9_rechazo_exacto_sin_revelar_tickets_ni_sla` | HTTP/autenticación | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R10 | `test_integracion_temporal_seguridad.py` | `test_r7_r8_r10_referencia_unica_aunque_el_procesamiento_cambie_de_minuto` | HTTP/middleware/SQL | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R11 | `test_existentes.py` | `test_r1_r3_r4_r11_existentes_sin_extension_ni_hitos_inferidos` | Alembic/SQLite/HTTP | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R12 | `test_sin_efectos.py` | `test_r7_r10_r12_detalle_repetido_conserva_todas_las_columnas_sin_escribir` | HTTP/SQL | Aprobado; JUnit xunit1 y auditoría T13. |
| MDA-4 | R13 | `test_contratos.py` | `test_r13_post_conserva_status_campos_tipos_y_persistencia` | HTTP/SQLite/OpenAPI | Aprobado; JUnit xunit1 y auditoría T13. |

El gate comprueba correspondencia historia–criterio; las aserciones y JUnit
con origen sustentan los resultados. Los contratos propios PostgreSQL y
Compose complementan esta tabla y se detallan en la auditoría.

Verificación actual de cierre, 31/12/2026, sobre `80f0d31`:
**1625 pruebas aprobadas**, sin omisiones ni deselecciones, en **206.85 s**;
perfil completo desde el host con SQLite, PostgreSQL sintético separado y
los contratos Compose. R1–R13 acreditados por archivo y función propios.
Las herramientas aprobaron **200 pruebas y 42 subtests**. Las 13 filas de
esta matriz se contrastaron también con el registro y las funciones actuales.
Esta actualización documental es local; los checks remotos acreditan `80f0d31`.

Evidencia histórica de T13, 30/12/2026: **1625 pruebas aprobadas** en el
verificador completo del host (1421 SQLite, 196 PostgreSQL, 8 Compose), sin
omisiones ni deselecciones. Las 305 pruebas propias SQLite/PostgreSQL pasaron
con JUnit `xunit1` y origen comprobado; el contrato propio Compose pasó dentro
del perfil completo. Las 26 filas de ambas matrices se contrastaron con ese
JUnit. También aprobaron 123 casos temporales en cada una de las dos zonas
del host, 200 pruebas y 42 subtests de herramientas, Ruff, gate y eval del spec
(80/100). La imagen recolectó 1625 casos y ejecutó sin red/montajes 276 pruebas
propias SQLite y 29 de T16. La auditoría conserva comandos y límites de cada
selección, sin atribuir resultados locales al CI final.

## Límites y pasos pendientes

MDA-2 y MDA-3 siguen diferidas. El adaptador productivo entrega hitos ausentes;
los tickets eventualmente vencen. Los hitos de pruebas son sintéticos y no
acreditan respuesta/cierre reales. MDA-5/6, marcado, escalamiento y conservación
de marcas futuras siguen fuera de alcance. Compose comprueba contratos lejos
de las fronteras temporales, cubiertas con reloj controlado en HTTP local.

La revisión publicada `80f0d31` incluye T01–T13, el ajuste de trazabilidad y
la corrección documental posterior. Se comprobaron los siete checks de
[Gates](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52971103984)
y [Harness](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52971103992)
aprobados sobre ese SHA. Esta actualización del borrador y de la evidencia
de cierre todavía local necesitará publicación autorizada y CI sobre su nueva revisión.

- [x] Publicar T01–T13 y abrir el PR #6 a `origin/main` (`e0dcf8a`).
- [x] Comprobar Gates y Harness aprobados sobre `e0dcf8a`.
- [x] Publicar la corrección documental `80f0d31` y comprobar sus siete checks.
- [x] Ejecutar `$cerrar-fase`: perfil completo satisfactorio, R1–R13 propios, sin omisiones.
- [ ] Revisar aserciones, contratos, seguridad y limitaciones; registrar aprobación humana.
- [ ] Coordinar el marcado del backlog tras la aprobación humana explícita.
- [ ] Publicar esta evidencia de cierre y actualizar el PR existente cuando se autorice.
- [ ] Integrar mediante merge realizado por una persona.

La revisión automática local se registra en la auditoría y no es independiente
de quien preparó T13. La publicación y el CI están comprobados; siguen
pendientes la aprobación humana, el merge y el cierre de fase. No se toca `upstream`.

Replanning propuesto: conservar **MDA-5 → MDA-6**, seguido de MDA-2/3/7.
MDA-5 aporta el escalamiento manual que reutilizará MDA-6 junto con el evaluador
SLA de MDA-4. Antes de implementar, sus specs deberán resolver permisos,
asignación y nivel 3; y, para MDA-6, vencimientos conjuntos, marcas tardías y
recuperación tras interrupciones. No se cambia el orden ni el tamaño del backlog.
