"""Independent read-only diagnostics."""
import argparse
import json
from pathlib import Path
from context_model import load, derive
RULES = {"requires":["feature","condition"],"uses":["feature","capability"],"honors":["capability","contract"],"contains":["space","point"],"owns":["solutionUnit","feature"]}
QUESTIONS = {"requires":"Is the condition necessary for the feature's declared intention?","uses":"Does the capability enable the feature without transferring its responsibility?","honors":"Do capability guarantees satisfy the contract commitments?","contains":"Does the point belong to the meaning of the space?","owns":"Does the solution unit have authority and responsibility for this feature?"}
def review_subject(e):
    a=next((a for a in e["interpretations"] if a["id"]==e["currentInterpretationId"]),None)
    return {"elementId":e["id"],"kind":e["kind"],"state":derive(e),"interpretation":a}

def diagnose(d):
    findings=[]
    reviews=[]
    elements={e["id"]:e for e in d["elements"]}
    for e in elements.values():
        state=derive(e)
        if state!="Defined":
            findings.append(dict(code="unsettled-element",severity="warning",elementId=e["id"],detail=state))
        if e["kind"]!="relation" or state!="Defined":
            continue
        a=next(a for a in e["interpretations"] if a["id"]==e["currentInterpretationId"])
        v=a["value"]
        left,right=elements[v["from"]],elements[v["to"]]
        rule=RULES.get(v["predicate"])
        if rule and [left["kind"],right["kind"]]!=rule:
            findings.append(dict(code="incompatible-endpoints",severity="error",elementId=e["id"],detail=v["predicate"]))
        for endpoint in (left,right):
            if derive(endpoint)!="Defined":
                findings.append(dict(code="unsettled-endpoint",severity="warning",elementId=e["id"],detail=endpoint["id"]))
        findings.append(dict(code="review-rationale",severity="review",elementId=e["id"],detail=v["justification"]))
        subjects=[review_subject(x) for x in (e,left,right)]
        reviews.append({"id":"relation:"+e["id"],"status":"pending","dimensions":["coherence","cohesion"],"question":QUESTIONS.get(v["predicate"],"Are the meanings compatible and is this relationship justified?"),"subjects":subjects})
    return {"contextId":d["id"],"revision":d["revision"],"findings":findings,"semanticReviews":reviews,"sources":d["sources"],"dimensions":{"integrity":"errors-detected" if any(f["severity"]=="error" for f in findings) else "no-detected-errors","coherence":"not-assessed","cohesion":"not-assessed"}}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("context",type=Path)
    args=p.parse_args()
    try:
        report=diagnose(load(args.context))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.error(str(exc))
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return int(any(f["severity"]=="error" for f in report["findings"]))
if __name__=="__main__":
    raise SystemExit(main())
