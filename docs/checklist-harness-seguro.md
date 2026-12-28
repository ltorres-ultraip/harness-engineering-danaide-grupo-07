# Checklist de harness seguro

Los controles que el harness del grupo hace cumplir, y dónde está cada uno. Es la plantilla del
enunciado del TFI (§3.2): la completa el grupo, y puede sumar filas.

La columna **Dónde está** apunta a algo concreto del repo: un archivo, un hook, un paso del pipeline,
una configuración del fork. Si un control solo está escrito en el `AGENTS.md`, es una instrucción:
decirlo así en «Cómo lo resolvemos».

| Control | Cómo lo resolvemos | Dónde está |
|---|---|---|
| Contexto que ve el agente | AGENTS.md organiza las instrucciones y enlaza constitución, specs y procedimientos. Es orientación para el agente, no una restricción técnica de lectura. | AGENTS.md; constitution.md; .agents/skills/ |
| Secretos fuera del repo | Credenciales por configuración externa; .env y .env.* ignorados por Git. Gitleaks aprobó el análisis del historial de [f3e3232][revision-gates] en [Gates][ci-gates] el 28/12/2026. Ignorar archivos no impide que el agente los lea. | constitution.md; .gitignore; job secretos de .github/workflows/gates.yml |
| Datos personales y redacción | Solo datos sintéticos y prohibición de ingresar información confidencial, por acuerdo del equipo. La aplicación tiene pruebas para evitar credenciales y descripciones en logs. No hay un detector general de datos personales en los textos. | constitution.md; specs/001-tickets/spec.md, R24; tests/test_r24_t14_*.py; tests/test_r24_r29_t15_deployed.py |
| Aislamiento de repositorio y entorno | Worktrees separados y entornos Python locales. El ejecutor de pruebas crea un proyecto Compose temporal con base sintética y limpia sus recursos. Los worktrees no son una barrera de seguridad. | gates/validar_aplicacion.py; compose.yaml; .venv/ local |
| Niveles de permiso del agente | El hook exige rama de fase y spec para determinadas ediciones. No controla todas las herramientas y permite continuar ante errores propios. Pendiente registrar los permisos y aprobaciones efectivos del cliente utilizado; responsable: equipo del grupo. | .codex/hooks.json; scripts/hooks/spec_primero.py; docs/plataformas.md; configuración local del cliente |
| Revisión humana antes del merge | Aprobación humana de @ltorres-ultraip comunicada en la conversación de revisión el 28/12/2026 para [f3e3232][revision-gates], correspondiente al [PR #3][pr-gates]. Los dos hallazgos de la revisión automática fueron corregidos y su corrección fue revisada sin nuevos hallazgos. La revisión automática no sustituye la aprobación humana ni este registro equivale a una aprobación formal en GitHub. No se acredita un bloqueo obligatorio de merge configurado en GitHub. | constitution.md; .agents/skills/revisar-cambios/SKILL.md; [PR #3 del fork][pr-gates] |
| Hooks y gates en CI | El hook spec_primero forma parte del harness mergeado. Los workflows verifican harness, trazabilidad, estructura de specs, secretos, lint y pruebas. Los siete checks de [Gates][ci-gates] y [Harness Linux][ci-harness] aprobaron para [f3e3232][revision-gates] el 28/12/2026. Esta evidencia corresponde a ese commit; los commits posteriores requieren sus propias ejecuciones. | scripts/hooks/spec_primero.py; .codex/hooks.json; .github/workflows/harness.yml; .github/workflows/gates.yml |
| Eval de la calidad del trabajo del agente | La eval determinista comprueba estructura del spec y exige 70/100. MDA-1 obtuvo 70/100. Las pruebas verifican comportamiento y la revisión humana evalúa sentido y alcance. La nota de estructura no demuestra calidad funcional. | evals/eval_spec.py; evals/tests/test_eval_spec.py; tests/; .agents/skills/revisar-cambios/SKILL.md |

La lente de la ISO/IEC 42001 ayuda a ordenar los controles. El checklist es de buenas prácticas:
queda fuera la política de IA o la auditoría.

[revision-gates]: https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/commit/f3e3232307b5dde79fc21f240d7f96f87458e94e
[pr-gates]: https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/3
[ci-gates]: https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52314260737
[ci-harness]: https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/actions/runs/52314260695
