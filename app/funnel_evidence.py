"""One private workspace's rebuildable dependency projection (ADR-012).

Keys point to immutable, versioned records in an authorized workspace. Their
contents, dates, locators and access checks stay with the authoritative store.
A fit node records a decision, including negative decisions. It grants no rights.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class EvidenceSummary:
    origins: tuple[str, ...]
    contradictions: tuple[str, ...]

    @property
    def uncontested(self) -> bool:
        """Necessary, never sufficient for a positive demand decision."""
        return bool(self.origins) and not self.contradictions


@dataclass(frozen=True)
class _Node:
    kind: str
    parents: tuple[str, ...]
    origin: str | None


# A support or counterclaim may cite multiple fragments. A need always belongs
# to one account. It cannot depend on a product, role or contact.
_PARENTS = {
    "source": (), "account": (), "offer": (), "fragment": ("source",),
    "fit": ("need", "offer"), "role": ("fit",), "permission": ("role",),
    "action": ("permission",), "observation": ("action",),
}


def _allowed(kind, kinds):
    if kind in {"claim", "counterclaim"}:
        return set(kinds) == {"fragment"}
    if kind == "need":
        return (kinds.count("account") == 1 and len(kinds) > 1
                and set(kinds) <= {"account", "claim", "counterclaim"})
    return kind in _PARENTS and sorted(kinds) == sorted(_PARENTS[kind])


def _key(value):
    return isinstance(value, str) and 0 < len(value) <= 256 and not any(c.isspace() for c in value)


def _digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class EvidenceGraph:
    """An append-only DAG. Never share an instance between workspace scopes."""

    def __init__(self, scope: str):
        if not _key(scope):
            raise ValueError("invalid scope")
        self._scope = scope
        self._nodes: dict[str, _Node] = {}
        self._stale: set[str] = set()
        self._withdrawn: list[str] = []
        self._frontier: dict[str, int] = {}
        self._retracted: set[str] = set()

    def is_current(self, node_id: str) -> bool:
        return node_id in self._nodes and node_id not in self._stale

    def add(self, node_id: str, kind: str, *, parents=(), origin: str | None = None) -> None:
        if not _key(node_id) or node_id in self._nodes:
            raise ValueError("invalid or reused version key")
        if not isinstance(parents, (tuple, list)) or not all(_key(k) and self.is_current(k) for k in parents):
            raise ValueError("unknown or withdrawn dependency")
        kinds = [self._nodes[k].kind for k in parents]
        if len(set(parents)) != len(parents) or not _allowed(kind, kinds):
            raise ValueError("invalid dependency types")
        if kind == "source":
            if not _key(origin) or origin in self._retracted:
                raise ValueError("missing or retracted canonical origin")
        elif origin is not None:
            raise ValueError("only a source has an origin")
        self._nodes[node_id] = _Node(kind, tuple(parents), origin)

    def assess(self, need_id: str) -> EvidenceSummary:
        if not self.is_current(need_id) or self._nodes[need_id].kind != "need":
            raise ValueError("expected a current need")
        origins = {"claim": set(), "counterclaim": set()}
        for key in self._nodes[need_id].parents:
            claim = self._nodes[key]
            if claim.kind in origins:
                for fragment in claim.parents:
                    source, = self._nodes[fragment].parents
                    origins[claim.kind].add(self._nodes[source].origin)
        return EvidenceSummary(tuple(sorted(origins["claim"])), tuple(sorted(origins["counterclaim"])))

    def withdraw(self, node_id: str) -> dict[str, str]:
        """Return the impacted pair runs and their first invalid dependency.

        Retraction of an origin covers mirrors. To discard just a faulty
        quotation, withdraw the fragment instead. Rebuilds replay withdrawals.
        """
        if node_id not in self._nodes:
            raise ValueError("unknown dependency")
        if not self.is_current(node_id):
            return {}
        root = self._nodes[node_id]
        if root.kind not in {"account", "offer", "source", "fragment", "claim", "counterclaim",
                             "need", "role", "permission"}:
            raise ValueError("withdraw a dependency rather than a decision")
        changed = {"account": "identity", "offer": "offer", "role": "role",
                   "permission": "permission"}.get(root.kind, "evidence")
        impacted = {}
        removed = {node_id}
        if root.kind == "source":
            self._retracted.add(root.origin)
            removed.update(k for k, node in self._nodes.items() if node.origin == root.origin)
        if root.kind in {"role", "permission"}:
            role = root if root.kind == "role" else self._nodes[root.parents[0]]
            impacted[role.parents[0]] = changed
        # Parents always precede their children. One pass suffices, even if a
        # shared fragment feeds different decisions in the same workspace.
        for key, node in self._nodes.items():
            if any(parent in removed for parent in node.parents):
                removed.add(key)
                if node.kind == "fit":
                    # A second withdrawal may require a deeper rewind even
                    # when the decision is already stale (offer, then source).
                    level = {"identity": 1, "evidence": 2, "offer": 3}[changed]
                    if level < self._frontier.get(key, 4):
                        impacted[key] = changed
                        self._frontier[key] = level
        self._stale.update(removed)
        self._withdrawn.append(node_id)
        return impacted

    def snapshot(self) -> dict:
        rows = [{"id": key, "kind": n.kind, "parents": list(n.parents), "origin": n.origin}
                for key, n in self._nodes.items()]
        data = {"version": 1, "scope": self._scope, "nodes": rows, "withdrawn": list(self._withdrawn)}
        return {**data, "checksum": _digest(data)}

    @classmethod
    def restore(cls, scope: str, payload: dict) -> EvidenceGraph:
        """Rebuild from a private snapshot. Checksum detects drift, not authorship."""
        data = dict(payload)
        if data.pop("checksum", None) != _digest(data) or data.get("scope") != scope or data.get("version") != 1:
            raise ValueError("invalid evidence snapshot")
        graph = cls(scope)
        for row in data["nodes"]:
            graph.add(row["id"], row["kind"], parents=row["parents"], origin=row["origin"])
        for key in data["withdrawn"]:
            graph.withdraw(key)
        if graph.snapshot() != payload:
            raise ValueError("inconsistent evidence history")
        return graph
