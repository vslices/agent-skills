import json
import subprocess
import sys
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from test_context import ContextTests, op_transition

HERE=Path(__file__).resolve().parent

class SchemaTests(unittest.TestCase):
    def test_example_and_mutation(self):
        schema=json.loads((HERE.parent/'assets/context.schema.json').read_text(encoding='utf-8'))
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema)
        validator.validate(json.loads((HERE.parent/'assets/context.example.json').read_text(encoding='utf-8')))
        case=ContextTests()
        case.setUp()
        try:
            case.setup_question()
            validator.validate(case.data)
            case.mutate(op_transition('A1','Answered'))
            validator.validate(case.data)
            cmd=[sys.executable,str(HERE/'validate_context.py'),str(case.path),'--schema']
            result=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            self.assertTrue(json.loads(result.stdout)['schemaValidated'])
            case.data['unexpected']=True
            case.save()
            result=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(result.returncode,1)
            self.assertIn('schema:',json.loads(result.stdout)['error'])
        finally:
            case.tearDown()
