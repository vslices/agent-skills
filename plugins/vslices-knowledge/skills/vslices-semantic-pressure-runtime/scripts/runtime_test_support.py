"""Shared Runtime test fixtures; deliberately not a unittest TestCase module."""
APPROVED={'actor':'user','reason':'explicit decision','approval':{'by':'user','reference':'test:explicit'}}
AGENT={'actor':'Limen','reason':'material question discovered'}

def fixture():
    return {'schemaVersion':'1.0.0','id':'ctx','contextId':'ctx','revision':0,
        'previousRevision':None,'activity':{'id':'act','phase':'awaitingOrientation'},
        'orientation':{'id':'ori','text':'Explore a domain','confirmed':False,'history':[]},
        'topics':[],'pendingConsequences':[],'events':[],'sources':[]}

def op_add(parent,kind,ident,**kw):
    return {'op':'add','parent':parent,'value':{'type':kind,'id':ident,**kw},'metadata':AGENT}

def op_transition(ident,to,meta=APPROVED,**kw):
    return {'op':'transition','id':ident,'to':to,'metadata':meta,**kw}
