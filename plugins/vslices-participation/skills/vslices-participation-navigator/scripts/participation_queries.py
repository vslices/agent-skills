"""Read-only, bounded navigation. No implicit network reads or authority inference."""
import json
import os
from pathlib import Path

import participation as p


def summary(state):
    return {"stateId": state["id"], "scope": state["scope"], "endpoint": p.endpoint(state),
            "counts": {c: len(state[c]) for c in p.COLLECTIONS},
            "statuses": {c: {s: sum(r["status"] == s for r in state[c].values()) for s in sorted(p.STATUS[c])}
                         for c in p.STATUS}}


def source(path):
    path = Path(path).resolve()
    try:
        state, history = p.head(path)
        if state is None:
            return {"path": str(path), "status": "not-found"}, None
        return {"path": str(path), "status": "found", "stateId": state["id"],
                "endpoint": p.endpoint(state), "history": history}, state
    except OSError as exc:
        return {"path": str(path), "status": "inaccessible", "detail": str(exc)}, None
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return {"path": str(path), "status": "indeterminate", "detail": str(exc)}, None


def sources(paths):
    result = []
    for path in sorted({Path(x).resolve() for x in paths}):
        result.append(source(path))
    return result


def provenance(src):
    return {k: src[k] for k in ("path", "stateId", "endpoint")}


def divergences(items):
    by_state, by_entity = {}, {}
    for src, state in items:
        if state is None:
            continue
        by_state.setdefault(state["id"], []).append(src)
        for coll in p.COLLECTIONS:
            for key, rec in state[coll].items():
                by_entity.setdefault(key, []).append({"source": provenance(src), "collection": coll,
                                                        "digest": p.digest(rec)})
    return {"states": [{"stateId": key, "copies": values,
                        "divergent": len({v["endpoint"]["digest"] for v in values}) > 1}
                       for key, values in sorted(by_state.items()) if len(values) > 1],
            "entities": [{"entityId": key, "copies": values,
                          "divergent": len({(v["collection"], v["digest"]) for v in values}) > 1}
                         for key, values in sorted(by_entity.items()) if len(values) > 1]}


def discover(paths, roots, follow=False, limit=100):
    p.require(0 < limit <= 10000, "discovery limit must be 1..10000")
    authorized = {Path(r).resolve() for r in roots}
    explicit = {Path(x).resolve() for x in paths}
    queue, diagnostics = set(explicit), []
    for root in sorted(authorized):
        if not root.is_dir():
            diagnostics.append({"path": str(root), "status": "inaccessible" if root.exists() else "not-found"})
            continue
        def error(exc):
            diagnostics.append({"path": str(exc.filename), "status": "inaccessible", "detail": str(exc)})
        for directory, dirs, files in os.walk(root, onerror=error, followlinks=False):
            dirs[:] = sorted(d for d in dirs if d not in (".git", "node_modules", "__pycache__") and
                             not (Path(directory) / d).is_symlink())
            if Path(directory).name == ".vslices" and "participation.json" in files:
                candidate = (Path(directory) / "participation.json").resolve()
                if candidate.is_relative_to(root):
                    queue.add(candidate)
                else:
                    diagnostics.append({"path": str(candidate), "status": "inaccessible", "detail": "outside root"})
            if len(queue) > limit:
                break
    found, unresolved, seen = [], [], set()
    while queue - seen and len(seen) < limit:
        path = min(queue - seen)
        seen.add(path)
        src, state = source(path)
        found.append((src, state))
        if not follow or state is None:
            continue
        for coll in p.COLLECTIONS:
            for key, rec in state[coll].items():
                for ref in p.records_refs(rec):
                    locator = ref["locator"]
                    if p.locator_is_local(locator, state["id"]):
                        continue
                    if locator.startswith("state:"):
                        unresolved.append({"from": provenance(src), "entityId": key, "reference": ref})
                        continue
                    if "://" not in locator and not locator.startswith(("git:", "urn:", "file:")) and locator.endswith(".json"):
                        target = (path.parent / locator).resolve()
                        if target in explicit or any(target.is_relative_to(root) for root in authorized):
                            queue.add(target)
                            continue
                    unresolved.append({"from": provenance(src), "entityId": key, "reference": ref})
    for item in unresolved:
        locator = item["reference"]["locator"]
        item["status"] = "candidate" if locator.startswith("state:") and any(
            s and s["id"] == locator[6:] for _, s in found) else "indeterminate"
    return {"status": "found" if any(s for _, s in found) else "not-found" if not diagnostics and
            not (queue - seen) and all(x["status"] == "not-found" for x, _ in found) else "indeterminate",
            "sources": [x for x, _ in found], "diagnostics": diagnostics, "references": unresolved,
            "divergences": divergences(found), "limits": {"roots": sorted(map(str, authorized)),
            "explicit": sorted(map(str, explicit)), "follow": follow, "limit": limit,
            "truncated": bool(queue - seen), "network": False}}


