import unittest
from types import SimpleNamespace
from source_queries import occurrences
from storage_contract import fragment, tags

class StructuredStorageTests(unittest.TestCase):
    def test_opaque_payload(self):
        ref={'kind':'json','locator':'source','pointer':'/record'}
        data={'id':'f','text':'record','sources':[ref],
              'structured':{'format':'json-excerpts-v1','entries':[
                  {'sourceIndex':0,'value':{'sources':['internal model data'],'a':[]}}]}}
        fragment(data)
        tags(['space','feature'])
        instance={'revision':1,'rootAnswer':{'fragments':[data]}}
        snapshot=SimpleNamespace(instances={'doc':[{'instance':instance,'path':'doc.json'}]})
        result=list(occurrences(snapshot))
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]['source'],ref)

if __name__=='__main__':
    unittest.main()
