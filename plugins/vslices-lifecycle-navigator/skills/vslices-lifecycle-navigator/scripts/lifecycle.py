"""Portable preview lifecycle state and semantic evolution; structural checks only."""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

VERSION = "0.1.0"
PHASES = {"Understanding", "Contextualizing", "Planning", "Building", "Validating"}
COLLECTIONS = ("iterations", "orientations", "openQuestions", "nextParticipation", "modalityReferences")
KINDS = {"observed", "interpretation", "proposal", "decision", "unknown", "conflict"}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}\Z")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def exact(value, fields, label):
    require(isinstance(value, dict) and set(value) == set(fields), f"{label}: expected fields {sorted(fields)}")


def string(value, label):
    require(isinstance(value, str) and bool(value.strip()), f"{label}: nonempty text required")


def identifier(value, label):
    require(isinstance(value, str) and ID.fullmatch(value), f"{label}: invalid ID")


def choice(value, allowed, label):
    require(isinstance(value, str) and value in allowed, f"{label}: invalid value {value!r}")


def array(value, label):
    require(isinstance(value, list), f"{label}: array required")


def sources(value, label, required=True):
    array(value, label)
    require(not required or bool(value), f"{label}: evidence required")
    for source in value:
        exact(source, ("locator", "detail"), label)
        string(source["locator"], label + ".locator")
        string(source["detail"], label + ".detail")


def claim(value, label):
    exact(value, ("kind", "text", "attributedTo", "sources"), label)
    choice(value["kind"], KINDS, label + ".kind")
    string(value["text"], label + ".text")
    string(value["attributedTo"], label + ".attributedTo")
    sources(value["sources"], label + ".sources", value["kind"] != "unknown")


def claims(value, label):
    array(value, label)
    for i, item in enumerate(value):
        claim(item, f"{label}[{i}]")


def scope(value):
    exact(value, ("id", "description"), "scope")
    identifier(value["id"], "scope.id")
    string(value["description"], "scope.description")


def iteration(value, label):
    exact(value, ("subject", "status", "statusBasis", "phases", "retrospectives", "feedback"), label)
    string(value["subject"], label + ".subject")
    choice(value["status"], {"unconfirmed", "open", "closed"}, label + ".status")
    claim(value["statusBasis"], label + ".statusBasis")
    if value["status"] != "unconfirmed":
        require(value["statusBasis"]["kind"] in {"observed", "interpretation", "decision"},
                f"{label}: state must have a grounded basis, not a proposal")
    phases = value["phases"]
    require(isinstance(phases, dict) and set(phases) <= PHASES, f"{label}: only Design phases allowed")
    for name, items in phases.items():
        claims(items, f"{label}.{name}")
        require(bool(items), f"{label}.{name}: omit empty phases")
    claims(value["retrospectives"], label + ".retrospectives")
    feedback = value["feedback"]
    exact(feedback, ("receipt", "basis", "items"), label + ".feedback")
    choice(feedback["receipt"], {"unknown", "none-received", "received"}, label + ".feedback.receipt")
    claim(feedback["basis"], label + ".feedback.basis")
    if feedback["receipt"] != "unknown":
        require(feedback["basis"]["kind"] in {"observed", "interpretation", "decision"},
                f"{label}: receipt needs grounded evidence")
    require(isinstance(feedback["items"], dict), f"{label}: feedback items must use stable IDs")
    for key, item in feedback["items"].items():
        identifier(key, label + ".feedback.id")
        exact(item, ("observation", "response"), label + ".feedback.item")
        claim(item["observation"], label + ".feedback.observation")
        if item["response"] is not None:
            claim(item["response"], label + ".feedback.response")
    if feedback["receipt"] == "none-received":
        require(not feedback["items"], f"{label}: conflicting feedback receipt")
    if feedback["receipt"] == "received":
        require(bool(feedback["items"]), f"{label}: received feedback must be represented")
    if value["status"] == "closed":
        require(any(c["kind"] in {"observed", "decision", "interpretation"} for c in value["retrospectives"]),
                f"{label}: closure needs retrospective evidence")
        require(feedback["receipt"] != "unknown", f"{label}: closure with unknown feedback remains unconfirmed")
        require(all(item["response"] is not None and item["response"]["kind"] in
                    {"observed", "decision", "interpretation"} for item in feedback["items"].values()),
                f"{label}: closure needs actual feedback response, not proposed response")


