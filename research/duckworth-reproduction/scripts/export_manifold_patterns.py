"""Export unlabeled graphlet prototypes for the confirmed-manifold candidate."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import extract_clip, extraction_signature
from duckworth.learning import source_tfidf
from qsrlib.qsrlib import QSRlib
from qsrlib_qstag.utils import graph_hash


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def main():
    config, objects = read("configs/author_2017.json"), read("raw/objects.json")["objects"]
    signature = extraction_signature(config, objects)
    output = ROOT / "outputs" / "graphlet_manifold_confirmation_v7"
    with np.load(ROOT / "outputs" / "author_2017" / "features.npz") as saved:
        clips, counts, words = saved["clip_ids"].tolist(), saved["counts"], saved["words"]
    keep = np.count_nonzero(counts, axis=0) >= config["minimum_document_frequency"]
    counts, words = counts[:, keep], words[keep]
    weighted = source_tfidf(counts)
    weighted /= np.linalg.norm(weighted, axis=1, keepdims=True)
    with np.load(output / "batch_0" / "partition_local_word_graph.npz") as saved:
        assignments = saved["assignments"]
    with np.load(output / "geometry.npz") as saved:
        affinity = saved["affinity"]
    clusters, targets = [], set()
    for cluster in np.unique(assignments):
        members = np.flatnonzero(assignments == cluster)
        representative = members[np.argmax(affinity[np.ix_(members, members)].sum(axis=1))]
        profile = weighted[members].mean(axis=0)
        top = np.argsort(-profile, kind="stable")[:3]
        targets.update(words[top].tolist())
        clusters.append({"cluster": int(cluster), "size": len(members), "representative_clip": clips[representative],
                         "member_clips": [clips[index] for index in members],
                         "top_graphwords": [{"word": words[index].item(), "mean_normalized_source_tfidf": float(profile[index]),
                                             "document_frequency_in_cluster": int(np.count_nonzero(counts[members, index])),
                                             "document_frequency_in_original_cohort": int(np.count_nonzero(counts[:, index]))}
                                            for index in top]})
    cache = ROOT / "cache" / config["name"] / signature[:16]
    available = {clip: read(cache / f"{clip}.json") for clip in clips}
    graphs, rebuilt = {}, []
    original = QSRlib.request_qsrs
    def capture(self, *args, **kwargs):
        response = original(self, *args, **kwargs)
        for key, graph in response.qstag.graphlets.graphlets.items():
            word = str(key)
            if word not in targets or word in graphs:
                continue
            if str(graph_hash(graph)) != word:
                raise ValueError("Source graph hash changed during interpretation")
            graphs[word] = {"vertices": [{"index": vertex.index, "type": vertex["node_type"], "name": vertex["name"]} for vertex in graph.vs],
                            "edges": graph.get_edgelist(), "directed": graph.is_directed(), "hash_verified": True}
        return response
    QSRlib.request_qsrs = capture
    try:
        while targets - graphs.keys():
            missing = targets - graphs.keys()
            clip = max(clips, key=lambda item: len(missing & available[item]["histogram"].keys()))
            if not missing & available[clip]["histogram"].keys():
                raise ValueError("A prototype is absent from original observations")
            observed = extract_clip(ROOT / "raw" / "text" / clip, objects, config)
            if observed["histogram"] != available[clip]["histogram"]:
                raise ValueError("Interpretation changed the complete source histogram")
            rebuilt.append(clip)
            print(f"Recovered manifold prototype graphs {len(graphs)}/{len(targets)}", flush=True)
    finally:
        QSRlib.request_qsrs = original
    result = {"clusters": clusters, "graphs": graphs, "labels_used": False,
              "all_original_clip_assignments_covered": sum(cluster["size"] for cluster in clusters) == 493,
              "original_source_histograms_exact_during_graph_inspection": True,
              "original_clips_freshly_rebuilt_for_interpretation": rebuilt,
              "source_extraction_signature": signature,
              "export_implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "activity_names_not_assigned_from_ground_truth_during_learning": True}
    (output / "inspectable_patterns.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"clusters": len(clusters), "cluster_sizes": [cluster["size"] for cluster in clusters],
                      "distinct_prototype_graphs": len(graphs), "source_clips_rebuilt": rebuilt, "labels_used": False}, indent=2), flush=True)


if __name__ == "__main__":
    main()
