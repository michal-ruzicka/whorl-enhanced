#!/usr/bin/env python3
"""Reproducible release packaging for the Whorl Enhanced Thunderbird add-on.

The single packaging implementation for every platform: the pack-release
(POSIX) and pack-release.cmd (Windows) wrappers both run this script, so the
XPI is byte-identical wherever it is produced -- by construction, not by
aligning different zip tools.

Reads the version from src/manifest.json - "X.Y.Z" for a release,
"X.Y.Z-devel" while the next version is being worked on, as the tc-*
projects keep it in pluginst.inf - and the release date of a release from its
CHANGELOG.md heading ("## [vX.Y.Z] – YYYY-MM-DD"), and writes
dist/whorl-enhanced.v<version>.xpi: a ZIP archive with the files of src/ at
its root, which Thunderbird installs with "Install Add-on From File".

Normalized sources of non-determinism (see CONTRIBUTING.md, "Reproducible
Builds"):
  - entry times     -> the release date, 00:00:00
  - entry order     -> the explicit, sorted FILES list below
  - attributes      -> made on Unix, mode 0644, no extra fields, no comment
  - line endings    -> taken as committed (.gitattributes pins LF), and a
                       CR in a text file is refused rather than packed
  - compression     -> none (stored), deliberately: deflate streams are not
                       stable across compressor builds (classic zlib and
                       zlib-ng emit different, equally valid bytes), and the
                       add-on is small; integrity and authenticity of a
                       release are covered by its GPG signature

Python 3.8+, standard library only.
"""

import datetime
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path

# Fixed, sorted entry order: paths inside the XPI, relative to src/. Every
# file in src/ must be listed and every listed file must exist, so a file
# added to the add-on cannot be left out of the package and a stray local
# file (an editor backup, .DS_Store) cannot slip into it.
FILES = [
    "background.js",
    "compose-script.js",
    "compose-styles.css",
    "contacts.js",
    "icon-16.png",
    "icon-32.png",
    "icon-48.png",
    "icon-96.png",
    "manifest.json",
    "options.css",
    "options.html",
    "options.js",
]

TEXT_SUFFIXES = {".css", ".html", ".js", ".json"}

# Entry time of a development build, which has no release date: the earliest
# time a ZIP entry can carry
DEVEL_DATE = datetime.date(1980, 1, 1)

# "## [v1.1.0] – 2026-12-02" (an en dash, as Keep a Changelog writes it; a
# hyphen is accepted too) and "## [Unreleased]"
RELEASE_HEADING = re.compile(r"^## \[v(?P<version>[^\]]+)\] [–-] (?P<date>\S+)\s*$", re.M)
UNRELEASED_HEADING = re.compile(r"^## \[Unreleased\]\s*$", re.M)


def fail(message):
    print("pack-release: " + message, file=sys.stderr)
    sys.exit(1)


def read_version(src: Path):
    """The manifest version, and whether it is a development one. Thunderbird
    loads an "X.Y.Z-devel" version with a warning about its format, and shows
    it as it is in the add-on manager; a release carries plain "X.Y.Z"."""
    version = json.loads((src / "manifest.json").read_text(encoding="utf-8"))["version"]
    m = re.fullmatch(r"(\d+\.\d+\.\d+)(-devel)?", version)
    if not m:
        fail("manifest.json version %r is neither X.Y.Z nor X.Y.Z-devel" % version)
    return m.group(1), bool(m.group(2))


def read_release_date(changelog: Path, version: str, devel: bool):
    """For a release, its date from CHANGELOG.md; for a development version,
    None. CHANGELOG.md has to agree with the manifest either way."""
    text = changelog.read_text(encoding="utf-8")
    released = None
    for m in RELEASE_HEADING.finditer(text):
        if m.group("version") == version:
            try:
                released = datetime.date.fromisoformat(m.group("date"))
            except ValueError:
                fail("CHANGELOG.md: the date of v%s, %r, is not YYYY-MM-DD"
                     % (version, m.group("date")))
            break
    unreleased = bool(UNRELEASED_HEADING.search(text))

    if devel:
        if released:
            fail("manifest.json says %s-devel, but CHANGELOG.md dates v%s %s;"
                 " a development version has to be newer than the last release"
                 % (version, version, released))
        if not unreleased:
            fail("manifest.json says %s-devel, but CHANGELOG.md has no '## [Unreleased]'"
                 " section" % version)
        return None

    if released is None:
        fail("manifest.json says %s, but CHANGELOG.md has no '## [v%s] – YYYY-MM-DD'"
             " heading (still working on it? make the version %s-devel)"
             % (version, version, version))
    if unreleased:
        fail("manifest.json says %s, which CHANGELOG.md dates %s, but CHANGELOG.md also"
             " has an [Unreleased] section; set the next version, X.Y.Z-devel"
             % (version, released))
    return released


def check_file_list(src: Path):
    present = sorted(p.relative_to(src).as_posix() for p in src.rglob("*") if p.is_file())
    if FILES != sorted(FILES):
        fail("FILES in pack-release.py is not sorted")
    missing = sorted(set(FILES) - set(present))
    extra = sorted(set(present) - set(FILES))
    if missing:
        fail("listed in FILES but not in src/: " + ", ".join(missing))
    if extra:
        fail("in src/ but not in FILES (add it to FILES, or delete it): " + ", ".join(extra))


def build_xpi(src: Path, date: datetime.date) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_STORED) as xpi:
        for name in FILES:
            data = (src / name).read_bytes()
            if Path(name).suffix in TEXT_SUFFIXES and b"\r" in data:
                fail("%s has CR line endings; check out with LF (see .gitattributes)" % name)
            info = zipfile.ZipInfo(name, date_time=(date.year, date.month, date.day, 0, 0, 0))
            info.compress_type = zipfile.ZIP_STORED
            # Python records the platform it runs on here (0 on Windows,
            # 3 elsewhere): fix it, together with Unix permissions 0644
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            xpi.writestr(info, data)
    return buf.getvalue()


def main():
    root = Path(__file__).resolve().parent
    src = root / "src"
    version, devel = read_version(src)
    date = read_release_date(root / "CHANGELOG.md", version, devel)
    check_file_list(src)

    if date is None:
        name = "whorl-enhanced.v%s-devel.xpi" % version
        data = build_xpi(src, DEVEL_DATE)
        what = "development version %s-devel" % version
    else:
        name = "whorl-enhanced.v%s.xpi" % version
        data = build_xpi(src, date)
        what = "version %s (dated %s)" % (version, date.isoformat())

    out = root / "dist" / name
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(data)

    print("%s  %s" % (hashlib.sha256(data).hexdigest(), out.relative_to(root).as_posix()))
    print("pack-release: packaged " + what)


if __name__ == "__main__":
    main()
