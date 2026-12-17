#!/usr/bin/env python3
"""Synthetic repository tests; no financial examples persist."""
import copy
import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from validate_knowledge_center import validate, TYPES, SCHEMA_HASHES
from test_artifact_schemas import fixtures

ROOT=Path(__file__).resolve().parents[1]

def main():
    passed=0
    def run(label, mutate=None, expected=None, count=None):
        nonlocal passed
        with tempfile.TemporaryDirectory(prefix='bkss-validate-') as tmp:
            r=Path(tmp); (r/'schemas').mkdir()
            for name in SCHEMA_HASHES: shutil.copyfile(ROOT/'schemas'/f'{name}.schema.json',r/'schemas'/f'{name}.schema.json')
            for name in TYPES: (r/name).mkdir()
            (r/'templates').mkdir(); (r/'templates'/'incomplete.template.json').write_text('{"artifact_type":"ontology","id":null}')
            (r/'validation').mkdir(); (r/'validation'/'fixture.json').write_text('{"artifact_type":"ontology","id":null}')
            if mutate: mutate(r)
            before={str(p.relative_to(r)):p.read_bytes() for p in r.rglob('*') if p.is_file() and not p.is_symlink()}
            if expected=='ABORT':
                try: validate(r)
                except ValueError: pass
                else: raise AssertionError(label+' expected abort')
            else:
                report=validate(r); codes={f['code'] for f in report['findings']}
                assert (report['status']=='PASS')==(expected is None),(label,report)
                if expected: assert expected in codes,(label,report)
                if count is not None: assert report['registered_artifacts']==count,(label,report)
                assert report['release_authorized'] is False
            after={str(p.relative_to(r)):p.read_bytes() for p in r.rglob('*') if p.is_file() and not p.is_symlink()}
            assert before==after, label+' modified files'
        passed+=1; print('PASS',label)
    def put(r,d,name=None):
        folder=next(k for k,v in TYPES.items() if v==d['artifact_type']); p=r/folder/(name or d['id']+'-'+d['version']+'.knowledge.json'); p.write_text(json.dumps(d)); return p
    def ont(name='SYNTHETIC',ver='0.1.0'):
        d=fixtures()['ontology']; d.update(id='BKC.O.TEST.'+name,version=ver,dependencies=[],relationships=[]); return d
    def ref(d): return {k:d[k] for k in ('id','version')}
    def pair(r,predicate,reverse=None):
        a,b=ont('A'),ont('B'); a['relationships']=[{'predicate':predicate,'target':ref(b)}]
        if reverse: b['relationships']=[{'predicate':reverse,'target':ref(a)}]
        put(r,a); put(r,b)
    def change(r,field,value):
        d=ont(); d[field]=value; put(r,d)
    def dependency(r,cycle=False):
        a,b=ont('A'),ont('B'); a['dependencies']=[ref(b)]
        if cycle: b['dependencies']=[ref(a)]
        put(r,a); put(r,b)
    def skill(r,mode='ok'):
        d=fixtures()['intelligence_skill']; d['dependencies']=[]
        p=r/'schemas'/'synthetic.schema.json'; p.write_text('{"type":"object"}' if mode!='invalid_schema' else '{"type":"nonexistent"}')
        f={'path':'schemas/synthetic.schema.json','sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        if mode=='bad_hash': f['sha256']='0'*64
        if mode=='missing': p.unlink()
        if mode=='symlink':
            p.unlink(); p.symlink_to(r/'schemas'/'ontology.schema.json')
        d['input_schema']=f; d['output_schema']=f; put(r,d)
    def all_types(r):
        target=ont('OTHER'); put(r,target)
        for typ,d in fixtures().items():
            if typ=='ontology': continue
            if typ=='intelligence_skill': skill(r); continue
            put(r,d)
    def approved(r,mode):
        d=ont(); d['status']='approved'; t=d['created_at']; d['validation']={'reviews':[{'reviewer':'synthetic','reviewed_at':t,'outcome':'accepted','evidence':'fixture'}],'checks':[{'gate':f'V{i:02}','outcome':'pass','checked_at':t,'evidence':'fixture'} for i in range(1,11)]}
        if mode=='missing_gate': d['validation']['checks'].pop()
        if mode=='conflict': d['validation']['reviews'].append({'reviewer':'other','reviewed_at':t,'outcome':'rejected','evidence':'fixture'})
        if mode=='draft_dependency':
            b=ont('OTHER'); put(r,b); d['dependencies']=[ref(b)]
        put(r,d)
    run('empty_repository_templates_excluded',count=0)
    run('all_six_types',all_types,count=6)
    run('acyclic_dependency',dependency,count=2)
    run('dependency_cycle',lambda r:dependency(r,True),'GRAPH_CYCLE')
    run('mutual_related_to_allowed',lambda r:pair(r,'related_to','related_to'),count=2)
    run('inverse_contains_part_of_allowed',lambda r:pair(r,'contains','part_of'),count=2)
    for pred in ('is_a','derived_from','part_of','requires','supersedes'):
        run('cycle_'+pred,lambda r,p=pred:pair(r,p,p),'GRAPH_CYCLE')
    run('unresolved_reference',lambda r:change(r,'dependencies',[ref(ont('ABSENT'))]),'UNRESOLVED_REFERENCE')
    run('self_reference',lambda r:change(r,'dependencies',[ref(ont())]),'SELF_REFERENCE')
    run('duplicate_version',lambda r:(put(r,ont()),put(r,ont(),'duplicate.knowledge.json')),'DUPLICATE')
    run('multiple_versions',lambda r:(put(r,ont()),put(r,ont(ver='0.2.0'))),count=2)
    run('schema_rejection',lambda r:change(r,'usage_policy',{'runtime':True,'training':False,'evaluation':False}),'SCHEMA')
    run('chronology',lambda r:change(r,'updated_at','2025-01-01T00:00:00Z'),'CHRONOLOGY')
    run('nested_language',lambda r:(lambda d:put(r,d))(dict(ont(),languages=['en','tr'],title={'en':'a','tr':'b'},description={'en':'a','tr':'b'},definition={'en':'a'},aliases={'en':['a'],'tr':['b']})),'SCHEMA')
    run('skill_hash_valid',skill,count=1)
    for mode,code in [('bad_hash','FILE_HASH'),('missing','FILE_REFERENCE'),('symlink','FILE_REFERENCE'),('invalid_schema','SUPPORT_SCHEMA')]: run('skill_'+mode,lambda r,m=mode:skill(r,m),code)
    run('approval_evidence_present_not_authorized',lambda r:approved(r,'ok'),count=1)
    run('approval_missing_gate',lambda r:approved(r,'missing_gate'),'APPROVAL_EVIDENCE')
    run('conflicting_review',lambda r:approved(r,'conflict'),'REVIEW_CONFLICT')
    run('approved_draft_dependency',lambda r:approved(r,'draft_dependency'),'DEPENDENCY_LIFECYCLE')
    run('malformed_json',lambda r:(r/'ontology'/'bad.knowledge.json').write_text('{'),'JSON')
    run('duplicate_json_keys',lambda r:(r/'ontology'/'bad.knowledge.json').write_text('{"id":1,"id":2}'),'JSON')
    run('nonfinite_json',lambda r:(r/'ontology'/'bad.knowledge.json').write_text('{"id":NaN}'),'JSON')
    run('unknown_json',lambda r:(r/'ontology'/'unknown.json').write_text('{}'),'UNCLASSIFIED_JSON')
    run('wrong_location',lambda r:(r/'domains'/'wrong.knowledge.json').write_text(json.dumps(ont())),'TYPE_LOCATION')
    run('directory_symlink',lambda r:(r/'ontology'/'link').symlink_to(r/'templates',target_is_directory=True),'SYMLINK')
    run('schema_tamper',lambda r:(r/'schemas'/'ontology.schema.json').write_text('{}'),'ABORT')
    print('Tests passed:',passed); print('BKSS E.04.C.5 VALIDATOR TESTS: PASS')
if __name__=='__main__': main()
