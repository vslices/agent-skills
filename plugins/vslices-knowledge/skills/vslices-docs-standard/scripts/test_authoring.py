import unittest
from authoring import prepare
from vocabulary import inventory

class AuthoringTests(unittest.TestCase):
    def test_all_perspectives(self):
        for entry in inventory()['documents']:
            with self.subTest(perspective=entry['type']):
                result = prepare('payment.authorization', entry['type'])
                self.assertEqual(result['question'], entry['question'])
                self.assertEqual(result['definition']['blob'], entry['blob'])
                self.assertEqual(result['target'], 'payment.authorization')
                self.assertNotIn('answer', result)

    def test_unknown_perspective(self):
        with self.assertRaises(ValueError):
            prepare('payment', 'invented')

    def test_invalid_target(self):
        with self.assertRaises(ValueError):
            prepare('Payment Authorization', 'behavior')
