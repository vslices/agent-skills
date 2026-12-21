import unittest
from interrogation import start, add_question, answer

class InterrogationTests(unittest.TestCase):
    def test_progressive_questions(self):
        initial = start('payment.authorization', 'behavior')
        self.assertEqual(initial['questions'], [])
        first = add_question(initial, 'When is authorization required?', 'Clarify trigger')
        second = add_question(first, 'What happens if it fails?', 'Clarify exception', first['questions'][0]['id'])
        self.assertEqual(initial['questions'], [])
        self.assertEqual(len(first['questions']), 1)
        self.assertEqual(second['questions'][1]['parent'], first['questions'][0]['id'])
        self.assertNotIn('answer', second['questions'][1])

    def test_invalid_questions(self):
        plan = start('payment', 'behavior')
        for text, reason, parent in [('', 'reason', None), ('Question?', '', None), ('Question?', 'reason', 'missing'), ('¿Qué debe ocurrir?', 'reason', None)]:
            with self.subTest(text=text, reason=reason, parent=parent):
                with self.assertRaises(ValueError):
                    add_question(plan, text, reason, parent)

    def test_duplicate_question(self):
        plan = add_question(start('payment', 'behavior'), 'What happens?', 'Clarify')
        with self.assertRaisesRegex(ValueError, 'duplicate-question'):
            add_question(plan, '  WHAT   HAPPENS? ', 'Other reason')

    def test_root_and_child_answers(self):
        plan = add_question(start('payment', 'behavior'), 'When?', 'Clarify trigger')
        sources = [{'kind': 'code', 'locator': 'payment.py:10'}]
        root = answer(plan, None, 'Authorization precedes payment.', sources)
        child = answer(root, plan['questions'][0]['id'], 'Before execution.', sources)
        self.assertNotIn('rootAnswer', plan)
        self.assertNotIn('answer', root['questions'][0])
        self.assertEqual(child['rootAnswer']['text'], 'Authorization precedes payment.')
        sources[0]['locator'] = 'changed'
        self.assertEqual(child['questions'][0]['answer']['sources'][0]['locator'], 'payment.py:10')

    def test_invalid_answers(self):
        plan = start('payment', 'behavior')
        for ident, text, sources in [(None, '', [{'kind':'code','locator':'x'}]), (None, 'text', []), ('missing', 'text', [{'kind':'code','locator':'x'}]), (None, 'text', [{'kind':'code'}]), (None, 'text', [{'kind':'semantic-pressure','locator':'x'}])]:
            with self.subTest(ident=ident, text=text, sources=sources):
                with self.assertRaises(ValueError):
                    answer(plan, ident, text, sources)

    def test_model_provenance(self):
        source = {'kind':'semantic-pressure','locator':'context.json','contextId':'c','elementId':'q','interpretationId':'a','revision':2,'schemaVersion':'1'}
        result = answer(start('payment','behavior'), None, 'Accepted rule.', [source])
        self.assertEqual(result['rootAnswer']['sources'], [source])
