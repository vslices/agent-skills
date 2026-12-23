"""Participation Navigator: independent local JSON continuity, standard library only."""
import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile
import uuid
from contextlib import contextmanager
from pathlib import Path

VERSION = "0.1.0"
KIND = "vslices-participation"
COLLECTIONS = ("efforts", "actors", "participations", "contributions", "relations", "claims")
FIELDS = {
    "efforts": "id name description purpose status origin references",
    "actors": "id name description kind references",
    "participations": "id actorId effortId description status roles responsibilities commitments authority origin references",
    "contributions": "id effortId description attributions kind intention result occurredAt references",
    "relations": "id sourceEffortId targetEffortId kind description attributedTo validFrom validUntil references",
    "claims": "id kind description attributedTo references",
}
STATUS = {"efforts": {"proposed", "active", "paused", "completed", "discontinued", "unknown"},
          "participations": {"proposed", "active", "paused", "ended", "unknown"}}
CLAIM_KINDS = {"observed", "interpretation", "proposal", "decision", "unknown", "conflict"}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
EVENT_NAME = re.compile(r"[0-9]{8,}-[a-f0-9]{32}\.json")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def exact(obj, fields, label, optional=()):
    required = set(fields.split() if isinstance(fields, str) else fields)
    require(isinstance(obj, dict) and required <= obj.keys() <= required | set(optional),
            f"{label}: expected fields {sorted(required)} (optional {sorted(optional)})")


def string(value, label, nullable=False):
    require((nullable and value is None) or (isinstance(value, str) and bool(value.strip())),
            f"{label}: expected nonempty string")


def ident(value, label):
    require(isinstance(value, str) and ID.fullmatch(value), f"{label}: invalid identifier")


def array(value, label):
    require(isinstance(value, list), f"{label}: expected array")


def choice(value, allowed, label):
    require(isinstance(value, str) and value in allowed, f"{label}: invalid value {value!r}")


def unique_ids(value, label):
    array(value, label)
    for v in value:
        ident(v, label)
    require(len(value) == len(set(value)), f"{label}: duplicate IDs")


def moment(value, label, nullable=True):
    if value is None and nullable:
        return None
    string(value, label)
    try:
        # Dates have day precision; timestamps must have an explicit offset.
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            return dt.datetime.combine(dt.date.fromisoformat(value), dt.time(), dt.timezone.utc)
        result = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        require("T" in value and result.tzinfo is not None, f"{label}: timestamp needs offset")
        return result.astimezone(dt.timezone.utc)
    except (ValueError, OverflowError) as exc:
        raise ValueError(f"{label}: invalid date or timestamp: {value!r}") from exc


def bounds(start, end, label):
    a, b = moment(start, label), moment(end, label)
    require(a is None or b is None or a <= b or
            (len(end) == 10 and a.date() == b.date()), f"{label}: reversed interval")


def extent(value, label):
    if value is None:
        return
    if isinstance(value, str):
        moment(value, label, False)
        return
    exact(value, "from to description", label)
    bounds(value["from"], value["to"], label)
    string(value["description"], label, True)


def references(value, label):
    array(value, label)
    for i, ref in enumerate(value):
        loc = f"{label}/{i}"
        exact(ref, "locator", loc, ("selector", "description", "revision", "digest"))
        string(ref["locator"], loc)
        for k in ("selector", "description", "digest"):
            string(ref.get(k), loc + "/" + k, True)
        require(ref.get("revision") is None or
                (type(ref["revision"]) is int and ref["revision"] >= 1) or
                (isinstance(ref["revision"], str) and ref["revision"].strip()), loc + ": invalid revision")


def origin(value, label):
    exact(value, "kind description startedAt recognizedAt recordedAt attributedTo references", label)
    choice(value["kind"], {"initiated", "discovered", "mixed", "unknown"}, label)
    string(value["description"], label)
    for k in ("startedAt", "recognizedAt", "recordedAt"):
        moment(value[k], f"{label}/{k}", k != "recordedAt")
    unique_ids(value["attributedTo"], label)
    references(value["references"], label)


