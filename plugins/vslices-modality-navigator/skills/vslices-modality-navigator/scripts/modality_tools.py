"""Read-only navigation, incremental authoring and audit for the modality contract.

No semantic inference; deliberately independent of other Skills and of network access.
"""
import copy
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path

import modality as mc

META = ("actor", "summary", "reason", "sources")
ANNOTATION = ("summary", "reason", "sources")
ERRORS = (ValueError, OSError, KeyError, TypeError, AttributeError, OverflowError)


def pointer(*parts):
    return "".join("/" + str(p).replace("~", "~0").replace("/", "~1") for p in parts)


def diagnostic(code, location, detail, severity="error"):
    return {"code": code, "pointer": location, "severity": severity, "detail": str(detail)}


def report(diagnostics, **fields):
    levels = {item["severity"] for item in diagnostics}
    status = ("invalid" if "error" in levels else "unverified" if "unverified" in levels
              else "review-required" if "review" in levels else "structurally-consistent")
    return {"status": status, "diagnostics": diagnostics, "semanticVerification": "not-performed", **fields}


def diagnostics(state, candidate=False):
    """Collect independent root, collection, record and exact duplicate diagnostics.

    Use the same contract validator as persistence; at most the first contract error
    per record, plus independently checkable references and duplicates.
    """
    found = []
    def check(code, path, callback):
        try:
            callback()
        except ERRORS as exc:
            found.append(diagnostic(code, path, exc))
    if not isinstance(state, dict):
        return report([diagnostic("state.object", "", "state must be an object")])
    fields = {"schemaVersion", "kind", "scope", "revision", *mc.COLLECTIONS}
    for key in sorted(fields - set(state)):
        found.append(diagnostic("state.missing", pointer(key), "required field absent"))
    for key in sorted(set(state) - fields):
        found.append(diagnostic("state.extra", pointer(key), "unknown field"))
    if state.get("schemaVersion") != mc.VERSION or state.get("kind") != "vslices-modality":
        found.append(diagnostic("state.contract", "", "unknown state contract"))
    check("state.scope", "/scope", lambda: mc.scope(state.get("scope")))
    rev = state.get("revision")
    if type(rev) is not int or rev < (0 if candidate else 1):
        found.append(diagnostic("state.revision", "/revision", "invalid revision"))
    for collection in mc.COLLECTIONS:
        records = state.get(collection)
        if not isinstance(records, dict):
            found.append(diagnostic("collection.object", pointer(collection), "object keyed by stable IDs required"))
            continue
        groups = defaultdict(list)
        for key, item in sorted(records.items()):
            loc = pointer(collection, key)
            check("record.id", loc, lambda: mc.identifier(key, collection + ".id"))
            # Check explicit dangling references independently of the record's first error.
            if isinstance(item, dict):
                for field, target in mc.RELATIONS.get(collection, {}).items():
                    refs, records_target = item.get(field), state.get(target)
                    if isinstance(refs, list) and isinstance(records_target, dict):
                        for i, ref in enumerate(refs):
                            if isinstance(ref, str) and ref not in records_target:
                                found.append(diagnostic("reference.missing", loc + pointer(field, i), ref))
            check("record.contract", loc, lambda: mc.validate_record(state, collection, key, item))
            groups[mc.canonical(item)].append(key)
        for keys in groups.values():
            if len(keys) > 1:
                found.append(diagnostic("record.exact-duplicate", pointer(collection),
                    f"exactly equal records: {', '.join(keys)}; inspect, do not merge automatically", "review"))
    return report(found)


def check_file(path, candidate=False):
    try:
        return diagnostics(mc.load(path), candidate)
    except ERRORS as exc:
        return report([diagnostic("json.read", "", exc)], path=str(path))


def checked_base(path, expected=None):
    base = mc.read(path)
    if expected is not None:
        mc.require(base["expected"] == expected, "stale base; re-read and review")
    return base


def present(path, expected=None):
    base = checked_base(path, expected)
    mc.require(base["state"] is not None, "state absent; review initialization")
    return base


