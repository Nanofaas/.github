import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import scope


class ScopeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.save("docs/a.md", "[ok](../README.md)")
        self.save("README.md", "Home")
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=test", "-c",
                                        "user.email=test@example.com", *args],
                                       cwd=self.root, text=True).strip()

    def save(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "test")
        return self.git("rev-parse", "HEAD")

    def check(self, base=None):
        return scope.classify(self.root, self.base if base is None else base, {"docs/input.md"})

    def test_scopes(self):
        for base in ["", "missing", self.base, "0" * 40]:
            self.assertEqual(self.check(base), "full")
        self.save("README.md", "[doc](docs/a.md#intro)")
        self.commit()
        self.assertEqual(self.check(), "docs")
        for path in ["docs/input.md", "docs/examples/run.md", "docs/test.yaml", "src/code.py"]:
            self.save(path, "example")
            self.commit()
            self.assertNotEqual(self.check(), "docs")
            self.base = self.git("rev-parse", "HEAD")

    def test_cross_owner_rename_and_deletion(self):
        self.save("other.txt", "move")
        old = self.commit()
        self.git("mv", "other.txt", "docs/new name.md")
        moved = self.commit()
        self.assertEqual(self.check(old), "run")
        self.git("rm", "docs/new name.md")
        self.commit()
        self.assertEqual(self.check(moved), "docs")

    def test_broken_relative_reference_in_mixed_change_fails(self):
        self.save("docs/a.md", "[broken](lost.md)")
        self.save("code.rs", "fn main() {}")
        self.commit()
        with self.assertRaisesRegex(ValueError, "lost.md"):
            self.check()

    def test_only_same_repository_workflow_tree_and_base_can_be_reused(self):
        merge, head = "b" * 40, "c" * 40
        tree = self.git("rev-parse", "HEAD^{tree}")
        run = dict(event="pull_request", conclusion="success", head_sha=head,
                   display_title="CI " + merge, path=".github/workflows/ci.yml",
                   head_repository={"full_name": "Nanofaas/test"})
        commit = dict(tree={"sha": tree}, parents=[{"sha": self.base}, {"sha": head}])
        def reused(candidate, evidence=commit):
            with patch.object(scope, "api", side_effect=[{"workflow_runs": [candidate]}, evidence]):
                return scope.verified("Nanofaas/test", "ci.yml", self.base, tree)
        self.assertTrue(reused(run))
        for change in [dict(event="push"), dict(conclusion="cancelled"), dict(conclusion="failure"),
                       dict(head_repository=None), dict(head_repository={"full_name": "fork/test"}),
                       dict(display_title="arbitrary"), dict(path="release.yml"), dict(head_sha=merge)]:
            self.assertFalse(reused({**run, **change}))
        for change in [dict(tree={"sha": head}), dict(parents=[]),
                       dict(parents=[{"sha": head}, {"sha": head}])]:
            self.assertFalse(reused(run, {**commit, **change}))
        with patch.object(scope, "api", side_effect=OSError):
            self.assertFalse(scope.verified("Nanofaas/test", "ci.yml", self.base, tree))
