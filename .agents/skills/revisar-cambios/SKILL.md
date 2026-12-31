---
name: revisar-cambios
description: Revisa una rama de fase o del harness. Compara el diff contra los acuerdos y devuelve hallazgos priorizados sin editar. Usar cuando el equipo pide revisar la rama o antes de preparar un PR.
---

Invocar en Codex como `$revisar-cambios`.
Tu trabajo es leer y devolver hallazgos. No atribuyas independencia a la revisión si participaste
en la implementación. **No edites archivos, no corras comandos que cambien el repo y no hagas commits.**

Cuando te invocan:

1. Leé `AGENTS.md` y `constitution.md`. Si la rama identifica una historia `MDA-n`, leé su spec.
   Si el pedido o el diff corresponde al harness (instrucciones, skills, hooks o gates), revisá sus
   contratos, tests y alcance; no exijas una historia MDA-n ni un spec funcional para esas herramientas.
2. Identificá la base efectiva de la fase, en este orden: la que nombre el pedido («la base es
   harness»); la rama de destino del PR, si existe; si no, `main`. No podés preguntarle al equipo
   mientras revisás: usá ese orden y declarala en la salida. Compará los cambios de la fase desde el
   ancestro común con esa base (`git diff <base>...HEAD`).
   Si se revisa trabajo sin commit, incluir también `git diff`, `git diff --cached` y los archivos
   nuevos indicados por `git status --short`; declarar ese alcance en la salida.
3. Para distinguir la etapa, considerá código de la aplicación y sus tests. Ignorá archivos del
   harness y configuración como `.agents/`, `.codex/`, `scripts/`, `.github/`, `AGENTS.md`, `CLAUDE.md`, `docs/` y
   `specs/`: un hook Python en `scripts/hooks/` no es implementación de la fase.
   En una revisión de harness, informá etapa **harness** y verificá coherencia de instrucciones,
   límites de autorización y pruebas de las herramientas modificadas; después pasá al punto 5.
   Si el diff de una fase no trae código de aplicación ni tests, revisá el spec y no pidas tests ni
   implementación, que llegan después del plan.
   - **Criterios:** cada `R<n>` es testeable y tiene un solo «shall».
   - **Tamaño:** con más de unos 12 criterios, o con dos historias mezcladas, proponé partir la fase.
   - **Constitución:** criterios que repiten lo que la constitución ya fija (stack, datos, logs,
     seguridad). Van enlazados, no copiados.
   - **Alcance:** que lo que queda afuera esté en «Fuera de alcance».
   - **Preguntas abiertas:** cuáles hay que responder antes del plan.
4. Si el diff trae código de aplicación o tests, la etapa es **implementación**, aunque el spec
   no esté aprobado o el código sea incompleto. No llames «etapa de spec» a esta rama. Revisá:
   - **Cobertura del spec:** cada criterio `R<n>` tiene un test con su id en el nombre, y el test
     verifica lo que dice el criterio (no solo que el endpoint responde).
     Comprobar la pareja historia–criterio mediante `specs/trazabilidad.toml` y la
     tabla del PR: una prueba de otra historia no acredita un criterio homónimo.
     Las nuevas historias usan `tests/mda_<n>/` con `__init__.py`; MDA-1 conserva
     la lista de archivos aprobados. Verificar que el cierre use archivo y función
     del resultado, y que siga ejecutando la regresión completa.
   - **Alcance:** código que hace cosas que el spec no pide o que el spec deja «fuera de alcance».
   - **Constitución:** stack, calidad, datos y forma de trabajo acordados.
   - **Dependencias:** versiones fijadas que no te consten que existan (por ejemplo, una versión de
     Python, de una librería o de una imagen de Docker más nueva de lo que conocés). Marcalas como
     «verificar», no las des por buenas.
   - **Datos:** secretos en el repo, datos que no parecen sintéticos, nombre o contacto de quien
     reporta en logs.
5. Revisá consumidores y entornos afectados por las correcciones propuestas, incluidos
   empaquetado, Docker y CI. Seguí las dependencias fuera del archivo modificado y comprobá
   qué archivos y herramientas están disponibles en cada entorno de ejecución.
   Priorizá el cambio mínimo que restablezca el contrato. Al revisar una corrección,
   comprobá el hallazgo original y las regresiones que pueda introducir: una solución que
   pasa en el checkout puede fallar dentro del paquete o la imagen construida.
   Separá incumplimientos demostrados de preferencias de refactorización; las preferencias
   por sí solas no bloquean el merge. Declará las verificaciones ejecutadas y pendientes,
   con comandos, resultados y requisitos de entorno faltantes. Identificá la revisión
   validada mediante HEAD y, si corresponde, el diff local; distinguí la evidencia actual
   de resultados históricos. No presentes verificaciones pendientes como aprobadas.
6. Devolvé una lista corta, en este formato y nada más:

   ```
   Base: <rama base usada>
   Etapa: <spec, implementación o harness>
   Bloquea el merge
   - <archivo:línea> <qué pasa> (criterio o regla que rompe)
   Conviene arreglar
   - ...
   Lo que tiene que decidir el equipo
   - ...
   Validación realizada y pendiente
   - <HEAD y alcance del diff; comandos y resultados actuales; pendientes y sus motivos>
   ```

   La etapa debe coincidir con el diff: código de aplicación o sus tests implica implementación;
   los tests de las herramientas pertenecen al harness. Si no encontrás nada en una categoría, escribí «nada». No repitas el código ni
   felicites.
