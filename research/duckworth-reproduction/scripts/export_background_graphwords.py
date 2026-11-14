"""Recover inspectable source graphs without labels or changing frozen extraction."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import extract_clip, extraction_signature
from qsrlib.qsrlib import QSRlib
from qsrlib_qstag.utils import graph_hash


def main():
    config = _layout_json.loads((ROOT / "configs" / "author_2017.json").read_text())
    objects = _layout_json.loads((ROOT / "raw" / "objects.json").read_text())["objects"]
    signature = extraction_signature(config, objects)
    with np.load(ROOT / "outputs" / "author_2017" / "features.npz") as saved:
        clips, counts, words = saved["clip_ids"].tolist(), saved["counts"], saved["words"]
    kept = np.count_nonzero(counts, axis=0) >= config["minimum_document_frequency"]
    counts, words = counts[:, kept], words[kept]
    output = ROOT / "outputs" / "foreground_background_v3"
    betas = []
    for seed in range(50, 60):
        with np.load(output / "background_ubiquity" / f"seed_{seed}.npz") as saved:
            betas.append(saved["full_topic_words"][-1])
    background = np.mean(betas, axis=0)
    top = np.argsort(-background, kind="stable")[:12]
    with np.load(output / "background_ubiquity" / "seed_50.npz") as saved:
        foreground = saved["topic_words"]
    topic_tops = [np.argsort(-row, kind="stable")[:3] for row in foreground]
    targets = set(words[np.concatenate([top, *topic_tops])].tolist())
    graphs, rebuilt = {}, []
    cache = ROOT / "cache" / config["name"] / signature[:16]
    available = {clip: _layout_json.loads((cache / f"{clip}.json").read_text()) for clip in clips}
    original = QSRlib.request_qsrs

    def capture(self, *args, **kwargs):
        response = original(self, *args, **kwargs)
        for key, graph in response.qstag.graphlets.graphlets.items():
            word = str(key)
            if word not in targets or word in graphs:
                continue
            if str(graph_hash(graph)) != word:
                raise ValueError("Graphword does not match its original source graph")
            vertices = [{"index": vertex.index, "type": vertex["node_type"], "name": vertex["name"]}
                        for vertex in graph.vs]
            graphs[word] = {"vertices": vertices, "edges": graph.get_edgelist(),
                            "directed": graph.is_directed(), "hash_verified": True}
        return response

    QSRlib.request_qsrs = capture
    try:
        while targets - graphs.keys():
            missing = targets - graphs.keys()
            clip = max(clips, key=lambda clip: len(missing & available[clip]["histogram"].keys()))
            if not missing & available[clip]["histogram"].keys():
                raise ValueError("Cannot recover an original target graphword")
            extracted = extract_clip(ROOT / "raw" / "text" / clip, objects, config)
            if extracted["histogram"] != available[clip]["histogram"]:
                raise ValueError("Graph inspection changed the source histogram")
            rebuilt.append(clip)
            print(f"Recovered graphs {len(graphs)}/{len(targets)} from original {clip}", flush=True)
    finally:
        QSRlib.request_qsrs = original
    def record(index, probability):
        word = words[index].item()
        return {"word": word, "probability": float(probability),
                "document_frequency": int(np.count_nonzero(counts[:, index])),
                "corpus_occurrences": int(counts[:, index].sum()), "graph": graphs[word]}
    result = {"source_extraction_signature": signature, "labels_used": False,
              "background_top_12_from_average_of_all_10_registered_runs": [record(index, background[index]) for index in top],
              "foreground_seed_50_fixed_not_best_run": [[record(index, foreground[topic, index]) for index in indices]
                                                       for topic, indices in enumerate(topic_tops)],
              "source_clips_rebuilt": rebuilt, "all_inspected_histograms_exact": True,
              "all_graph_hashes_verified": True,
              "object_ids_are_not_automatically_named_activity_labels": True,
              "semantic_hypothesis_not_established_by_commonness_alone": True}
    (output / "inspectable_graphwords.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"graphs": len(graphs), "source_clips_rebuilt": rebuilt}, indent=2), flush=True)


if __name__ == "__main__":
    main()
