# Consulta de GitHub Issues por MCP

Las historias del proyecto se consultan en el [README](../README.md), de acuerdo con
[constitution.md](../constitution.md) y la skill
[siguiente-fase](../.agents/skills/siguiente-fase/SKILL.md).

GitHub Issues puede consultarse mediante MCP como referencia complementaria. Su contenido
no reemplaza al README ni cambia por sí solo los requisitos acordados por el equipo.

## Configuración de Codex en Linux

El servidor remoto de GitHub permite restringir la conexión a issues de solo lectura
con la URL `https://api.githubcopilot.com/mcp/x/issues/readonly`.
Usar un token fine-grained con acceso solo a los repositorios necesarios, permiso
`Issues: Read-only` y vencimiento corto. No incluir el token en archivos del repo.
La selección de herramientas de solo lectura está documentada en la
[guía del servidor remoto de GitHub](https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md).

1. Crear el token desde GitHub, Settings, Developer settings, Personal access tokens,
   Fine-grained tokens. Seleccionar `deployr-ai/harness-engineering-danaide` y el fork
   del grupo si corresponde; otorgar `Issues: Read-only` y un vencimiento de 30 días.
2. Agregar esta sección a `~/.codex/config.toml`, conservando las secciones existentes:

   ```toml
   [mcp_servers.github-issues]
   url = "https://api.githubcopilot.com/mcp/x/issues/readonly"
   bearer_token_env_var = "GITHUB_ISSUES_TOKEN"
   ```

   La configuración referencia una variable de entorno; no contiene el token.
   El formato está documentado en la
   [guía MCP de Codex](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).
3. En Bash, cargar el token sin dejar su valor en el historial y lanzar Codex desde
   ese entorno:

   ```bash
   read -r -s -p 'Token de GitHub Issues: ' GITHUB_ISSUES_TOKEN
   printf '\n'
   export GITHUB_ISSUES_TOKEN
   codex
   ```

   Para la extensión, iniciar el editor desde el entorno que contiene la variable.
4. Comprobar la conexión en `/mcp` y pedir: «Leé el issue MDA-4 de
   deployr-ai/harness-engineering-danaide y resumime qué pide».

Esta guía no configura credenciales ni realiza una conexión autenticada durante
las pruebas del harness.