def temporal(rec, coll):
    if coll == "relations":
        return rec["validFrom"], rec["validUntil"]
    if coll in p.STATUS:
        return rec["origin"]["startedAt"], rec["origin"]["startedAt"]
    value = rec.get("occurredAt")
    if isinstance(value, dict):
        return value["from"], value["to"]
    return value, value


def upper(value):
    if value is None:
        return None
    result = p.moment(value, "time")
    if len(value) == 10:
        return result + p.dt.timedelta(days=1) - p.dt.timedelta(microseconds=1)
    return result


def time_match(rec, coll, start, end):
    if start is None and end is None:
        return "not-filtered"
    first, last = temporal(rec, coll)
    a, b = p.moment(first, "time"), upper(last)
    if (b is not None and start is not None and b < start) or (a is not None and end is not None and a > end):
        return "outside"
    return "indeterminate" if a is None or b is None else "overlap"


def query(items, args):
    start, end = p.moment(args.start, "from"), upper(args.end)
    p.require(start is None or end is None or start <= end, "reversed search time")
    p.require(args.offset >= 0 and 0 < args.limit <= 1000, "invalid pagination")
    rows = []
    unknown = 0
    for src, state in items:
        if state is None:
            continue
        for coll in ([args.collection] if args.collection else p.COLLECTIONS):
            for key, rec in state[coll].items():
                expanded = [rec]
                for _, target, entity in p.links(rec, coll):
                    if target == "claims" and entity in state[target]:
                        expanded.append(state[target][entity])
                searchable = json.dumps(expanded, ensure_ascii=False).casefold()
                if args.q and not all(term.casefold() in searchable for term in args.q.split()):
                    continue
                if args.status and rec.get("status") != args.status or args.kind and rec.get("kind") != args.kind:
                    continue
                related = {(t, k) for _, t, k in p.links(rec, coll)} | {(coll, key)}
                if args.actor and ("actors", args.actor) not in related or args.effort and ("efforts", args.effort) not in related:
                    continue
                if args.evidence and not any(args.evidence.casefold() in r["locator"].casefold()
                                             for v in expanded for r in p.records_refs(v)):
                    continue
                match = time_match(rec, coll, start, end)
                unknown += int(match == "indeterminate")
                if match == "outside" or match == "indeterminate" and not args.include_unknown:
                    continue
                fields = args.fields.split(",") if args.fields else ["id", "name", "description", "status", "kind"]
                if args.full:
                    projected = rec
                else:
                    projected = {k: rec[k] for k in fields if k in rec}
                rows.append({"source": provenance(src), "collection": coll, "entityId": key,
                             "record": projected, "temporalMatch": match, "_sort": str(rec.get(args.sort, "")).casefold()})
    sort_key = lambda row: (row["_sort"], row["collection"],
                            row["entityId"], row["source"]["path"])
    rows.sort(key=sort_key)
    for row in rows:
        del row["_sort"]
    return {"sources": [x for x, _ in items], "divergences": divergences(items),
            "total": len(rows), "indeterminateTemporalCount": unknown, "offset": args.offset, "limit": args.limit,
            "matches": rows[args.offset:args.offset + args.limit],
            "status": "found" if rows else "indeterminate" if unknown or any(not s for _, s in items) else "not-found",
            "limits": {"match": "literal terms; no semantic inference", "time": "origin start for effort/participation; occurrence or relation extent otherwise",
                       "unknownIncluded": args.include_unknown}}


def get(items, coll, key):
    return [{"source": provenance(src), "collection": coll, "entityId": key, "record": state[coll][key]}
            for src, state in items if state and key in state[coll]]


def ref_status(ref, src, items):
    locator = ref["locator"]
    if p.locator_is_local(locator, src["stateId"]):
        candidates = [(s, state) for s, state in items if state and s["path"] == src["path"]]
    elif locator.startswith("state:"):
        candidates = [(s, state) for s, state in items if state and state["id"] == locator[6:]]
    else:
        target = (Path(src["path"]).parent / locator).resolve() if "://" not in locator else None
        candidates = [(s, state) for s, state in items if state and target == Path(s["path"])]
    matched = []
    sel = (ref.get("selector") or "").split("/")
    for s, state in candidates:
        if len(sel) != 3 or sel[1] not in p.COLLECTIONS or sel[2] not in state[sel[1]]:
            continue
        rev, digest = ref.get("revision"), ref.get("digest")
        matched.append({"source": provenance(s), "status": "resolved" if
                        (rev is None or rev == state["revision"]) and (digest is None or digest == p.digest(state))
                        else "revision-or-digest-mismatch"})
    return {"reference": ref, "status": "resolved" if len(matched) == 1 and matched[0]["status"] == "resolved"
            else "candidate" if matched else "indeterminate", "candidates": matched}


