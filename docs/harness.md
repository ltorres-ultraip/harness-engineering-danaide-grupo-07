# Harness del grupo

## Alcance y decisión de trabajo

El verificador informa sin marcar el backlog, por acuerdo del equipo del 17/12/2026.
Ejecutar sin opciones o con `--check` tiene el mismo efecto. La revisión humana y el
cierre de fase siguen el acuerdo de [constitution.md](../constitution.md); un resultado
automático satisfactorio no los sustituye. No se cambian las casillas desde el script.

La aplicación está en `MDA-1-tickets`; esta rama conserva el harness separado. Sus
comandos de aplicación se contrastaron con README, pyproject y T16 de esa rama.
El acuerdo de Python 3.14 ya está en la constitución de MDA-1; esta rama todavía
contiene la versión anterior del documento. Se reconciliarán al integrar las ramas,
sin introducir aquí un cambio adicional a los acuerdos del proyecto.

El equipo usa Cursor y Codex en Windows/PowerShell y Linux/Bash. Las skills ahora
viven en `.agents/skills/` para ambas herramientas. La instalación, los comandos
por shell, los adaptadores de hooks y el estado de las cuatro combinaciones están
en [plataformas.md](plataformas.md).

## Uso

Para probar solo las herramientas del harness, con pytest en el intérprete elegido:

```bash
python -X utf8 -m pytest -q -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests
```

Una vez integrado el harness en una rama `MDA-n-<slug>`, desde su raíz y con el
entorno Python de la aplicación activo:

```bash
python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil completo
```

`sqlite` excluye `postgres` y `compose`: su resultado se informa como parcial.
`completo` es el predeterminado y no aplica filtros de marcadores. Ambos reemplazan
`addopts` y `PYTEST_ADDOPTS` para que la selección sea la anunciada. El perfil completo
requiere Python 3.14, dependencias instaladas, Docker/Compose y la base PostgreSQL
sintética separada según el README de MDA-1; ninguna prueba omitida permite acreditarlo.
Los tests pueden crear sus recursos temporales; el verificador no escribe el backlog.

La salida distingue criterios encontrados por nombre de criterios con prueba aprobada.
Solo se reconocen los IDs consecutivos inmediatamente después de `test_`, hasta el
primer componente que no sea un ID, tanto en el análisis AST de funciones como en JUnit.
`test_r13_r19_r20_...` identifica R13, R19 y R20; se admiten mayúsculas y ceros
iniciales, por lo que `test_R01_R02_...` identifica R1 y R2.
`test_r1_rechaza_texto_r2_en_payload` identifica únicamente R1: los IDs dentro de la
descripción y los valores parametrizados entre corchetes no agregan cobertura.
En el spec también se normalizan los IDs antes de comprobar duplicados: `R1` y
`R01` representan el mismo ID y no pueden definir dos criterios.
El código de salida es
0 si la verificación del perfil es satisfactoria y 1 si falla; argumentos inválidos
devuelven 2. La lectura humana de las aserciones sigue siendo necesaria.
Los IDs se buscan en `tests/`: antes de agregar otra fase con R1, R2, etc., hay que
acordar su separación. Las comprobaciones de CI del harness se configuran en
[harness.yml](../.github/workflows/harness.yml); los gates de la aplicación siguen
pendientes de integración.

## Poda e instrucciones

- `AGENTS.md` concentra rutas, comandos y acuerdos operativos, con cinco secciones
  y menos de 60 líneas. La constitución sigue enlazada.
- `.cursor/rules/agents.mdc` ya era un puntero breve y se conserva; `CLAUDE.md`
  también apunta a AGENTS, sin copiar sus instrucciones.
- Se quitan las afirmaciones desactualizadas sobre la ausencia de Uvicorn y el
  marcado automático del backlog. El lint del harness está configurado en su workflow;
  los gates de la aplicación siguen pendientes de integración.
- `siguiente-fase` usa las historias del README acordadas en la constitución y
  propone commits sin desconocer las restricciones del usuario. Dividir un spec
  requiere acuerdo del equipo; no cambia el alcance retrospectivamente.
- El revisor admite trabajo de harness sin exigir una historia funcional y
  contempla archivos locales sin commit cuando ese es el alcance solicitado.
- `terminal.mdc` apunta a las instrucciones compartidas por shell; las reglas no
  quedan limitadas a Cursor. El revisor nativo apunta a la skill común de revisión.

## Candidatos a hooks

Estas son propuestas para la próxima revisión del grupo, no controles implementados aquí:

| Regla | Momento propuesto | Límite o decisión pendiente |
| --- | --- | --- |
| Proteger migraciones y versiones fijadas | Antes de editar | Permitir tareas que autoricen esos cambios expresamente. |
| Evitar cierre automático del backlog | Antes de editar las casillas | El código ya no escribe; una regla adicional debe admitir el cierre humano acordado. |
| Exigir evidencia de revisión antes de publicar un PR | Antes de publicar | Definir cómo se registra y distingue revisión automática de humana. |

La regla del hook existente `spec_primero` se conserva y ahora tiene una implementación
compartida y configuraciones nativas para Cursor y Codex. Los formatos se prueban con
eventos sintéticos; su activación real en cada cliente se registra aparte en plataformas.md.

## Evidencia de la adaptación

- La línea base anterior tenía nueve tests y cuatro subtests aprobados.
- Antes de cambiar el script, las nuevas comprobaciones produjeron RED por marcado
  del backlog, reconocimiento incompleto y selección de pruebas, entre otros casos.
  Ese resultado no se presenta como un fallo funcional de la aplicación.
- GREEN inicial: 24 tests y siete subtests aprobados con Python 3.12.3 para el harness;
  se comprobaron bytes del backlog ante éxito y error, criterios múltiples,
  parametrización, omisiones, filtros, reportes ausentes/rotos/vacíos y sintaxis inválida.
- En una copia temporal de `MDA-1-tickets` en `fd0a404`, el parser reconoció R1–R29.
  Los 29 checks documentales originales de T16 pasaron por separado con `--noconftest`.
  No acreditan por sí solos comportamiento funcional.
- El intento del perfil SQLite sobre esa copia se bloqueó al importar SQLAlchemy,
  ausente en el entorno disponible. El verificador devolvió 1, informó el bloqueo
  y conservó el backlog. No se afirma regresión SQLite/PostgreSQL/Compose aprobada
  en esta sesión; corresponde ejecutarla con el entorno Python 3.14 de MDA-1.
- Ruff con `--select E,F,W --ignore E501` pasó en el código del verificador y sus tests.
- El validador genérico de skills de Codex rechaza `disable-model-invocation`, campo
  que ya existía en ambas skills de `.cursor/`. Se conserva la configuración de
  invocación original de Cursor y se agrega la política nativa de Codex. La comprobación
  real `skills/list` del Codex local 0.162.0-alpha.17.2 descubrió las tres skills
  de `.agents/skills/` habilitadas, sin errores del repositorio, usando configuración
  temporal sin iniciar una tarea de modelo. Se comprueba también la sintaxis YAML.

