"""Experimental cross-model continuity diagnostics. Read-only, no AI dependency."""
import argparse
import json
from pathlib import Path

def diagnose(work, system, links):
    findings = []
    def emit(code, severity, link, detail):
        findings.append(dict(code=code,severity=severity,linkId=link,detail=detail))
    def index(ctx):
        return {e["id"]:e for e in ctx["elements"]}
    def current(e):
        return next((a for a in e["interpretations"] if a["id"]==e["currentInterpretationId"]),None)
    w,s=index(work),index(system)
    if work["kind"]!="work-semantics" or system["kind"]!="system-realizations":
        raise ValueError("Wrong context kinds")
    if links["workContextId"]!=work["id"] or links["systemContextId"]!=system["id"]:
        raise ValueError("Wrong context identities")
    for link in links["links"]:
        lid=link["id"]
        def resolve(idx, ident, kind):
            e=idx.get(ident)
            if not e or e["kind"]!=kind:
                emit("invalid-reference","error",lid,ident+" must reference "+kind)
                return False
            a=current(e)
            if not a or a["state"]!="Defined" or a["effect"]!="definesElement":
                emit("unsettled-reference","warning",lid,ident)
                return False
            return True
        resolve(s,link["featureId"],"feature")
        resolve(w,link["workFlowId"],"workFlow")
        if not isinstance(link.get("justification"),str) or not link["justification"].strip():
            emit("missing-justification","error",lid,"Explicit correspondence rationale required")
        for profile in link.get("profileIds",[]):
            resolve(w,profile,"profile")
            matches=[]
            for e in w.values():
                a=current(e)
                if e["kind"]=="relation" and a and a["state"]=="Defined" and a["effect"]=="definesElement":
                    v=a["value"]
                    if (v.get("from"),v.get("predicate"),v.get("to"))==(profile,"executes",link["workFlowId"]):
                        matches.append(e["id"])
            if not matches:
                emit("execution-not-established","warning",lid,profile)
        emit("semantic-review","review",lid,"Assess correspondence, responsibility coverage and justification against evidence")
    return {"workRevision":work["revision"],"systemRevision":system["revision"],"findings":findings}

def main():
    p=argparse.ArgumentParser()
    for name in ("work","system","links"):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    try:
        report=diagnose(*(json.loads(getattr(args,n).read_text(encoding="utf-8")) for n in ("work","system","links")))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.error(str(exc))
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return int(any(f["severity"]=="error" for f in report["findings"]))

if __name__=="__main__":
    raise SystemExit(main())
