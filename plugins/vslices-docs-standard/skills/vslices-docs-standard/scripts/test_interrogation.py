import unittest
from interrogation import start, add_question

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
