# Harness del grupo

## Alcance y decisión de trabajo

El verificador informa sin marcar el backlog, por acuerdo del equipo del 17/12/2026.
Ejecutar sin opciones o con `--check` tiene el mismo efecto. La revisión humana y el
cierre de fase siguen el acuerdo de [constitution.md](../constitution.md); un resultado
automático satisfactorio no los sustituye. No se cambian las casillas desde el script.

MDA-1 está integrada mediante el [PR #2](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/2),
el Harness mediante el [PR #4](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/4)
y Gates mediante el [PR #3](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/3).
Las verificaciones de Gates y Harness Linux aprobaron sobre el merge `ec3bfac`.
La constitución establece Python 3.14 para la aplicación. El workflow del harness
comprueba sus herramientas, la recolección de pytest y T16 dentro de la imagen;
el de Gates ejecuta también la suite funcional SQLite, PostgreSQL y Compose.
Esta evidencia del merge no acredita la ejecución de CI de los cambios actuales.

El harness usa Codex sobre Linux/Bash. Las skills viven en `.agents/skills/`.
La instalación, los comandos, el hook y los límites de las comprobaciones están
en [plataformas.md](plataformas.md).

## Uso

Para probar solo las herramientas del harness, con pytest en el intérprete elegido:

```bash
python -X utf8 -m pytest -q -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests
```

Para verificar la aplicación en una rama `MDA-n-<slug>`, desde su raíz y con el
entorno Python 3.14 de la aplicación activo:

```bash
python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil completo
```

`sqlite` excluye `postgres` y `compose`: su resultado se informa como parcial.
`completo` es el predeterminado y no aplica filtros de marcadores. Ambos reemplazan
`addopts` y `PYTEST_ADDOPTS` para que la selección sea la anunciada. El perfil completo
requiere Python 3.14, dependencias instaladas, Docker/Compose y la base PostgreSQL
sintética separada según el [README](../README.md); ninguna prueba omitida permite acreditarlo.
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
El código de salida es 0 si la verificación del perfil es satisfactoria y 1 si falla;
argumentos inválidos devuelven 2. La lectura humana de las aserciones sigue siendo necesaria.
Los IDs se vinculan por historia mediante el registro descrito abajo.
La regresión funcional completa de la aplicación está
integrada en CI mediante [gates.yml](../.github/workflows/gates.yml).

## Trazabilidad por historia

Estado: implementada en `ad0d46c`, sobre `main` en `37021f6`.
La [validación local](#validación-local-de-trazabilidad-por-historia--29122026)
está registrada. El ajuste está incluido junto con T01–T13 de MDA-4 en
`origin/MDA-4-prioridad`, commit `e0dcf8a`, con PR #6 abierto y Gates/Harness
aprobados sobre ese SHA. Sigue pendiente de integración en `main`.
La [comprobación del 31/12/2026](../specs/002-sla-prioridad/validation.md#estado-de-entrega-al-31122026)
registra referencias remotas y CI; actualiza el estado histórico del 29/12.

La identidad de un requisito es `(historia, criterio)`: `MDA-1/R1` y `MDA-4/R1`
son distintos. El spec conserva sus IDs locales y las funciones conservan el
prefijo `test_r1_r2_...`. La historia se obtiene de la asignación explícita de
rutas en [specs/trazabilidad.toml](../specs/trazabilidad.toml), sin inferirla del
orden del backlog, del nombre descriptivo del test ni de sus parámetros.

MDA-1 conserva una lista cerrada de sus archivos originales, sin moverlos ni
cambiar sus aserciones. Al incorporar pruebas de una nueva historia, crear
`tests/mda_<n>/__init__.py` y sus módulos de prueba, y registrar ese directorio.
El paquete evita colisiones de importación si dos historias usan el mismo nombre
de módulo. MDA-4 ya tiene su spec, paquete de pruebas y esta asignación:

```toml
# Asignación existente en specs/trazabilidad.toml; version = 1 se declara una sola vez.
[historias."MDA-4"]
rutas = ["tests/mda_4"]
```

El número es el de la historia; el spec de MDA-4 tiene prefijo `002` por el
orden acordado. No registrar anticipadamente directorios inexistentes. Un spec
pendiente puede carecer de asignación y el gate informa sus criterios sin test.

El lector compartido [scripts/trazabilidad_historias.py](../scripts/trazabilidad_historias.py)
usa solo la biblioteca estándar de Python 3.12+. Ambos controles rechazan rutas
inexistentes, ajenas a `tests/`, asignaciones superpuestas (también mediante
enlaces simbólicos), historias sin spec único y tests que declaren criterios
inexistentes en el spec de su historia. No se permite asignar todo `tests/`.
Las funciones anidadas y los ejemplos en cadenas o comentarios no son evidencia.
Los archivos sin asignación y las utilidades compartidas no acreditan criterios.

El gate comprueba existencia de pruebas por historia; no ejecuta sus aserciones.
El verificador ejecuta toda la suite de `tests/` según el perfil elegido y pide
JUnit `xunit1` para conservar el atributo `file`. Solo acredita resultados
aprobados cuya ruta y función correspondan al registro de la historia actual.
Un resultado con ID de criterio y sin archivo de origen se rechaza; no se
adivina la historia por el nombre. Fallos de regresión impiden la verificación,
y los perfiles conservan sus reglas de omisiones y selección.

Para ejecutar el verificador en otra copia o dentro de un contenedor, conservar
su ruta `.agents/skills/cerrar-fase/verificar_cierre.py`, el módulo compartido
en `scripts/`, los specs y el registro. La imagen actual ejecuta T16 de forma
autocontenida y no incluye el verificador; este cambio no añade dependencias a T16.

Cada PR mantiene una tabla con **historia, criterio y archivo/función de prueba**.
La asignación y un resultado aprobado no sustituyen la revisión humana de las
aserciones frente al requisito.

## Instrucciones y herramientas

- `AGENTS.md` concentra rutas, comandos y acuerdos operativos. La constitución sigue
  enlazada; `CLAUDE.md` apunta a AGENTS sin copiar sus instrucciones.
- Las tres skills de Codex viven en `.agents/skills/`. `cerrar-fase` y `siguiente-fase`
  requieren invocación explícita mediante `allow_implicit_invocation: false` en sus
  respectivos `agents/openai.yaml`.
- `siguiente-fase` usa las historias del README y retoma el spec y la rama existentes.
  Dividir un spec requiere acuerdo del equipo; no cambia el alcance retrospectivamente.
- El revisor admite trabajo de harness sin exigir una historia funcional y contempla
  archivos locales sin commit cuando ese es el alcance solicitado.
- El hook `spec_primero` vive en `scripts/hooks/spec_primero.py` y se configura en
  `.codex/hooks.json`. Sus eventos y decisiones se prueban con datos sintéticos.
- El job del harness en CI ejecuta diagnóstico, tests y Ruff en Linux con Python 3.12 y 3.14. El diagnóstico
  informa raíz Git, `cwd`, rutas resueltas y clasificación del hook para el checkout
  y un repositorio temporal con espacios y acentos, sin modificar el checkout.
- Un job adicional de ese workflow construye el Dockerfile y ejecuta `pytest tests
  --collect-only -q -o addopts= -p no:cacheprovider -W error` y los 29 checks T16
  dentro de esa imagen, con `PYTEST_ADDOPTS` vacío, UID del Dockerfile, sin red ni
  montajes del checkout. La recolección incluye los marcadores PostgreSQL/Compose,
  pero no ejecuta sus fixtures ni acredita sus contratos funcionales. `.agents/`
  sigue excluido; ambos parsers se contrastan en el harness con resultados explícitos.

## Candidatos a hooks

Estas son propuestas para la próxima revisión del grupo:

| Regla | Momento propuesto | Límite o decisión pendiente |
| --- | --- | --- |
| Proteger migraciones y versiones fijadas | Antes de editar | Permitir tareas que autoricen esos cambios expresamente. |
| Evitar cierre automático del backlog | Antes de editar las casillas | El código ya no escribe; una regla adicional debe admitir el cierre humano acordado. |
| Exigir evidencia de revisión antes de publicar un PR | Antes de publicar | Definir cómo se registra y distingue revisión automática de humana. |

## Evidencia y límites

La adaptación inicial del verificador comprobó conservación del backlog ante éxito y
error, criterios múltiples, parametrización, omisiones, filtros, reportes ausentes,
rotos o vacíos y sintaxis inválida. En una copia temporal de `MDA-1-tickets` en
`fd0a404`, el parser reconoció R1–R29 y los 29 checks documentales originales de T16
pasaron con `--noconftest`. Estos checks no acreditan comportamiento funcional.
El intento del perfil SQLite se bloqueó al importar SQLAlchemy, ausente en aquel
entorno; el verificador informó el bloqueo y conservó el backlog.

La corrección de trazabilidad del 17/12/2026 fue revisada y aprobada por el usuario.
Reprodujo el reconocimiento incorrecto de R2 en `test_r1_rechaza_texto_r2_en_payload`
y lo corrigió con `ids_del_test()`, conservando los tests preexistentes. La suite
de aquella tarea aprobó 46 tests y 39 subtests en Linux/Python 3.14.10, junto con
Ruff y `git diff --check`. El backlog conservó sus bytes. Esa aprobación corresponde
a la corrección; en aquella fecha, la revisión del conjunto del harness por otra integrante seguía pendiente.

Las comprobaciones de Codex CLI y de la extensión de VS Code del 17/12/2026 están
en [plataformas.md](plataformas.md#comprobación-codex-cli--17122026) y en su
[registro de la extensión](plataformas.md#comprobación-de-la-extensión-codex-en-vs-code--17122026).
Acreditaron carga acotada de skills en CLI y bloqueo/permiso del hook de aquella
definición, después de aprobar su confianza. Tras cambiar la configuración del hook,
corresponde revisar la definición vigente en el cliente. Las skills dentro de la
extensión y la regresión funcional de MDA-1 seguían pendientes en aquella comprobación.

La suite del harness cubre el comando del hook en Bash desde la raíz y un subdirectorio,
rutas con espacios y acentos, enlaces simbólicos y escapes con `..`. Los tests del
verificador conservan las comprobaciones de codificación y finales de línea.
La configuración reproducible de CI está en
[harness.yml](../.github/workflows/harness.yml). Los resultados históricos no acreditan
una ejecución de CI de los cambios actuales ni cierran una fase.

La validación local del 23/12/2026 sobre Linux/Python 3.12.3 aprobó **52 tests y
42 subtests**, sin omisiones, el diagnóstico de rutas, Ruff y `git diff --check`.
También se comprobaron enlaces locales, sintaxis Bash y configuración JSON, YAML
y TOML. El backlog y la suite del verificador de cierre conservaron sus bytes.
En aquella validación quedaron pendientes la ejecución de la matriz en CI y la
activación de la definición del hook en el cliente. La matriz ya aprobó sobre
`ec3bfac`; la activación del hook en el cliente sigue pendiente de comprobar.

La corrección de la dependencia Docker de T16 del **23/12/2026** se validó sobre
HEAD `8963bad05b792fe13b29f5cadf4139077ced1abf` más el diff local de T16, los
contratos de parsers/revisor, el skill de revisión, CI y esta documentación.
La imagen anterior reprodujo el error de recolección por ausencia de `.agents/`.
Con la corrección, la suite del harness aprobó **99 tests y 42 subtests** en cada
intérprete (Python 3.12.3 y 3.14.11); pasaron Ruff, el diagnóstico de rutas,
la sintaxis YAML/Bash del workflow y `git diff --check`. T16 aprobó sus **29 checks**
en el host Python 3.14 y en la imagen recién construida. En esa imagen se
recolectaron **1237 tests**, sin ejecutar la suite funcional completa; se confirmó
UID 10001 y ausencia de `.agents/`. Las aserciones/fixtures anteriores de T16 y
del contrato del harness conservaron su AST, y el backlog conservó sus bytes.
Esta evidencia es distinta del GREEN histórico de T16: la ejecución remota del
workflow y la regresión funcional completa PostgreSQL/Compose no se ejecutaron
en esta corrección. La revisión final de Codex es propia de quien implementó;
en aquella corrección, la revisión humana seguía pendiente. El estado de integración
vigente se indica al inicio de este documento.

## Validación local de trazabilidad por historia · 29/12/2026

Registro histórico de la validación, anterior al commit `ad0d46c`.
Base en aquel momento: `main`, HEAD `37021f6`, más el cambio local del harness.
La adopción del registro fue acordada por el usuario. Durante esa validación no
se cambió de rama, no se marcaron fases ni se realizaron staging, commits, push,
PR o merge. El estado vigente del ajuste se indica en
[Trazabilidad por historia](#trazabilidad-por-historia).

La suite inicial de herramientas aprobó **155 pruebas y 42 subtests**. Los casos
nuevos reprodujeron que el gate y el verificador de cierre acreditaban MDA-4/R1
solo con una prueba de MDA-1/R1, incluso cuando la prueba propia estaba omitida
en el perfil parcial. También reprodujeron la aceptación de reportes sin origen
y de registros ambiguos o inválidos.

La implementación comparte el lector entre ambos controles. Las fixtures del
harness agregan su registro sintético; el contrato del gate ahora espera parejas
historia–criterio. La prueba de traslado conserva la estructura del verificador
y copia también el módulo compartido. No se relajan las aserciones funcionales.

La suite final aprobó **200 pruebas y 42 subtests**, sin omisiones, en Python
**3.12.16** y **3.14.11** sobre Linux. Incluye **45 casos nuevos** de aislamiento
entre historias, omisiones, regresión sin asignación, rutas inválidas o ambiguas,
enlaces simbólicos, reportes sin origen y módulos homónimos en paquetes distintos.
El gate reconoce los **29 criterios de MDA-1**, y los **29 checks T16** aprobaron
con `--noconftest`. Ruff, el diagnóstico de rutas y `git diff --check` aprobaron.
La comparación SHA-256 conservó los **71 archivos originales de `tests/`**.

Comandos desde la raíz, con cada intérprete del harness activo:

```bash
PYTHONDONTWRITEBYTECODE=1 python -X utf8 -m pytest -q -o addopts= -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests gates/tests evals/tests
python -B gates/trazabilidad.py
python -B scripts/diagnosticar_rutas.py
python -m ruff check --select E,F,W --ignore E501 .
git diff --check
```

Comprobación documental de MDA-1 con Python 3.14:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m pytest tests/test_t16_traceability.py -q -o addopts= --noconftest -p no:cacheprovider -W error
```

Los entornos se prepararon en `/tmp`, sin cambiar las versiones fijadas. Los
reportes temporales son `/tmp/mda-trazabilidad-final-{312,314}.xml`; no se
requieren para repetir los comandos. No se ejecutaron la regresión funcional
de la aplicación ni los contratos PostgreSQL/Compose, no se reconstruyó la
imagen y no se atribuye esta validación a CI ni a revisión humana.