def plan_template(scope_id=None, description=None):
    mc.require((scope_id is None) == (description is None), "provide both scope id and description")
    plan = {k: None for k in META}
    plan["sources"] = []
    plan["operations"] = []
    if scope_id is not None:
        plan["scope"] = {"id": scope_id, "description": description}
        mc.scope(plan["scope"])
    return plan


def record_template(collection):
    assertion = {"kind": None, "text": None, "attributedTo": None, "sources": []}
    if collection == "selection":
        return {"status": "unknown", "modality": None, "basis": assertion, "assessmentIds": []}
    if collection == "assessments":
        return {"modality": None, "feasibility": "unassessed", "basis": assertion, "considerationIds": []}
    if collection == "recommendations":
        return {"action": None, "modality": None, "basis": assertion, "assessmentIds": []}
    mc.choice(collection, mc.COLLECTIONS, "collection")
    return assertion


def operation_template(collection, action):
    mc.choice(collection, mc.COLLECTIONS, "collection")
    op = {"op": action, "collection": collection, "id": "current" if collection == "selection" else None, "summary": None, "reason": None, "sources": []}
    if action == "add":
        op["value"] = record_template(collection)
    elif action == "update":
        op["fields"] = {}
    else:
        mc.choice(action, {"remove"}, "op")
    return op


def edit_record(record, edits):
    """Explicit, ordered nested edits; no inferred paths, merges or cascades."""
    mc.array(edits, "update.edits")
    mc.require(bool(edits), "update.edits must be nonempty")
    for i, edit in enumerate(edits):
        label = f"edit {i}"
        mc.require(isinstance(edit, dict), f"{label}: object required")
        action, ref = edit.get("op"), edit.get("pointer")
        mc.choice(action, {"add", "replace", "remove", "append"}, label)
        mc.exact(edit, ("op", "pointer", "value") if action != "remove" else ("op", "pointer"), label)
        mc.require(isinstance(ref, str) and ref.startswith("/") and not re.search(r"~(?![01])", ref),
                   f"{label}: non-root JSON pointer required")
        if action == "append":
            target = resolve_pointer(record, ref)
            mc.require(isinstance(target, list), f"{label}: append requires existing array")
            target.append(copy.deepcopy(edit["value"]))
            continue
        parent_ref, token = ref.rsplit("/", 1)
        parent = resolve_pointer(record, parent_ref)
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(parent, dict):
            if action == "add":
                mc.require(token not in parent, f"{label}: add requires absent property")
                parent[token] = copy.deepcopy(edit["value"])
            else:
                mc.require(token in parent, f"{label}: property absent")
                if action == "replace":
                    parent[token] = copy.deepcopy(edit["value"])
                else:
                    del parent[token]
        elif isinstance(parent, list):
            mc.require(action != "add", f"{label}: use append for arrays")
            mc.require(re.fullmatch(r"0|[1-9][0-9]*", token) is not None, f"{label}: invalid index")
            index = int(token)
            mc.require(index < len(parent), f"{label}: array index out of range")
            if action == "replace":
                parent[index] = copy.deepcopy(edit["value"])
            else:
                del parent[index]
        else:
            raise ValueError(f"{label}: parent must be object or array")


class CandidateError(ValueError):
    def __init__(self, result):
        self.result = result
        super().__init__("invalid candidate: " + "; ".join(f'{d["pointer"]}: {d["detail"]}' for d in result["diagnostics"]
                                                         if d["severity"] == "error"))


