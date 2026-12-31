---
name: siguiente-fase
description: Prepara o retoma el spec de la primera fase pendiente de specs/backlog.md, con entrevista al equipo y criterios EARS. Usar cuando el equipo pide "¿qué sigue?", "arrancá la próxima fase" o "spec de la fase siguiente".
---

# Siguiente fase

Invocar en Codex como `$siguiente-fase`.
Ejecutar Git en Bash sobre Linux, según `docs/plataformas.md`.

Prepara o retoma el spec de la primera fase pendiente. **No planifica ni escribe código**:
termina cuando el spec está escrito y el equipo lo revisó.

> Ajustar al repo del grupo: si sus rutas o nombres difieren (otra carpeta de specs, otro formato de
> rama), cambiar este archivo, no el pedido al agente.

## Pasos

1. **Fase.** Leer `specs/backlog.md`. La fase es la primera casilla sin marcar (`- [ ]`). Anotar su
   historia `MDA-n` y su título. Si la fase anterior tiene una rama abierta sin mergear, avisar y
   frenar.
2. **Historia.** Leer la historia `MDA-n` en el README del proyecto. La constitución define esa
   fuente; no sustituirla por Jira o un issue de GitHub sin un nuevo acuerdo del equipo.
3. **Spec existente.** Antes de crear la rama o asignar un número, buscar el ID completo `MDA-n`
   en las primeras cinco líneas de cada `specs/*/spec.md`, sin distinguir mayúsculas, como hace
   el verificador de cierre. Las menciones en el cuerpo no identifican la fase.

   - Si hay uno, leerlo y conservar su ruta, numeración y acuerdos; retomar su revisión sin
     generar otro spec para la misma historia.
   - Si hay varios, informar las rutas y frenar para que el equipo resuelva la ambigüedad.
   - Si el backlog ya enlaza un spec, comprobar que exista y coincida con el identificado;
     ante una inconsistencia, informar y frenar. Solo sin spec existente se asigna un número nuevo.
4. **Rama.** Revisar las ramas locales y las referencias de `origin` por el ID completo `MDA-n`
   antes de elegir un slug. Conservar el nombre y el historial de la rama de la fase.

   - Si hay distintos nombres `MDA-n-<slug>` para la misma fase, informar y frenar para que el
     equipo resuelva cuál continuar; no crear otra rama.
   - Si la rama ya existe localmente, continuar en ella si es la actual; si no, usar
     `git switch <rama-existente>`.
   - Si existe solo en `origin`, usar `git switch --track origin/<rama-existente>` para retomar
     esa misma rama con seguimiento local.
   - Solo si no existe ni localmente ni en las referencias de `origin`, crear
     `git switch -c MDA-n-<slug>` desde la base del grupo (normalmente `main`, actualizada con
     `git pull`). Usar un slug corto en minúsculas, con guiones. Si la base no está clara, preguntar.

   Después de cambiar de rama, volver a comprobar el spec del paso 3 en esa rama.
5. **Contexto.** Leer `constitution.md` y los specs de las fases ya cerradas, para no repetir lo que
   ya está acordado ni contradecirlo.
   Leer también la convención de trazabilidad de `docs/harness.md` y el registro
   `specs/trazabilidad.toml`: los IDs R1, R2, etc. son propios de cada historia.
   Al planificar las pruebas, reservar `tests/mda_<n>/` según el número de historia,
   con `__init__.py`, y registrar la ruta cuando existan sus primeros tests.
   Un spec pendiente puede no tener pruebas asignadas; no crear tests ficticios
   ni registrar rutas inexistentes para preparar el spec.
6. **Entrevista.** Hacer **una pregunta por vez**, como máximo cinco, solo sobre lo que la historia
   y el spec existente no resuelven. Las preguntas de stack van a la constitución y las de diseño
   técnico van al plan: no se preguntan acá.
7. **Spec.** Si ya existe, conservarlo y actualizar solo lo acordado con el equipo. Si no existe,
   escribir `specs/NNN-<slug>/spec.md` (NNN = siguiente número libre en `specs/`) con esta estructura:

   ```markdown
   # MDA-n — <título>

   Historia: <link al README>.

   ## Contexto
   ## Historias
   ## Criterios
   - **R1.** <EARS: When / While / If ... then / Where / The system shall ...>
   ## Fuera de alcance
   ## Preguntas abiertas
   ```

   Un solo «shall» por criterio. Ids `R1`, `R2`, ... correlativos. Si un criterio no se puede testear,
   reescribirlo o pasarlo a «Preguntas abiertas».
8. **Backlog.** Conservar el enlace al spec si ya existe. Si falta, agregarlo en la entrada de la
   fase en `specs/backlog.md`, usando la ruta del spec reutilizado o creado, sin duplicar el enlace.
   No marcar la casilla: el cierre de fase requiere pruebas y revisión humana.
9. **Entrega.** Mostrar el spec y la lista de preguntas abiertas. Proponer el commit
   `MDA-n: spec de <título>`; respetar la autorización vigente para commit, push y publicación.
   El plan arranca cuando una persona del equipo aprueba el spec.

## Tamaño

Si el spec pasa de unos 12 criterios, proponer partir la fase en dos. Cambiar el alcance o el
orden del backlog solo con acuerdo del equipo; no dividir retrospectivamente una fase implementada.
