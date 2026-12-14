"""Render the public project catalog and enrich it with published release assets."""
import argparse
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


REPO_SEGMENT = re.compile(r"[A-Za-z0-9_.-]+")
INSTALLER_EXTENSIONS = (".ipa", ".deb", ".apk", ".exe", ".dmg", ".pkg", ".AppImage", ".rbxl", ".rbxlx", ".zip")


def escape(value):
    return html.escape(str(value), quote=True)


def safe_url(url):
    parsed = urllib.parse.urlsplit(url)
    return url if parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password else ""


def validate_segment(segment):
    if not REPO_SEGMENT.fullmatch(segment) or segment in (".", ".."):
        raise ValueError(f"Invalid GitHub namespace segment: {segment!r}")
    return segment


def github_get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "projects-hub"}
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request("https://api.github.com" + path, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        print(f"GitHub API {error.code} for {path}", file=sys.stderr)
    except (OSError, ValueError):
        print(f"GitHub API unavailable for {path}", file=sys.stderr)
    return None


def collect(config, owner, fetch):
    projects = []
    for project in config["projects"]:
        owner_name = validate_segment(project.get("owner", owner))
        project = dict(project)
        repo_name = project.get("repository")
        project["downloads"] = []
        if repo_name and fetch:
            repo = owner_name + "/" + validate_segment(repo_name)
            if github_get("/repos/" + repo):
                project["source_url"] = "https://github.com/" + repo
                releases = github_get("/repos/" + repo + "/releases?per_page=30") or []
                published = sorted((r for r in releases if not r.get("draft")),
                                   key=lambda r: r.get("published_at") or "", reverse=True)
                stable = [r for r in published if not r.get("prerelease")]
                release = next(iter(stable or published), None)
                if release:
                    project["version"] = release["tag_name"]
                    project["prerelease"] = bool(release.get("prerelease"))
                    project["release_url"] = safe_url(release["html_url"])
                    preview = next((r for r in published if r.get("prerelease")), None)
                    if stable and preview and preview.get("published_at", "") > release.get("published_at", ""):
                        project["preview"] = {"version": preview["tag_name"], "url": safe_url(preview["html_url"])}
                    for asset in release.get("assets", []):
                        name = asset["name"]
                        url = safe_url(asset["browser_download_url"])
                        if url and name.lower().endswith(tuple(ext.lower() for ext in INSTALLER_EXTENSIONS)):
                            project["downloads"].append({"name": name, "url": url})
        projects.append(project)
    return projects


def link(url, label):
    return f'<a href="{escape(url)}">{escape(label)}</a>' if url else ""


def render(config, projects):
    cards = []
    for project in projects:
        version = project.get("version")
        if version:
            version += " · przedpremierowe" if project.get("prerelease") else ""
        elif project.get("local_version"):
            version = project["local_version"] + " · wersja odnaleziona lokalnie"
        else:
            version = "Brak potwierdzonego wydania"
        links = [link(project.get("source_url"), "Kod na GitHubie"), link(project.get("release_url"), "Wydanie")]
        preview = project.get("preview")
        if preview:
            links.append(link(preview["url"], "Wersja przedpremierowa " + preview["version"]))
        actions = " ".join(filter(None, links))
        downloads = "".join(f"<li>{link(a['url'], a['name'])}</li>" for a in project["downloads"])
        cards.append(f"""<article>
  <div class="status">{escape(project['status'])}</div>
  <h2>{escape(project['name'])}</h2>
  <p>{escape(project['description'])}</p>
  <dl><dt>Wersja</dt><dd>{escape(version)}</dd><dt>Zgodność</dt><dd>{escape(project['compatibility'])}</dd></dl>
  <p class="links">{actions or 'Brak potwierdzonego linku do kodu lub wydania.'}</p>
  {f'<ul class="downloads">{downloads}</ul>' if downloads else ''}
</article>""")
    distribution = config.get("distribution", {})
    cydia = link(safe_url(distribution.get("cydia", "")), "Źródło Cydia") or "Źródło Cydia czeka na publikację"
    catalog_owner = config.get("owner")
    iosign = (link("https://"+validate_segment(catalog_owner)+".github.io/iosign-repo/", "Katalog IPA") + " · ") if catalog_owner else ""
    iosign += "zgodność iOSign do potwierdzenia"
    return """<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Katalog projektów</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header>
<h1>Katalog projektów</h1>
<p>Wersje, zgodność i pliki do pobrania.</p>
<nav aria-label="Źródła aplikacji"><span>""" + cydia + "</span><span>" + iosign + """</span></nav>
</header>
<main>
""" + "\n".join(cards) + """
</main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("catalog.json"))
    parser.add_argument("--output", type=Path, default=Path("site"))
    parser.add_argument("--owner")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    owner = validate_segment(args.owner or config["owner"])
    projects = collect(config, owner, not args.offline)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "index.html").write_text(render(config, projects), encoding="utf-8")
    (args.output / "projects.json").write_text(json.dumps(projects, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
