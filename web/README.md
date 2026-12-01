# Portal de seriesMX

Genera el sitio desde la raíz del repositorio con Python 3.9 o posterior y Pandoc.

```sh
python web/build.py
```

El sitio compilado queda en `web/dist`. El archivo `web/portal.zip` contiene los mismos archivos desde la raíz del portal, incluidos `.htaccess` y `.well-known/`.

## Publicación

Respalda el directorio público del dominio, incluida la configuración de `.htaccess`. Extrae el ZIP dentro del directorio público de `seriesmx.com.mx` y conserva cualquier regla existente que necesite el sitio. Las rutas dinámicas requieren PHP y un servidor compatible con las reglas de Apache en `.htaccess`.

Comprueba la portada HTML y su alternativa Markdown, incluyendo las cabeceras `Link` y `Vary`. Verifica también las cinco páginas del sitemap y la inicialización de MCP.

```sh
curl -fsSI https://seriesmx.com.mx/
curl -fsS -i -H 'Accept: text/markdown' https://seriesmx.com.mx/
curl -fsS https://seriesmx.com.mx/robots.txt
curl -fsS https://seriesmx.com.mx/sitemap.xml
curl -fsS https://seriesmx.com.mx/llms.txt
curl -fsS https://seriesmx.com.mx/.well-known/mcp/server-card.json
curl -fsS https://seriesmx.com.mx/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","clientInfo":{"name":"curl","version":"1"},"capabilities":{}}}'
```

La herramienta `list_portal_pages` enumera las páginas públicas desde el servidor MCP y, en navegadores compatibles, desde WebMCP. Para actualizar las páginas informativas, edita los archivos de `web/content/`. Para actualizar la guía del paquete, edita el `README.md` y vuelve a generar el portal.
