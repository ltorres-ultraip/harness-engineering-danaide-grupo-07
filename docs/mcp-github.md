# Consulta de GitHub Issues por MCP

Las historias del proyecto se consultan en el [README](../README.md), de acuerdo con
[constitution.md](../constitution.md) y la skill
[siguiente-fase](../.agents/skills/siguiente-fase/SKILL.md).

GitHub Issues puede consultarse mediante MCP como referencia complementaria. Su contenido
no reemplaza al README ni cambia por sí solo los requisitos acordados por el equipo.

## Qué se expone y qué no

- **Solo lectura y solo issues.** La URL `.../mcp/x/issues/readonly` limita el servidor al conjunto
  de herramientas de issues y sin escritura: el agente puede leer historias, no crearlas ni
  cerrarlas.
- **El token no va al repo.** La configuración va en `~/.cursor/mcp.json` (de tu usuario), no en
  `.cursor/mcp.json` del proyecto, porque lleva tu token. Un `mcp.json` con token commiteado en un
  fork público queda expuesto.
- **Token mínimo.** Un token *fine-grained* con acceso solo a los repos que hacen falta, permiso
  `Issues: Read-only` y vencimiento corto.

## Pasos

1. GitHub, Settings, Developer settings, Personal access tokens, **Fine-grained tokens**, Generate
   new token. Repositorios: `deployr-ai/harness-engineering-danaide` (y el fork del grupo si quieren
   cargar sus propias historias). Permiso: **Issues, Read-only**. Vencimiento: 30 días.
2. En `~/.cursor/mcp.json` (crearlo si no existe):

   ```json
   {
     "mcpServers": {
       "github-issues": {
         "url": "https://api.githubcopilot.com/mcp/x/issues/readonly",
         "headers": {
           "Authorization": "Bearer <TU_TOKEN>"
         }
       }
     }
   }
   ```

3. En Cursor, Settings, MCP: el servidor `github-issues` tiene que aparecer en verde con sus
   herramientas.
4. Probar en el chat del agente: «Leé el issue MDA-4 de deployr-ai/harness-engineering-danaide y
   resumime qué pide».

Fuente: [github/github-mcp-server](https://github.com/github/github-mcp-server), guías
`docs/installation-guides/install-cursor.md` y `docs/remote-server.md` (consultadas el 2026-12-03).
