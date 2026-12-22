"""Repository/distribution structure, not automatic installation or agent behavior."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
GUIDE='vslices-development-guide'
DEV=('vslices-spaces-development','vslices-feature-development','vslices-capability-development')

def plugin(name):
    return ROOT/'plugins'/name

def skill(name):
    return plugin(name)/'skills'/name

class DevelopmentMetadataIntegration(unittest.TestCase):
    def test_single_resource_and_registration(self):
        marketplace=json.loads((ROOT/'.agents/plugins/marketplace.json').read_text())
        entries={x['name']:x for x in marketplace['plugins']}
        self.assertEqual(len(entries),len(marketplace['plugins']))
        for name in (*DEV,GUIDE,'vslices-knowledge-reader'):
            self.assertEqual(entries[name]['source']['path'],'./plugins/'+name)
            manifest=json.loads((plugin(name)/'plugin.json').read_text())
            self.assertEqual(manifest['name'],name)
        self.assertEqual(list((ROOT/'plugins').glob('*/skills/*/scripts/realization_metadata.py')),
                         [skill(GUIDE)/'scripts/realization_metadata.py'])
        self.assertFalse((ROOT/'tools/realization_metadata.py').exists())
        self.assertTrue((skill(GUIDE)/'references/realization-metadata.md').is_file())
        for name in DEV:
            source=(skill(name)/'SKILL.md').read_text()
            self.assertIn('name: '+name,source)
            for marker in ('vslices-knowledge-reader','vslices-development-guide',
                           'references/realization-metadata.md','scripts/realization_metadata.py',
                           '.meta.json','development-feedback.json'):
                self.assertIn(marker,source,(name,marker))
            for document in skill(name).rglob('*.md'):
                for target in re.findall(r'\]\(([^)]+)\)',document.read_text()):
                    if '://' in target or target.startswith('#'):
                        continue
                    self.assertTrue((document.parent/target.split('#',1)[0]).is_file(),(document,target))
        self.assertIn('una Feature por archivo',(skill(DEV[1])/'SKILL.md').read_text())
        self.assertIn('variantes semánticamente inseparables',(skill(DEV[0])/'SKILL.md').read_text())
        self.assertIn('No introducir mecanismos para formalizar garantías',(skill(DEV[2])/'SKILL.md').read_text())

    def test_resource_bundle_works_outside_repository(self):
        # Copy only the shared guide resource and exercise standard-library CLI
        # outside the authoring checkout. This is not a real marketplace install.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            resources=root/'separate-plugin'
            shutil.copytree(skill(GUIDE),resources,ignore=shutil.ignore_patterns('__pycache__'))
            report=root/'feedback.json'
            report.write_text(json.dumps({'schemaVersion':'1.0.0','findings':[]}))
            proc=subprocess.run([sys.executable,str(resources/'scripts/realization_metadata.py'),
                                 '--code-root',str(root),'--feedback',str(report)],
                                cwd=root,capture_output=True,text=True)
            self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
            output=json.loads(proc.stdout)
            self.assertEqual(output['status'],'unchanged-observed')
            self.assertIsNone(output['snapshot'])
            self.assertEqual(output['semanticVerification'],'not-performed')

if __name__=='__main__':
    unittest.main()
