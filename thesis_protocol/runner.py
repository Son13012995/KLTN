"""Read-only historical replay and isolated fresh experiment execution."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime
from statistics import mean, stdev
import argparse
import csv
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import platform
import subprocess
import sys
import time

EXPECTED = {"numpy": "2.3.5", "scipy": "1.18.1", "scikit-learn": "1.9.1", "numba": "0.68.0", "lda": "3.0.2", "joblib": "1.6.0"}
MAIN = "map_joint_spectral_r1"
SELECTED = ["source_gibbs", MAIN, "map_joint_spectral", "map_overlap_spectral_r1", "map_duration_spectral_r1", "spectral_native", "pam_l2"]
SECTIONS = ["quick", "all", "scores", "topic", "ablation", "days", "failure", "segments", "nested", "convergence", "query", "tests", "integrity"]


def read(path):
    return _layout_json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(2**20), b""):
            digest.update(block)
    return digest.hexdigest()


def save_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def save_csv(path, rows):
    rows = list(rows)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8-sig")
        return
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


class Protocol:
    def __init__(self, root, output):
        self.root = root
        self.study = root / "research/trig-lda"
        self.historic = self.study / "outputs/v1"
        self.output = output
        self.events = []
        self.sources = {}
        self._data = None
        self._loaded = False

    def source(self, path, expected=None):
        path = Path(path)
        if not path.is_file():
            raise FileNotFoundError(f"Thiếu tệp nguồn: {path}. Khôi phục từ bản dự án gốc trước khi chạy phần này.")
        actual = sha(path)
        if expected is not None and actual != expected:
            raise ValueError(f"Tệp nguồn khác bản đã khóa: {path}. Không ghi đè registration để bỏ qua kiểm tra.")
        key=str(path.relative_to(self.root))
        if key in self.sources and self.sources[key]!=actual:
            raise ValueError(f"Nguồn thay đổi trong lúc đang chạy: {path}. Hãy kết thúc chỉnh sửa rồi chạy lại.")
        self.sources[key] = actual
        return path

    def load_runtime(self):
        if self._loaded:
            return
        for key in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
            os.environ[key] = "1"
        os.environ["NUMBA_CACHE_DIR"] = str(self.root / "thesis_protocol/_cache/numba")
        # Preload from the independent environment BEFORE historical common.py
        # inserts its old _runtime path. Submodules then resolve through each
        # already-loaded package's __path__, rather than the copied environment.
        import numpy as np
        import scipy
        import sklearn
        import numba
        import llvmlite
        import lda
        import joblib
        import igraph
        import texttable
        import yaml
        import threadpoolctl
        from sklearn import metrics
        from threadpoolctl import threadpool_limits
        modules = [np, scipy, sklearn, numba, llvmlite, lda, joblib, igraph, texttable, yaml, threadpoolctl]
        self.runtime_modules = {module.__name__: str(module.__file__) for module in modules}
        sys.path.insert(0, str(self.study))
        import gt_common
        import gt_core
        self.c, self.core, self.np, self.joblib = gt_common, gt_core, np, joblib
        self.metrics, self.threadpool_limits = metrics, threadpool_limits
        self._loaded = True

    def record_loaded_sources(self):
        for name in ["CHAY_THUC_NGHIEM.py", "thesis_protocol/runner.py", "thesis_protocol/requirements.txt"]:
            self.source(self.root / name)
        for module in list(sys.modules.values()):
            value = getattr(module, "__file__", None)
            if not value:
                continue
            path = Path(value)
            if path.suffix != ".py":
                continue
            try:
                relative = path.resolve().relative_to(self.root.resolve())
            except (ValueError, OSError):
                continue
            if any(part in {".venv", ".venv-thesis", "_runtime", "node_modules"} for part in relative.parts):
                continue
            if path.is_file():
                self.source(path)

    def data(self):
        self.load_runtime()
        if self._data is None:
            preparation = read(self.historic / "preparation.json")
            path = self.source(self.historic / "prepared.joblib", preparation["sha256"])
            self._data = self.joblib.load(path)
            self.meta = self._data["metadata"]
            self.labels = self.np.array([(self.root / "research/duckworth-reproduction/raw/text" / item["clip_id"] / "label.txt").read_text(encoding="utf-8-sig").splitlines()[1].strip() for item in self.meta])
            self.splits = read(self.historic / "splits.json")
        return self._data

    def score(self, labels, prediction):
        return {key: float(function(labels, prediction)) for key, function in [("v", self.metrics.v_measure_score), ("ari", self.metrics.adjusted_rand_score), ("ami", self.metrics.adjusted_mutual_info_score)]}

    def verify_fit(self, directory):
        directory = Path(directory)
        fit = read(self.source(directory / "fit.json"))
        for name, digest in fit["files"].items():
            self.source(directory / name, digest)
        return fit

    def integrity(self, deep=False):
        registration = read(self.historic / "registration.json")
        for name, digest in registration["files"].items():
            self.source(self.root / name, digest)
        preparation = read(self.historic / "preparation.json")
        self.source(self.historic / "prepared.joblib", preparation["sha256"])
        checked = 11
        if deep:
            for clip, digest in preparation["cache_hashes"].items():
                self.source(self.root / "research/duckworth-reproduction/outputs/global_temporal_graphlets_v4/cache" / f"{clip}.json", digest)
                checked += 1
            for filename in ["training_complete.json", "robustness_complete.json"]:
                for rel, digest in read(self.historic / filename)["fit_hashes"].items():
                    path = self.source(self.historic / rel, digest)
                    self.verify_fit(path.parent)
                    checked += 1
        self.events.append({"section": "integrity", "deep": deep, "checked_registration_prepared_cache_groups": checked, "status": "passed"})
        print(f"Tính toàn vẹn: {checked} mục mã/dữ liệu/hồ sơ khớp bản đã khóa.")

    def prediction(self, method, split, block):
        self.data()
        name = split["name"]
        if method == "source_gibbs":
            predictions = []
            for seed in range(501, 506):
                directory = self.root / "research/classical-sequence/outputs/v1/models" / name / f"lda_{seed}"
                self.verify_fit(directory)
                z = self.np.load(directory / "assignments.npz")
                self.np.testing.assert_array_equal(z["test_indices"], split["test"])
                predictions.append(z["test_clusters"])
            return self.np.array(predictions)
        if method in ["spectral_native", "spectral_global_mean", "pam_l2"]:
            profile = "linear_mix_medoids" if method == "pam_l2" else "hard_legacy_spectral"
            directory = self.root / "research/soft-gaussian-centroid/outputs" / ("v1" if block == 501 else "robustness") / "models" / name / profile
            if block != 501:
                directory /= str(block)
            self.verify_fit(directory)
            z = self.np.load(directory / "assignments.npz")
            self.np.testing.assert_array_equal(z["test_indices"], split["test"])
            return z[{"spectral_native": "native", "spectral_global_mean": "global_mean", "pam_l2": "feature_l2"}[method]]
        directory = self.historic / "models" / name / method / str(block)
        self.verify_fit(directory)
        z = self.np.load(directory / "assignments.npz")
        self.np.testing.assert_array_equal(z["test_indices"], split["test"])
        return z["test_clusters"]

    def scores(self):
        self.data()
        rows = []
        for cohort in ["initial", "confirmation"]:
            evaluation = read(self.source(self.historic / f"{cohort}_evaluation.json"))
            source_rows = read_csv(self.source(self.historic / f"{cohort}_runs.csv"))
            for method in SELECTED:
                for split in self.splits[:6]:
                    blocks = [501, 601] if cohort == "confirmation" and method != "source_gibbs" else [501]
                    if not any(r["method"] == method and r["split"] == split["name"] and int(r["block"]) == 601 for r in source_rows):
                        blocks = [501]
                    for block in blocks:
                        predictions = self.prediction(method, split, block)
                        for j, prediction in enumerate(predictions):
                            measured = self.score(self.labels[split["test"]], prediction)
                            historical = next(r for r in source_rows if r["method"] == method and r["split"] == split["name"] and int(r["seed"]) == block + j)
                            for metric in measured:
                                if abs(measured[metric] - float(historical[metric])) > 1e-12:
                                    raise ValueError(f"Điểm phát lại khác bảng gốc: {method}, {split['name']}, seed {block+j}")
                            rows.append(dict(cohort=cohort, method=method, split=split["name"], seed=block+j, **measured))
            table = []
            for method in SELECTED:
                mr = [r for r in rows if r["cohort"] == cohort and r["method"] == method]
                full = mean(r["v"] for r in mr if r["split"] == "full")
                by_day = defaultdict(list)
                for row in mr:
                    if row["split"] != "full":
                        by_day[row["split"]].append(row["v"])
                day = mean(mean(values) for values in by_day.values())
                expected = evaluation["summary"][method]
                if abs(full-expected["full"]["v"]) > 1e-12 or abs(day-expected["day"]["v"]) > 1e-12:
                    raise ValueError(f"Trung bình không khớp: {method}")
                full_values=[r["v"] for r in mr if r["split"]=="full"]
                by_seed=defaultdict(list)
                for row in mr:
                    if row["split"]!="full":
                        by_seed[row["seed"]].append(row["v"])
                seed_macros=[mean(values) for values in by_seed.values()]
                table.append(dict(method=method, full_v=full, full_sd_across_seeds=stdev(full_values) if len(full_values)>1 else 0., heldout_day_macro_v=day, heldout_sd_across_seed_macros=stdev(seed_macros) if len(seed_macros)>1 else 0., seed_count=expected["day"]["seed_count"]))
            save_csv(self.output / f"scores_{cohort}.csv", table)
            print(f"\nBảng {cohort} (V; toàn tập / trung bình đều ngày; seed):")
            for row in table:
                print(f"  {row['method']:<31} {row['full_v']:.5f} / {row['heldout_day_macro_v']:.5f} ; {row['seed_count']}")
        save_csv(self.output / "replayed_score_rows.csv", rows)
        self.events.append({"section": "scores", "assignment_metric_rows_replayed": len(rows), "status": "passed", "bootstrap_recomputed": False})

    def topic(self):
        self.data()
        manifest = read(self.study / "outputs/export/manifest.json")
        rows, traces = [], []
        for profile in [MAIN, "map_joint_spectral", "map_overlap_spectral_r1", "map_duration_spectral_r1"]:
            item = next(m for m in manifest["models"] if m["profile"] == profile and m["split"] == "full")
            path = self.source(self.study / item["path"], item["sha256"])
            model = self.joblib.load(path)
            member = model.artifact_["models"][0]
            for value in [model.theta_, model.phi_]:
                assert (value > 0).all()
                self.np.testing.assert_allclose(value.sum(1), 1, atol=1e-12)
            objective = member["objective"]
            assert self.np.diff(objective).min() > -1e-7 * max(1, abs(objective[0]))
            rows.append(dict(profile=profile, theta_rows=model.theta_.shape[0], topics=model.theta_.shape[1], word_columns=model.phi_.shape[1], dominant_topics=len(set(model.labels_)), iterations=member["iterations"], converged=member["converged"], minimum_objective_step=float(self.np.diff(objective).min()), spectral_final_ari=float(self.metrics.adjusted_rand_score(member["spectral_initial_partition"], model.labels_)), full_v=float(self.metrics.v_measure_score(self.labels, model.labels_))))
            traces.extend(dict(profile=profile, iteration=i, objective=float(value)) for i, value in enumerate(objective))
        save_csv(self.output / "topic_validity.csv", rows)
        save_csv(self.output / "objective_traces.csv", traces)
        self.events.append({"section": "topic", "models_loaded": len(rows), "status": "passed"})
        print("Mô hình chủ đề: kiểm tra 4 mô hình MAP, xác suất, topic cuối và trace mục tiêu.")

    def ablation(self):
        for cohort in ["initial", "confirmation"]:
            comparisons = read_csv(self.source(self.historic / f"{cohort}_comparisons.csv"))
            runs = read_csv(self.source(self.historic / f"{cohort}_runs.csv"))
            for row in comparisons:
                relevant = {}
                for method in [row["candidate"], row["reference"]]:
                    mr = [r for r in runs if r["method"] == method and ((r["split"] == "full") == (row["cohort"] == "full"))]
                    relevant[method] = {(r["split"], int(r["seed"])): float(r["v"]) for r in mr}
                left, right = relevant[row["candidate"]], relevant[row["reference"]]
                keys = left.keys() & right.keys()
                delta = mean(left[k]-right[k] for k in keys)
                if abs(delta-float(row["delta_v"])) > 1e-12:
                    raise ValueError(f"Ablation không khớp: {row}")
                row["delta_recomputed_from_matched_rows"] = delta
                row["interval_origin"] = "historical_recording_stratified_bootstrap_5000_fixed_models"
            save_csv(self.output / f"ablation_{cohort}.csv", comparisons)
        self.events.append({"section": "ablation", "paired_deltas_recomputed": True, "bootstrap_recomputed": False})
        print("Ablation: đã tính lại ΔV trên seed ghép cặp; khoảng bootstrap được giữ đúng nguồn lịch sử.")

    def days(self):
        result = []
        for cohort in ["initial", "confirmation"]:
            rows = read_csv(self.source(self.historic / f"{cohort}_runs.csv"))
            grouped = defaultdict(list)
            for row in rows:
                if row["method"] in SELECTED and row["split"] != "full":
                    grouped[row["method"], row["split"]].append(float(row["v"]))
            result.extend(dict(cohort=cohort, method=method, day=day, v=mean(values), seed_count=len(values)) for (method, day), values in sorted(grouped.items()))
        save_csv(self.output / "per_day.csv", result)
        self.events.append({"section": "days", "per_day_rows": len(result), "macro_is_equal_day_weight": True})
        print("Tách ngày: đã dựng lại bảng từng ngày, tách rõ 5 và 10 seed.")

    def failure(self):
        self.data()
        split = next(s for s in self.splits if s["name"] == "2016-04-08")
        rows = []
        for method in [MAIN, "map_joint_spectral", "pam_l2"]:
            for block in [501, 601]:
                predictions = self.prediction(method, split, block)
                for j, prediction in enumerate(predictions):
                    counter = Counter(zip(self.labels[split["test"]], prediction.tolist()))
                    rows.extend(dict(method=method, seed=block+j, reference_label=str(label), topic=int(topic), clips=count) for (label, topic), count in sorted(counter.items()))
        save_csv(self.output / "april8_label_topic_counts.csv", rows)
        save_json(self.output / "april8_historical_diagnosis.json", read(self.source(self.historic / "diagnostics.json")))
        self.events.append({"section": "failure", "day": "2016-04-08", "clips": len(split["test"]), "seeds": 10})
        print("Ngày 08/04: đã tạo bảng nhãn tham chiếu × topic cho TriG-LDA, bỏ graph và PAM.")

    def segments(self):
        self.data()
        base = self.root / "research/tssc/outputs/v1"
        source_rows = read_csv(self.source(base / "runs.csv"))
        rows = []
        for m in range(1, 9):
            method = f"phase{m}_spectral"
            for split in self.splits[:6]:
                directory = base / "models" / split["name"] / method
                self.verify_fit(directory)
                z = self.np.load(directory / "assignments.npz")
                self.np.testing.assert_array_equal(z["test_indices"], split["test"])
                for j, prediction in enumerate(z["test_clusters"]):
                    v = float(self.metrics.v_measure_score(self.labels[split["test"]], prediction))
                    expected = next(r for r in source_rows if r["method"] == method and r["split"] == split["name"] and int(r["seed"]) == 501+j)
                    assert abs(v-float(expected["v"])) < 1e-12
                    rows.append(dict(m=m, method=method, split=split["name"], seed=501+j, v=v, learner="Spectral_not_TriG_LDA"))
        table = []
        for m in range(1,9):
            mr = [r for r in rows if r["m"] == m]
            table.append(dict(m=m, full_v=mean(r["v"] for r in mr if r["split"] == "full"), heldout_day_macro_v=mean(r["v"] for r in mr if r["split"] != "full"), learner="Spectral"))
        save_csv(self.output / "segments_1_to_8.csv", table)
        save_csv(self.output / "segments_replayed_rows.csv", rows)
        self.events.append({"section": "segments", "assignment_metric_rows_replayed": len(rows), "learner": "Spectral"})
        print("Số đoạn m=1…8: phát lại 240 điểm với Spectral; không gọi là quét m của TriG-LDA.")

    def nested(self):
        inner = read_csv(self.source(self.historic / "inner_runs.csv"))
        decisions = read(self.source(self.historic / "nested_selection.json"))["decisions"]
        outer = read_csv(self.source(self.historic / "initial_runs.csv"))
        rows = []
        for decision in decisions:
            day = decision["day"]
            mr = [r for r in inner if r["outer_day"] == day]
            values = defaultdict(list)
            for row in mr:
                values[row["method"]].append(float(row["v"]))
            means = {k: mean(v) for k,v in values.items()}
            for method, value in means.items():
                if abs(value-decision["inner_means"][method]) > 1e-12:
                    raise ValueError("Trung bình inner không khớp")
            chosen = max(means, key=means.get)
            assert chosen == decision["chosen"]
            selected = [r for r in outer if r["method"] == chosen and r["split"] == day]
            rows.append(dict(day=day, chosen_by_inner=chosen, inner_v=means[chosen], outer_v=mean(float(r["v"]) for r in selected), seed_count=len(selected), outer_labels_used_for_selection=False))
        save_csv(self.output / "nested_selection_recomputed.csv", rows)
        self.events.append({"section": "nested", "outer_macro_v": mean(r["outer_v"] for r in rows), "decisions_recomputed": len(rows), "validation_labels_used": True})
        print(f"Lựa chọn MAP lồng: {mean(r['outer_v'] for r in rows):.5f}; tính lại 5 quyết định inner.")

    def convergence(self):
        rows = read_csv(self.source(self.historic / "initial_fit_diagnostics.csv"))
        actual = [r for r in rows if r["engine"] == "map" and r["actual_optimization"] == "True"]
        not_converged = sum(r["converged"] != "True" for r in actual)
        extended = read(self.source(self.study / "outputs/convergence/evaluation.json"))
        save_json(self.output / "convergence.json", dict(initial_actual_map_optimizations=len(actual), initial_not_converged=not_converged, extended_full_seed501=extended, note="Extended evidence covers four full-data seed501 models, not every held-out fit."))
        self.events.append({"section": "convergence", "initial_actual_map_optimizations": len(actual), "initial_not_converged": not_converged, "extended_evidence_is_historical": True})
        print(f"Hội tụ: {not_converged}/{len(actual)} tối ưu MAP thực chưa đạt ngưỡng trong ngân sách lịch sử.")

    def query(self, day="2016-04-08"):
        self.data()
        split = next(s for s in self.splits[:6] if s["name"] == day)
        manifest = read(self.study / "outputs/export/manifest.json")
        item = next(m for m in manifest["models"] if m["profile"] == MAIN and m["split"] == day)
        model = self.joblib.load(self.source(self.study / item["path"], item["sha256"]))
        old_theta, old_phi = model.theta_.copy(), model.phi_.copy()
        with self.threadpool_limits(limits=1):
            theta = model.transform(self._data, split["test"])
            singleton = model.transform(self._data, split["test"][:1])
        self.np.testing.assert_allclose(theta[0], singleton[0], atol=1e-7)
        self.np.testing.assert_array_equal(old_theta, model.theta_)
        self.np.testing.assert_array_equal(old_phi, model.phi_)
        z = self.np.load(self.historic / "models" / day / MAIN / "501/assignments.npz")
        self.np.testing.assert_allclose(theta, z["test_theta"][0], atol=1e-12, rtol=1e-12)
        self.np.testing.assert_array_equal(theta.argmax(1), z["test_clusters"][0])
        self.np.savez_compressed(self.output / f"query_{day}.npz", indices=split["test"], theta=theta, clusters=theta.argmax(1))
        result = dict(section="query", day=day, seed=501, clips=len(split["test"]), max_saved_theta_error=float(abs(theta-z["test_theta"][0]).max()), singleton_batch_error=float(abs(theta[0]-singleton[0]).max()), train_unchanged=True, **self.score(self.labels[split["test"]], theta.argmax(1)))
        self.events.append(result)
        print(f"Suy luận lại {day}: {result['clips']} clip, V={result['v']:.5f}; train giữ cố định.")

    def tests(self):
        self.load_runtime()
        # A subprocess prevents unittest's module aliases and argv from changing
        # this protocol's state; only tests' synthetic small arrays are fitted.
        code = "import numpy,scipy,sklearn,numba,lda,joblib,igraph,texttable,yaml;import runpy,sys;sys.path.insert(0,sys.argv[1]);sys.argv=[sys.argv[2],'-v'];runpy.run_path(sys.argv[0],run_name='__main__')"
        environment = dict(os.environ)
        environment["PYTHONUTF8"] = "1"
        proc = subprocess.run([sys.executable, "-X", "utf8", "-B", "-c", code, str(self.study), str(self.study / "gt_test.py")], capture_output=True, text=True, encoding="utf-8", env=environment)
        (self.output / "core_tests.log").write_text(proc.stdout + proc.stderr, encoding="utf-8")
        if proc.returncode:
            raise RuntimeError("Kiểm thử lõi thất bại. Xem core_tests.log trong thư mục kết quả mới.")
        self.events.append({"section": "tests", "suite": "gt_test.py", "exit_code": 0})
        print("Kiểm thử lõi: 9/9 qua.")

    def fresh(self, family, profiles, split_names, seeds):
        self.data()
        splits = self.splits if split_names == ["all"] else self.splits[:6] if split_names == ["outer"] else [s for s in self.splits if s["name"] in split_names]
        if not splits:
            raise ValueError("Không tìm thấy split. Dùng full, một ngày 2016-04-xx, outer hoặc all.")
        if set(split_names) - {s["name"] for s in splits} and split_names not in [["all"], ["outer"]]:
            raise ValueError("Có split không tồn tại; chạy --help để xem ví dụ.")
        if family == "segments":
            self.fresh_segments(splits, seeds)
            return
        if family in {"controls", "tssc", "gibbs", "pam"}:
            selected = {"tssc": ["spectral_native"], "gibbs": ["source_gibbs"], "pam": ["pam_l2"]}
            self.fresh_controls(splits, seeds, selected.get(family))
            return
        if family == "convergence":
            self.fresh_convergence()
            return
        if family == "chapter4":
            self.fresh("topic", profiles, split_names, seeds)
            self.fresh_controls([s for s in splits if not s["name"].startswith("inner_")], seeds)
            self.fresh_segments([s for s in splits if not s["name"].startswith("inner_")], seeds)
            return
        cfg = self.c.config()
        choices = cfg["profiles"] if profiles == ["all"] else [p for p in cfg["profiles"] if p["name"] in profiles]
        if not choices or (profiles != ["all"] and set(profiles) != {p["name"] for p in choices}):
            raise ValueError("Profile không hợp lệ. Xem danh sách trong registration hoặc dùng --profiles all.")
        planned_fits = sum(
            len(seeds) for split in splits for profile in choices
            if not split["name"].startswith("inner_") or profile["engine"] == "map"
        )
        print(f"HỌC MỚI: {planned_fits} lượt fit topic theo {len(choices)} cấu hình, {len(splits)} tập chia và {len(seeds)} seed; Gibbs không chạy vòng trong. Kết quả ghi riêng.", flush=True)
        rows = []
        for split in splits:
            for profile in choices:
                if split["name"].startswith("inner_") and profile["engine"] != "map":
                    continue
                for seed in seeds:
                    tick = time.perf_counter()
                    print(f"Đang học: {profile['name']} / {split['name']} / seed{seed}", flush=True)
                    with self.threadpool_limits(limits=1):
                        model = self.core.GraphTemporalLDA(profile["name"], seed).fit(self._data, split["train"])
                        member = model.artifact_["models"][0]
                        if split["name"] == "full":
                            theta, pred = model.theta_, model.labels_
                        else:
                            theta = model.transform(self._data, split["test"])
                            pred = theta.argmax(1)
                    directory = self.output / "models" / split["name"] / profile["name"] / str(seed)
                    directory.mkdir(parents=True)
                    self.joblib.dump(model, directory / "model.joblib", compress=3)
                    self.np.savez_compressed(directory / "assignments.npz", train_indices=split["train"], test_indices=split["test"], train_clusters=model.labels_, test_clusters=pred, train_theta=model.theta_, test_theta=theta)
                    labels = self.labels[split["test"]]
                    measured = self.score(labels, pred)
                    result = dict(method=profile["name"], split=split["name"], seed=seed, seconds=time.perf_counter()-tick, iterations=member["iterations"], converged=member.get("converged"), **measured)
                    save_json(directory / "fit.json", dict(**result, files={name:sha(directory/name) for name in ["model.joblib", "assignments.npz"]}, historical_overwritten=False, labels_used_for_fit=False))
                    rows.append(result)
                    save_csv(self.output / "fresh_runs.csv", rows)
                    print(f"  V={measured['v']:.5f}; {result['seconds']:.1f}s", flush=True)
        self.events.append({"section": "fresh", "family": "topic", "fits": len(rows), "historical_overwritten": False, "source_cache_reused": True})
        self.fresh_summary()
        if split_names == ["all"] and profiles == ["all"]:
            self.fresh_nested()

    def fresh_controls(self, splits, seeds, methods=None):
        self.data()
        import sg_common
        from sg_model import SoftCentroidModel
        sg_path = self.root / "research/soft-gaussian-centroid/outputs/v1/prepared.joblib"
        sg_data = self.joblib.load(self.source(sg_path, read(sg_path.with_name("preparation.json"))["sha256"]))
        self.np.testing.assert_array_equal([m["clip_id"] for m in sg_data["metadata"]], [m["clip_id"] for m in self.meta])
        legacy = self.c.t.legacy()
        baseline = read(self.source(self.root / "research/classical-sequence/protocol.json"))["baseline"]
        counts = self._data["counts"].toarray()
        rows = read_csv(self.output / "fresh_runs.csv") if (self.output / "fresh_runs.csv").is_file() else []
        count = 0
        for split in splits:
            if split["name"].startswith("inner_"):
                continue
            for method in (methods if methods is not None else ["source_gibbs", "spectral_native", "pam_l2"]):
                for seed in seeds:
                    if method == "source_gibbs" and seeds == list(range(501,506))+list(range(601,606)) and seed >= 601:
                        continue
                    tick = time.perf_counter()
                    print(f"Đang học đối chứng: {method} / {split['name']} / seed{seed}", flush=True)
                    with self.threadpool_limits(limits=1):
                        if method == "source_gibbs":
                            tr, te = split["train"], split["test"]
                            model = legacy.train_model(counts[tr], [self.meta[i]["clip_id"] for i in tr], "lda", seed, baseline)
                            train_pred = model["assignments"]
                            pred = train_pred if split["name"] == "full" else legacy.predict(model, counts[te])["assignments"]
                            saved = dict(kind="source_gibbs_legacy_5nn_transfer", model=model)
                        else:
                            model = SoftCentroidModel(profile="hard_legacy_spectral" if method == "spectral_native" else "linear_mix_medoids", transfer="native" if method == "spectral_native" else "feature_l2", seed=seed).fit(sg_data, split["train"])
                            train_pred = model.labels_
                            pred = train_pred if split["name"] == "full" else model.predict(sg_data, split["test"])
                            saved = model
                    directory = self.output / "models" / split["name"] / method / str(seed)
                    directory.mkdir(parents=True)
                    self.joblib.dump(saved, directory / "model.joblib", compress=3)
                    self.np.savez_compressed(directory / "assignments.npz", train_indices=split["train"], test_indices=split["test"], train_clusters=train_pred, test_clusters=pred)
                    result = dict(method=method, split=split["name"], seed=seed, seconds=time.perf_counter()-tick, **self.score(self.labels[split["test"]], pred))
                    save_json(directory / "fit.json", dict(**result, labels_used_for_fit=False, files={name:sha(directory/name) for name in ["model.joblib", "assignments.npz"]}))
                    rows.append(result)
                    save_csv(self.output / "fresh_runs.csv", rows)
                    count += 1
        self.events.append({"section":"fresh", "family":"controls", "fits":count, "source_gibbs_transfer":"historical_source_5NN_adapter", "source_cache_reused":True})
        self.fresh_summary()

    def fresh_summary(self):
        path = self.output / "fresh_runs.csv"
        if not path.is_file():
            return
        rows = read_csv(path)
        summary = []
        for method in sorted({r["method"] for r in rows}):
            mr = [r for r in rows if r["method"] == method]
            full = [float(r["v"]) for r in mr if r["split"] == "full"]
            by_day = defaultdict(list)
            for r in mr:
                if r["split"] != "full" and not r["split"].startswith("inner_"):
                    by_day[r["split"]].append(float(r["v"]))
            by_seed=defaultdict(list)
            for r in mr:
                if r["split"]!="full" and not r["split"].startswith("inner_"):
                    by_seed[r["seed"]].append(float(r["v"]))
            seed_macros=[mean(v) for v in by_seed.values() if len(v)==5]
            summary.append(dict(method=method, full_v=mean(full) if full else None, full_sd_across_seeds=stdev(full) if len(full)>1 else 0. if full else None, full_seed_count=len(full), heldout_day_macro_v=mean(mean(v) for v in by_day.values()) if by_day else None, heldout_sd_across_seed_macros=stdev(seed_macros) if len(seed_macros)>1 else 0. if seed_macros else None, complete_day_seed_macros=len(seed_macros), evaluated_days=len(by_day), all_five_days_available=len(by_day)==5))
        save_csv(self.output / "fresh_summary.csv", summary)

    def fresh_nested(self):
        self.data()
        rows = read_csv(self.output / "fresh_runs.csv") if (self.output / "fresh_runs.csv").is_file() else []
        profiles = [p["name"] for p in self.c.config()["profiles"] if p["engine"] == "map"]
        days = sorted({m["day"] for m in self.meta})
        decisions = []
        for day in days:
            scores = {}
            for profile in profiles:
                validation_values = []
                for validation_day in days:
                    if validation_day == day:
                        continue
                    split = next(s for s in self.splits if s["name"].startswith("inner_") and set(s["excluded_days"]) == {day, validation_day})
                    ids = [i for i in split["test"] if self.meta[i]["day"] == validation_day]
                    positions = [split["test"].index(i) for i in ids]
                    candidates = sorted((self.output / "models" / split["name"] / profile).glob("*/assignments.npz"))
                    if not candidates:
                        raise ValueError("Chọn lồng mới cần đủ 16 cấu hình MAP × 10 split inner; chạy --fresh --family topic --profiles all --split all --seeds initial.")
                    seed_values = []
                    for path in candidates:
                        z = self.np.load(path)
                        self.np.testing.assert_array_equal(z["test_indices"], split["test"])
                        seed_values.append(float(self.metrics.v_measure_score(self.labels[ids], z["test_clusters"][positions])))
                    validation_values.append(mean(seed_values))
                scores[profile] = mean(validation_values)
            chosen = max(scores, key=scores.get)
            outer = [float(r["v"]) for r in rows if r["method"] == chosen and r["split"] == day]
            if not outer:
                raise ValueError(f"Thiếu fit outer mới: {chosen}/{day}")
            decisions.append(dict(day=day, chosen=chosen, inner_v=scores[chosen], outer_v=mean(outer), seed_count=len(outer), validation_labels_used=True, outer_labels_used_for_selection=False))
        save_csv(self.output / "fresh_nested_selection.csv", decisions)
        self.events.append({"section":"fresh_nested", "outer_day_macro_v":mean(r["outer_v"] for r in decisions), "source":"fresh_models_in_this_run_only", "decisions":len(decisions)})

    def fresh_convergence(self):
        self.data()
        rows = []
        for profile in ["map_joint_spectral", MAIN, "map_overlap_spectral_r1", "map_duration_spectral_r1"]:
            directory = self.historic / "models/full" / profile / "501"
            self.verify_fit(directory)
            artifact = self.joblib.load(directory / "model.joblib")
            original = artifact["models"][0]
            model = dict(original)
            theta, phi = original["theta"].copy(), original["phi"].copy()
            trace = list(original["objective"])
            x = artifact["encoder"].transform(self._data, artifact["encoder"].train_indices)
            w = artifact["graph"]
            converged, stable = original["converged"], 0
            change, relative = original["theta_change"], original["relative_objective_change"]
            tick = time.perf_counter()
            action = "Đã hội tụ; chỉ kiểm tra checkpoint" if converged else "Tiếp tục tối ưu từ checkpoint"
            print(f"{action}: {profile}, ngân sách tổng tối đa 2000 vòng, toàn tập/seed 501", flush=True)
            with self.threadpool_limits(limits=1):
                if not converged:
                    for _ in range(original["iterations"], 2000):
                        nd, nw, _ = self.core.expectations(x.indptr,x.indices,x.data,theta,phi)
                        fresh_phi = nw + original["beta_excess"]
                        fresh_phi /= fresh_phi.sum(1,keepdims=True)
                        fresh_theta = self.core.graph_theta(nd+original["alpha_excess"],theta,w.indptr,w.indices,w.data,original["lam"],3)
                        objective = self.core.objective(x,fresh_theta,fresh_phi,w,original["lam"],original["alpha_excess"],original["beta_excess"])
                        assert objective >= trace[-1]-1e-6
                        change = float(self.np.max(abs(fresh_theta-theta)))
                        relative = (objective-trace[-1])/max(1,abs(trace[-1]))
                        theta, phi = fresh_theta, fresh_phi
                        trace.append(objective)
                        stable = stable+1 if relative<1e-7 and change<1e-4 else 0
                        if stable>=3:
                            converged=True
                            break
            model.update(theta=theta,phi=phi,objective=self.np.array(trace),iterations=len(trace)-1,converged=converged,theta_change=change,relative_objective_change=relative)
            destination = self.output / "convergence" / profile
            destination.mkdir(parents=True)
            self.joblib.dump(model,destination/"model.joblib",compress=3)
            self.np.savez_compressed(destination/"trace.npz",objective=self.np.array(trace),theta=theta,phi=phi)
            result = dict(profile=profile, initial_iterations=original["iterations"], final_iterations=len(trace)-1, converged=bool(converged), initial_v=float(self.metrics.v_measure_score(self.labels,original["theta"].argmax(1))), final_v=float(self.metrics.v_measure_score(self.labels,theta.argmax(1))), changed_clips=int((original["theta"].argmax(1)!=theta.argmax(1)).sum()), seconds=time.perf_counter()-tick, historical_initial_model_reused=True)
            save_json(destination/"fit.json",result)
            rows.append(result)
            save_csv(self.output/"fresh_convergence.csv",rows)
        optimized = sum(r["final_iterations"] > r["initial_iterations"] for r in rows)
        self.events.append({"section":"fresh_convergence", "checkpoints_checked":len(rows), "models_optimized":optimized, "new_iterations":sum(r["final_iterations"]-r["initial_iterations"] for r in rows), "max_total_iterations":2000})

    def bootstrap(self, cohort="initial", repetitions=5000, fresh=False):
        self.data()
        source = self.source(self.root/"research/classical-sequence/evaluate.py")
        spec = importlib.util.spec_from_file_location("thesis_bootstrap_evaluation", source)
        evaluation = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = evaluation
        spec.loader.exec_module(evaluation)
        contrasts = read_csv(self.source(self.historic/f"{cohort}_comparisons.csv"))
        pairs = list(dict.fromkeys((r["candidate"],r["reference"]) for r in contrasts))
        if fresh:
            available = {(s.name,p.name,int(seed.name)) for s in (self.output/"models").glob("*") for p in s.glob("*") for seed in p.glob("*") if (seed/"assignments.npz").is_file()}
            def get_predictions(method,split):
                cohort_seeds=set(range(501,506)) | (set(range(601,606)) if cohort=="confirmation" else set())
                seeds=sorted(seed for s,m,seed in available if s==split["name"] and m==method and seed in cohort_seeds)
                pred={seed:self.np.load(self.output/"models"/split["name"]/method/str(seed)/"assignments.npz")["test_clusters"] for seed in seeds}
                return pred
        else:
            historical_rows=read_csv(self.historic/f"{cohort}_runs.csv")
            def get_predictions(method,split):
                seeds={int(r["seed"]) for r in historical_rows if r["method"]==method and r["split"]==split["name"]}
                pred={}
                for block in [501,601]:
                    if block in seeds:
                        pred.update({block+j:p for j,p in enumerate(self.prediction(method,split,block))})
                return pred
        predictions={}
        for method in {m for pair in pairs for m in pair}:
            for split in self.splits[:6]:
                predictions[split["name"],method]=get_predictions(method,split)
        weights={}
        for j,split in enumerate(self.splits[:6]):
            selected=[self.meta[i] for i in split["test"]]
            w,recs=evaluation.bootstrap_weights(selected,repetitions,20261022+j)
            weights[split["name"]]=(w,recs,selected)
        cache={}
        comparisons=[]
        for candidate,reference in pairs:
            common_by_split={s["name"]:sorted(predictions[s["name"],candidate].keys() & predictions[s["name"],reference].keys()) for s in self.splits[:6]}
            for target,names in [("full",["full"]),("day",[s["name"] for s in self.splits[1:6]])]:
                if not all(common_by_split[n] for n in names):
                    continue
                seeds=sorted(set.intersection(*(set(common_by_split[n]) for n in names)))
                if not seeds:
                    continue
                deltas=[]
                point=[]
                for name in names:
                    split=next(s for s in self.splits if s["name"]==name)
                    w,recs,selected=weights[name]
                    for method in [candidate,reference]:
                        key=(name,method,tuple(seeds))
                        if key not in cache:
                            pp=self.np.array([predictions[name,method][seed] for seed in seeds])
                            with self.threadpool_limits(limits=1):
                                cache[key]=evaluation.bootstrap_v(self.labels[split["test"]],pp,selected,w,recs)
                    deltas.append(cache[name,candidate,tuple(seeds)]-cache[name,reference,tuple(seeds)])
                    point.append(mean(float(self.metrics.v_measure_score(self.labels[split["test"]],predictions[name,candidate][seed]))-float(self.metrics.v_measure_score(self.labels[split["test"]],predictions[name,reference][seed])) for seed in seeds))
                delta=self.np.mean(deltas,axis=0)
                comparisons.append(dict(candidate=candidate,reference=reference,cohort=target,seed_count=len(seeds),repetitions=repetitions,delta_v=mean(point),lower95=float(self.np.quantile(delta,.025)),upper95=float(self.np.quantile(delta,.975)),lower98_33=float(self.np.quantile(delta,.05/6)),upper98_33=float(self.np.quantile(delta,1-.05/6)),conditional_fixed_model_interval=True,bootstrap_unit="recording_stratified_by_day",origin="new_bootstrap_from_fresh_predictions" if fresh else "new_bootstrap_from_historical_predictions"))
                print(f"Bootstrap mới: {candidate} − {reference} / {target}, {len(seeds)}seed",flush=True)
        if not comparisons:
            raise ValueError("Không đủ cặp mô hình/seed chung để bootstrap; học cả candidate và reference trên cùng split trước.")
        save_csv(self.output/f"bootstrap_recomputed_{cohort}.csv",comparisons)
        self.events.append({"section":"bootstrap", "recomputed":True,"repetitions":repetitions,"comparisons":len(comparisons),"fresh_predictions":fresh})

    def fresh_segments(self, splits, seeds):
        path = self.root / "research/tssc/outputs/v1/prepared.joblib"
        prep = read(path.with_name("preparation.json"))
        data = self.joblib.load(self.source(path, prep["sha256"]))
        rows = []
        for split in splits:
            for m in range(1,9):
                spec = dict(raw=f"hard{m}", bins=m, backend="spectral", weighting="legacy32")
                enc = self.c.t.Encoder(spec).fit(data, split["train"])
                x = enc.transform(data, split["train"])
                xt = enc.transform(data, split["test"])
                geometry = self.c.t.spectral_geometry(x)
                for seed in seeds:
                    print(f"Đang học Spectral m={m} / {split['name']} / seed{seed}", flush=True)
                    with self.threadpool_limits(limits=1):
                        model = self.c.t.cluster(x, spec, seed, geometry)
                        pred = model["labels"] if split["name"] == "full" else self.c.t.predict(model, xt, x)
                    directory = self.output / "models" / split["name"] / f"phase{m}_spectral" / str(seed)
                    directory.mkdir(parents=True)
                    self.joblib.dump(dict(encoder=enc, model=model, train_x=x), directory / "model.joblib", compress=3)
                    self.np.savez_compressed(directory / "assignments.npz", train_indices=split["train"], test_indices=split["test"], train_clusters=model["labels"], test_clusters=pred)
                    rows.append(dict(method=f"phase{m}_spectral", m=m, split=split["name"], seed=seed, **self.score(self.labels[split["test"]], pred)))
                    save_csv(self.output / "fresh_segments.csv", rows)
        self.events.append({"section": "fresh", "family": "segments", "fits": len(rows), "learner": "Spectral", "historical_overwritten": False})


def environment(root):
    versions = {}
    missing, different = [], []
    for name, expected in {**EXPECTED, "threadpoolctl":"3.7.0", "llvmlite":"0.50.0", "cloudpickle":"3.1.2", "narwhals":"2.26.0", "igraph":"0.11.9", "texttable":"1.7.0", "PyYAML":"6.0.3"}.items():
        try:
            value = importlib.metadata.version(name)
            versions[name] = value
            if value != expected:
                different.append(f"{name}: {value} (bản kết quả: {expected})")
        except importlib.metadata.PackageNotFoundError:
            missing.append(name)
    info = dict(python=sys.version, executable=sys.executable, platform=platform.platform(), packages=versions, missing=missing, version_differences=different, historical_python="3.12.14", expected_python_minor="3.12", independent_venv_exists=(root/".venv-thesis").is_dir())
    if sys.version_info[:2] != (3,12):
        raise RuntimeError("Protocol cần Python 3.12 để nạp mô hình đã lưu. Chạy thesis_protocol/setup_windows.ps1 hoặc chọn .venv-thesis trong VS Code.")
    if missing:
        raise RuntimeError("Thiếu thư viện: " + ", ".join(missing) + ". Chạy thesis_protocol/setup_windows.ps1; hoặc .venv-thesis/Scripts/python.exe -m pip install -r thesis_protocol/requirements.txt")
    if different:
        raise RuntimeError("Phiên bản thư viện khác kết quả đã khóa: " + "; ".join(different) + ". Dùng .venv-thesis và requirements.txt; không sửa registration lịch sử.")
    return info


def parse_seeds(value):
    if value == "initial":
        return list(range(501,506))
    if value == "confirmation":
        return list(range(501,506))+list(range(601,606))
    seeds = [int(v.strip()) for v in value.split(",")]
    if not seeds or len(seeds) != len(set(seeds)) or min(seeds) < 0:
        raise argparse.ArgumentTypeError("Seed phải không âm, không trùng; ví dụ 501 hoặc 501,502 hoặc initial.")
    return seeds


def run(root, default_section):
    parser = argparse.ArgumentParser(description="Một protocol cho thực nghiệm khóa luận; mặc định kiểm tra nhanh, không học lại toàn bộ.")
    parser.add_argument("--section", choices=SECTIONS, default=default_section)
    parser.add_argument("--check", action="store_true", help="Chỉ kiểm tra môi trường và hash mã/dữ liệu chính")
    parser.add_argument("--fresh", action="store_true", help="Học mô hình mới từ đặc trưng đã lưu, ghi kết quả vào thư mục mới")
    parser.add_argument("--family", choices=["topic", "segments", "controls", "tssc", "gibbs", "pam", "convergence", "chapter4"], default="topic", help="Học mới: topic=MAP/Gibbs, segments=Spectral m1..8, controls=Gibbs nguồn/Spectral/PAM; tssc/gibbs/pam=chỉ một phương pháp; convergence=tiếp tục4MAPfull tới2000vòng, chapter4=kết hợp và chọn lồng")
    parser.add_argument("--profiles", default=MAIN, help="Học mới: tên profile phân cách dấu phẩy, hoặc all (20 cấu hình)")
    parser.add_argument("--split", default="full", help="Học mới: full, 2016-04-08, danh sách cách dấu phẩy, outer (6 tập), hoặc all (16 tập)")
    parser.add_argument("--seeds", default="501", help="Học mới: 501, danh sách seed, initial (5), confirmation (10)")
    parser.add_argument("--query-day", choices=["2016-04-05", "2016-04-06", "2016-04-07", "2016-04-08", "2016-04-11"], default="2016-04-08")
    parser.add_argument("--bootstrap",action="store_true",help="Tính lại bootstrap theo recording, không chỉ đọc khoảng đã lưu")
    parser.add_argument("--bootstrap-cohort",choices=["initial","confirmation"],default="initial")
    parser.add_argument("--bootstrap-repetitions",type=int,default=5000,help="5000 cho bảng chính; số nhỏ hơn chỉ để kiểm tra nhanh")
    args = parser.parse_args()
    root = Path(root)
    if args.fresh and args.family == "chapter4" and (args.profiles != "all" or args.split != "all"):
        parser.error("--family chapter4 cần --profiles all --split all để có đủ dữ liệu chọn lồng. Chọn --family topic/controls/segments nếu chỉ muốn chạy một phần.")
    if args.fresh and args.family=="convergence" and (args.split!="full" or args.seeds!="501"):
        parser.error("Kiểm tra hội tụ được cố định cho4MAP toàn tập seed501; dùng --split full --seeds501.")
    if args.fresh and args.bootstrap and args.family not in {"topic","chapter4"}:
        parser.error("Bootstrap mới cần cặp topic/đối chứng; chọn --family topic với ít nhất2profile ghép cặp, hoặc chapter4. Không dùng bootstrap cho segments/controls/convergence riêng.")
    if args.fresh and args.bootstrap and args.profiles!="all" and len(args.profiles.split(","))<2:
        parser.error("Bootstrap mới cần ít nhất2profile so sánh trong cùng lượt fit, không chỉ một mô hình.")
    if args.bootstrap_repetitions<2:
        parser.error("Số bootstrap phải từ2 trở lên.")
    result_root = root / "thesis_protocol/results"
    for parent in [result_root, result_root.parent]:
        if parent.is_symlink() or (hasattr(parent, "is_junction") and parent.is_junction()):
            parser.error("Thư mục kết quả không được là symbolic link/junction ra ngoài dự án.")
    now = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    destination = result_root / (("fresh_" if args.fresh else "replay_")+now)
    destination.mkdir(parents=True)
    protocol = Protocol(root, destination)
    started = time.perf_counter()
    result = {"started_local": datetime.now().isoformat(), "mode": "fresh" if args.fresh else "replay", "arguments": vars(args), "output": str(destination), "historical_outputs_overwritten": False}
    try:
        result["environment"] = environment(root)
        protocol.record_loaded_sources()
        print("Python:", sys.executable)
        if args.check:
            print("CHẾ ĐỘ: KIỂM TRA MÔI TRƯỜNG VÀ NGUỒN — KHÔNG HUẤN LUYỆN MỚI.")
        elif not args.fresh:
            print("CHẾ ĐỘ: REPLAY — ĐỐI CHIẾU KẾT QUẢ ĐÃ LƯU, KHÔNG HUẤN LUYỆN MỚI.")
            print("Điểm được tính lại từ dự đoán cũ; query chỉ suy luận bằng mô hình đã học. Học mới cần --fresh.")
        elif args.family == "convergence":
            print("CHẾ ĐỘ: KIỂM TRA/TỐI ƯU TIẾP CHECKPOINT CŨ — KHÔNG HỌC LẠI TỪ ĐẦU.")
        else:
            print("CHẾ ĐỘ: HUẤN LUYỆN MỚI — KHỞI TẠO VÀ FIT MÔ HÌNH, DÙNG ĐẶC TRƯNG ĐÃ CHUẨN BỊ.")
        print("Kết quả mới:", destination, flush=True)
        protocol.integrity(deep=args.section == "integrity")
        if not args.check:
            if args.fresh:
                protocol.fresh(args.family, args.profiles.split(","), args.split.split(","), parse_seeds(args.seeds))
            else:
                sections = ["scores", "topic", "query"] if args.section == "quick" else ["scores", "topic", "ablation", "days", "failure", "segments", "nested", "convergence", "query", "tests"] if args.section == "all" else [args.section]
                for section in sections:
                    if section == "integrity":
                        continue
                    print(f"\nĐang kiểm tra phần: {section}", flush=True)
                    getattr(protocol, section)(**({"day":args.query_day} if section == "query" else {}))
            if args.bootstrap:
                protocol.bootstrap(args.bootstrap_cohort,args.bootstrap_repetitions,args.fresh)
        protocol.record_loaded_sources()
        new_fits = sum(e.get("fits", 0) for e in protocol.events if e["section"] == "fresh")
        continued = sum(e.get("models_optimized", 0) for e in protocol.events if e["section"] == "fresh_convergence")
        result.update(status="passed", new_benchmark_fits=new_fits, optimized_historical_checkpoints=continued, sections=protocol.events, sources=protocol.sources, loaded_module_paths=getattr(protocol,"runtime_modules",{}), seconds=time.perf_counter()-started)
        save_json(destination / "run_manifest.json", result)
        print(f"\nLƯỢT NÀY: {new_fits} lượt huấn luyện benchmark mới; {continued} checkpoint cũ được tối ưu tiếp.")
        if not args.fresh:
            print("HOÀN TẤT ĐỐI CHIẾU/KIỂM TRA — chưa huấn luyện lại benchmark.")
        else:
            print("HOÀN TẤT PHẠM VI HỌC ĐÃ CHỌN — số lượt thực hiện được ghi ở trên.")
        print(f"Kết quả: {destination}", flush=True)
        return 0
    except Exception as exc:
        result.update(status="failed", error=f"{type(exc).__name__}: {exc}", sections=protocol.events, sources=protocol.sources, loaded_module_paths=getattr(protocol,"runtime_modules",{}), seconds=time.perf_counter()-started)
        save_json(destination / "run_manifest.json", result)
        print(f"\nChưa chạy xong: {exc}\nChi tiết: {destination / 'run_manifest.json'}", file=sys.stderr)
        return 1