def validate(state, candidate=False):
    exact(state, ("schemaVersion", "kind", "scope", "revision", *COLLECTIONS), "state")
    require(state["schemaVersion"] == VERSION and state["kind"] == "vslices-lifecycle", "unknown state contract")
    scope(state["scope"])
    require(type(state["revision"]) is int and state["revision"] >= (0 if candidate else 1), "invalid revision")
    for collection in COLLECTIONS:
        items = state[collection]
        require(isinstance(items, dict), f"{collection}: object keyed by stable IDs required")
        for key, item in items.items():
            identifier(key, collection + ".id")
            validate_record(state, collection, key, item)
    return state


def validate_record(state, collection, key, item):
    if collection == "iterations":
        iteration(item, key)
    elif collection == "orientations":
        exact(item, ("perspective", "subject", "iterationIds", "claims"), key)
        choice(item["perspective"], {"actor", "team"}, key + ".perspective")
        string(item["subject"], key + ".subject")
        array(item["iterationIds"], key + ".iterationIds")
        for ref in item["iterationIds"]:
            identifier(ref, key + ".iterationId")
            require(ref in state["iterations"], f"{key}: unknown iteration {ref}")
        require(len(set(item["iterationIds"])) == len(item["iterationIds"]), f"{key}: duplicate iteration reference")
        claims(item["claims"], key + ".claims")
        require(bool(item["claims"]), f"{key}: orientation needs claims")
    else:
        claim(item, key)


def reject_duplicates(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, f"duplicate key {k!r}")
        obj[k] = v
    return obj


def reject_constant(value):
    raise ValueError("invalid JSON constant " + value)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=reject_duplicates, parse_constant=reject_constant)


def canonical(obj):
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(state):
    return hashlib.sha256(canonical(state)).hexdigest()


def endpoint(state):
    return None if state is None else {"revision": state["revision"], "sha256": digest(state)}


def empty(scope_value, revision):
    return {"schemaVersion": VERSION, "kind": "vslices-lifecycle",
            "scope": scope_value, "revision": revision, **{c: {} for c in COLLECTIONS}}


def differences(before, after):
    result = []
    for collection in COLLECTIONS:
        prior = {} if before is None else before[collection]
        later = after[collection]
        for key in sorted(set(prior) | set(later)):
            if prior.get(key) != later.get(key):
                result.append({"collection": collection, "id": key, "before": prior.get(key), "after": later.get(key)})
    return result


def prepare(before, candidate):
    validate(candidate, candidate=True)
    require(candidate["revision"] == (before["revision"] if before else 0), "candidate must keep base revision (0 for initialization)")
    if before is not None:
        require(candidate["scope"] == before["scope"], "scope identity/description changed; review explicitly, never overwrite another scope")
    changes = differences(before, candidate)
    state = dict(candidate)
    state["revision"] = 1 if before is None else before["revision"] + bool(changes)
    validate(state)
    return state, changes


def annotation(value, label):
    exact(value, ("summary", "reason", "sources"), label)
    string(value["summary"], label + ".summary")
    string(value["reason"], label + ".reason")
    sources(value["sources"], label + ".sources")


