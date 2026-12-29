# Codex en Linux

## Instrucciones y skills

`AGENTS.md` es la fuente de instrucciones del proyecto. Codex lo descubre directamente.
Las skills se mantienen en `.agents/skills/`, sin copias de procedimientos ni entradas
de compatibilidad. Los comandos siguientes se ejecutan desde la raíz del repositorio.

| Trabajo | Skill de Codex |
| --- | --- |
| Verificar/preparar fase | `$cerrar-fase` |
| Preparar siguiente spec | `$siguiente-fase` |
| Revisar cambios | `$revisar-cambios` |

La revisión usa el procedimiento de su skill. Para cierre y siguiente fase se exige
invocación explícita mediante `agents/openai.yaml` con `allow_implicit_invocation: false`.

## Preparar Python para el harness

El harness se prueba con Python 3.12 y 3.14 sobre Linux/Bash. La aplicación MDA-1
requiere 3.14. Git y Bash deben estar disponibles en PATH. Para el harness no hace
falta activar el entorno:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install pytest ruff
.venv/bin/python -X utf8 scripts/diagnosticar_rutas.py
.venv/bin/python -X utf8 -m pytest -q -p no:cacheprovider .agents/skills/cerrar-fase/tests scripts/tests
.venv/bin/python -m ruff check --select E,F,W --ignore E501 .agents/skills scripts
```

Si falta el módulo venv, preparar ese requisito del sistema antes de estos comandos.
No usar una ruta absoluta de otra integrante en los comandos compartidos.

Para la aplicación, crear el entorno con `python3.14` y seguir el README de MDA-1
para dependencias y configuración externa. Con ese entorno activo:

```bash
python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil sqlite
python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check --perfil completo
```

Reemplazar `python` por `.venv/bin/python` si no se activó el entorno.
`sqlite` informa una verificación parcial. `completo` requiere Docker con contenedores
Linux y PostgreSQL sintético separado según el README; no basta con tener Docker instalado.

## Shell y archivos

- Usar Bash y pasar argumentos por separado. Los scripts Python usan listas de
  argumentos y `sys.executable` para conservar el intérprete activo.
- Guardar archivos de texto como UTF-8. El verificador admite BOM y distintos finales
  de línea sin reescribir el backlog, y emite UTF-8 aunque el entorno use otra codificación.
- Los tests usan directorios temporales del sistema con espacios y acentos;
  no requieren modificar la instalación global de Python.

## Hook de Codex

La regla `spec_primero` vive en `scripts/hooks/spec_primero.py`. Permite documentación
y herramientas del harness; para editar aplicación exige rama MDA-n y spec de esa fase.
Conserva el fallo abierto ante errores propios; no es una barrera de seguridad ni cubre
escrituras arbitrarias por shell o cualquier herramienta externa.

`.codex/hooks.json` configura el evento `PreToolUse` y la respuesta usa
`hookSpecificOutput`. Se reconocen las rutas de `apply_patch`, incluidos origen y
destino de un renombrado. El comando resuelve el script desde la raíz Git, también
al ejecutarse desde un subdirectorio. Las rutas se resuelven contra el sistema de
archivos para reconocer enlaces simbólicos y normalizar `..` antes de clasificarlas.

El hook necesita Python 3.12+ disponible como `python3` para el proceso del editor.
Comprobar `python3 --version` en el entorno que lanza la aplicación: un venv creado
en otra terminal no cambia el PATH de un editor que ya estaba abierto. Reiniciar
la aplicación desde el entorno preparado cuando corresponda.

Los hooks de proyecto requieren confianza en el proyecto y revisión de su definición.
Consultar `/hooks` en versiones que lo admiten. Comprobar que el hook actual esté
activo y no pendiente de revisión, también después de cambiar `.codex/hooks.json`.
Después de cargar las skills, comprobar que aparecen en `/skills`.
Si la terminal no encuentra `codex`, puede usarse el ejecutable incluido en la
extensión. La CLI debe usar el mismo `CODEX_HOME` que la extensión. Después de aprobar
el hook, recargar VS Code y abrir una conversación nueva para comprobar bloqueo y
permiso con archivos sintéticos.

## Matriz de comprobación y límites

`.github/workflows/harness.yml` ejecuta diagnóstico, tests y lint en `ubuntu-latest`
con Python 3.12 y 3.14. Un test ejecuta el comando configurado del hook mediante Bash,
desde la raíz y un subdirectorio de un repositorio temporal con espacios y acentos.
Las pruebas de rutas cubren enlaces simbólicos, rutas absolutas y relativas,
normalización de `..` y bloqueo de aplicación. Los tests del verificador comprueban
éxito, errores, trazabilidad y conservación de los bytes del backlog.

Otro job construye la imagen de la aplicación y ejecuta la recolección completa
de pytest y los checks T16 dentro de ella, sin montar el checkout ni requerir
servicios externos. Su alcance y límites se detallan en [harness.md](harness.md).

Las pruebas automáticas del harness y las comprobaciones en clientes reales tienen
alcances distintos. No acreditan regresión funcional de MDA-1 ni cierran la fase.

## Comprobación Codex CLI · 17/12/2026

Cliente: Codex CLI `0.162.0-alpha.17.2` en Linux, ejecutado con `--no-daemon`
en sesiones efímeras sobre el worktree de harness. El usuario revisó y aprobó la
confianza del hook, conservando la configuración personal y el sandbox.

- **Skills:** `skills/list` registró las tres skills habilitadas y sin errores.
  Una sesión real las invocó explícitamente y leyó sus `SKILL.md`. Se comprobó
  carga e instrucciones; no se ejecutaron los procedimientos completos de fase.
- **Bloqueo:** una llamada real a `apply_patch` desde la rama `harness` intentó crear
  un Python sintético fuera del repo. El cliente registró el bloqueo del hook por
  rama sin identificador MDA. El archivo no se creó.
- **Permiso:** otra sesión creó un Markdown sintético mediante `apply_patch`.
  Una traza confirmó la ejecución de `scripts/hooks/spec_primero.py --agente codex`.

Esta evidencia es anterior a la configuración actual; su activación en cada cliente
debe comprobarse tras revisar la definición vigente.

## Comprobación de la extensión Codex en VS Code · 17/12/2026

Cliente instalado en aquella prueba: extensión `openai.chatgpt` versión `26.1007.21434`
en VS Code Remote sobre Linux, con Codex `0.162.0-alpha.17.2`.

Una edición inicial de aplicación se permitió cuando debía bloquearse. `hooks/list`
encontró la definición habilitada, con `trustStatus: untrusted`, aunque el proyecto
ya era confiable. El usuario aprobó el hook mediante `/hooks`, recargó VS Code y
abrió una conversación nueva. Después se comprobó el bloqueo de
`app/prueba_hook_extension_2.py` y el permiso de `docs/prueba_hook_extension.md`.
El primero no existía en disco y se verificó el contenido del segundo.

La prueba acreditó bloqueo y permiso del hook de aquella definición sobre Linux.
No acreditó invocación de las tres skills desde la extensión ni regresión funcional
de MDA-1. En aquella comprobación, la revisión humana del PR seguía pendiente.
El estado de integración vigente se registra en [harness.md](harness.md).

## Referencias

- [OpenAI: skills locales e invocación](https://learn.chatgpt.com/docs/build-skills).
- [OpenAI: instrucciones AGENTS](https://learn.chatgpt.com/docs/agent-configuration/agents-md).
- [OpenAI: hooks de Codex](https://learn.chatgpt.com/docs/hooks).