def knowledge(value, label):
    require(isinstance(value, dict), f"{label}: expected KnowledgeReference")
    if value.get("kind") == "inline":
        exact(value, "kind value", label)
        exact(value["value"], "description", label, ("kind", "attributedTo", "references"))
        string(value["value"]["description"], label)
        if "kind" in value["value"]:
            choice(value["value"]["kind"], CLAIM_KINDS, label)
        unique_ids(value["value"].get("attributedTo", []), label)
        references(value["value"].get("references", []), label)
    else:
        exact(value, "kind claimId", label)
        choice(value["kind"], {"reference"}, label)
        ident(value["claimId"], label)


def records_refs(value):
    """Yield reference objects anywhere in an explicitly structured record."""
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "references" and isinstance(child, list):
                yield from child
            else:
                yield from records_refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from records_refs(child)


def pointer(collection, entity_id):
    return f"/{collection}/{entity_id}"


def locator_is_local(locator, state_id):
    return locator in ("#", f"state:{state_id}")


def links(record, collection):
    """Explicit internal IDs, including evidence-backed external IDs, never text inference."""
    for key, target in (("actorId", "actors"), ("effortId", "efforts"),
                        ("sourceEffortId", "efforts"), ("targetEffortId", "efforts")):
        if key in record:
            yield key, target, record[key]
    for field in ("attributedTo",):
        for actor_id in record.get(field, []):
            yield field, "actors", actor_id
    for attr in record.get("attributions", []):
        yield "attributions", "actors", attr["actorId"]
    for actor_id in record.get("origin", {}).get("attributedTo", []):
        yield "origin.attributedTo", "actors", actor_id
    for field in ("purpose", "roles", "responsibilities", "commitments", "authority"):
        value = record.get(field)
        for item in (value if isinstance(value, list) else [value]):
            if not isinstance(item, dict):
                continue
            if item.get("kind") == "reference":
                yield field, "claims", item["claimId"]
            elif item.get("kind") == "inline":
                for a in item["value"].get("attributedTo", []):
                    yield field + ".attributedTo", "actors", a


def validate_record(collection, key, rec):
    label = f"/{collection}/{key}"
    exact(rec, FIELDS[collection], label)
    ident(key, label)
    require(rec["id"] == key, f"{label}: key and id mismatch")
    string(rec["description"], label)
    references(rec["references"], label)
    if "name" in rec:
        string(rec["name"], label)
    if "kind" in rec:
        string(rec["kind"], label)
    if collection in STATUS:
        choice(rec["status"], STATUS[collection], label)
        origin(rec["origin"], label + "/origin")
    if collection == "efforts":
        if rec["purpose"] is not None:
            knowledge(rec["purpose"], label + "/purpose")
    elif collection == "participations":
        for field in ("roles", "responsibilities", "commitments", "authority"):
            array(rec[field], label)
            for item in rec[field]:
                knowledge(item, label + "/" + field)
    elif collection == "contributions":
        array(rec["attributions"], label)
        require(rec["attributions"], f"{label}: at least one attribution")
        for attr in rec["attributions"]:
            exact(attr, "actorId description", label)
            ident(attr["actorId"], label)
            string(attr["description"], label)
        unique_ids([a["actorId"] for a in rec["attributions"]], label)
        string(rec["intention"], label, True)
        string(rec["result"], label, True)
        extent(rec["occurredAt"], label)
    elif collection == "relations":
        bounds(rec["validFrom"], rec["validUntil"], label)
        unique_ids(rec["attributedTo"], label)
    elif collection == "claims":
        choice(rec["kind"], CLAIM_KINDS, label)
        unique_ids(rec["attributedTo"], label)
    for _, _, target in links(rec, collection):
        ident(target, label)


