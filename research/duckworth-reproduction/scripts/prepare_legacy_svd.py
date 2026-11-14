"""Mechanically extract the BSD-licensed scikit-learn 0.17.1 SVD dependency."""

import ast
import hashlib
import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://raw.githubusercontent.com/scikit-learn/scikit-learn/0.17.1/"
FUNCTIONS = ("safe_sparse_dot", "randomized_range_finder", "randomized_svd", "svd_flip")


def main():
    destination = ROOT / "vendor" / "sklearn_0171"
    if destination.exists():
        raise SystemExit("Legacy vendor tree already exists; preserve recorded evidence")
    response = requests.get(BASE + "sklearn/utils/extmath.py", timeout=30)
    response.raise_for_status()
    license_response = requests.get(BASE + "COPYING", timeout=30)
    license_response.raise_for_status()
    source = response.text
    tree = ast.parse(source)
    extracted = {node.name: ast.get_source_segment(source, node) for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS}
    if set(extracted) != set(FUNCTIONS):
        raise ValueError("Upstream function inventory changed")
    prefix = ("\"\"\"Mechanically extracted BSD scikit-learn 0.17.1 functions; see provenance.json.\"\"\"\n"
              + "\n".join(source.splitlines()[3:12]) + "\n\n"
              "import numpy as np\nfrom scipy import linalg\nfrom scipy.sparse import issparse\n"
              "from sklearn.utils import check_random_state\nfast_dot = np.dot\n\n")
    converted = prefix + "\n\n".join(extracted[name].replace("xrange(", "range(") for name in FUNCTIONS) + "\n"
    destination.mkdir(parents=True)
    (destination / "original_extmath.py").write_bytes(response.content)
    (destination / "COPYING").write_bytes(license_response.content)
    file = destination / "legacy_extmath.py"
    file.write_text(converted, encoding="utf-8", newline="\n")
    manifest = {"source_url": response.url, "tag": "0.17.1", "license": "BSD-3-Clause",
                "source_sha256": hashlib.sha256(response.content).hexdigest(),
                "port_sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
                "functions": list(FUNCTIONS),
                "mechanical_changes": ["Extract only named functions", "xrange to range",
                                       "Use numpy.dot for source fast_dot on numpy >= 1.7.2",
                                       "Import unchanged RandomState helper from installed sklearn"],
                "author_actual_sklearn_version_confirmed": False,
                "a_fourth_baseline_paper": False, "a_research_improvement": False}
    (destination / "provenance.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