def evolution(before, after, changes, notes, use_id, recorded_at=None):
    recorded_at = recorded_at or datetime.now(timezone.utc).isoformat()
    require(isinstance(recorded_at, str), "recordedAt must be UTC ISO timestamp")
    require(datetime.fromisoformat(recorded_at).utcoffset() == timezone.utc.utcoffset(None),
            "recordedAt must have UTC offset")
    exact(notes, ("actor", "summary", "reason", "sources", "changes"), "notes")
    string(notes["actor"], "notes.actor")
    annotation({k: notes[k] for k in ("summary", "reason", "sources")}, "notes")
    array(notes["changes"], "notes.changes")
    by_key = {}
    for entry in notes["changes"]:
        exact(entry, ("collection", "id", "summary", "reason", "sources"), "change note")
        choice(entry["collection"], COLLECTIONS, "change collection")
        identifier(entry["id"], "change ID")
        key = (entry["collection"], entry["id"])
        require(key not in by_key, "duplicate change annotation")
        annotation({k: entry[k] for k in ("summary", "reason", "sources")}, "change")
        by_key[key] = entry
    expected = {(c["collection"], c["id"]) for c in changes}
    require(set(by_key) == expected, "one semantic annotation per changed record required (no fabricated changes)")
    return {"schemaVersion": VERSION, "kind": "vslices-lifecycle-evolution", "useId": use_id,
            "scope": after["scope"], "recordedAt": recorded_at, "from": endpoint(before), "to": endpoint(after),
            "outcome": "initialized" if before is None else "changed" if changes else "unchanged",
            **{k: notes[k] for k in ("actor", "summary", "reason", "sources")},
            "changes": [{**c, **by_key[(c["collection"], c["id"])]} for c in changes]}


def validate_endpoint(value, label, nullable=False):
    if value is None and nullable:
        return
    exact(value, ("revision", "sha256"), label)
    require(type(value["revision"]) is int and value["revision"] >= 1, label + ": invalid revision")
    require(isinstance(value["sha256"], str) and re.fullmatch(r"[a-f0-9]{64}", value["sha256"]),
            label + ": invalid SHA-256")


def replay(before, event):
    exact(event, ("schemaVersion", "kind", "useId", "scope", "recordedAt", "from", "to", "outcome",
                  "actor", "summary", "reason", "sources", "changes"), "evolution")
    require(event["schemaVersion"] == VERSION and event["kind"] == "vslices-lifecycle-evolution", "unknown evolution contract")
    identifier(event["useId"], "useId")
    scope(event["scope"])
    validate_endpoint(event["from"], "from", nullable=True)
    validate_endpoint(event["to"], "to")
    if before is not None:
        validate(before)
        require(before["scope"] == event["scope"], "evolution scope mismatch")
    require(endpoint(before) == event["from"], "evolution source revision/digest mismatch")
    candidate = empty(event["scope"], 0) if before is None else json.loads(canonical(before))
    array(event["changes"], "evolution.changes")
    notes = {k: event[k] for k in ("actor", "summary", "reason", "sources")}
    notes["changes"] = []
    for change in event["changes"]:
        exact(change, ("collection", "id", "before", "after", "summary", "reason", "sources"), "change")
        name, key = change["collection"], change["id"]
        choice(name, COLLECTIONS, "change collection")
        identifier(key, "change ID")
        records = candidate[name]
        require(records.get(key) == change["before"], "change before value mismatch")
        if change["after"] is None:
            records.pop(key, None)
        else:
            records[key] = change["after"]
        notes["changes"].append({k: change[k] for k in ("collection", "id", "summary", "reason", "sources")})
    after, delta = prepare(before, candidate)
    require(canonical(evolution(before, after, delta, notes, event["useId"], event["recordedAt"])) == canonical(event), "evolution not congruent with derived destination")
    return after


def evolution_dir(path):
    return path.with_name(path.stem + "-evolution")


def pending_path(path):
    return evolution_dir(path) / ".pending"


def lock_path(path):
    return path.with_name(path.name + ".lock")


