"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def maven(path, key):
    project = ET.parse(ROOT / path)
    if key.endswith(".version"):
        return [node.text.strip() for node in project.findall(f".//{{*}}properties/{{*}}{key}")]
    return [dep.findtext("{*}version").strip()
            for dep in project.findall(".//{*}dependency")
            if dep.findtext("{*}artifactId") == key and dep.findtext("{*}version")]


def declared(path, package):
    manifest = json.loads((ROOT / path).read_text(encoding="utf-8"))
    return [manifest[group][package] for group in
            ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")
            if package in manifest.get(group, {})]


class DependencySecurity(unittest.TestCase):
    def test_junit(self):
        values = maven("java/pom.xml", "junit")
        self.assertTrue(values, "Missing  junit")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.13.2"))

    def test_google_closure_library(self):
        values = declared("js/package.json", "google-closure-library")
        self.assertTrue(values, "Missing google-closure-library")
        for value in values:
            self.assertGreaterEqual(version(value), version("20200830.0.0"))


if __name__ == "__main__":
    unittest.main()