def prepare_operations(before, plan):
    """One annotated operation per record, with explicit field or ordered nested edits."""
    mc.exact(plan, (*META, "operations", *(("scope",) if before is None else ())), "operation plan")
    mc.string(plan["actor"], "plan.actor")
    mc.annotation({k: plan[k] for k in ANNOTATION}, "plan")
    mc.array(plan["operations"], "operations")
    if before is None:
        mc.scope(plan["scope"])
        candidate = mc.empty(plan["scope"], 0)
    else:
        mc.validate(before)
        candidate = copy.deepcopy(before)
    ids, annotations = set(), {}
    resolved = []
    for i, op in enumerate(plan["operations"]):
        mc.require(isinstance(op, dict), f"operation {i}: object required")
        name, action = op.get("collection"), op.get("op")
        mc.choice(name, mc.COLLECTIONS, f"operation {i}.collection")
        mc.choice(action, {"add", "update", "remove"}, f"operation {i}.op")
        required = {"op", "collection", *ANNOTATION}
        if action != "add" or "id" in op:
            required.add("id")
        if action == "add":
            required.add("value")
        elif action == "update":
            mc.require(("fields" in op) != ("edits" in op), f"operation {i}: provide fields or edits, not both")
            required.add("fields" if "fields" in op else "edits")
        mc.exact(op, required, f"operation {i}")
        mc.annotation({k: op[k] for k in ANNOTATION}, f"operation {i}")
        key = op.get("id")
        if action == "add" and key is None and name == "selection":
            key = "current"
        elif action == "add" and key is None:
            # Stable across preview/apply for identical plan and base. Collision is a
            # hard error, not a reason to silently rename an existing record.
            seed = {"scope": candidate["scope"], "base": mc.endpoint(before), "index": i, "operation": op}
            key = "r-" + mc.digest(seed)[:24]
        mc.identifier(key, f"operation {i}.id")
        target = (name, key)
        mc.require(target not in ids, f"operation {i}: multiple operations on {name}/{key}; consolidate explicitly")
        ids.add(target)
        records = candidate[name]
        if action == "add":
            mc.require(key not in records, f"operation {i}: record already exists: {name}/{key}")
            records[key] = copy.deepcopy(op["value"])
        elif action == "update":
            mc.require(key in records, f"operation {i}: missing record {name}/{key}")
            if "fields" in op:
                fields = op["fields"]
                mc.require(isinstance(fields, dict) and set(fields) <= set(records[key]),
                           f"operation {i}: update must replace known top-level fields")
                records[key].update(copy.deepcopy(fields))
            else:
                edit_record(records[key], op["edits"])
        else:
            mc.require(key in records, f"operation {i}: missing record {name}/{key}")
            del records[key]
        annotations[target] = {"collection": name, "id": key, **{k: op[k] for k in ANNOTATION}}
        resolved.append({"index": i, "op": action, "collection": name, "id": key})
    outcome = diagnostics(candidate, candidate=True)
    if outcome["status"] == "invalid":
        raise CandidateError(outcome)
    after, changes = mc.prepare(before, candidate)
    changed = {(c["collection"], c["id"]) for c in changes}
    notes = {**{k: plan[k] for k in META}, "changes": [annotations[(c["collection"], c["id"])] for c in changes]}
    for item in resolved:
        item["changed"] = (item["collection"], item["id"]) in changed
    return candidate, notes, after, changes, resolved, outcome["diagnostics"]


def edges(state):
    if state is None:
        return set()
    return {(collection, key, target, ref)
            for collection, relations in mc.RELATIONS.items()
            for key, record in state[collection].items()
            for field, target in relations.items()
            for ref in record[field]}


def edge_row(edge):
    c, key, target, ref = edge
    return {"from": {"collection": c, "id": key}, "to": {"collection": target, "id": ref}}


def structural_impacts(before, after, changes):
    old, new = edges(before), edges(after)
    affected = {(c["collection"], c["id"]) for c in changes}
    return {"addedReferences": [edge_row(e) for e in sorted(new - old)],
            "removedReferences": [edge_row(e) for e in sorted(old - new)],
            "incomingToChangedRecords": [edge_row(e) for e in sorted(old | new) if e[2:] in affected],
            "semanticImpact": "not-inferred"}


def compact_changes(changes):
    rows = []
    for c in changes:
        old, new = c["before"], c["after"]
        rows.append({"collection": c["collection"], "id": c["id"],
                     "action": "add" if old is None else "remove" if new is None else "update",
                     "changedFields": sorted(k for k in set(old or {}) | set(new or {})
                                             if (old or {}).get(k) != (new or {}).get(k)),
                     "beforeSha256": mc.digest(old) if old is not None else None,
                     "afterSha256": mc.digest(new) if new is not None else None})
    return rows


