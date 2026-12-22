import unittest
from vocabulary import inventory, classify, document_type, validate_inventory

class VocabularyTests(unittest.TestCase):
    def test_inventory(self):
        data = inventory()
        self.assertEqual({k: len(v) for k, v in data['families'].items()},
                         {'documents': 27, 'nexus': 15, 'continuity-paths': 19, 'support-notes': 4})
        self.assertEqual(data['source']['blob'], 'f1146e1d1bffaaf5e096269b320ae82dd39f777e')
        for entries in data['families'].values():
            self.assertEqual(len(entries), len(set(entries)))

    def test_membership(self):
        self.assertTrue(classify('documents', 'documents/domain-vocabulary.yml')['registered'])
        self.assertFalse(classify('documents', 'documents/context-document.proposed.yml')['registered'])
        self.assertFalse(classify('nexus', 'documents/domain-vocabulary.yml')['registered'])

    def test_unknown_family(self):
        with self.assertRaisesRegex(ValueError, 'unknown-family'):
            classify('unknown', 'anything')

    def test_document_types(self):
        entries = inventory()['documents']
        self.assertEqual(len({e['type'] for e in entries}), 27)
        self.assertEqual({e['path'] for e in entries}, set(inventory()['families']['documents']))
        self.assertEqual(document_type('behavior')['question']['text'], '¿Qué debe ocurrir?')
        self.assertTrue(all(e['question']['id'] and e['question']['text'] and e['blob'] for e in entries))
        with self.assertRaises(ValueError):
            document_type('invented')

    def test_invalid_inventory(self):
        from copy import deepcopy
        original = inventory()
        for mutation in (
            lambda d: d['documents'].pop(),
            lambda d: d['documents'].append(deepcopy(d['documents'][0])),
            lambda d: d['documents'][0]['question'].update(text=' '),
            lambda d: d['documents'][0].update(blob='invalid'),
            lambda d: d['families']['documents'].append('documents/invented.yml'),
            lambda d: d['families']['nexus'].append('../escape.yml'),
            lambda d: d['documents'][1].update(type=d['documents'][0]['type']),
        ):
            with self.subTest(mutation=mutation):
                data = deepcopy(original)
                mutation(data)
                with self.assertRaisesRegex(ValueError, 'invalid-vocabulary-inventory'):
                    validate_inventory(data)
