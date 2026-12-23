"""Distribution, exact documentary citations, independent navigators and evaluation regression."""
import copy
import importlib.util
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from skill_location import resolve_skill

ROOT=Path(__file__).resolve().parents[1]
NAME="vslices-modality-navigator"
PLUGIN = resolve_skill(NAME).parent.parent
SKILL=PLUGIN/"skills"/NAME
DIR=ROOT/"evaluations/modality-navigator/vitae-2026-12-23"
LC_DIR=ROOT/"evaluations/lifecycle-navigator/vitae-2026-12-23"
sys.path.insert(0,str(SKILL/"scripts"))
import modality as mc
import modality_tools as nav
from test_modality import candidate,claim,notes,op,plan,selection

PROV=resolve_skill("vslices-docs-standard") / "scripts/provenance.py"
spec=importlib.util.spec_from_file_location("docs_provenance",PROV)
provenance=importlib.util.module_from_spec(spec)
spec.loader.exec_module(provenance)


def event_plan(event):
    """Re-encode a historical delta as explicit author input, without semantic inference."""
    out={k:event[k] for k in nav.META}
    out["operations"]=[]
    for c in event["changes"]:
        op={k:c[k] for k in ("collection","id","summary","reason","sources")}
        old,new=c["before"],c["after"]
        if old is None:
            op.update(op="add",value=new)
        elif new is None:
            op.update(op="remove")
        else:
            op.update(op="update",fields={k:v for k,v in new.items() if old[k]!=v})
        out["operations"].append(op)
    return out


