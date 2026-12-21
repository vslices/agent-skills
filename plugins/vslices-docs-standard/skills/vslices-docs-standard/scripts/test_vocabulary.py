import unittest
from vocabulary import inventory, classify, document_type

class VocabularyTests(unittest.TestCase):
    def test_inventory(self):
        data = inventory()
        self.assertEqual({k: len(v) for k, v in data['families'].items()},
                         {'documents': 16, 'nexus': 2, 'continuity-paths': 13, 'support-notes': 4})
        self.assertEqual(data['source']['blob'], '2976a3c488b638656a5cf1ab5293832fb7cb25f4')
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
        self.assertEqual(len({e['type'] for e in entries}), 16)
        self.assertEqual({e['path'] for e in entries}, set(inventory()['families']['documents']))
        self.assertEqual(document_type('behavior')['question']['text'], '¿Qué debe ocurrir?')
        self.assertTrue(all(e['question']['id'] and e['question']['text'] and e['blob'] for e in entries))
        with self.assertRaises(ValueError):
            document_type('invented')