def navigate(items, key, depth, direction):
    p.require(0 <= depth <= 20, "depth must be 0..20")
    seen, frontier, edges = {key}, {key}, []
    used = set()
    for level in range(depth):
        next_ids = set()
        for src, state in items:
            if not state:
                continue
            for rid, rec in sorted(state["relations"].items()):
                a, b = rec["sourceEffortId"], rec["targetEffortId"]
                reachable = set()
                if direction in ("out", "both") and a in frontier:
                    reachable.add(b)
                if direction in ("in", "both") and b in frontier:
                    reachable.add(a)
                if not reachable:
                    continue
                edge_id = (src["path"], rid)
                if edge_id not in used:
                    edges.append({"source": provenance(src), "depth": level + 1, "relation": rec})
                    used.add(edge_id)
                next_ids |= reachable - seen
        frontier = next_ids
        seen |= next_ids
        if not frontier:
            break
    return {"sources": [x for x, _ in items], "divergences": divergences(items),
            "efforts": [{"effortId": k, "candidates": get(items, "efforts", k)} for k in sorted(seen)],
            "relations": edges, "depth": depth, "direction": direction,
            "limits": "ID matches are navigation candidates; no equivalence, transitivity, or state propagation inferred"}


def diagnose(path):
    checks = {"stateExists": path.is_file(), "lockPresent": p.lock_path(path).exists(),
              "pendingPresent": p.pending(path).exists(), "historyFiles": len(p.history_paths(path))}
    try:
        status = p.audit(path) if checks["stateExists"] else {"status": "absent"}
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        status = {"status": "indeterminate", "detail": str(exc)}
    return {"path": str(path), **checks, "audit": status,
            "recovery": "inspect stale lock before removal; recover pending; restore-local only from retained history"}


def add_commands(sub):
    a = sub.add_parser("discover")
    a.add_argument("--path", action="append", default=[])
    a.add_argument("--root", action="append", default=[])
    a.add_argument("--follow", action="store_true")
    a.add_argument("--limit", type=int, default=100)
    a = sub.add_parser("query")
    a.add_argument("paths", nargs="+")
    a.add_argument("--collection", choices=p.COLLECTIONS)
    for arg in ("q", "status", "kind", "actor", "effort", "evidence", "fields"):
        a.add_argument("--" + arg)
    a.add_argument("--from", dest="start")
    a.add_argument("--to", dest="end")
    a.add_argument("--include-unknown", action="store_true")
    a.add_argument("--full", action="store_true")
    a.add_argument("--sort", choices=("id", "name", "status", "kind", "description"), default="id")
    a.add_argument("--offset", type=int, default=0)
    a.add_argument("--limit", type=int, default=50)
    for cmd in ("get", "references"):
        a = sub.add_parser(cmd)
        a.add_argument("collection", choices=p.COLLECTIONS)
        a.add_argument("entity_id")
        a.add_argument("paths", nargs="+")
    a = sub.add_parser("navigate")
    a.add_argument("effort")
    a.add_argument("paths", nargs="+")
    a.add_argument("--depth", type=int, default=1)
    a.add_argument("--direction", choices=("in", "out", "both"), default="both")
    for cmd in ("history", "changes"):
        a = sub.add_parser(cmd)
        a.add_argument("path", type=Path)
        a.add_argument("--revision", type=int)
        a.add_argument("--entity")
        a.add_argument("--from", dest="start")
        a.add_argument("--to", dest="end")
        a.add_argument("--offset", type=int, default=0)
        a.add_argument("--limit", type=int, default=50)


def dispatch(args):
    cmd = args.command
    if cmd == "discover":
        p.require(args.path or args.root, "provide explicit paths or roots")
        return discover(args.path, args.root, args.follow, args.limit)
    if cmd in ("history", "changes"):
        path = args.path.resolve()
        audited = p.audit(path)
        p.require(audited["status"] == "structurally-consistent", "history not verified")
        events = p.ordered_events(p.history_paths(path))
        start, end = p.moment(args.start, "from"), upper(args.end)
        p.require(start is None or end is None or start <= end, "reversed interval")
        p.require(args.offset >= 0 and 0 < args.limit <= 1000, "invalid pagination")
        rows = []
        for file, e in events:
            at = p.moment(e["recordedAt"], "recordedAt")
            if args.revision and args.revision != e["to"]["revision"] or start and start > at or end and end < at:
                continue
            changes = [c for c in e["changes"] if not args.entity or c["entityId"] == args.entity]
            if args.entity and not changes:
                continue
            row = {"path": str(file), **{k: v for k, v in e.items() if k != "changes"}, "changeCount": len(changes)}
            if cmd == "changes":
                row["changes"] = changes
            rows.append(row)
        p.require(p.audit(path) == audited, "history changed during read; retry")
        return {"status": "found" if rows else "not-found", "total": len(rows),
                "events": rows[args.offset:args.offset + args.limit], "audit": audited}
    items = sources(args.paths)
    if cmd == "query":
        return query(items, args)
    if cmd == "navigate":
        return navigate(items, args.effort, args.depth, args.direction)
    records = get(items, args.collection, args.entity_id)
    if cmd == "references":
        for row in records:
            row["references"] = [ref_status(r, row["source"], items) for r in p.records_refs(row.pop("record"))]
    return {"status": "found" if records else "indeterminate" if any(not s for _, s in items) else "not-found",
            "records": records, "sources": [x for x, _ in items], "divergences": divergences(items)}
