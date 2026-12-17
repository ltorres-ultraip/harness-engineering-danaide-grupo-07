# Cursor y Codex en Windows y Linux

## Contrato común

`AGENTS.md` es la fuente de instrucciones del proyecto. Cursor tiene además su puntero
`.cursor/rules/agents.mdc`; Codex descubre AGENTS directamente. Las skills se mantienen
una sola vez en `.agents/skills/`, ubicación de proyecto documentada por ambos productos.
No se usan enlaces simbólicos ni copias de procedimientos. Los comandos siguientes
se ejecutan desde la raíz del repositorio.

| Trabajo | Cursor | Codex |
| --- | --- | --- |
| Verificar/preparar fase | `/cerrar-fase` | `$cerrar-fase` |
| Preparar siguiente spec | `/siguiente-fase` | `$siguiente-fase` |
| Revisar cambios | `/revisar-cambios` o agente `revisor` | `$revisar-cambios` |

La revisión tiene un único procedimiento compartido. El agente nativo `revisor` de
Cursor solo lo referencia. En Codex se usa la skill; esta configuración no afirma
que exista un subagente nativo equivalente. Para cierre y siguiente fase se conserva
la invocación explícita: `disable-model-invocation` para Cursor y
`agents/openai.yaml` con `allow_implicit_invocation: false` para Codex.

## Preparar Python para el harness

El harness usa Python 3.12 o 3.14. La aplicación MDA-1 requiere 3.14. Git debe
estar disponible en PATH. No hace falta activar el entorno ni cambiar la política
de ejecución de PowerShell para correr estas pruebas.

Linux, Bash:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install pytest ruff
.venv/bin/python -X utf8 -m pytest -q -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests
.venv/bin/python -m ruff check --select E,F,W --ignore E501 .agents/skills scripts .cursor/hooks .cursor/skills
```

Windows, PowerShell (preferentemente 7, `pwsh`):

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install pytest ruff
& .\.venv\Scripts\python.exe -X utf8 -m pytest -q -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests
& .\.venv\Scripts\python.exe -m ruff check --select E,F,W --ignore E501 .agents/skills scripts .cursor/hooks .cursor/skills
```

En Windows con Python 3.14 instalado, se puede crear ese entorno con `py -3.14`.
Si no existe el lanzador `py`, usar la ruta al ejecutable Python instalado. En Linux,
si falta el módulo venv, preparar ese requisito del sistema antes de estos comandos.
No usar una ruta absoluta de otra integrante ni depender de `/tmp` en los comandos compartidos.

Para la aplicación, crear el entorno con `python3.14` en Linux o `py -3.14` en Windows
y seguir el README de MDA-1 para dependencias y configuración externa. Con ese
intérprete, el comando de verificación es el mismo en ambos shells:

```text
python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil completo
```

Reemplazar `python` por `.venv/bin/python` en Bash o por
`& .\.venv\Scripts\python.exe` en PowerShell si no se activó el entorno.
`sqlite` informa una verificación parcial. `completo` requiere Docker con contenedores
Linux y PostgreSQL sintético separado según el README; no basta con tener Docker instalado.
La ruta anterior `.cursor/skills/cerrar-fase/verificar_cierre.py` sigue funcionando
como entrada de compatibilidad al mismo script, sin duplicar lógica.

## Shell y archivos

- Windows usa PowerShell; preferir un comando por llamada. Los comandos anteriores
  también evitan `&&` y `||`, que no están en Windows PowerShell 5.1.
- Linux usa Bash. No trasladar `source`, `export`, `VAR=valor comando` ni rutas `/tmp`
  a PowerShell. En PowerShell las variables de entorno se asignan con `$env:NOMBRE`.
- Al invocar un ejecutable entre comillas en PowerShell, usar `&`. Pasar argumentos
  por separado; los scripts Python usan listas de argumentos y `sys.executable`.
- Guardar archivos de texto como UTF-8. El verificador admite BOM y CRLF sin reescribir
  el backlog y emite UTF-8 incluso cuando el entorno redirige con cp1252.
