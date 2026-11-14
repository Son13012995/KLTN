
import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import ast
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
import warnings

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "vendor" / "qsrlib" / "src"
sys.path.insert(0, str(LIB))
from igraph import Graph
from qsrlib.qsrlib import QSRlib, QSRlib_Request_Message
from qsrlib_io.world_trace import Object_State, World_Trace
from qsrlib_qstag.utils import get_allen_relation, graph_hash

DATA = ROOT / "vendor" / "qsrlib" / "original_tests" / "data"


def original_world(name):
    world = World_Trace()
    states = []
    with (DATA / f"{name}.csv").open() as file:
        for timestamp, row in enumerate(csv.DictReader(file), 1):
            for index in (1, 2, 3):
                if f"o{index}" not in row:
                    continue
                args = {"name": row[f"o{index}"], "timestamp": timestamp,
                        "x": float(row[f"x{index}"]), "y": float(row[f"y{index}"])}
                if f"w{index}" in row:
                    args.update(xsize=float(row[f"w{index}"]), ysize=float(row[f"l{index}"]))
                states.append(Object_State(**args))
    world.add_object_state_series(states)
    return world


def parsed_source_relations(name):
    expected = []
    for record in _layout_json.loads((DATA / name).read_text()):
        fields = record.split(",")
        relation_start = next(index for index, field in enumerate(fields) if "{" in field)
        expected.append((float(fields[0]), ",".join(fields[1:relation_start]),
                         ast.literal_eval(",".join(fields[relation_start:]))))
    return expected


class SourceFixtureTests(unittest.TestCase):
    def test_author_qdc_fixtures(self):
        args = {"argd": {"qsr_relations_and_values": {"close": 10., "near": 20., "far": 30., "veryfar": 40.}}}
        for world in ("data2", "data3", "data4"):
            with self.subTest(world=world):
                self.check_fixture(world, "argd", args)

    def test_author_qtc_fixtures(self):
        for world in ("data1", "data2", "data3", "data4"):
            with self.subTest(world=world):
                self.check_fixture(world, "qtcbs", {})

    def test_author_qtc_source_no_collapse_no_validate(self):
        self.check_fixture("data1", "qtcbs", {"qtcbs": {"no_collapse": True, "validate": False}},
                           suffix="novalidate_nocollapse")

    def test_author_tpcc_fixtures(self):
        for world in ("data2", "data3", "data4"):
            with self.subTest(world=world):
                self.check_fixture(world, "tpcc", {})

    def check_fixture(self, world, relation, args, suffix="defaults"):
        result = QSRlib().request_qsrs(QSRlib_Request_Message(relation, original_world(world), args)).qsrs
        actual = [(timestamp, name, item.qsr) for timestamp in result.get_sorted_timestamps()
                  for name, item in sorted(result.trace[timestamp].qsrs.items())]
        self.assertEqual(actual, parsed_source_relations(f"{world}_{relation}_{suffix}.txt"))


class GraphEncodingTests(unittest.TestCase):
    @staticmethod
    def graph(relation=None):
        graph = Graph(n=4, edges=[(0, 1), (1, 2), (2, 3)], directed=True)
        graph.vs["name"] = ["hand", relation or {"argd": "Near", "qtcbs": "-,0"}, "m", "object_4"]
        return graph

    def test_vertex_permutation(self):
        graph = self.graph()
        self.assertEqual(graph_hash(graph), graph_hash(graph.permute_vertices([3, 1, 0, 2])))

    def test_dict_order_is_not_a_new_word(self):
        self.assertEqual(graph_hash(self.graph()), graph_hash(self.graph({"qtcbs": "-,0", "argd": "Near"})))

    def test_relation_change_is_a_new_word(self):
        self.assertNotEqual(graph_hash(self.graph()), graph_hash(self.graph({"argd": "Touch", "qtcbs": "-,0"})))

    def test_warning_policy_is_not_modified(self):
        before = warnings.filters[:]
        graph_hash(self.graph())
        self.assertEqual(warnings.filters, before)

    def test_hash_seed_does_not_change_identifier(self):
        code = ("from igraph import Graph; from qsrlib_qstag.utils import graph_hash; "
                "g=Graph(n=3,edges=[(0,1),(1,2)],directed=True); "
                "g.vs['name']=['hand',{'argd':'Near','qtcbs':'-,0'},'object_4']; print(graph_hash(g))")
        results = []
        for seed in ("1", "99"):
            env = dict(os.environ, PYTHONPATH=str(LIB), PYTHONHASHSEED=seed)
            results.append(subprocess.check_output([sys.executable, "-W", "ignore", "-c", code], env=env, text=True))
        self.assertEqual(*results)

    def test_allen_direction_and_meeting(self):
        self.assertEqual(get_allen_relation((1, 2), (3, 4)), "m")
        self.assertEqual(get_allen_relation((3, 4), (1, 2)), "mi")
        self.assertEqual(get_allen_relation((1, 4), (2, 3)), "di")


if __name__ == "__main__":
    unittest.main()
