import copy
import json
import unittest
from pathlib import Path
from diagnose_context import diagnose

class DiagnosisTests(unittest.TestCase):
    def test_full_review(self):
        d=json.loads((Path(__file__).resolve().parent.parent/'assets/context.example.json').read_text(encoding='utf-8'))
        before=copy.deepcopy(d)
        report=diagnose(d)
        self.assertEqual(d,before)
        self.assertEqual(report['revision'],d['revision'])
        self.assertEqual(report['dimensions']['coherence'],'not-assessed')
        self.assertEqual(report['dimensions']['continuity'],'not-assessed')
        self.assertIn('continuity:question-1',[r['id'] for r in report['semanticReviews']])
        for r in report['semanticReviews']:
            self.assertEqual(r['status'],'pending')
            self.assertTrue(set(r['subjectIds']) <= set(report['subjects']))

    def test_incremental_answer_change(self):
        from test_context import ContextTests, op_transition
        case=ContextTests()
        case.setUp()
        try:
            case.setup_question()
            old=copy.deepcopy(case.data)
            case.mutate(op_transition('A1','Answered'))
            report=diagnose(case.data,old)
            ids={r['id'] for r in report['semanticReviews']}
            self.assertIn('answer:Q1',ids)
            self.assertIn('summary:T1-summary',ids)
            self.assertNotIn('topic:T2',ids)
            self.assertEqual(report['scope'],'incremental-candidates')
        finally:
            case.tearDown()
