import json
import subprocess
import sys
import unittest
from pathlib import Path

from catalog import catalog
from vocabulary import inventory
from composition import composition_inventory


class CatalogTests(unittest.TestCase):
    def test_covers_each_registered_family_only(self):
        result = catalog()
        self.assertEqual(result['source'], inventory()['source'])
        expected = {'document': inventory()['documents'],
                    'nexus': composition_inventory()['nexus'],
                    'path': composition_inventory()['continuity-paths']}
        self.assertEqual(set(result['families']), set(expected))
        for family, entries in expected.items():
            actual = result['families'][family]['types']
            self.assertEqual({e['type'] for e in actual}, {e['type'] for e in entries})
            self.assertNotIn('typeless', {e['type'] for e in actual})
            for entry in actual:
                for omitted in ('blob', 'path', 'children', 'recommendations', 'definition'):
                    self.assertNotIn(omitted, entry)

    def test_family_disambiguates_same_identifier(self):
        doc = catalog('document', 'viability')['families']['document']['types'][0]
        path = catalog('path', 'viability')['families']['path']['types'][0]
        self.assertNotEqual(doc['question'], path['question'])
        self.assertIn('purpose', path)
        self.assertNotIn('purpose', doc)

    def test_invalid_selection(self):
        for family, typ in [('support-notes', None), ('document', 'typeless'),
                            ('nexus', 'invented'), (None, 'viability')]:
            with self.subTest(family=family, typ=typ), self.assertRaises(ValueError):
                catalog(family, typ)

    def test_cli_lightweight_single_type(self):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name('catalog.py')),
             '--family', 'document', '--type', 'behavior'],
            capture_output=True, text=True, check=True)
        parsed = json.loads(result.stdout)
        self.assertEqual(parsed, catalog('document', 'behavior'))
        self.assertLess(len(result.stdout), 1000)