def preview_operations(path, expected, plan, include_details=False):
    base = checked_base(path, expected)["state"]
    candidate, notes, after, changes, resolved, warnings = prepare_operations(base, plan)
    event = mc.evolution(base, after, changes, notes, "preview", "1970-01-01T00:00:00+00:00")
    mc.require(mc.replay(base, event) == after, "replay mismatch")
    return {"expected": expected, "planSha256": mc.digest(plan), "from": event["from"], "to": event["to"],
            "outcome": event["outcome"], "operations": resolved,
            "changes": event["changes"] if include_details else compact_changes(changes),
            "impacts": structural_impacts(base, after, changes), "diagnostics": warnings,
            "semanticVerification": "not-performed"}


def apply_operations(path, expected, plan, plan_sha256=None):
    if plan_sha256 is not None:
        mc.require(mc.digest(plan) == plan_sha256, "plan changed since preview")
    before = checked_base(path, expected)["state"]
    candidate, notes, after, changes, resolved, warnings = prepare_operations(before, plan)
    result = mc.apply(path, expected, candidate, notes)
    return {**result, "planSha256": mc.digest(plan), "operations": resolved, "diagnostics": warnings}


def context(base):
    state = base["state"]
    return {"scope": state["scope"] if state else None, "endpoint": mc.endpoint(state),
            "expected": base["expected"], "history": base["history"]}


def claims_in(value):
    """Yield all claim objects nested in a record without inferring relevance."""
    if isinstance(value, dict):
        if set(value) == {"kind", "text", "attributedTo", "sources"}:
            yield value
        else:
            for v in value.values():
                yield from claims_in(v)
    elif isinstance(value, list):
        for v in value:
            yield from claims_in(v)


def summary(path, expected=None):
    base = checked_base(path, expected)
    if base["state"] is None:
        return {**context(base), "status": "absent"}
    s = base["state"]
    current = s["selection"].get("current")
    assessments = Counter((r["modality"], r["feasibility"]) for r in s["assessments"].values())
    actions = Counter(r["action"] for r in s["recommendations"].values())
    kinds = Counter(c["kind"] for col in mc.COLLECTIONS for value in s[col].values() for c in claims_in(value))
    return {**context(base), "selection": None if current is None else {
                "status": current["status"], "modality": current["modality"], "basisKind": current["basis"]["kind"]},
            "counts": {k: len(s[k]) for k in mc.COLLECTIONS},
            "assessments": {m: {f: assessments[m, f] for f in sorted(mc.FEASIBILITY)}
                            for m in sorted(mc.MODALITIES)},
            "recommendationsByAction": {k: actions[k] for k in sorted(mc.ACTIONS)},
            "claimKinds": {k: kinds[k] for k in sorted(mc.KINDS)},
            "semanticVerification": "not-performed"}


def page(rows, offset=0, limit=25):
    mc.require(type(offset) is int and offset >= 0 and type(limit) is int and 1 <= limit <= 100,
               "offset must be >=0 and limit 1..100")
    return {"items": rows[offset:offset + limit], "total": len(rows), "offset": offset, "limit": limit,
            "nextOffset": offset + limit if offset + limit < len(rows) else None}


def query(path, collection=None, kind=None, status=None, modality=None, feasibility=None,
          action=None, id_prefix=None, ids_only=False, offset=0, limit=25, expected=None):
    base = present(path, expected)
    state = base["state"]
    rows = []
    for col in ([collection] if collection else mc.COLLECTIONS):
        mc.choice(col, mc.COLLECTIONS, "collection")
        for key, record in sorted(state[col].items()):
            if id_prefix is not None and not key.startswith(id_prefix):
                continue
            if kind is not None and not any(c["kind"] == kind for c in claims_in(record)):
                continue
            if status is not None and (col != "selection" or record["status"] != status):
                continue
            if modality is not None and (col not in {"selection", "assessments", "recommendations"} or record["modality"] != modality):
                continue
            if feasibility is not None and (col != "assessments" or record["feasibility"] != feasibility):
                continue
            if action is not None and (col != "recommendations" or record["action"] != action):
                continue
            rows.append({"collection": col, "id": key, **({} if ids_only else {"value": record})})
    return {**context(base), **page(rows, offset, limit)}