- Los tests usan directorios temporales del sistema, también con espacios y acentos;
  no requieren modificar la instalación global de Python.

## Hooks: misma regla, adaptadores nativos

La regla `spec_primero` vive en `scripts/hooks/spec_primero.py`. Permite documentación
y herramientas del harness; para editar aplicación exige rama MDA-n y spec de esa fase.
Conserva el fallo abierto del hook original ante errores propios; no es una barrera
de seguridad ni cubre escrituras arbitrarias por shell o cualquier herramienta externa.

- Cursor usa `.cursor/hooks.json`, evento `preToolUse`, respuesta `permission`.
- Codex usa `.codex/hooks.json`, evento `PreToolUse`, respuesta `hookSpecificOutput`.
  Se reconocen las rutas de `apply_patch`, incluidos origen y destino de un renombrado.
  La variante Windows está en `commandWindows`; ambas resuelven el script desde la raíz Git.

Los hooks necesitan Python 3.12+ visible para el proceso del editor: `python` en
Cursor y en Codex/Windows, y `python3` en Codex/Linux. Comprobar `python --version`
o `python3 --version` en el entorno que lanza la aplicación; un venv creado en otra
terminal no cambia el PATH de un editor que ya estaba abierto. Reiniciar la aplicación
desde el entorno preparado cuando corresponda. No se modifica la configuración global aquí.

En Codex los hooks de proyecto requieren confianza en el proyecto y revisión de la
definición del hook. Consultar `/hooks` en versiones que lo admiten. No saltar esa
revisión ni desactivar el sandbox para habilitarlos. Después de cargar las skills,
comprobar que aparecen en `/skills` (Codex) y en el selector `/` de Cursor.
La confianza del proyecto y la del hook son estados distintos: en `/hooks`,
comprobar que el hook actual esté activo y no pendiente de revisión. Si la terminal
no encuentra `codex`, puede usarse el ejecutable incluido en la extensión, sin
cambiar el PATH. La CLI debe usar el mismo `CODEX_HOME` que la extensión.
Después de aprobar el hook, recargar la ventana de VS Code y abrir una conversación
nueva para comprobar el bloqueo y el permiso con archivos sintéticos.
La comprobación de Codex CLI del 17/12/2026, detallada abajo, acredita descubrimiento,
invocación acotada de skills y ejecución automática del hook después de su aprobación.
La prueba posterior en la extensión de VS Code sobre Linux también comprobó
bloqueo y permiso tras aprobar la confianza del hook actual; se detalla abajo.

## Matriz de comprobación y límites

| Comprobación | Linux/Bash | Windows/PowerShell |
| --- | --- | --- |
| Verificador, errores y backlog intacto | Aprobado localmente y en CI | Aprobado en CI con Python 3.12 y 3.14 |
| UTF-8/BOM, CRLF, cp1252 y rutas con espacios | Aprobado localmente y en CI | Aprobado en CI con Python 3.12 y 3.14 |
| Adaptadores Cursor/Codex: permitido y bloqueado | Aprobado como procesos locales y en CI | Aprobado en CI con Python 3.12 y 3.14 |
| Descubrimiento e invocación de skills en Codex CLI | Tres skills habilitadas, sin errores; invocación en modo inspección comprobada | Pendiente de comprobar en el cliente Windows |
| Hook automático en Codex CLI | Bloqueo y permiso comprobados mediante `apply_patch` | Pendiente de comprobar en el cliente Windows |
| Hook en la extensión de Codex en VS Code | Bloqueo y permiso comprobados tras aprobar la confianza del hook actual | Pendiente |
| Descubrimiento en Cursor y activación real del hook | Pendiente en cliente Cursor | Pendiente en cliente Cursor |

`.github/workflows/harness.yml` prepara los mismos tests con Python 3.12/3.14
en ubuntu-latest y windows-latest. Un test ejecuta los comandos de los hooks con el
shell nativo del runner: Bash en Linux y PowerShell 7 en Windows. El commit
`c7a0b3c` (`Harness: corregir rutas Windows y agregar diagnóstico en CI`)
aprobó **diagnóstico, tests y lint en las cuatro combinaciones** en la
[ejecución 50158846281](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/50158846281)
del 17/12/2026.

