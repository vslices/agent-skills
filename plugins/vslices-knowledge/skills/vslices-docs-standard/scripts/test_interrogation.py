import unittest
from interrogation import start, add_question, answer, answer_fragments, limit
from provenance import cite_json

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
        self.assertEqual(child['rootAnswer']['fragments'][0]['text'], 'Authorization precedes payment.')
        sources[0]['locator'] = 'changed'
        self.assertEqual(child['questions'][0]['answer']['fragments'][0]['sources'][0]['locator'], 'payment.py:10')

    def test_invalid_answers(self):
        plan = start('payment', 'behavior')
        for ident, text, sources in [(None, '', [{'kind':'code','locator':'x'}]), (None, 'text', []), ('missing', 'text', [{'kind':'code','locator':'x'}]), (None, 'text', [{'kind':'code'}]), (None, 'text', [{'kind':'semantic-pressure','locator':'x'}])]:
            with self.subTest(ident=ident, text=text, sources=sources):
                with self.assertRaises(ValueError):
                    answer(plan, ident, text, sources)

    def test_model_provenance(self):
        snapshot = {'schemaVersion':'1.0.0','contextId':'c','revision':2,'topics':[{'id':'q','text':'Accepted rule.'}]}
        source = cite_json('semantic-pressure','context.json',snapshot,'/topics/0/text')
        result = answer(start('payment','behavior'), None, 'Accepted rule.', [source], snapshots={'context.json':snapshot})
        self.assertEqual(result['rootAnswer']['fragments'][0]['sources'], [source])

    def test_partial_and_resolution(self):
        plan = start('payment', 'behavior')
        sources = [{'kind':'code','locator':'payment.py'}]
        known = answer(plan, None, 'Authorization required.', sources)
        partial = limit(known, None, 'partial', 'Exceptions unknown.', sources)
        self.assertEqual(partial['rootAnswer'], known['rootAnswer'])
        self.assertNotIn('rootLimitation', known)
        resolved = answer(partial, None, 'Authorization always required.', sources)
        self.assertNotIn('rootLimitation', resolved)

    def test_unknown_and_not_applicable(self):
        plan = add_question(start('payment','behavior'), 'When?', 'Clarify')
        ident = plan['questions'][0]['id']
        unknown = limit(plan, ident, 'unknown', 'Source explicitly leaves timing open.', [{'kind':'document','locator':'notes.md#timing'}])
        self.assertNotIn('answer', unknown['questions'][0])
        self.assertEqual(unknown['questions'][0]['limitation']['status'], 'unknown')
        excluded = limit(unknown, ident, 'not-applicable', 'Outside scope.', [{'kind':'document','locator':'notes.md#scope'}])
        self.assertEqual(excluded['questions'][0]['limitation']['status'], 'not-applicable')

    def test_conflict_preserves_attributed_positions(self):
        plan = start('payment','behavior')
        positions = [{'text':'Required', 'sources':[{'kind':'code','locator':'a'}]}, {'text':'Optional', 'sources':[{'kind':'document','locator':'b'}]}]
        result = limit(plan, None, 'conflicting', 'Sources disagree.', positions=positions)
        self.assertEqual(result['rootLimitation']['positions'], positions)
        self.assertNotIn('rootAnswer', result)

    def test_invalid_limitations(self):
        plan = start('payment','behavior')
        for status in ('partial','conflicting','invented'):
            with self.assertRaises(ValueError):
                limit(plan, None, status, 'Reason')
        with self.assertRaises(ValueError):
            limit(plan, 'missing', 'unknown', 'Reason')
        with self.assertRaises(ValueError):
            limit(plan, None, 'unknown', '')

    def test_silence_is_not_a_source(self):
        plan = start('payment', 'behavior')
        for status in ('unknown', 'not-applicable'):
            with self.assertRaisesRegex(ValueError, 'sources-required'):
                limit(plan, None, status, 'No mention.')
        self.assertNotIn('rootLimitation', plan)

    def test_independent_fragments(self):
        snapshot = {'rule':'Approval required.', 'exception':'Except internal transfers.'}
        sources = [cite_json('json', 'rules.json', snapshot, '/' + k) for k in snapshot]
        fragments = [{'text': snapshot[k], 'sources': [source]} for k, source in zip(snapshot, sources)]
        plan = start('payment','behavior')
        result = answer_fragments(plan, None, fragments, snapshots={'rules.json': snapshot})
        self.assertEqual([{k: v for k, v in f.items() if k != 'id'} for f in result['rootAnswer']['fragments']], fragments)
        with self.assertRaisesRegex(ValueError, 'source-snapshot-required'):
            answer_fragments(plan, None, fragments)
        with self.assertRaisesRegex(ValueError, 'sources-required'):
            answer_fragments(plan, None, [fragments[0], {'text':'Unsupported.', 'sources':[]}], snapshots={'rules.json':snapshot})
        self.assertNotIn('rootAnswer', plan)