def get(path, collection, key, expected=None):
    base = present(path, expected)
    s = base["state"]
    mc.choice(collection, mc.COLLECTIONS, "collection")
    mc.require(key in s[collection], f"unknown record {collection}/{key}")
    return {**context(base), "collection": collection, "id": key, "value": s[collection][key]}


def references(path, collection, key, expected=None, offset=0, limit=25):
    base = present(path, expected)
    state = base["state"]
    mc.choice(collection, mc.COLLECTIONS, "collection")
    mc.require(key in state[collection], f"unknown record {collection}/{key}")
    rows = []
    for edge in sorted(edges(state)):
        if edge[:2] == (collection, key):
            rows.append({"direction": "outgoing", "collection": edge[2], "id": edge[3]})
        if edge[2:] == (collection, key):
            rows.append({"direction": "incoming", "collection": edge[0], "id": edge[1]})
    return {**context(base), "collection": collection, "id": key, **page(rows, offset, limit),
            "semanticImpact": "not-inferred"}


def audit_data(path):
    """Inspect retained local history and replay the complete state-producing chain."""
    items, events = [], []
    state = None
    state_present = path.exists()
    if mc.lock_path(path).exists() or mc.pending_path(path).exists():
        return report([diagnostic("storage.pending", "", "lock or pending evolution; inspect before audit")]), None, []
    if state_present:
        try:
            state = mc.load(path)
            items.extend(diagnostics(state)["diagnostics"])
            mc.validate(state)
        except ERRORS as exc:
            items.append(diagnostic("state.invalid", "", exc))
            state = None
    paths = sorted(mc.evolution_dir(path).glob("*.json"))
    seen = set()
    for p in paths:
        try:
            pair = mc.ordered_events([p])[0]
            event = pair[1]
            mc.require(mc.final_path(path, event) == p, "evolution filename/identity mismatch")
            mc.require(event["useId"] not in seen, "duplicate evolution use")
            seen.add(event["useId"])
            events.append(pair)
        except ERRORS as exc:
            items.append({**diagnostic("history.file", "", exc), "file": str(p)})
    events.sort(key=lambda pair: (pair[1]["to"]["revision"], pair[1]["outcome"] == "unchanged",
                                 pair[1]["recordedAt"], pair[1]["useId"]))
    by_revision = defaultdict(list)
    for p, event in events:
        by_revision[event["to"]["revision"]].append((p, event))
    prior_revision = 0
    for rev, group in sorted(by_revision.items()):
        if rev != prior_revision + 1:
            items.append(diagnostic("history.gap", "", f"revision {prior_revision + 1}..{rev - 1} absent"))
        producers = [(p, event) for p, event in group if event["outcome"] != "unchanged"]
        if len(producers) > 1:
            items.append(diagnostic("history.fork", "", f"multiple state-producing events for revision {rev}"))
        if not producers:
            items.append(diagnostic("history.missing-producer", "", f"no state-producing event for revision {rev}"))
        prior_revision = rev
    rebuilt = None
    if events:
        try:
            rebuilt = mc.replay_events(events)
        except ERRORS as exc:
            items.append(diagnostic("history.edge", "", exc))
        if state is not None and rebuilt is not None and mc.endpoint(state) != mc.endpoint(rebuilt):
            items.append(diagnostic("history.head", "", "retained history and current state disagree"))
        if not state_present and rebuilt is not None:
            items.append(diagnostic("state.reconstructable", "", "current file absent; review before restore", "review"))
    elif not paths:
        items.append(diagnostic("history.absent", "", "no retained local history; reconstruction not demonstrated", "unverified"))
    # Detect cooperative changes during the audit, including no-op file additions.
    if mc.lock_path(path).exists() or mc.pending_path(path).exists() or paths != sorted(mc.evolution_dir(path).glob("*.json")):
        items.append(diagnostic("storage.changed", "", "history changed during audit; retry"))
    try:
        if path.exists() != state_present or (state is not None and mc.endpoint(mc.current(path)) != mc.endpoint(state)):
            items.append(diagnostic("storage.changed", "", "current state changed during audit; retry"))
    except ERRORS as exc:
        items.append(diagnostic("storage.changed", "", exc))
    result = report(items, current=mc.endpoint(state), reconstructed=mc.endpoint(rebuilt),
                    scope=rebuilt["scope"] if rebuilt else state["scope"] if state else None,
                    historyFiles=len(paths), outcomes=dict(Counter(e["outcome"] for _, e in events)),
                    historySha256=mc.digest([mc.digest(e) for _, e in events]),
                    # The chain cannot attest to absent no-ops without an external inventory.
                    completeness="retained-state-chain-only")
    return result, rebuilt, events


