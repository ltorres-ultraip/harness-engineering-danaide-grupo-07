---
name: cerrar-fase
description: Verifica las pruebas de una fase MDA-n sin modificar el backlog y prepara su PR con trazabilidad. Usar cuando el equipo pide verificar o preparar el cierre de una fase. El cierre requiere revisión humana.
disable-model-invocation: true
---

# Cerrar fase

Invocar en Cursor como `/cerrar-fase` y en Codex como `$cerrar-fase`.
Los comandos Python sirven en PowerShell y Bash con el entorno activo indicado en `docs/plataformas.md`.

Verifica una fase y prepara su revisión. La verificación no marca el backlog, no hace commits,
no publica el PR y no mergea. Respetar el alcance autorizado por el equipo para cada acción.

Requiere el entorno de la aplicación y sus dependencias instaladas. Para MDA-1 integrado,
usar Python 3.14; la configuración y los comandos de arranque están en el README de esa fase.
El comando y la carpeta de pruebas se definen en `COMANDO_TESTS` y `CARPETA_TESTS` del script.

## Pasos

1. **Fase.** Sacar la historia `MDA-n` del nombre de la rama y buscar su spec en
   `specs/*/spec.md`. Si no hay spec, frenar: sin spec no hay fase que cerrar.
2. **Verificación.** Desde la raíz de la rama de fase, con su entorno Python activo, ejecutar:

   ```text
   python -X utf8 .agents/skills/cerrar-fase/verificar_cierre.py --check
   ```

   El único modo es informativo, también sin `--check`. El perfil predeterminado `completo`
   elimina los filtros de `addopts` y `PYTEST_ADDOPTS`, incluye PostgreSQL y Compose y requiere
   la base sintética separada y Docker preparados según el README. Una prueba omitida impide
   acreditar ese perfil. Para una comprobación parcial, usar `--check --perfil sqlite`:
   excluye los marcadores `postgres` y `compose` y nunca acredita validación completa.
   Si se configura ejecución en contenedor, montar el directorio `{tmp}` y ajustar
   `REPORTE_EN_CONTENEDOR` para que el JUnit sea legible desde el host.
3. **Si dice «VERIFICACIÓN NO SATISFACTORIA».** Mostrar qué criterios tienen test y cuáles no, o por qué
   no corrieron los tests. Para los criterios sin test, proponer el nombre de cada test
   (`test_r<n>_<qué verifica>`) sin escribirlos: se escriben solo con OK explícito, y después se
   vuelve al paso 2. **Terminar ahí:** no marcar la casilla y no preparar ni abrir un PR de cierre,
   aunque pidan anotar los faltantes en el PR. Una excepción necesita cambiar primero el proceso con
   el equipo; una respuesta ambigua no autoriza a cerrar.
4. **Resultado y revisión.** Informar perfil, resultado y criterios con test aprobado. Una función
   `test_r13_r19_r20_...` identifica los tres criterios, también en JUnit. Solo cuentan los IDs
   consecutivos inmediatamente después de `test_`, hasta el primer componente que no sea un ID.
   Se admiten mayúsculas y ceros iniciales: `test_R01_R02_...` identifica R1 y R2.
   `test_r1_rechaza_texto_r2_en_payload` identifica únicamente R1; la descripción y los valores
   entre corchetes de parametrización no agregan criterios. La correspondencia por nombre no prueba
   cobertura funcional: una persona debe comparar las aserciones con el spec. Hoy el script busca
   en `tests/`; al incorporar más fases, acordar su separación para no mezclar IDs R<n> repetidos.
   La revisión humana y el marcado del backlog son pasos posteriores según la constitución.
5. **PR.** Escribir el cuerpo del PR:
   - historia y link al spec;
   - la tabla de trazabilidad;
   - decisiones y desvíos: lo que el código descubrió y el spec no decía, y qué se hizo (reintentar,
     replanear o escalar);
   - qué tiene que mirar quien revisa.

   Preparar primero un borrador local; si ya existe PR, actualizarlo en lugar de duplicarlo cuando
   se autorice su publicación. El PR va **contra el main del fork**, no contra el repo de la cursada.
   Con `gh` disponible y publicación autorizada, sacar
   el fork de `git remote get-url origin` y usar
   `gh pr create --repo <usuario>/<fork> --base main --title "MDA-n: <título>" --body-file <archivo>`.
   Sin `--repo`, con un remoto `upstream`, `gh` puede apuntar al repo de la cursada. Si no hay `gh`,
   mostrar el cuerpo para pegarlo y recordar que en la web la *base repository* es el fork.
6. **Replanning.** Releer las fases que siguen en el backlog y proponer cambios de orden o de tamaño,
   con una línea de por qué. No cambiar el backlog sin OK del equipo.
