"""Build the installable QGIS zip (releases/RasterClassification-<version>.zip).

Usage (from the repository root):
    python dev/build_zip.py

Every file tracked by git (or new and not ignored) is packed under the folder
RasterClassification/, except dev tooling, releases and hidden files.
Then the plugin's Python files are compiled to catch syntax errors, and
metadata.txt is checked the way anbmng.com reads it (the page of the plugin is
filled from it when the zip is uploaded): the build stops if a field is
missing or too long (check_metadata), and anbmng_listing.json, the page of the
plugin (description, features, FAQ, data safety, in French and English), is
checked too (check_listing).
"""
import os
import py_compile
import re
import subprocess
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN_DIR = "RasterClassification"
EXCLUDED = re.compile(r"^(dev|releases|debug|docs|tests)/|(^|/)\.[^/]*$|^(Makefile|DEVELOPMENT\.md)$")
NEWLINE = "\n"


def version():
    with open(os.path.join(ROOT, "metadata.txt"), encoding="utf-8") as f:
        return re.search(r"^version=(\S+)", f.read(), re.M).group(1)


def read_metadata():
    """Same reading as inc/apk-manifest.php of anbmng.com: [general] only,
    comment lines skipped, an indented line continues the previous value."""
    values, last, inside = {}, None, False
    with open(os.path.join(ROOT, "metadata.txt"), encoding="utf-8") as f:
        for raw in f.read().splitlines():
            line = raw.strip()
            if not line or line[0] in ";#":
                continue
            if inside and last and raw[0] in " \t":
                values[last] += NEWLINE + line
                continue
            if line[0] == "[":
                inside, last = line.lower() == "[general]", None
                continue
            if inside and "=" in line:
                key, value = line.split("=", 1)
                last = key.strip().lower()
                values[last] = value.strip()
    return values


def changelog_section(changelog, ver):
    """Notes of the version, like anbmng_changelog_section() of the site."""
    lines = changelog.split(NEWLINE)
    start = next((i for i, line in enumerate(lines)
                  if re.match(r"^v?%s(?![\w.])" % re.escape(ver), line.strip(), re.I)), None)
    if start is None:
        return None
    out = [lines[start]]
    for line in lines[start + 1:]:
        if re.match(r"^v?\d+(\.\d+)+(?![\w.])", line.strip()):
            break
        out.append(line)
    return NEWLINE.join(out).strip()


def check_metadata(names):
    """Stops the build when anbmng.com would not find everything it fills
    the page with: title, tagline (50 characters at most), description,
    release notes of this version (brief), icon, version and QGIS minimum."""
    m, errors = read_metadata(), []
    for key in ("name", "version", "qgisminimumversion", "author", "description", "about", "changelog",
                "tags", "category", "icon", "homepage", "tracker", "repository", "experimental", "deprecated"):
        if not m.get(key):
            errors.append("metadata.txt: %s is missing" % key)
    if m.get("name") != "Raster Classification":
        errors.append("metadata.txt: name must stay 'Raster Classification' (title of the page)")
    if len(m.get("description", "")) > 50:
        errors.append("metadata.txt: description has %d characters, 50 at most (tagline)" % len(m["description"]))
    if re.search(r"<[a-z/][^>]*>", m.get("about", ""), re.I):
        errors.append("metadata.txt: about must be plain text, one block per line (the site shows tags as text)")
    notes = changelog_section(m.get("changelog", ""), m.get("version", "?"))
    if notes is None:
        errors.append("metadata.txt: the changelog has no line for version %s" % m.get("version"))
    elif len(notes.split(NEWLINE)) > 4 or any(len(line) > 110 for line in notes.split(NEWLINE)):
        errors.append("metadata.txt: the notes of the version must be brief (4 lines, 110 characters each at most)")
    if m.get("icon") and m["icon"] not in names:
        errors.append("metadata.txt: the icon %s is not in the zip" % m["icon"])
    if errors:
        raise SystemExit(NEWLINE.join(errors))
    print("anbmng.com will read: title '%s', tagline '%s', %d lines of description, notes '%s', icon %s, QGIS %s+" % (
        m["name"], m["description"], len(m["about"].split(NEWLINE)), notes.replace(NEWLINE, " / "),
        m["icon"], m["qgisminimumversion"]))


def check_listing(names):
    """anbmng_listing.json (schema 1): the page of the plugin on anbmng.com
    (tagline, description, features, FAQ, data safety, release notes), in
    French and in English. It wins over metadata.txt on the site."""
    import json
    if "anbmng_listing.json" not in names:
        raise SystemExit("anbmng_listing.json is missing (page of the plugin on anbmng.com)")
    with open(os.path.join(ROOT, "anbmng_listing.json"), encoding="utf-8") as f:
        data = json.load(f)
    errors = []
    if data.get("schema") != 1:
        errors.append("schema must be 1")
    for lang in ("fr", "en"):
        if not 0 < len(data.get("tagline", {}).get(lang, "")) <= 50:
            errors.append("tagline.%s: 1 to 50 characters" % lang)
        d = data.get("description", {}).get(lang, {})
        if not d.get("intro") or len(d.get("features", [])) < 4:
            errors.append("description.%s: an intro and at least 4 features" % lang)
        faq = data.get("faq", {}).get(lang, [])
        if len(faq) < 8 or any(not i.get("q", "").strip() or not i.get("a", "").strip() for i in faq):
            errors.append("faq.%s: at least 8 questions with an answer" % lang)
        if len(data.get("dataSafety", {}).get(lang, [])) < 3:
            errors.append("dataSafety.%s: at least 3 lines" % lang)
        if not data.get("releaseNotes", {}).get(lang, "").strip():
            errors.append("releaseNotes.%s is empty" % lang)
    if errors:
        raise SystemExit("anbmng_listing.json: " + "; ".join(errors))
    print("anbmng.com listing: %d FAQ, %d features, fr + en" % (
        len(data["faq"]["fr"]), len(data["description"]["fr"]["features"])))


def files():
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                         cwd=ROOT, capture_output=True, text=True, check=True)
    return [p for p in out.stdout.splitlines() if p and not EXCLUDED.search(p)
            and os.path.exists(os.path.join(ROOT, p))]


def main():
    names = files()
    check_metadata(names)
    check_listing(names)
    for n in names:
        if n.endswith(".py"):
            py_compile.compile(os.path.join(ROOT, n), cfile=os.path.join(tempfile.gettempdir(), "scp_chk.pyc"), doraise=True)
    os.makedirs(os.path.join(ROOT, "releases"), exist_ok=True)
    path = os.path.join(ROOT, "releases", "%s-%s.zip" % (PLUGIN_DIR, version()))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.write(os.path.join(ROOT, n), "%s/%s" % (PLUGIN_DIR, n))
    print("%d files -> %s (%.1f MB)" % (len(names), path, os.path.getsize(path) / 1e6))


if __name__ == "__main__":
    main()