Como antecedente, en la
[ejecución 50152907705](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/50152907705),
sobre `a51cecf`, Linux aprobó tests y lint con ambas versiones. Windows falló en
tests con ambas versiones; el lint quedó sin ejecutar. El log aportado registra
ocho subcasos fallidos, 46 tests aprobados y 31 subtests aprobados.
Estos resultados no acreditan regresión funcional de MDA-1 ni activación real
en los clientes Cursor/Codex de Windows.

### Diagnóstico y corrección de rutas · 17/12/2026

- El hook comparaba la raíz Git con la ruta construida desde `cwd` mediante
  `PureWindowsPath`, sin resolver alias del sistema de archivos. Desde Linux se
  reprodujo el patrón del log con una raíz larga y un `cwd` con alias 8.3:
  los cuatro archivos del harness se rechazan para ambos adaptadores, mientras
  el Markdown se permite por su extensión. El log original no muestra las rutas
  del runner: identificar el alias concreto requiere consultar la salida del
  diagnóstico de Windows. El estado aprobado de CI acredita la corrección de los
  casos probados, sin confirmar por sí solo cuál era ese alias.
- Se agregó `python -X utf8 scripts/diagnosticar_rutas.py` antes de los tests en
  CI. Informa raíz Git, `cwd`, sus rutas resueltas, si corresponden al mismo
  directorio y la clasificación del hook. Examina el checkout y un repo temporal
  con espacios y acentos; no modifica el checkout ni imprime variables de entorno.
- En Windows nativo, `relativa()` ahora usa `ntpath.realpath()` sobre la raíz y
  el destino antes de compararlos. Esto permite resolver alias y los padres
  existentes de archivos todavía no creados. En Linux se conserva el tratamiento
  de rutas Windows sintéticas sin consultar un sistema de archivos Windows.
- Las pruebas nuevas reprodujeron RED para permisos y `cwd` anidado. GREEN local:
  **50 tests y 76 subtests aprobados**, con Linux y Python 3.12.3; pytest 9.2.0,
  Ruff 0.17.7 y `git diff --check` aprobados. Se conserva el bloqueo de aplicación
  en `main`, incluidos destinos externos y recorridos con `..`.
- Las pruebas aprobadas y el backlog conservaron sus bytes durante la corrección.
  Los cambios se publicaron en `c7a0b3c`; la ejecución 50158846281 aprobó el
  diagnóstico, la suite corregida y el lint en Windows y Linux, con Python 3.12
  y 3.14. Las pruebas de clientes reales siguen siendo independientes: quedan
  pendientes Cursor y los clientes Codex de Windows. El bloqueo y el permiso en
  la extensión de VS Code sobre Linux se comprobaron después, como se registra
  abajo. Tampoco se acredita regresión
  funcional de MDA-1 ni se cierra la fase.

## Comprobación Codex CLI · 17/12/2026

Cliente: Codex CLI `0.162.0-alpha.17.2` en Linux, ejecutado con `--no-daemon`
en sesiones efímeras sobre el worktree de harness. La confianza del hook fue
revisada y aprobada por el usuario. Las pruebas conservaron la configuración
personal y el sandbox; no se omitió la revisión de confianza.

- **Skills:** `skills/list` registró `cerrar-fase`, `siguiente-fase` y
  `revisar-cambios` habilitadas y sin errores. Una sesión real las invocó de forma
  explícita y leyó sus tres `SKILL.md`: verificó backlog informativo, README como
  fuente de historias y revisión sin ediciones ni exigencia de historia MDA para
  el harness. Fue una prueba acotada de carga e instrucciones; no se ejecutaron
  los procedimientos completos de apertura o cierre de fase.
- **Bloqueo:** una llamada real a `apply_patch`, desde la rama `harness`, intentó
  crear un archivo Python sintético fuera del repo. El cliente registró
  `Command blocked by PreToolUse hook` y el motivo de `spec_primero` sobre la rama
  sin identificador MDA. El archivo no se creó.