def validate(state):
    exact(state, ("kind", "schemaVersion", "id", "revision", "scope", *COLLECTIONS), "state")
    require(state["kind"] == KIND and state["schemaVersion"] == VERSION, "invalid state kind/version")
    ident(state["id"], "state/id")
    require(type(state["revision"]) is int and state["revision"] >= 1, "invalid revision")
    exact(state["scope"], "description", "scope")
    string(state["scope"]["description"], "scope/description")
    seen = {state["id"]}
    for coll in COLLECTIONS:
        require(isinstance(state[coll], dict), f"/{coll}: expected map")
        for key, rec in state[coll].items():
            validate_record(coll, key, rec)
            require(key not in seen, f"duplicate entity identifier: {key}")
            seen.add(key)
    for coll in COLLECTIONS:
        for key, rec in state[coll].items():
            refs = list(records_refs(rec))
            for ref in refs:
                if locator_is_local(ref["locator"], state["id"]):
                    sel = ref.get("selector")
                    require(isinstance(sel, str) and re.fullmatch(r"/[^/]+/[^/]+", sel),
                            f"{coll}/{key}: local reference requires entity selector")
                    _, target_coll, target = sel.split("/")
                    require(target_coll in COLLECTIONS and target in state[target_coll],
                            f"{coll}/{key}: unresolved local reference {sel}")
            for field, target_coll, target in links(rec, coll):
                if target in state[target_coll]:
                    continue
                require(target not in seen, f"{coll}/{key}/{field}: wrong target collection")
                # An external target is explicit, not an accidentally dangling internal FK.
                require(any(ref.get("selector") == pointer(target_coll, target)
                            and not locator_is_local(ref["locator"], state["id"]) for ref in refs),
                        f"{coll}/{key}/{field}: unresolved internal ID {target}")
    return state


def reject_duplicates(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, f"duplicate JSON property: {k}")
        obj[k] = v
    return obj


def reject_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def load(path):
    with Path(path).open(encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=reject_duplicates, parse_constant=reject_constant)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def endpoint(state):
    return None if state is None else {"revision": state["revision"], "digest": digest(state)}


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def empty(state_id, scope):
    return {"kind": KIND, "schemaVersion": VERSION, "id": state_id, "revision": 1,
            "scope": copy.deepcopy(scope), **{k: {} for k in COLLECTIONS}}


def delta(before, after):
    result = []
    for coll in COLLECTIONS:
        old = before[coll] if before else {}
        new = after[coll]
        for key in sorted(old.keys() | new.keys()):
            if old.get(key) != new.get(key):
                result.append({"collection": coll, "entityId": key, "before": old.get(key), "after": new.get(key)})
    return result


def metadata(meta):
    exact(meta, "actor reason summary references", "metadata")
    exact(meta["actor"], "id name", "metadata/actor")
    ident(meta["actor"]["id"], "actor/id")
    string(meta["actor"]["name"], "actor/name")
    string(meta["reason"], "reason")
    string(meta["summary"], "summary")
    references(meta["references"], "references")