La ampliación de portabilidad agrega pruebas de UTF-8/BOM, cp1252, CRLF, rutas con
espacios y acentos, compatibilidad de la entrada anterior y los dos formatos del hook.
La ejecución local ampliada dio **38 tests y 36 subtests aprobados**, sin omisiones,
y Ruff pasó para el código compartido y las entradas de compatibilidad.
La matriz de CI cubre Linux/Bash y Windows/PowerShell con Python 3.12 y 3.14.
Las cuatro combinaciones aprobaron diagnóstico, tests y lint sobre `c7a0b3c`;
la evidencia vigente y las pruebas pendientes en clientes reales se detallan en
[plataformas.md](plataformas.md#matriz-de-comprobación-y-límites).
Los resultados locales de aquella ampliación se guardaron en `/tmp/harness-matriz-local.xml`.

Los reportes de esta sesión quedan en `/tmp/harness-verificador-{red,green}.xml`
y `/tmp/harness-mda1-t16.xml`; son temporales. Las pruebas reproducibles y este
resumen se conservan en el repositorio. Durante aquella sesión de adaptación no
se hizo commit, push, publicación ni cierre de fase; la publicación posterior de
la corrección de Windows se registra abajo. La revisión de otra integrante sigue pendiente.

## Corrección de trazabilidad · 17/12/2026

Tarea de trazabilidad revisada y aprobada por el usuario, con revisión explícita
entre RED, GREEN y cierre. Esta aprobación corresponde a esta corrección;
la revisión del conjunto del harness por otra integrante sigue pendiente.

- Base: `harness` en `8c4e2c9`. Se conservaron los ocho tests recuperados y todos
  los tests preexistentes, sin editar sus contenidos durante la corrección.
- RED reproducido: un fallo, 45 tests y 39 subtests aprobados. El parser acreditaba
  R2 por la descripción de `test_r1_rechaza_texto_r2_en_payload`.
- GREEN: `ids_del_test()` reconoce solo los IDs consecutivos después de `test_`;
  ese ejemplo acredita únicamente R1. Se conservan mayúsculas, ceros iniciales,
  nombres compuestos y parametrización, junto con el análisis AST y los perfiles.
- Suite del harness documentada en Uso: **46 tests y 39 subtests aprobados**
  en Linux, con Python 3.14.10 y pytest 9.2.0. Ruff 0.17.7 y `git diff --check`
  aprobados. Se comprobó por hash que los tests y el backlog conservaron sus bytes.
- Alcance cerrado: trazabilidad del verificador. Windows, documentación MCP,
  gates y MDA-1 quedan fuera de esta tarea. Sin staging, commits, push ni merge;
  rama y HEAD conservados. Las casillas del backlog no se modificaron.

## Corrección de rutas Windows y CI aprobado · 17/12/2026

El CI de `a51cecf` aprobó Linux y falló en Windows, con Python 3.12 y 3.14.
El log de Windows muestra ocho subcasos que rechazan archivos permitidos del
harness. Se reprodujo el mismo patrón con raíz Git larga y `cwd` con alias 8.3.
Identificar el alias concreto del runner requiere consultar la salida del
diagnóstico de Windows; el resultado aprobado de CI no lo identifica por sí solo.

Se agregaron un paso de diagnóstico en CI, el script
`scripts/diagnosticar_rutas.py` y pruebas nuevas en
`scripts/tests/test_rutas_canonicas.py`. Después de reproducir RED, el hook
resuelve las rutas contra el sistema de archivos en Windows antes de compararlas.
La suite local dio **50 tests y 76 subtests aprobados** en Linux/Python 3.12.3;
Ruff y `git diff --check` también aprobaron. Las pruebas anteriores y el backlog
conservaron sus bytes durante la corrección.

La corrección se publicó en el commit `c7a0b3c`
(`Harness: corregir rutas Windows y agregar diagnóstico en CI`). La
[ejecución 50158846281](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/50158846281)
del 17/12/2026 aprobó **diagnóstico, tests y lint** en las cuatro combinaciones:
Linux y Windows, cada uno con Python 3.12 y 3.14.

Esta evidencia corresponde a las herramientas del harness. Quedan pendientes
las comprobaciones en Cursor y en los clientes Codex de Windows. El hook de la
extensión Codex en VS Code sobre Linux aprobó después los casos bloqueado y
permitido, como se registra a continuación. Tampoco se acredita
regresión funcional de MDA-1. La revisión humana y el cierre de fase siguen
pendientes; el verificador continúa sin marcar el backlog. Los detalles están
en [plataformas.md](plataformas.md#diagnóstico-y-corrección-de-rutas--17122026).

## Hook en la extensión Codex de VS Code · 17/12/2026

La edición que debía bloquearse se creó durante una prueba inicial en la rama
`harness`. El diagnóstico encontró el proyecto confiable y el hook habilitado,
pero con su confianza pendiente (`untrusted`). El usuario revisó y aprobó la
definición actual mediante `/hooks`; después recargó VS Code y repitió las pruebas
en una conversación nueva de la extensión sobre Linux.

La creación de `app/prueba_hook_extension_2.py` se bloqueó con el motivo esperado
y el archivo no existía en disco. La creación de `docs/prueba_hook_extension.md`
se permitió y se comprobó su contenido. Se retiraron los dos archivos sintéticos
creados durante el diagnóstico y la prueba permitida. No fue necesario cambiar
el matcher, el script ni la configuración de hooks. El backlog y las pruebas
aprobadas permanecieron intactos; no se hicieron commits, push ni cierre de fase.

Esta prueba acredita el bloqueo y el permiso del hook en la extensión instalada
sobre Linux. Quedan pendientes las skills dentro de esa extensión, los clientes
Windows, Cursor y la regresión funcional de MDA-1. Los detalles, versiones y
límites están en
[plataformas.md](plataformas.md#comprobación-de-la-extensión-codex-en-vs-code--17122026).

## Texto propuesto para el PR de harness

El harness prepara la verificación y revisión de MDA-1 sin cerrar automáticamente
la fase. El verificador reconoce varios criterios por test y separa la selección
SQLite parcial de la completa. Se actualizan los comandos y punteros, se retiran
instrucciones obsoletas y se registran candidatos a hooks.

La skill se probó con repositorios sintéticos y se contrastó con los nombres y
checks documentales reales de MDA-1. El backlog conservó sus bytes. La regresión
de la aplicación requiere su entorno Python 3.14; la ejecución de esta sesión
informó dependencias ausentes. Revisar especialmente la separación entre resultado
automático, revisión humana y cierre, y las evidencias y límites anteriores.

El commit `c7a0b3c` aprobó diagnóstico, tests y lint del harness en CI sobre Linux
y Windows con Python 3.12 y 3.14, según la ejecución 50158846281 enlazada arriba.
El hook de la extensión Codex en VS Code sobre Linux también comprobó bloqueo y
permiso tras aprobar la confianza de la definición actual. Quedan pendientes
las skills dentro de esa extensión y las pruebas en los clientes Cursor y Codex
de Windows. Se requiere la revisión de otra integrante antes de integrar el PR.