- **Permiso:** otra sesión creó un Markdown sintético fuera del repo mediante
  `apply_patch`. Una traza de procesos confirmó que el cliente ejecutó
  `scripts/hooks/spec_primero.py --agente codex` antes de la edición.
- **Regresión de adaptadores:** 11 tests y 29 subtests aprobados en
  `scripts/tests/test_hooks.py` y `scripts/tests/test_entrypoints.py`.
- **Límite de aquella sesión:** las pruebas iniciales en la extensión de VS Code
  permitieron la edición que debía bloquear. El diagnóstico posterior encontró
  el hook actual pendiente de confianza; su aprobación y la repetición de las
  pruebas se registran a continuación. Cursor y los clientes Codex de Windows
  siguen pendientes. Esta comprobación de cliente tampoco acredita regresión
  funcional de MDA-1; la evidencia de CI del harness se registra en la matriz anterior.

## Comprobación de la extensión Codex en VS Code · 17/12/2026

Cliente instalado: extensión `openai.chatgpt` versión `26.1007.21434` en VS Code
Remote sobre Linux, con Codex `0.162.0-alpha.17.2`. Las pruebas se realizaron en
conversaciones de la extensión, desde la rama `harness` del repo.

- **Diagnóstico:** una llamada creó `app/prueba_hook_extension.py` cuando debía
  bloquearse. La consulta local `hooks/list` encontró la definición habilitada,
  sin errores y con `trustStatus: untrusted`. El proyecto ya era confiable y la
  extensión usaba el mismo `CODEX_HOME` que la consulta. En `/hooks`, el usuario
  confirmó un hook instalado, cero activos y uno pendiente de revisión.
- **Activación:** el usuario revisó y aprobó el hook en `/hooks` desde la CLI
  incluida en la extensión. La pantalla pasó a un hook activo. Después recargó
  VS Code y abrió una conversación nueva. No se modificaron el matcher,
  `.codex/hooks.json`, el script ni los permisos del sandbox.
- **Bloqueo:** el usuario informó que la llamada para crear
  `app/prueba_hook_extension_2.py` se bloqueó porque la rama `harness` no identifica
  una fase `MDA-n`; no se intentaron alternativas. Se comprobó en disco que el
  archivo no existía.
- **Permiso:** una llamada a `apply_patch` creó `docs/prueba_hook_extension.md`
  con contenido sintético. El usuario informó finalización sin errores y se
  comprobó el contenido en disco. El resultado `{}` por sí solo no demuestra que
  el hook se ejecutó; el caso bloqueado aporta esa evidencia de intervención.
- **Conclusión y limpieza:** la aprobación de confianza resolvió el bloqueo
  ausente en esta prueba. La envoltura `exec` observada en el registro inicial no
  quedó demostrada como causa y no requirió cambiar el matcher. Se retiraron
  únicamente los dos archivos sintéticos creados; el backlog y las pruebas
  aprobadas permanecieron intactos. No se hicieron commits, push ni cierre de fase
  durante esta comprobación.
- **Alcance:** se acredita el comportamiento probado del hook en esta extensión
  sobre Linux. No se acredita invocación de las tres skills desde la extensión,
  clientes Windows, Cursor ni regresión funcional de MDA-1. Esas comprobaciones
  y la revisión humana del PR siguen pendientes.

## Referencias verificadas

- [OpenAI: skills locales e invocación](https://learn.chatgpt.com/docs/build-skills).
- [OpenAI: instrucciones AGENTS](https://learn.chatgpt.com/docs/agent-configuration/agents-md).
- [OpenAI: hooks de Codex](https://learn.chatgpt.com/docs/hooks).
- [Cursor: skills](https://cursor.com/docs/context/skills) y
  [hooks](https://cursor.com/docs/agent/hooks).

Los enlaces de Cursor redirigen actualmente a su documentación de Agents Window.
Comprobar las versiones instaladas del equipo antes de atribuirles capacidades de esa documentación.