def prepare(before, plan):
    """Pure preparation. IDs for plans are client generated via template or new-id."""
    exact(plan, "actor reason summary references operations", "plan", ("id", "scope"))
    meta = {k: plan[k] for k in ("actor", "reason", "summary", "references")}
    metadata(meta)
    if before is None:
        require("id" in plan and "scope" in plan, "initial plan requires state id and scope")
        after = empty(plan["id"], plan["scope"])
    else:
        require(("id" not in plan or plan["id"] == before["id"]) and
                ("scope" not in plan or plan["scope"] == before["scope"]),
                "state identity/scope cannot change with entity operations")
        after = copy.deepcopy(before)
    array(plan["operations"], "operations")
    annotations = {}
    for op in plan["operations"]:
        exact(op, "op collection entityId reason references", "operation", ("value", "fields"))
        coll, key = op["collection"], op["entityId"]
        choice(coll, COLLECTIONS, "collection")
        ident(key, "entityId")
        string(op["reason"], "operation/reason")
        references(op["references"], "operation/references")
        require((coll, key) not in annotations, "only one operation per entity per plan")
        annotations[(coll, key)] = {"reason": op["reason"], "references": op["references"]}
        items = after[coll]
        if op["op"] == "add":
            require(key not in items and "value" in op and "fields" not in op, "add requires new entity and value")
            require(isinstance(op["value"], dict) and op["value"].get("id", key) == key, "add id mismatch")
            items[key] = {**copy.deepcopy(op["value"]), "id": key}
        elif op["op"] == "update":
            require(key in items and "fields" in op and "value" not in op, "update requires existing entity and fields")
            require(isinstance(op["fields"], dict) and "id" not in op["fields"], "cannot edit identity")
            items[key].update(copy.deepcopy(op["fields"]))
        elif op["op"] == "remove":
            require(key in items and "value" not in op and "fields" not in op, "remove requires existing entity")
            del items[key]
        else:
            raise ValueError("unsupported operation")
    changes = delta(before, after)
    if before and changes:
        after["revision"] += 1
    validate(after)
    return after, [{**c, **annotations[(c["collection"], c["entityId"])]} for c in changes], meta


def evolution(before, after, changes, meta, use_id=None, recorded_at=None):
    use_id = use_id or uuid.uuid4().hex
    return {"kind": KIND + "-evolution", "schemaVersion": VERSION, "id": "evolution-" + use_id,
            "stateId": after["id"], "scope": after["scope"], "useId": use_id,
            "recordedAt": recorded_at or now(), **meta, "from": endpoint(before), "to": endpoint(after),
            "outcome": "initialized" if before is None else "changed" if changes else "unchanged",
            "changes": changes}


def check_endpoint(ep, label, nullable=False):
    if nullable and ep is None:
        return
    exact(ep, "revision digest", label)
    require(type(ep["revision"]) is int and ep["revision"] >= 1, f"{label}: invalid revision")
    require(isinstance(ep["digest"], str) and re.fullmatch("[a-f0-9]{64}", ep["digest"]), f"{label}: invalid digest")


def validate_event(event):
    exact(event, "kind schemaVersion id stateId scope useId recordedAt actor from to outcome reason summary changes references", "event")
    require(event["kind"] == KIND + "-evolution" and event["schemaVersion"] == VERSION, "invalid evolution kind/version")
    require(isinstance(event["useId"], str) and re.fullmatch("[a-f0-9]{32}", event["useId"]), "invalid useId")
    require(event["id"] == "evolution-" + event["useId"], "invalid evolution id")
    ident(event["stateId"], "stateId")
    exact(event["scope"], "description", "scope")
    string(event["scope"]["description"], "scope/description")
    moment(event["recordedAt"], "recordedAt", False)
    check_endpoint(event["from"], "from", True)
    check_endpoint(event["to"], "to")
    choice(event["outcome"], {"initialized", "changed", "unchanged"}, "outcome")
    metadata({k: event[k] for k in ("actor", "reason", "summary", "references")})
    array(event["changes"], "changes")
    seen = set()
    for c in event["changes"]:
        exact(c, "collection entityId before after reason references", "change")
        choice(c["collection"], COLLECTIONS, "change/collection")
        ident(c["entityId"], "change/entityId")
        require((c["collection"], c["entityId"]) not in seen, "duplicate change")
        seen.add((c["collection"], c["entityId"]))
        require(c["before"] != c["after"], "empty change")
        for k in ("before", "after"):
            if c[k] is not None:
                validate_record(c["collection"], c["entityId"], c[k])
        string(c["reason"], "change/reason")
        references(c["references"], "change/references")
    old, new = event["from"], event["to"]
    if event["outcome"] == "initialized":
        require(old is None and new["revision"] == 1, "invalid initialization")
    elif event["outcome"] == "changed":
        require(old and new["revision"] == old["revision"] + 1 and event["changes"], "invalid changed edge")
    else:
        require(old and old == new and not event["changes"], "invalid unchanged edge")
    return event