class Integration(unittest.TestCase):
    def test_distribution_and_independence(self):
        market=json.loads((ROOT/".agents/plugins/marketplace.json").read_text())
        names=[e["name"] for e in market["plugins"]]
        self.assertEqual(len(names),len(set(names)))
        entry=next(e for e in market["plugins"] if e["name"] == PLUGIN.name)
        self.assertEqual(entry["source"],{"source":"local","path":"./plugins/" + PLUGIN.name})
        manifest=json.loads((PLUGIN/"plugin.json").read_text())
        self.assertEqual(manifest["name"], PLUGIN.name)
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+")
        frontmatter=(SKILL/"SKILL.md").read_text().split("---",2)[1]
        self.assertRegex(frontmatter,rf"(?m)^name: {NAME}$")
        self.assertRegex(frontmatter,r"(?m)^description: \S")
        self.assertIn("$"+NAME,(SKILL/"agents/openai.yaml").read_text())
        for source in SKILL.rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)",source.read_text()):
                if "://" in target or target.startswith("#"):
                    continue
                self.assertTrue((source.parent/target.split("#",1)[0]).is_file(),(source,target))
        # Only the installed Modality skill folder is needed to execute the CLI.
        with tempfile.TemporaryDirectory() as tmp:
            import subprocess
            dst=Path(tmp)/NAME
            shutil.copytree(SKILL,dst)
            p=subprocess.run([sys.executable,str(dst/"scripts/modality.py"),"summary",str(Path(tmp)/"modality.json")],
                             capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(json.loads(p.stdout)["status"],"absent")

    def test_published_vitae_sequence_and_source_binding(self):
        path=DIR/"modality.json"
        lc_bytes=(LC_DIR/"lifecycle.json").read_bytes()
        events=mc.ordered_events(list((DIR/"modality-evolution").glob("*.json")))
        self.assertEqual([e["outcome"] for _,e in events],["initialized","changed","unchanged"])
        s=mc.read(path)["state"]
        self.assertEqual(mc.from_history([p for p,_ in events]),s)
        self.assertEqual(s["selection"]["current"]["status"],"unknown")
        self.assertIsNone(s["selection"]["current"]["modality"])
        self.assertEqual(s["recommendations"]["clarify-next-decision"]["action"],"defer")
        self.assertEqual(len(s["assessments"]),3)
        audit=nav.audit(path)
        self.assertEqual(audit["status"],"structurally-consistent")
        self.assertEqual(audit["current"],audit["reconstructed"])
        self.assertEqual(events[-1][1]["from"],events[-1][1]["to"])
        self.assertEqual(events[-1][1]["changes"],[])
        loc=s["lifecycleReferences"]["lifecycle-evaluation"]["sources"][0]["locator"]
        bound=nav.sources_report(path,ROOT,{loc:{
            "path":str((LC_DIR/"lifecycle.json").relative_to(ROOT)),
            "sha256":"5eb17b9c6220b0b62270747ce5e874019ce8800da2f1698efd75fe9a10e2e63a",
            "pointer":"/modalityReferences","expectedValue":{}}},include_history=True)
        row=next(r for r in bound["items"] if r["locator"]==loc)
        self.assertEqual(row["status"],"matched-digest")
        self.assertEqual(row["pointerStatus"],"matched-exact-value")
        # Canonical remote sources are not checked by the local source mechanism.
        self.assertEqual(bound["status"],"unverified")
        self.assertEqual((LC_DIR/"lifecycle.json").read_bytes(),lc_bytes)
        with self.assertRaisesRegex(ValueError,"expected fields"):
            mc.validate(mc.load(LC_DIR/"lifecycle.json"))

    def test_exact_vitae_incremental_and_volume(self):
        events=mc.ordered_events(list((DIR/"modality-evolution").glob("*.json")))
        initialized,changed,_=[e for _,e in events]
        before=mc.replay(None,initialized)
        after=mc.replay(before,changed)
        p=event_plan(changed)
        c,n,target,delta,_,_=nav.prepare_operations(before,p)
        self.assertEqual(after,target)
        self.assertEqual(mc.evolution(before,target,delta,n,changed["useId"],changed["recordedAt"]),changed)
        legacy_bytes=len(mc.canonical(c))+len(mc.canonical(n))
        plan_bytes=len(mc.canonical(p))
        self.assertLess(plan_bytes,legacy_bytes)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"modality.json"
            # Preserve actual initialization as well; test on a temporary copy.
            mc.save_atomic(path,before)
            mc.save_atomic(mc.final_path(path,initialized),initialized)
            preview=nav.preview_operations(path,mc.digest(before),p)
            legacy_preview={"state":after,"evolution":mc.evolution(before,target,delta,n,"preview",changed["recordedAt"])}
            compact_bytes=len(mc.canonical(preview))
            legacy_preview_bytes=len(mc.canonical(legacy_preview))
            self.assertLess(compact_bytes,legacy_preview_bytes)
            result=nav.apply_operations(path,mc.digest(before),p,preview["planSha256"])
            self.assertEqual(mc.current(path),after)
            self.assertEqual(mc.load(result["evolutionPath"])["changes"],changed["changes"])
            self.assertEqual(nav.audit(path)["status"],"structurally-consistent")
        print(f"Vitae canonical UTF-8 bytes: legacy input={legacy_bytes}; operation input={plan_bytes}; legacy preview={legacy_preview_bytes}; compact preview={compact_bytes}")

    def test_docs_standard_consumes_exact_proposal_and_reason(self):
        events=mc.ordered_events(list((DIR/"modality-evolution").glob("*.json")))
        path,event=events[1]
        data=path.read_bytes()
        i=next(i for i,c in enumerate(event["changes"]) if c["collection"]=="recommendations")
        ref=provenance.cite_json("json",path.name,event,f"/changes/{i}/after/basis")
        proposal=provenance.resolve_json(ref,event)
        self.assertEqual(proposal["kind"],"proposal")
        self.assertGreater(len(proposal["sources"]),0)
        provenance.validate_sources([ref],[(path.name,event)])
        reason=provenance.cite_json("json",path.name,event,f"/changes/{i}/reason")
        self.assertEqual(provenance.resolve_json(reason,event),event["changes"][i]["reason"])
        tampered=copy.deepcopy(event)
        tampered["changes"][i]["after"]["basis"]["kind"]="decision"
        with self.assertRaisesRegex(ValueError,"mismatch"):
            provenance.resolve_json(ref,tampered)
        self.assertEqual(path.read_bytes(),data)


if __name__=="__main__":
    unittest.main()
