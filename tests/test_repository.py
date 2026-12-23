import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "protein_a_ht_column_design-v2.ipynb"


class RepositoryTests(unittest.TestCase):
    def test_notebook_basic_structure(self):
        """Inspect structure only; do not execute or validate scientific outputs."""
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        self.assertEqual(notebook["nbformat"], 4)
        self.assertEqual(notebook["metadata"]["kernelspec"]["language"], "python")
        self.assertGreater(len(notebook["cells"]), 0)
        for cell in notebook["cells"]:
            self.assertIn(cell["cell_type"], ("code", "markdown", "raw"))
            self.assertIsInstance(cell["source"], (str, list))
            if cell["cell_type"] == "code":
                self.assertIsInstance(cell["outputs"], list)
                self.assertIn("execution_count", cell)

    def test_documentation_has_real_repository_links(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("YOUR_USERNAME", readme)
        self.assertNotIn("YOUR_REPO", readme)
        self.assertIn("christophergaughan/ProteinA-Column-Chromatography-Scale-up", readme)

    def test_local_readme_links_exist(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\(([^)]+)\)", readme)
        for link in links:
            if "://" not in link and not link.startswith("#"):
                with self.subTest(link=link):
                    self.assertTrue((ROOT / link.split("#")[0]).exists())

    def test_notebook_dependency_group_is_documented(self):
        requirements = (ROOT / "requirements-notebooks.txt").read_text(encoding="utf-8")
        self.assertIn("-e .[notebooks]", requirements)


if __name__ == "__main__":
    unittest.main()
