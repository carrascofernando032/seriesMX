"""Ejecutar con Python 3 y Pandoc instalados."""

from html import escape
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree
import zipfile

WEB = Path(__file__).resolve().parent
REPO = WEB.parent
SITE = "https://seriesmx.com.mx"
GITHUB = "https://github.com/carrascofernando032/seriesMX"
LINKEDIN = "https://www.linkedin.com/in/fernando-carrasco-gutierrez-17a889346/"
EMAIL = "carrascofernando032@gmail.com"
HOME_DESCRIPTION = (
    "Consulta, grafica y compara series macroeconómicas de México del INEGI y del "
    "Banco de México con el buscador web y el paquete seriesMX para R."
)
PAGES = {
    "/": ("Inicio", HOME_DESCRIPTION),
    "/proyecto/": ("Proyecto", "Presentación y guía de uso del paquete seriesMX para R."),
    "/buscador/": ("Buscador beta", "Localiza indicadores por clave, nombre o tema."),
    "/contacto/": ("Contacto", "Contacta al responsable del proyecto seriesMX o reporta un error."),
    "/terminos/": ("Términos de uso", "Fuentes de datos, condiciones de reutilización y licencia del paquete."),
}
SERVER_INFO = {"name": "seriesmx", "title": "seriesMX", "version": "1.0.0"}
CAPABILITIES = {"tools": {}}
PROTOCOL_VERSION = "2025-11-25"
TOOL = {
    "name": "list_portal_pages",
    "description": "Enumera las páginas públicas de seriesMX con sus URL y descripciones.",
    "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    "annotations": {"readOnlyHint": True, "openWorldHint": False},
}


def page(path, body):
    title, description = PAGES[path]
    home_tags = ""
    if path == "/":
        home_tags = (
            '<link rel="alternate" type="text/markdown" href="/index.md">\n'
            '<script type="application/ld+json">'
            + json.dumps(structured_data(), ensure_ascii=False).replace("<", "\\u003c")
            + '</script>\n<script src="/webmcp.js" defer></script>'
        )
    return f"""<!doctype html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · seriesMX</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{SITE}{path}">
<link rel="stylesheet" href="/estilo.css">
{home_tags}
</head>
<body>
<header><a href="/">seriesMX</a><nav aria-label="Principal">
<a href="/proyecto/">Proyecto</a><a href="/buscador/">Buscador beta</a>
<a href="{GITHUB}">GitHub</a></nav></header>
<main>{body}</main>
<footer>
<p>Desarrollado por <strong>Fernando Carrasco Gutiérrez</strong> · Proyecto seriesMX</p>
<nav aria-label="Información del portal">
<a href="/proyecto/">Acerca del proyecto</a>
<a href="/contacto/">Contacto</a><a href="/terminos/">Términos de uso</a></nav>
<p><a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="{LINKEDIN}">LinkedIn</a> ·
<a href="{GITHUB}">GitHub</a></p>
<p>seriesMX es un proyecto independiente. Los datos consultados provienen del INEGI y del Banco de México.</p>
</footer>
</body>
</html>
"""


def structured_data():
    organization = {"@id": SITE + "/#organization"}
    founder = {"@id": SITE + "/#founder"}
    website = {"@id": SITE + "/#website"}
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                **organization, "@type": "Organization", "name": "seriesMX",
                "url": SITE + "/", "description": HOME_DESCRIPTION, "email": EMAIL,
                "sameAs": [GITHUB], "founder": founder,
            },
            {
                **founder, "@type": "Person", "name": "Fernando Carrasco Gutiérrez",
                "sameAs": [LINKEDIN], "email": EMAIL,
            },
            {
                **website, "@type": "WebSite", "name": "seriesMX", "url": SITE + "/",
                "inLanguage": "es-MX", "publisher": organization,
            },
            {
                "@type": "WebPage", "@id": SITE + "/#webpage", "url": SITE + "/",
                "name": "Series macroeconómicas de México", "description": HOME_DESCRIPTION,
                "inLanguage": "es-MX", "isPartOf": website, "about": organization,
            },
            {
                "@type": "WebApplication", "@id": SITE + "/buscador/#app",
                "name": "Buscador seriesMX beta", "url": SITE + "/buscador/",
                "applicationCategory": "EducationalApplication", "operatingSystem": "Web",
                "description": PAGES["/buscador/"][1], "publisher": organization,
            },
            {
                "@type": "SoftwareSourceCode", "@id": SITE + "/proyecto/#seriesmx-r",
                "name": "seriesMX para R", "url": SITE + "/proyecto/",
                "codeRepository": GITHUB, "programmingLanguage": "R",
                "license": GITHUB + "/blob/master/LICENSE.md", "author": founder,
            },
        ],
    }