def audit(path):
    return audit_data(path)[0]


def history_rows(path, expected=None, expected_history=None):
    base = present(path, expected)
    checked, rebuilt, events = audit_data(path)
    mc.require(checked["status"] != "invalid", "history audit failed; run audit for diagnostics")
    mc.require(checked["current"] == mc.endpoint(base["state"]), "state changed during history read; retry")
    if expected_history is not None:
        mc.require(checked["historySha256"] == expected_history, "history changed; restart pagination")
    return {**context(base), "historySha256": checked["historySha256"], "auditStatus": checked["status"]}, events


def history(path, expected=None, expected_history=None, offset=0, limit=25):
    meta, events = history_rows(path, expected, expected_history)
    rows = [{"file": str(p), **{k: e[k] for k in ("useId", "recordedAt", "from", "to", "outcome", "actor", "summary")},
             "changeCount": len(e["changes"])} for p, e in events]
    return {**meta, **page(rows, offset, limit)}


def changes(path, from_revision=None, to_revision=None, collection=None, record_id=None,
            expected=None, expected_history=None, offset=0, limit=25):
    if from_revision is not None:
        mc.require(type(from_revision) is int and from_revision >= 0, "from revision must be >= 0")
    if to_revision is not None:
        mc.require(type(to_revision) is int and to_revision >= 1, "to revision must be >= 1")
    mc.require(from_revision is None or to_revision is None or from_revision <= to_revision, "inverted revision interval")
    meta, events = history_rows(path, expected, expected_history)
    rows = []
    for p, event in events:
        rev = event["to"]["revision"]
        if (from_revision is not None and rev <= from_revision) or (to_revision is not None and rev > to_revision):
            continue
        for index, change in enumerate(event["changes"]):
            if (collection is None or change["collection"] == collection) and (record_id is None or change["id"] == record_id):
                rows.append({"file": str(p), "pointer": pointer("changes", index), "useId": event["useId"],
                             "from": event["from"], "to": event["to"], **change})
    return {**meta, **page(rows, offset, limit)}


def restore_local(path):
    checked, rebuilt, events = audit_data(path)
    mc.require(checked["status"] != "invalid" and rebuilt is not None, "history cannot be reconstructed; inspect audit")
    mc.require(not path.exists(), "restore only when state is absent")
    return mc.restore(path, [p for p, _ in events])


def resolve_pointer(value, ref):
    mc.require(isinstance(ref, str) and (ref == "" or ref.startswith("/")), "invalid JSON pointer")
    for token in ref.split("/")[1:]:
        mc.require(not re.search(r"~(?![01])", token), "invalid JSON pointer escape")
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            mc.require(re.fullmatch(r"0|[1-9][0-9]*", token) is not None, "invalid array index")
            index = int(token)
            mc.require(index < len(value), "JSON pointer does not resolve")
            value = value[index]
        elif isinstance(value, dict):
            mc.require(token in value, "JSON pointer does not resolve")
            value = value[token]
        else:
            raise ValueError("JSON pointer does not resolve")
    return value


