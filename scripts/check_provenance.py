"""Offline research-provenance inventory, drift check, and catalogue renderer.

Uses only the standard library. A review receipt records traceability, never
scientific correctness, independent peer review, or a successful experiment.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = Path("docs/provenance")
SOURCE_ROOTS = ("src", "backend", "scripts", "frontend/src", "extern", "tests",
                "data/benchmarks/exploration", "data/presets/builtin",
                "data/scene_library/prompt", "data/scenes", "models/unitree_go2", ".github/workflows")
SUFFIXES = {".py", ".ts", ".tsx", ".js", ".jsx", ".cpp", ".cc", ".c", ".h", ".hpp",
            ".json", ".xml", ".yaml", ".yml", ".sh"}
EXTRA_FILES = ("pyproject.toml", "uv.lock", "flake.nix", "flake.lock", "Makefile", "run.sh",
               "frontend/package.json", "frontend/package-lock.json", "frontend/tsconfig.json",
               "frontend/vite.config.ts", "frontend/vitest.config.ts")
BASES = {"upstream", "standard", "adaptation", "project", "conditional", "engineering", "placeholder"}
RUNTIMES = {"exploration", "optional", "offline", "prototype", "infrastructure", "placeholder"}
RELATIONS = {"implements", "adapts", "background", "contrast", "upstream"}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(path: Path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def digest(path: Path) -> str:
    # Git checkouts may change line endings. Everything else, including comments,
    # changes the receipt; no claim of semantic equivalence is made.
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def discover(root: Path) -> set[str]:
    files = set()
    for directory in SOURCE_ROOTS:
        for path in (root / directory).rglob("*"):
            if path.is_file() and path.suffix in SUFFIXES and not set(path.parts) & {"__pycache__", "node_modules", "build"}:
                files.add(path.relative_to(root).as_posix())
        for path in (root / directory).rglob("CMakeLists.txt"):
            files.add(path.relative_to(root).as_posix())
    files.update(name for name in EXTRA_FILES if (root / name).is_file())
    return files


def symbols(path: Path) -> dict[str, int]:
    if path.suffix != ".py":
        return {}
    tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    result = {}

    def walk(nodes, prefix=""):
        for node in nodes:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                name = prefix + node.name
                result[name] = node.lineno
                # Nested functions are implementation details; classes expose methods.
                if isinstance(node, ast.ClassDef):
                    walk(node.body, name + ".")
    walk(tree.body)
    return result


def local_path(root: Path, value: str) -> Path:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or "\\" in value:
        raise ValueError(f"Expected repository-relative POSIX path: {value}")
    target = root / path
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path leaves repository: {value}")
    return target


def validate(root: Path, catalogue: dict, inventory: dict, *, check_digests=True) -> list[str]:
    errors = []
    if catalogue.get("schema_version") != 1 or inventory.get("schema_version") != 1:
        return ["Unsupported catalogue or inventory schema"]
    sources = catalogue.get("sources", {})
    components = catalogue.get("components", [])
    ids = [c["id"] for c in components]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate component IDs")
    owners = {}
    for key, source in sources.items():
        for field in ("title", "authors", "year", "kind", "url", "read", "verified_on", "verification"):
            if not source.get(field):
                errors.append(f"{key}: missing source {field}")
        if not source.get("url", "").startswith("https://"):
            errors.append(f"{key}: expected HTTPS primary source")
        if type(source.get("peer_reviewed")) is not bool:
            errors.append(f"{key}: explicit peer_reviewed boolean required")
    for c in components:
        cid = c["id"]
        if not re.fullmatch(r"[a-z][a-z0-9-]+", cid):
            errors.append(f"Invalid component ID: {cid}")
        for field in ("title", "basis", "runtime", "summary", "lineage", "differences", "assumptions", "gaps", "files"):
            if not c.get(field):
                errors.append(f"{cid}: missing {field}")
        if c.get("basis") not in BASES or c.get("runtime") not in RUNTIMES:
            errors.append(f"{cid}: invalid basis/runtime")
        if c.get("basis") in {"upstream", "standard", "adaptation", "conditional"} and not c.get("references"):
            errors.append(f"{cid}: literature-backed category requires a reference")
        for ref in c.get("references", []):
            if ref.get("source") not in sources or ref.get("relation") not in RELATIONS or not ref.get("note"):
                errors.append(f"{cid}: invalid source relationship {ref}")
        for name in c.get("files", []):
            if name in owners:
                errors.append(f"{name}: duplicate ownership ({owners[name]}, {cid})")
            owners[name] = cid
            path = local_path(root, name)
            if not path.is_file():
                errors.append(f"{cid}: missing file {name}")
        for item in c.get("entrypoints", []):
            name, symbol = item["file"], item["symbol"]
            path = local_path(root, name)
            if name not in c["files"] or not path.is_file() or symbol not in symbols(path):
                errors.append(f"{cid}: missing/foreign Python entrypoint {name}:{symbol}")
        for evidence in c.get("evidence", []):
            if not local_path(root, evidence).is_file():
                errors.append(f"{cid}: missing evidence {evidence}")
        for dependency in c.get("depends_on", []):
            if dependency not in ids or dependency == cid:
                errors.append(f"{cid}: invalid dependency {dependency}")
    actual = discover(root)
    for name in sorted(actual - owners.keys()):
        errors.append(f"Unclassified file: {name}")
    for name in sorted(owners.keys() - actual):
        errors.append(f"Classified file outside inventory scope or deleted: {name}")
    receipts = inventory.get("files", {})
    for name in sorted(actual | receipts.keys()):
        receipt = receipts.get(name)
        if name not in actual:
            errors.append(f"Deleted file still in review receipts: {name}")
        elif receipt is None:
            errors.append(f"No review receipt: {name}")
        else:
            if receipt.get("component") != owners.get(name):
                errors.append(f"Owner changed; review required: {name}")
            if not re.fullmatch(r"[0-9a-f]{40}", receipt.get("reviewed_revision", "")):
                errors.append(f"Invalid reviewed revision: {name}")
            if not re.fullmatch(r"[0-9a-f]{64}", receipt.get("sha256", "")):
                errors.append(f"Invalid digest: {name}")
            elif check_digests and receipt["sha256"] != digest(root / name):
                errors.append(f"Source changed; review {owners.get(name, 'unclassified')}: {name}")
    # Dependencies describe conceptual inputs, not every Python import.
    graph = {c["id"]: c.get("depends_on", []) for c in components}
    visited, active = set(), set()

    def visit(cid):
        if cid in active:
            errors.append(f"Dependency cycle at {cid}")
            return
        if cid in visited or cid not in graph:
            return
        active.add(cid)
        for dependency in graph[cid]:
            visit(dependency)
        active.remove(cid)
        visited.add(cid)
    for cid in graph:
        visit(cid)
    return errors


def render(root: Path, catalogue: dict, inventory: dict) -> dict[str, str]:
    components = catalogue["components"]
    lines = ["# Algorithm and system catalogue", "", "Generated by `python scripts/check_provenance.py --render`. Edit `catalogue.json`.",
             "", f"Audit baseline: `{catalogue.get('baseline_revision', 'fixture / unspecified')}`. Per-file working-tree content receipts are in `inventory.json`.",
             "", "Traceability review is not independent peer review or a correctness certificate. Evidence links identify existing material; they do not assert tests passed at this revision.", "",
             "| Component | Basis | Runtime |", "| --- | --- | --- |"]
    for c in components:
        lines.append(f"| [{c['title']}](#{c['id']}) | {c['basis']} | {c['runtime']} |")
    for c in components:
        lines += ["", f"<a id=\"{c['id']}\"></a>", "", f"## {c['title']}", "", c["summary"], "",
                  f"**Classification:** {c['basis']}; **wiring:** {c['runtime']}.", "",
                  f"**Historical lineage:** {c['lineage']}", "", f"**Implementation differences:** {c['differences']}", "",
                  f"**Assumptions:** {c['assumptions']}", "", f"**Remaining evidence:** {c['gaps']}", ""]
        for item in c.get("entrypoints", []):
            number = symbols(root / item["file"])[item["symbol"]]
            lines.append(f"- Code: [`{item['symbol']}`](../../{item['file']}#L{number})")
        for ref in c.get("references", []):
            lines.append(f"- Reading: [{ref['source']}](sources.md#{ref['source']}) ({ref['relation']}): {ref['note']}")
        if not c.get("references"):
            lines.append("- Reading: no specific research derivation identified; project design/engineering record.")
        for name in c.get("evidence", []):
            lines.append(f"- Existing evidence: [{name}](../../{name})")
        if c.get("depends_on"):
            lines.append("- Conceptual inputs: " + ", ".join(f"[{d}](#{d})" for d in c["depends_on"]))
        lines.append("- Files: " + ", ".join(f"[`{name}`](../../{name})" for name in c["files"]))
    index = ["# Complete in-scope file and Python symbol index", "", "Generated; file ownership is explicit in `catalogue.json`. Python classes and their methods and top-level functions are indexed using AST without importing the runtime. Nested local functions and non-Python symbols are not individually indexed; their entire files are hashed.", "",
             f"{len(inventory['files'])} files. Digests normalize CRLF to LF and preserve every other byte. Tests, fixtures, manifests, and UI files are classified as such, not counted as research algorithms.", ""]
    for c in components:
        index += [f"## {c['title']}", ""]
        for name in c["files"]:
            index += [f"### [{name}](../../{name})", "", f"Owner: [{c['id']}](catalogue.md#{c['id']}).", ""]
            for symbol, number in symbols(root / name).items():
                index.append(f"- [`{symbol}`](../../{name}#L{number})")
            index.append("")
    sources = ["# Primary sources and reading notes", "", f"Audit date: {catalogue.get('audit_date', 'see individual records')}. This is a targeted technique audit, not a systematic literature review. A book, standard, model card, software manual, or arXiv report is labeled separately from a reviewed conference/journal paper. A related paper does not establish historical authorship or correctness of Argus code.", ""]
    for key, s in catalogue["sources"].items():
        sources += [f"<a id=\"{key}\"></a>", "", f"## {key}: {s['title']}", "",
                    f"{s['authors']} ({s['year']}). {s['kind']}. **Peer-reviewed paper:** {'yes' if s['peer_reviewed'] else 'not established / not applicable'}." , "",
                    f"[Primary source]({s['url']}).", "", f"**Read for:** {s['read']}", "",
                    f"**Verification:** {s['verification']} Checked {s['verified_on']}.", ""]
    return {"catalogue.md": "\n".join(lines).rstrip() + "\n", "code-index.md": "\n".join(index).rstrip() + "\n",
            "sources.md": "\n".join(sources).rstrip() + "\n"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check schema, coverage, source digests, symbols, evidence, and generated docs (default)")
    parser.add_argument("--render", action="store_true", help="Regenerate Markdown after a successful inventory check")
    parser.add_argument("--file", help="Show the catalogue record owning a repository-relative file")
    parser.add_argument("--record-review", action="append", metavar="COMPONENT", help="Record current file digests for an explicitly reviewed component; repeatable")
    parser.add_argument("--reviewed-revision", help="Full Git commit reviewed before recording current working-tree content")
    args = parser.parse_args(argv)
    catalogue = read_json(ROOT / DIRECTORY / "catalogue.json")
    path = ROOT / DIRECTORY / "inventory.json"
    inventory = read_json(path) if path.exists() else {"schema_version": 1, "files": {}}
    if args.file:
        matched = [c for c in catalogue["components"] if args.file.replace("\\", "/") in c["files"]]
        print(json.dumps(matched, indent=2, ensure_ascii=False))
        return 0 if matched else 1
    if args.record_review:
        revision = args.reviewed_revision or ""
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            parser.error("--record-review requires --reviewed-revision with a full Git commit")
        subprocess.run(["git", "cat-file", "-e", revision + "^{commit}"], cwd=ROOT, check=True, capture_output=True)
        selected = set(args.record_review)
        known = {c["id"] for c in catalogue["components"]}
        if selected - known:
            parser.error("Unknown components: " + ", ".join(sorted(selected - known)))
        # No blanket acknowledge mode. The user explicitly selects reviewed components.
        updated = dict(inventory["files"])
        for c in catalogue["components"]:
            if c["id"] in selected:
                updated = {name: receipt for name, receipt in updated.items() if receipt["component"] != c["id"]}
                for name in c["files"]:
                    updated[name] = {"component": c["id"], "sha256": digest(local_path(ROOT, name)), "reviewed_revision": revision}
        inventory = {"schema_version": 1, "files": dict(sorted(updated.items()))}
        errors = validate(ROOT, catalogue, inventory)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 1
        dump_json(path, inventory)
        print("Recorded traceability review; no scientific approval or test result is implied.")
    errors = validate(ROOT, catalogue, inventory)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    documents = render(ROOT, catalogue, inventory)
    for name, content in documents.items():
        target = ROOT / DIRECTORY / name
        if args.render:
            target.write_text(content, encoding="utf-8", newline="\n")
        elif not target.exists() or target.read_text(encoding="utf-8") != content:
            errors.append(f"Generated documentation stale: {target.relative_to(ROOT).as_posix()} (run --render)")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Provenance OK: {len(catalogue['components'])} components, {len(inventory['files'])} files, {len(catalogue['sources'])} primary sources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