@contextmanager
def locked(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = lock_path(path)
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError(f"writer lock exists: {lock}; inspect active writers before manual removal")
    try:
        os.close(fd)
        yield
    finally:
        lock.unlink()


def save_atomic(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix="." + path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(obj, f, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def current(path):
    return validate(load(path)) if path.exists() else None


def read(path):
    require(not lock_path(path).exists(), "active or stale writer lock; do not infer stable head")
    require(not pending_path(path).exists(), "pending evolution; inspect and recover explicitly")
    state = current(path)
    history = evolution_dir(path)
    # Locate only the greatest destination revision; do not replay history for ordinary reads.
    names = list(history.glob("*.json")) if history.exists() else []
    if names:
        require(state is not None, "state absent but evolution history exists; reconstruct, do not initialize")
        for p in names:
            require(re.fullmatch(r"[0-9]+-[a-f0-9]{32}\.json", p.name), f"unrecognized history file: {p}")
        last_revision = max(int(p.name.split("-")[0]) for p in names)
        require(last_revision == state["revision"], "state and latest evolution revision disagree")
        for p in names:
            if int(p.name.split("-")[0]) == last_revision:
                item = load(p)
                require(item.get("scope") == state["scope"] and item.get("to") == endpoint(state),
                        f"state and evolution destination disagree: {p}")
                require(final_path(path, item) == p, f"evolution identity mismatch: {p}")
                reconstruct_before(state, item)
    require(not lock_path(path).exists() and not pending_path(path).exists(), "state changed during read; retry")
    return {"state": state, "expected": digest(state) if state else "absent",
            "history": "head-matched" if names else "not-present"}


def final_path(path, event):
    # useId generated by uuid4, validated before path construction.
    require(re.fullmatch(r"[a-f0-9]{32}", event["useId"]), "invalid persisted use ID")
    return evolution_dir(path) / f'{event["to"]["revision"]:08d}-{event["useId"]}.json'


def apply(path, expected, candidate, notes):
    initial = read(path)
    require(initial["expected"] == expected, "stale base; re-read and review")
    with locked(path):
        require(not pending_path(path).exists(), "pending evolution; recover first")
        before = current(path)
        require((digest(before) if before else "absent") == expected, "stale base; re-read and review")
        require(before is not None or not list(evolution_dir(path).glob("*.json")), "existing history: reconstruct instead")
        after, changes = prepare(before, candidate)
        event = evolution(before, after, changes, notes, uuid.uuid4().hex)
        require(replay(before, event) == after, "replay mismatch")
        destination = final_path(path, event)
        require(not destination.exists(), "evolution destination already exists")
        save_atomic(pending_path(path), event)
        # The pending record is intentionally retained if either operation fails.
        if before != after:
            save_atomic(path, after)
        os.replace(pending_path(path), destination)
        return {"statePath": str(path), "evolutionPath": str(destination), "from": event["from"], "to": event["to"],
                "outcome": event["outcome"]}


def reconstruct_before(after, event):
    """Reverse exact record changes and verify by forward replay."""
    require(endpoint(after) == event["to"] and after["scope"] == event["scope"], "pending destination mismatch")
    if event["from"] is None:
        before = None
    else:
        before = json.loads(canonical(after))
        before["revision"] = event["from"]["revision"]
        for change in reversed(event["changes"]):
            records = before[change["collection"]]
            require(records.get(change["id"]) == change["after"], "pending change destination mismatch")
            if change["before"] is None:
                records.pop(change["id"], None)
            else:
                records[change["id"]] = change["before"]
    require(replay(before, event) == after, "pending replay mismatch")
    return before


def recover(path):
    with locked(path):
        require(pending_path(path).is_file(), "no pending evolution")
        event = load(pending_path(path))
        state = current(path)
        if endpoint(state) == event["from"]:
            after = replay(state, event)
        elif state is not None and endpoint(state) == event["to"]:
            reconstruct_before(state, event)
            after = state
        else:
            raise ValueError("pending evolution matches neither state endpoint; preserve and investigate")
        destination = final_path(path, event)
        require(not destination.exists(), "evolution destination already exists")
        if state != after:
            save_atomic(path, after)
        os.replace(pending_path(path), destination)
        return {"statePath": str(path), "evolutionPath": str(destination), "to": endpoint(after)}



def ordered_events(paths):
    """Order state-producing edges then self-loops at each revision; reject forks/gaps."""
    events = []
    seen = set()
    for path in paths:
        event = load(path)
        require(isinstance(event, dict), f"invalid evolution: {path}")
        identifier(event.get("useId"), "useId")
        require(event["useId"] not in seen, "duplicate evolution use")
        seen.add(event["useId"])
        to = event.get("to")
        require(isinstance(to, dict) and type(to.get("revision")) is int and to["revision"] >= 1,
                f"invalid destination revision: {path}")
        choice(event.get("outcome"), {"initialized", "changed", "unchanged"}, "outcome")
        string(event.get("recordedAt"), "recordedAt")
        events.append((Path(path), event))
    return sorted(events, key=lambda pair: (pair[1]["to"]["revision"],
                  pair[1]["outcome"] == "unchanged", pair[1]["recordedAt"], pair[1]["useId"]))


def replay_events(events):
    state = None
    for path, event in events:
        try:
            state = replay(state, event)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ValueError(f"{path}: invalid history edge (possible gap/fork): {exc}") from exc
    require(state is not None, "initialization required")
    return state


def from_history(paths):
    return replay_events(ordered_events(paths))


def restore(path, paths):
    """Restore a missing current file from retained history; no semantic change."""
    with locked(path):
        require(not path.exists(), "restore only when state is absent")
        require(not pending_path(path).exists(), "pending evolution; recover first")
        state = from_history(paths)
        local = list(evolution_dir(path).glob("*.json"))
        if local:
            supplied = {digest(load(p)) for p in paths}
            require(all(digest(load(p)) in supplied for p in local), "restore omits retained history")
            greatest = max(load(p)["to"]["revision"] for p in local)
            require(greatest == state["revision"], "local history lacks reconstructed head")
            for p in local:
                event = load(p)
                require(final_path(path, event) == p, f"evolution identity mismatch: {p}")
                if event["to"]["revision"] == greatest:
                    require(event["to"] == endpoint(state) and event["scope"] == state["scope"],
                            "local history head mismatch")
        save_atomic(path, state)
    return {"statePath": str(path), "restored": endpoint(state), "history": "retained" if local else "external"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("read", "preview", "apply", "recover", "verify"):
        p = sub.add_parser(command)
        p.add_argument("state", type=Path)
        if command in {"preview", "apply"}:
            p.add_argument("--candidate", required=True, type=Path)
            p.add_argument("--expected", required=True)
            p.add_argument("--notes", required=True, type=Path)
        elif command == "verify":
            p.add_argument("evolution", type=Path)
    p = sub.add_parser("restore")
    p.add_argument("state", type=Path)
    p.add_argument("evolutions", nargs="+", type=Path)
    p = sub.add_parser("replay")
    p.add_argument("evolutions", nargs="+", type=Path, help="retained evolutions including initialization, any order")
    # Make the CLI and helpers share the same core module when executed as a script.
    if __name__ == "__main__":
        sys.modules.setdefault("lifecycle", sys.modules[__name__])
    from lifecycle_tools import add_commands, dispatch
    add_commands(sub)
    args = parser.parse_args()
    try:
        if args.command == "read":
            result = read(args.state)
        elif args.command == "preview":
            base = read(args.state)
            require(base["expected"] == args.expected, "stale base")
            after, changes = prepare(base["state"], load(args.candidate))
            result = {"state": after, "evolution": evolution(base["state"], after, changes, load(args.notes), "preview")}
        elif args.command == "apply":
            result = apply(args.state, args.expected, load(args.candidate), load(args.notes))
        elif args.command == "recover":
            result = recover(args.state)
        elif args.command == "verify":
            base = read(args.state)["state"]
            require(base is not None, "state absent")
            reconstruct_before(base, load(args.evolution))
            result = {"status": "structurally-consistent", "to": endpoint(base)}
        elif args.command == "restore":
            result = restore(args.state, args.evolutions)
        elif args.command == "replay":
            result = from_history(args.evolutions)
        else:
            result = dispatch(args)
        print(json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, OverflowError) as exc:
        print(f"lifecycle: {exc}", file=sys.stderr)
        return 1
    return 1 if isinstance(result, dict) and result.get("status") == "invalid" else 0


if __name__ == "__main__":
    sys.exit(main())