def replay(before, event):
    validate_event(event)
    require(endpoint(before) == event["from"], "history gap, fork or stale endpoint")
    if before is None:
        state = empty(event["stateId"], event["scope"])
    else:
        require(before["id"] == event["stateId"] and before["scope"] == event["scope"], "history identity mismatch")
        state = copy.deepcopy(before)
    for c in event["changes"]:
        items = state[c["collection"]]
        require(items.get(c["entityId"]) == c["before"], "change before mismatch")
        if c["after"] is None:
            del items[c["entityId"]]
        else:
            items[c["entityId"]] = copy.deepcopy(c["after"])
    state["revision"] = event["to"]["revision"]
    validate(state)
    require(endpoint(state) == event["to"], "destination digest mismatch")
    return state


def reverse(after, event):
    validate_event(event)
    require(endpoint(after) == event["to"] and after["id"] == event["stateId"] and
            after["scope"] == event["scope"], "destination mismatch")
    before = None
    if event["from"] is not None:
        before = copy.deepcopy(after)
        before["revision"] = event["from"]["revision"]
        for c in event["changes"]:
            records = before[c["collection"]]
            require(records.get(c["entityId"]) == c["after"], "change after mismatch")
            if c["before"] is None:
                del records[c["entityId"]]
            else:
                records[c["entityId"]] = copy.deepcopy(c["before"])
        validate(before)
    require(replay(before, event) == after, "reverse/replay mismatch")
    return before


def history_dir(path):
    return path.with_name(path.stem + "-evolution")


def pending(path):
    return history_dir(path) / ".pending"


def lock_path(path):
    return path.with_name(path.name + ".lock")


