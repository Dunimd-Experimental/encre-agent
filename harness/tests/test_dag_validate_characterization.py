"""Characterization tests for DAG validation.

Locks the CURRENT behavior of `DagExecutor._validate` (`dag/executor.py`) --
missing-dependency and cycle detection over a task tree.
"""
from __future__ import annotations

from encre.dag.executor import DagExecutor
from encre.swarm.planner import TaskNode, TaskTree


def _node(nid: str, deps: list[str] | None = None) -> TaskNode:
    return TaskNode(id=nid, name=nid.upper(), description=f"task {nid}",
                    dependencies=deps or [])


def _tree(nodes: dict[str, TaskNode], entry: str, exit_: str) -> TaskTree:
    return TaskTree(goal="g", nodes=nodes, entry_nodes=[entry], exit_nodes=[exit_])


def test_valid_tree_returns_none():
    tree = _tree({"a": _node("a"), "b": _node("b", ["a"])}, "a", "b")
    assert DagExecutor._validate(None, tree) is None


def test_missing_dependency_reported():
    tree = _tree({"a": _node("a", ["ghost"])}, "a", "a")
    err = DagExecutor._validate(None, tree)
    assert err is not None
    assert "unknown node" in err


def test_cycle_detected():
    tree = _tree({"a": _node("a", ["b"]), "b": _node("b", ["a"])}, "a", "b")
    err = DagExecutor._validate(None, tree)
    assert err is not None
    assert "cycle" in err


def test_self_cycle_detected():
    tree = _tree({"a": _node("a", ["a"])}, "a", "a")
    err = DagExecutor._validate(None, tree)
    assert err is not None
    assert "cycle" in err


def test_diamond_dependency_valid():
    tree = _tree({
        "a": _node("a"),
        "b": _node("b", ["a"]),
        "c": _node("c", ["a"]),
        "d": _node("d", ["b", "c"]),
    }, "a", "d")
    assert DagExecutor._validate(None, tree) is None
