"""Inventory research artifacts and inspect source/document contents for cleanup."""

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".deps"}
OFFICE_NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
             "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
TEXT_SUFFIXES = {".md", ".py", ".ps1", ".mjs", ".js", ".toml"}


def sha256(path):
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def office_text(path):
    with zipfile.ZipFile(path) as archive:
        if path.suffix.lower() == ".docx":
            names = ["word/document.xml"]
            tag = "w:t"
        else:
            names = sorted((name for name in archive.namelist()
                            if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)),
                           key=lambda name: int(re.search(r"slide(\d+)", name)[1]))
            tag = "a:t"
        return "\n\n".join(f"[{name}]\n" + "\n".join(
            node.text or "" for node in ET.fromstring(archive.read(name)).findall(f".//{tag}", OFFICE_NS)
        ) for name in names), len(names)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="before_cleanup")
    args = parser.parse_args()
    out = ROOT / "_audit" / args.name
    out.mkdir(parents=True, exist_ok=True)
    extracted = out / "document_text"
    extracted.mkdir(exist_ok=True)
    inventory, documents, syntax, skipped, errors = [], [], [], [], []
    sizes, counts, duplicates = Counter(), Counter(), defaultdict(list)
    for directory, dirs, files in os.walk(ROOT):
        parent = Path(directory)
        excluded = [name for name in dirs if name in SKIP_DIRS or name.startswith(".venv")
                    or (parent == ROOT and name == "_audit") or (parent / name).is_symlink()]
        skipped.extend(str((parent / name).relative_to(ROOT)).replace("\\", "/") for name in excluded)
        dirs[:] = [name for name in dirs if name not in excluded]
        for name in files:
            path = parent / name
            relative = path.relative_to(ROOT).as_posix()
            try:
                size = path.stat().st_size
                section = relative.split("/")[0]
                sizes[section] += size
                counts[section] += 1
                record = {"path": relative, "bytes": size}
                parts = path.relative_to(ROOT).parts
                owned = not any(part in {"reference", "vendor", "sources", "build", "portability_checks"} for part in parts)
                candidate = path.suffix.lower() in TEXT_SUFFIXES | {".pptx", ".docx", ".pdf"}
                if candidate and owned:
                    record["sha256"] = sha256(path)
                    duplicates[record["sha256"]].append(relative)
                    if path.suffix.lower() == ".py":
                        try:
                            tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=relative)
                            imports = sorted({node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)} |
                                             {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names})
                            definitions = [node.name for node in tree.body if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
                            syntax.append({"path": relative, "valid": True, "imports": imports, "definitions": definitions})
                        except (SyntaxError, UnicodeError) as error:
                            syntax.append({"path": relative, "valid": False, "error": str(error)})
                    if path.suffix.lower() in {".md", ".pptx", ".docx", ".pdf"}:
                        if path.suffix.lower() in {".pptx", ".docx"}:
                            content, units = office_text(path)
                        elif path.suffix.lower() == ".pdf":
                            from pypdf import PdfReader
                            reader = PdfReader(path)
                            units = len(reader.pages)
                            content = "\n\n".join(f"[PDF page {i + 1}]\n{page.extract_text() or ''}"
                                                  for i, page in enumerate(reader.pages))
                        else:
                            content = path.read_text(encoding="utf-8-sig")
                            units = None
                        destination = extracted / (relative.replace("/", "__") + ".txt")
                        destination.write_text(content, encoding="utf-8")
                        documents.append({**record, "units": units, "text_characters": len(content),
                                          "extracted": destination.relative_to(ROOT).as_posix(),
                                          "headings": re.findall(r"^#{1,4} .+$", content, re.MULTILINE),
                                          "scope_terms": {term: len(re.findall(term, content, re.IGNORECASE))
                                                          for term in ["DVSM", "MG-PrefixSpan", "FPAM", "Duckworth", "LP-Mine", "0[.,]8743", "0[.,]69794"]}})
                inventory.append(record)
            except Exception as error:
                errors.append({"path": relative, "error": str(error)})
    summary = {"root": str(ROOT), "files": len(inventory), "bytes": sum(sizes.values()),
               "sections": [{"path": key, "files": counts[key], "bytes": sizes[key]} for key in sorted(sizes)],
               "owned_python_files": len(syntax), "syntax_failures": [item for item in syntax if not item["valid"]],
               "documents_inspected": len(documents), "duplicate_groups": [value for value in duplicates.values() if len(value) > 1],
               "excluded_directories": skipped, "errors": errors,
               "scope": "All file names/sizes outside explicit environment/reference exclusions; full text of owned documents; AST of owned Python. AST validity is not a correctness proof."}
    for name, value in [("inventory.json", inventory), ("documents.json", documents), ("python_index.json", syntax), ("summary.json", summary)]:
        (out / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in summary.items() if key not in {"excluded_directories", "duplicate_groups"}}, ensure_ascii=False))
    print(f"Duplicate groups: {len(summary['duplicate_groups'])}")


if __name__ == "__main__":
    main()