@contextmanager
def locked(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = lock_path(path)
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError(f"writer lock present: {lock}; inspect before removing stale lock") from exc
    try:
        with os.fdopen(fd, "w") as f:
            f.write(str(os.getpid()) + "\n")
        yield
    finally:
        lock.unlink()


def save_atomic(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix="." + path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(obj, f, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def current(path):
    try:
        return validate(load(path))
    except FileNotFoundError:
        return None


def history_paths(path):
    return sorted(history_dir(path).glob("*.json"))


def event_path(path, event):
    validate_event(event)
    return history_dir(path) / f'{event["to"]["revision"]:08d}-{event["useId"]}.json'


def head(path, own_lock=False):
    require(own_lock or not lock_path(path).exists(), "writer lock present")
    require(not pending(path).exists(), "pending evolution; recover explicitly")
    state = current(path)
    paths = history_paths(path)
    if paths:
        require(state is not None, "state absent with retained history; restore")
        for p in paths:
            require(EVENT_NAME.fullmatch(p.name), f"invalid history filename: {p}")
        latest = max(int(p.name.split("-")[0]) for p in paths)
        require(latest == state["revision"], "history head revision mismatch")
        for p in paths:
            if int(p.name.split("-")[0]) == latest:
                event = load(p)
                require(event_path(path, event) == p, "history filename mismatch")
                reverse(state, event)
    require(own_lock or not lock_path(path).exists(), "writer appeared during read")
    require(not pending(path).exists(), "pending evolution appeared during read")
    # Detect a complete concurrent write even if its lock is already gone.
    require(current(path) == state and history_paths(path) == paths, "state changed during read; retry")
    return state, "head-matched" if paths else "not-present"


def ordered_events(paths):
    items, ids = [], set()
    for p in paths:
        e = validate_event(load(p))
        require(e["useId"] not in ids, "duplicate evolution useId")
        ids.add(e["useId"])
        require(Path(p).name == f'{e["to"]["revision"]:08d}-{e["useId"]}.json', "history filename mismatch")
        items.append((Path(p), e))
    return sorted(items, key=lambda x: (x[1]["to"]["revision"], x[1]["outcome"] == "unchanged",
                                       moment(x[1]["recordedAt"], "recordedAt", False), x[1]["useId"]))


def reconstruct(path, revision=None):
    events = ordered_events(history_paths(path))
    require(events, "history absent")
    state, selected = None, None
    for _, event in events:
        state = replay(state, event)
        if revision is not None and state["revision"] == revision:
            selected = state
    require(revision is None or selected is not None, "requested revision absent")
    return state if revision is None else selected


def audit(path):
    state, history = head(path)
    require(state is not None, "state absent")
    if history == "not-present":
        return {"status": "unverified", "current": endpoint(state), "reason": "history absent"}
    paths = history_paths(path)
    rebuilt = reconstruct(path)
    require(rebuilt == state, "reconstructed state mismatch")
    require(head(path) == (state, history) and history_paths(path) == paths, "history changed during audit; retry")
    return {"status": "structurally-consistent", "current": endpoint(state), "reconstructed": endpoint(rebuilt),
            "events": len(history_paths(path))}


def expected_state(state, expected):
    require(expected == (digest(state) if state else "absent"), "stale base; read and review again")


def preview(path, expected, plan, details=False):
    before, _ = head(path)
    expected_state(before, expected)
    after, changes, _ = prepare(before, plan)
    compact = [{**{k: c[k] for k in ("collection", "entityId", "reason")},
                "operation": "add" if c["before"] is None else "remove" if c["after"] is None else "update",
                "fields": sorted(k for k in (c["before"] or {}).keys() | (c["after"] or {}).keys()
                                 if (c["before"] or {}).get(k) != (c["after"] or {}).get(k))} for c in changes]
    return {"stateId": after["id"], "from": endpoint(before), "to": endpoint(after),
            "outcome": "initialized" if before is None else "changed" if changes else "unchanged",
            "planDigest": digest(plan), "changes": changes if details else compact,
            "changeCount": len(changes)}


def apply(path, expected, plan, plan_digest):
    require(plan_digest == digest(plan), "reviewed plan digest mismatch")
    with locked(path):
        before, history = head(path, own_lock=True)
        expected_state(before, expected)
        # A copied state is readable; continuing its history needs the actual retained history.
        require(before is None or history == "head-matched", "history absent; cannot append reconstructible edge")
        if before is not None:
            require(reconstruct(path) == before, "retained history mismatch")
        after, changes, meta = prepare(before, plan)
        event = evolution(before, after, changes, meta)
        require(replay(before, event) == after, "replay mismatch")
        destination = event_path(path, event)
        require(not destination.exists(), "evolution already exists")
        save_atomic(pending(path), event)
        if before != after:
            save_atomic(path, after)
        os.replace(pending(path), destination)
        return {"statePath": str(path), "evolutionPath": str(destination), "stateId": after["id"],
                "from": event["from"], "to": event["to"], "outcome": event["outcome"]}


def recover(path):
    with locked(path):
        e = validate_event(load(pending(path)))
        state = current(path)
        if endpoint(state) == e["from"]:
            before, after = state, replay(state, e)
        elif state is not None and endpoint(state) == e["to"]:
            before, after = reverse(state, e), state
        else:
            raise ValueError("pending matches neither endpoint")
        retained = history_paths(path)
        require((not retained and before is None) or (retained and reconstruct(path) == before),
                "pending predecessor disagrees with retained history")
        dest = event_path(path, e)
        require(not dest.exists(), "evolution destination exists")
        if state != after:
            save_atomic(path, after)
        os.replace(pending(path), dest)
        return {"statePath": str(path), "evolutionPath": str(dest), "to": endpoint(after)}


def restore(path):
    with locked(path):
        require(current(path) is None and not pending(path).exists(), "restore requires absent state and no pending evolution")
        state = reconstruct(path)
        save_atomic(path, state)
        return {"statePath": str(path), "restored": endpoint(state)}


def template(collection=None, action="add", scope=None):
    if collection is None:
        plan = {"actor": {"id": "", "name": ""}, "reason": "", "summary": "", "references": [], "operations": []}
        if scope is not None:
            plan.update(id=uuid.uuid4().hex, scope={"description": scope})
        return plan
    key = uuid.uuid4().hex if action == "add" else ""
    op = {"op": action, "collection": collection, "entityId": key, "reason": "", "references": []}
    if action == "update":
        op["fields"] = {}
    if action == "add":
        v = dict.fromkeys(FIELDS[collection].split())
        for k in ("references", "attributions", "attributedTo", "roles", "responsibilities", "commitments", "authority"):
            if k in v:
                v[k] = []
        for k in ("name", "description", "actorId", "effortId", "sourceEffortId", "targetEffortId"):
            if k in v:
                v[k] = ""
        v["id"] = key
        if "kind" in v:
            v["kind"] = "unknown" if collection in ("actors", "claims") else ""
        if "status" in v:
            v["status"] = "unknown"
            v["origin"] = {"kind": "unknown", "description": "", "startedAt": None, "recognizedAt": None,
                           "recordedAt": now(), "attributedTo": [], "references": []}
        op["value"] = v
    return op


def print_json(obj):
    print(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False))


def main():
    import participation_queries as q
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("new-id")
    t = sub.add_parser("template")
    t.add_argument("--scope")
    t.add_argument("--collection", choices=COLLECTIONS)
    t.add_argument("--action", choices=("add", "update", "remove"), default="add")
    for cmd in ("read", "summary", "validate", "audit", "diagnose", "reconstruct", "restore-local", "recover",
                "preview-ops", "init", "apply-ops"):
        s = sub.add_parser(cmd)
        s.add_argument("path", type=Path)
        if cmd == "reconstruct":
            s.add_argument("--revision", type=int)
        if cmd in ("preview-ops", "init", "apply-ops"):
            s.add_argument("plan", type=Path)
            s.add_argument("--expected", required=cmd != "init", default="absent")
            if cmd == "preview-ops":
                s.add_argument("--details", action="store_true")
            else:
                s.add_argument("--plan-digest", required=True)
    q.add_commands(sub)
    args = p.parse_args()
    c = args.command
    try:
        if c == "new-id":
            out = {"id": uuid.uuid4().hex}
        elif c == "template":
            out = template(args.collection, args.action, args.scope)
        elif c == "validate":
            out = {"status": "structurally-valid", "endpoint": endpoint(validate(load(args.path)))}
        elif c == "audit":
            out = audit(args.path.resolve())
        elif c == "diagnose":
            out = q.diagnose(args.path.resolve())
        elif c == "reconstruct":
            out = reconstruct(args.path.resolve(), args.revision)
        elif c == "restore-local":
            out = restore(args.path.resolve())
        elif c == "recover":
            out = recover(args.path.resolve())
        elif c == "preview-ops":
            out = preview(args.path.resolve(), args.expected, load(args.plan), args.details)
        elif c in ("init", "apply-ops"):
            require(c != "init" or args.expected == "absent", "init expects absent")
            out = apply(args.path.resolve(), args.expected, load(args.plan), args.plan_digest)
        elif c in ("read", "summary"):
            state, history = head(args.path.resolve())
            out = {"status": "found" if state else "absent", "path": str(args.path.resolve()),
                   "history": history, "expected": digest(state) if state else "absent"}
            if state:
                out.update({"state": state} if c == "read" else q.summary(state))
        else:
            out = q.dispatch(args)
        print_json(out)
        return 0
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        print_json({"status": "error", "detail": str(exc)})
        return 1


if __name__ == "__main__":
    sys.exit(main())
