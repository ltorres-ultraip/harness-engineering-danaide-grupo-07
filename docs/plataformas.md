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
En la configuración temporal aislada usada aquí, `hooks/list` devolvió una lista
vacía: esa consulta no acredita que el hook de proyecto esté cargado o activo.

## Matriz de comprobación y límites

| Comprobación | Linux/Bash | Windows/PowerShell |
| --- | --- | --- |
| Verificador, errores y backlog intacto | Ejecutado localmente | Preparado en CI; ejecución pendiente |
| UTF-8/BOM, CRLF, cp1252 y rutas con espacios | Ejecutado localmente | Preparado en CI; ejecución pendiente |
| Adaptadores Cursor/Codex: permitido y bloqueado | Ejecutado como procesos locales | Preparado en CI; ejecución pendiente |
| Descubrimiento en Codex | `skills/list` local: tres skills sin errores | Pendiente de comprobar en el cliente Windows |
| Descubrimiento en Cursor y activación real del hook | Pendiente en cliente Cursor | Pendiente en cliente Cursor |

`.github/workflows/harness.yml` prepara los mismos tests con Python 3.12/3.14
en ubuntu-latest y windows-latest. Un test ejecuta los comandos de los hooks con el
shell nativo del runner: Bash en Linux y PowerShell 7 en Windows. El workflow todavía
no se ejecutó en GitHub: no se hizo commit ni push. Tampoco se acredita aquí regresión
funcional de MDA-1 en Windows ni detección automática en las cuatro combinaciones.

## Referencias verificadas

- [OpenAI: skills locales e invocación](https://learn.chatgpt.com/docs/build-skills).
- [OpenAI: instrucciones AGENTS](https://learn.chatgpt.com/docs/agent-configuration/agents-md).
- [OpenAI: hooks de Codex](https://learn.chatgpt.com/docs/hooks).
- [Cursor: skills](https://cursor.com/docs/context/skills) y
  [hooks](https://cursor.com/docs/agent/hooks).

Los enlaces de Cursor redirigen actualmente a su documentación de Agents Window.
Comprobar las versiones instaladas del equipo antes de atribuirles capacidades de esa documentación.