def write(out, path, content):
    destination = out / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding="utf-8")


def json_text(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def pandoc(*args, **kwargs):
    return subprocess.check_output(["pandoc", *args], cwd=REPO, encoding="utf-8", **kwargs)


def build(out):
    bodies = {
        path: (WEB / "content" / f"{path.strip('/') or 'home'}.html").read_text(encoding="utf-8")
        for path in PAGES if path != "/proyecto/"
    }
    article = pandoc(
        "-f", "gfm", "-t", "html5", "--toc", "--standalone",
        "--metadata", "title=Presentación y guía de uso de seriesMX", "README.md",
    )
    bodies["/proyecto/"] = article.split("<body>", 1)[1].split("</body>", 1)[0]
    for path in PAGES:
        write(out, path.lstrip("/") + "index.html", page(path, bodies[path]))

    shutil.copytree(REPO / "README_files", out / "proyecto/README_files")
    shutil.copytree(WEB / "runtime", out, dirs_exist_ok=True)
    shutil.copy(WEB / "estilo.css", out)

    write(out, "robots.txt",
          f"User-agent: *\nAllow: /\nContent-Signal: search=yes, ai-train=no\n"
          f"Sitemap: {SITE}/sitemap.xml\n")
    sitemap = ElementTree.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in PAGES:
        node = ElementTree.SubElement(sitemap, "url")
        ElementTree.SubElement(node, "loc").text = SITE + path
    ElementTree.indent(sitemap)
    ElementTree.ElementTree(sitemap).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)

    pages = [
        {"title": title, "url": SITE + path, "description": description}
        for path, (title, description) in PAGES.items()
    ]
    links = "\n".join(
        f"- [{item['title']}]({item['url']}): {item['description']}" for item in pages[1:]
    )
    write(out, "llms.txt",
          f"# seriesMX\n\n> {HOME_DESCRIPTION}\n\n"
          f"## Páginas principales\n\n{links}\n")
    markdown = pandoc("-f", "html", "-t", "gfm", "--wrap=none", input=bodies["/"])
    write(out, "index.md",
          f"{markdown.replace('](/', f']({SITE}/')}\n## Páginas del portal\n\n{links}\n"
          f"\nContacto: [Fernando Carrasco Gutiérrez](mailto:{EMAIL}).\n")
    definition = {"tool": TOOL, "pages": pages}
    write(out, "portal-tool.json", json_text(definition))
    write(out, "webmcp.js", f"""(() => {{
  const context = navigator.modelContext;
  if (typeof context?.registerTool !== "function") return;
  const {{tool, pages}} = {json_text(definition).strip()};
  const {{annotations, ...definition}} = tool;
  context.registerTool({{
    ...definition,
    execute: async () => ({{content: [{{type: "text", text: JSON.stringify(pages)}}]}}),
  }});
}})();
""")
    card = {
        "version": "1.0",
        "protocolVersion": PROTOCOL_VERSION,
        "serverInfo": SERVER_INFO,
        "description": "Consulta de páginas públicas del portal seriesMX.",
        "documentationUrl": SITE + "/llms.txt",
        "transport": {"type": "streamable-http", "endpoint": SITE + "/mcp"},
        "capabilities": CAPABILITIES,
        "authentication": {"required": False},
        "tools": [TOOL],
    }
    write(out, ".well-known/mcp/server-card.json", json_text(card))
    write(out, ".well-known/mcp.json", json_text(card))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=WEB) as temporary:
        source = Path(temporary)
        build(source)
        output = WEB / "dist"
        if output.exists():
            shutil.rmtree(output)
        shutil.copytree(source, output)
        output.chmod(0o755)
        for entry in output.rglob("*"):
            entry.chmod(0o755 if entry.is_dir() else 0o644)
        with zipfile.ZipFile(WEB / "portal.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for file in sorted(output.rglob("*")):
                if file.is_file():
                    archive.write(file, file.relative_to(output))
