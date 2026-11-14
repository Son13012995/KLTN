"""Observe source graphlet selections without changing their enumeration or hashes."""

import ast
from collections import Counter
from contextlib import contextmanager
import hashlib
import inspect

from qsrlib_qstag import qstag

from .reliability import graphlet_reliability


def observer_function(original, observer):
    tree = ast.parse(inspect.getsource(original))
    injected = 0

    class Capture(ast.NodeTransformer):
        def visit_Assign(self, node):
            nonlocal injected
            self.generic_visit(node)
            if (len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                    and node.targets[0].id == "h" and isinstance(node.value, ast.Call)
                    and isinstance(node.value.func, ast.Attribute) and node.value.func.attr == "graph_hash"):
                injected += 1
                callback = ast.parse("__capture(h, graph, [episode_ids[code] for code in id_codes])").body[0]
                return [node, callback]
            return node

    transformed = ast.fix_missing_locations(Capture().visit(tree))
    if injected != 1:
        raise ValueError("Source graphlet selection changed; refusing unsafe instrumentation")
    namespace = dict(original.__globals__)
    namespace["__capture"] = observer
    exec(compile(transformed, "<source_graphlet_observer>", "exec"), namespace)
    return namespace[original.__name__]


@contextmanager
def capture_graphlets(reliability):
    original = qstag.get_graphlet_selections
    state = {"counts": Counter(), "weighted": Counter(), "metadata": {}}

    def observe(word, graph, episodes):
        word = str(word)
        channel = "camera" if all(set(episode[1]) == {"tpcc"} for episode in episodes) else "map"
        meta = {"channel": channel, "episodes": len(episodes)}
        if word in state["metadata"] and state["metadata"][word] != meta:
            raise ValueError("A graphword mixes incompatible channel/scale metadata")
        state["metadata"][word] = meta
        state["counts"][word] += 1
        state["weighted"][word] += graphlet_reliability(episodes, reliability)

    qstag.get_graphlet_selections = observer_function(original, observe)
    try:
        yield state
    finally:
        qstag.get_graphlet_selections = original


def selection_source_sha256():
    return hashlib.sha256(inspect.getsource(qstag.get_graphlet_selections).encode()).hexdigest()
