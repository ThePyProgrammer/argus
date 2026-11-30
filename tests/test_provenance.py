"""Exercise provenance failures without importing robotics or running simulation."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import io
from pathlib import Path
import shutil
import unittest
from unittest.mock import patch
from uuid import uuid4

from scripts import check_provenance as provenance


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        # Avoid pytest's shared temp/cache and heavyweight repository conftest.
        self.test_root = (Path(__file__).resolve().parents[1] / "outputs/provenance-tests").resolve()
        self.root = self.test_root / ("case-" + uuid4().hex)
        self.root.mkdir(parents=True)
        self.addCleanup(self.cleanup)
        (self.root / "src").mkdir()
        (self.root / "docs/provenance").mkdir(parents=True)
        (self.root / "src/method.py").write_text("def estimate():\n    return 1\n", encoding="utf-8")
        (self.root / "src/helper.py").write_text("class Helper:\n    def run(self):\n        return 2\n", encoding="utf-8")
        self.catalogue = {
            "schema_version": 1,
            "sources": {"source": {
                "title": "Fixture source", "authors": "Fixture author", "year": "2000",
                "kind": "documentation", "peer_reviewed": False, "url": "https://example.org/method",
                "read": "Fixture", "verified_on": "2026-11-30", "verification": "Fixture only",
            }},
            "components": [self.component("method", "src/method.py", "estimate"),
                           self.component("helper", "src/helper.py", "Helper.run")],
        }
        self.inventory = {"schema_version": 1, "files": {
            name: {"component": c["id"], "sha256": provenance.digest(self.root / name),
                   "reviewed_revision": "a" * 40}
            for c in self.catalogue["components"] for name in c["files"]
        }}

    def cleanup(self):
        target = self.root.resolve()
        if target == self.test_root or not target.is_relative_to(self.test_root):
            raise ValueError("Refusing to remove a test directory outside the intended workspace")
        shutil.rmtree(target)

    @staticmethod
    def component(cid, name, symbol):
        return {"id": cid, "title": cid, "basis": "standard", "runtime": "offline",
                "summary": "Fixture method", "lineage": "Fixture", "differences": "Fixture",
                "assumptions": "Fixture", "gaps": "Fixture", "files": [name],
                "entrypoints": [{"file": name, "symbol": symbol}], "evidence": [], "depends_on": [],
                "references": [{"source": "source", "relation": "implements", "note": "Fixture"}]}

    def errors(self):
        return provenance.validate(self.root, self.catalogue, self.inventory)

    def save(self):
        provenance.dump_json(self.root / "docs/provenance/catalogue.json", self.catalogue)
        provenance.dump_json(self.root / "docs/provenance/inventory.json", self.inventory)

    def test_valid_inventory_and_methods(self):
        self.assertEqual([], self.errors())
        self.assertIn("Helper.run", provenance.symbols(self.root / "src/helper.py"))

    def test_numerical_change_with_same_symbol_requires_review(self):
        (self.root / "src/method.py").write_text("def estimate():\n    return 3\n", encoding="utf-8")
        self.assertTrue(any("Source changed; review method" in e for e in self.errors()))

    def test_new_file_is_not_silently_owned_by_directory(self):
        (self.root / "src/new_method.py").write_text("def new_method(): pass\n", encoding="utf-8")
        errors = self.errors()
        self.assertIn("Unclassified file: src/new_method.py", errors)
        self.assertIn("No review receipt: src/new_method.py", errors)

    def test_cpp_and_workflow_changes_are_in_scope(self):
        (self.root / "extern").mkdir()
        (self.root / "extern/new.cpp").write_text("int method() { return 0; }", encoding="utf-8")
        (self.root / ".github/workflows").mkdir(parents=True)
        (self.root / ".github/workflows/check.yml").write_text("name: fixture", encoding="utf-8")
        self.assertIn("Unclassified file: extern/new.cpp", self.errors())
        self.assertIn("Unclassified file: .github/workflows/check.yml", self.errors())

    def test_deleted_file_and_receipt_are_reported(self):
        (self.root / "src/helper.py").unlink()
        errors = self.errors()
        self.assertTrue(any("missing file src/helper.py" in e for e in errors))
        self.assertIn("Deleted file still in review receipts: src/helper.py", errors)

    def test_missing_evidence_is_reported(self):
        self.catalogue["components"][0]["evidence"] = ["docs/missing.md"]
        self.assertIn("method: missing evidence docs/missing.md", self.errors())

    def test_missing_symbol_is_reported_even_with_fresh_digest(self):
        self.catalogue["components"][0]["entrypoints"][0]["symbol"] = "invented"
        self.assertTrue(any("missing/foreign Python entrypoint" in e for e in self.errors()))

    def test_missing_and_misclassified_sources_are_reported(self):
        del self.catalogue["sources"]["source"]["peer_reviewed"]
        self.assertIn("source: explicit peer_reviewed boolean required", self.errors())
        self.catalogue["components"][0]["references"][0]["source"] = "invented"
        self.assertTrue(any("invalid source relationship" in e for e in self.errors()))

    def test_duplicate_owner_and_reassignment_require_review(self):
        self.catalogue["components"][1]["files"].append("src/method.py")
        errors = self.errors()
        self.assertTrue(any("duplicate ownership" in e for e in errors))
        self.assertIn("Owner changed; review required: src/method.py", errors)

    def test_dependency_cycle_is_reported(self):
        self.catalogue["components"][0]["depends_on"] = ["helper"]
        self.catalogue["components"][1]["depends_on"] = ["method"]
        self.assertTrue(any("Dependency cycle" in e for e in self.errors()))

    def test_line_endings_do_not_create_false_drift(self):
        path = self.root / "src/method.py"
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        self.assertEqual([], self.errors())

    def test_repository_path_escape_is_rejected(self):
        for name in ("../outside.py", "src\\method.py", str(self.root / "src/method.py")):
            with self.subTest(name=name), self.assertRaises(ValueError):
                provenance.local_path(self.root, name)

    def test_render_is_deterministic_and_keeps_unknown_publication_explicit(self):
        before = deepcopy(self.catalogue)
        first = provenance.render(self.root, self.catalogue, self.inventory)
        self.assertEqual(first, provenance.render(self.root, self.catalogue, self.inventory))
        self.assertEqual(before, self.catalogue)
        self.assertIn("not established / not applicable", first["sources.md"])
        self.assertIn("Helper.run", first["code-index.md"])

    def test_render_and_check_cannot_refresh_stale_source(self):
        self.save()
        with patch.object(provenance, "ROOT", self.root), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(0, provenance.main(["--render"]))
            self.assertEqual(0, provenance.main(["--check"]))
            path = self.root / "src/method.py"
            path.write_text("def estimate(): return 99\n", encoding="utf-8")
            self.assertEqual(1, provenance.main(["--render"]))
            self.assertEqual(1, provenance.main(["--check"]))
        saved = provenance.read_json(self.root / "docs/provenance/inventory.json")
        self.assertEqual(self.inventory, saved)

    def test_generated_documentation_drift_is_reported(self):
        self.save()
        output = io.StringIO()
        with patch.object(provenance, "ROOT", self.root), redirect_stdout(io.StringIO()), redirect_stderr(output):
            self.assertEqual(0, provenance.main(["--render"]))
            (self.root / "docs/provenance/catalogue.md").write_text("stale", encoding="utf-8")
            self.assertEqual(1, provenance.main(["--check"]))
        self.assertIn("Generated documentation stale", output.getvalue())

    def test_review_updates_only_explicitly_selected_component(self):
        self.save()
        (self.root / "src/method.py").write_text("def estimate(): return 99\n", encoding="utf-8")
        revision = "b" * 40
        with patch.object(provenance, "ROOT", self.root), patch.object(provenance.subprocess, "run"), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(0, provenance.main(["--record-review", "method", "--reviewed-revision", revision, "--render"]))
        saved = provenance.read_json(self.root / "docs/provenance/inventory.json")
        self.assertEqual(revision, saved["files"]["src/method.py"]["reviewed_revision"])
        self.assertEqual(self.inventory["files"]["src/helper.py"], saved["files"]["src/helper.py"])


if __name__ == "__main__":
    unittest.main()