def source_occurrences(value, path=()):
    if isinstance(value, dict):
        if set(value) == {"locator", "detail"}:
            yield value, pointer(*path)
        else:
            for key, item in sorted(value.items()):
                yield from source_occurrences(item, (*path, key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from source_occurrences(item, (*path, index))


def check_binding(root, binding):
    """Validate explicitly mapped local evidence, never fetch a locator."""
    mc.require(isinstance(binding, dict) and "path" in binding and
               set(binding) <= {"path", "sha256", "pointer", "expectedValue"}, "invalid source binding")
    mc.string(binding["path"], "binding.path")
    mc.require("expectedValue" not in binding or "pointer" in binding, "expectedValue requires pointer")
    path = Path(binding["path"])
    mc.require(not path.is_absolute() and ".." not in path.parts, "path must be relative, without traversal")
    resolved = (root / path).resolve()
    mc.require(resolved.is_relative_to(root), "source escapes supplied root")
    if "sha256" in binding:
        mc.require(isinstance(binding["sha256"], str) and re.fullmatch(r"[a-f0-9]{64}", binding["sha256"]),
                   "invalid expected sha256")
    if not resolved.is_file():
        return {"status": "unverified", "detail": "bound file unavailable"}
    try:
        content = resolved.read_bytes()
    except OSError as exc:
        return {"status": "unverified", "detail": str(exc)}
    actual = hashlib.sha256(content).hexdigest()
    result = {"status": "located", "sha256": actual}
    if "sha256" in binding:
        mc.require(actual == binding["sha256"], "source byte digest mismatch")
        result["status"] = "matched-digest"
    if "pointer" in binding:
        import json
        value = json.loads(content.decode("utf-8"), object_pairs_hook=mc.reject_duplicates,
                           parse_constant=mc.reject_constant)
        actual_value = resolve_pointer(value, binding["pointer"])
        result["pointer"] = binding["pointer"]
        result["pointerSha256"] = mc.digest(actual_value)
        result["pointerStatus"] = "resolved"
        if "expectedValue" in binding:
            mc.require(mc.canonical(actual_value) == mc.canonical(binding["expectedValue"]),
                       "source JSON pointer value mismatch")
            result["pointerStatus"] = "matched-exact-value"
    return result


def sources_report(path, root=None, bindings=None, include_history=False, expected=None, offset=0, limit=25):
    base = present(path, expected)
    if bindings is None:
        bindings = {}
    mc.require(isinstance(bindings, dict), "bindings must map exact locators to local files")
    mc.require(not bindings or root is not None, "explicit source root required with bindings")
    if root is not None:
        root = Path(root).resolve()
        mc.require(root.is_dir(), "source root must be a directory")
    occurrences = defaultdict(list)
    for src, ptr in source_occurrences(base["state"]):
        occurrences[src["locator"]].append({"file": str(path), "pointer": ptr})
    if include_history:
        meta, events = history_rows(path, expected=base["expected"])
        for p, event in events:
            for src, ptr in source_occurrences(event):
                occurrences[src["locator"]].append({"file": str(p), "pointer": ptr})
    else:
        meta = context(base)
    rows, issues = [], []
    if include_history and meta["auditStatus"] == "unverified":
        issues.append(diagnostic("history.absent", "", "historical sources cannot be inventoried", "unverified"))
    for locator, uses in sorted(occurrences.items()):
        if locator not in bindings:
            check = {"status": "unverified", "detail": "no explicit local binding"}
        else:
            try:
                check = check_binding(root, bindings[locator])
            except ERRORS as exc:
                check = {"status": "invalid", "detail": str(exc)}
        if check["status"] in {"unverified", "invalid"}:
            issues.append(diagnostic("source." + check["status"], "", locator + ": " + check["detail"],
                                     "error" if check["status"] == "invalid" else "unverified"))
        rows.append({"locator": locator, "occurrenceCount": len(uses), "occurrences": uses, **check})
    unused = sorted(set(bindings) - set(occurrences))
    for locator in unused:
        issues.append(diagnostic("source.unused-binding", "", locator, "review"))
    return {**meta, **report(issues, counts=dict(Counter(row["status"] for row in rows)), unusedBindings=unused,
                             **page(rows, offset, limit))}


def add_commands(sub):
    def state_command(command):
        p = sub.add_parser(command)
        p.add_argument("state", type=Path)
        return p
    def base_arg(p):
        p.add_argument("--expected")
    def pagination(p):
        p.add_argument("--offset", type=int, default=0)
        p.add_argument("--limit", type=int, default=25)
    p = sub.add_parser("template", help="draft input skeleton to stdout (not a persisted result)")
    p.add_argument("--scope-id")
    p.add_argument("--description")
    p.add_argument("--collection", choices=mc.COLLECTIONS)
    p.add_argument("--op", choices=("add", "update", "remove"), default="add")
    for name in ("init", "preview-ops", "apply-ops"):
        p = state_command(name)
        p.add_argument("--plan", required=True, type=Path)
        if name != "init":
            p.add_argument("--expected", required=True)
        if name != "preview-ops":
            p.add_argument("--plan-sha256")
        else:
            p.add_argument("--details", action="store_true", help="include complete before/after records and annotations")
    p = state_command("diagnose")
    p.add_argument("--candidate", action="store_true")
    p = state_command("summary")
    base_arg(p)
    p = state_command("query")
    base_arg(p)
    pagination(p)
    p.add_argument("--collection", choices=mc.COLLECTIONS)
    p.add_argument("--kind", choices=sorted(mc.KINDS))
    p.add_argument("--status", choices=sorted(mc.SELECTION_STATUSES))
    p.add_argument("--modality", choices=sorted(mc.MODALITIES))
    p.add_argument("--feasibility", choices=sorted(mc.FEASIBILITY))
    p.add_argument("--action", choices=sorted(mc.ACTIONS))
    p.add_argument("--id-prefix")
    p.add_argument("--ids-only", action="store_true")
    for name in ("get", "references"):
        p = state_command(name)
        base_arg(p)
        p.add_argument("collection", choices=mc.COLLECTIONS)
        p.add_argument("id")
        if name == "references":
            pagination(p)
    state_command("audit")
    state_command("restore-local")
    for name in ("history", "changes"):
        p = state_command(name)
        base_arg(p)
        pagination(p)
        p.add_argument("--expected-history")
        if name == "changes":
            p.add_argument("--from-revision", type=int)
            p.add_argument("--to-revision", type=int)
            p.add_argument("--collection", choices=mc.COLLECTIONS)
            p.add_argument("--id")
    p = state_command("sources")
    base_arg(p)
    pagination(p)
    p.add_argument("--root", type=Path)
    p.add_argument("--bindings", type=Path)
    p.add_argument("--include-history", action="store_true")


def dispatch(args):
    try:
        return execute(args)
    except CandidateError as exc:
        return {**exc.result, "command": args.command}
    except ERRORS as exc:
        return report([diagnostic("command.failed", "", exc)], command=args.command)


def execute(args):
    command = args.command
    if command == "template":
        if args.collection:
            mc.require(args.scope_id is None and args.description is None, "record template does not accept scope")
            return operation_template(args.collection, args.op)
        return plan_template(args.scope_id, args.description)
    path = args.state
    if command in {"init", "preview-ops", "apply-ops"}:
        plan = mc.load(args.plan)
        if command == "preview-ops":
            return preview_operations(path, args.expected, plan, args.details)
        return apply_operations(path, "absent" if command == "init" else args.expected, plan, args.plan_sha256)
    if command == "diagnose":
        return check_file(path, args.candidate)
    if command == "summary":
        return summary(path, args.expected)
    if command == "query":
        return query(path, args.collection, args.kind, args.status, args.modality, args.feasibility,
                     args.action, args.id_prefix, args.ids_only, args.offset, args.limit, args.expected)
    if command == "get":
        return get(path, args.collection, args.id, args.expected)
    if command == "references":
        return references(path, args.collection, args.id, args.expected, args.offset, args.limit)
    if command == "audit":
        return audit(path)
    if command == "restore-local":
        return restore_local(path)
    if command == "history":
        return history(path, args.expected, args.expected_history, args.offset, args.limit)
    if command == "changes":
        return changes(path, args.from_revision, args.to_revision, args.collection, args.id,
                       args.expected, args.expected_history, args.offset, args.limit)
    if command == "sources":
        return sources_report(path, args.root, mc.load(args.bindings) if args.bindings else None,
                              args.include_history, args.expected, args.offset, args.limit)
    raise ValueError("unknown command " + command)
