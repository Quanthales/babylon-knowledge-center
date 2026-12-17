#!/usr/bin/env python3
"""BKSS structural tests. Synthetic placeholders only; no financial knowledge or network access."""
import argparse
import copy
import hashlib
import json
from importlib.metadata import version
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

BASE = 'https://bkc.invalid/schemas/0.1.0/'
COMMON_HASH = 'd6e508d6e9bd0025f5191c944391ab693fd6863cdeb2439f7b488a786f427e2b'
TYPES = dict(ontology='O', domain_knowledge='D', intelligence_policy='I', intelligence_skill='S', application_contract='A', language_knowledge='L')

def load_validators(directory):
    checker = FormatChecker()
    if checker.conforms('not-a-date', 'date-time') or checker.conforms('2026-02-30','date'):
        raise RuntimeError('Required format checker unavailable')
    if not checker.conforms('2026-12-16T00:00:00Z','date-time'):
        raise RuntimeError('Valid timestamp rejected')
    schemas = {}
    for name in ['common_metadata', *TYPES]:
        raw = (directory / (name+'.schema.json')).read_bytes()
        if name == 'common_metadata' and hashlib.sha256(raw).hexdigest() != COMMON_HASH:
            raise RuntimeError('Common schema fingerprint mismatch')
        schema = json.loads(raw)
        if schema['$id'] != BASE + name + '.schema.json':
            raise RuntimeError('Unexpected schema identity: '+name)
        Draft202012Validator.check_schema(schema)
        schemas[name] = schema
    registry = Registry().with_resources((s['$id'], Resource.from_contents(s)) for s in schemas.values())
    return {name: Draft202012Validator(s, registry=registry, format_checker=checker) for name,s in schemas.items() if name in TYPES}

def fixtures():
    t='2026-12-16T00:00:00Z'
    loc={'en':'Synthetic structural fixture'}
    dep={'id':'BKC.O.TEST.OTHER','version':'0.1.0'}
    file={'path':'schemas/synthetic.schema.json','sha256':'0'*64}
    rule={'rule_id':'R1','condition':loc,'action':loc,'exceptions':[]}
    step={'step_id':'S1','instruction':loc}
    term={'term':'synthetic','language':'en','role':'preferred','concept':dep,'usage_note':loc}
    payloads={
      'ontology':dict(concept_type='financial_concept',definition=loc,aliases={'en':['synthetic']},relationships=[{'predicate':'related_to','target':dep}],applicability=[],limitations=[],measurement={'dimension':'synthetic','display_unit':'synthetic'},methodology=loc),
      'domain_knowledge':dict(methodology=loc,assumptions=[],procedure=[step],limitations=[],concepts=[dep]),
      'intelligence_policy':dict(policy_id='P_TEST',objective=loc,rules=[rule],prohibited_assumptions=[],policy_refs=[]),
      'intelligence_skill':dict(objective=loc,triggers=[loc],procedure=[step],rules=[rule],safeguards=[loc],input_schema=file,output_schema=file),
      'application_contract':dict(system='synthetic',contract_kind='output_contract',source_revision='synthetic',as_of=t,bindings=[{'namespace':'intent','identifier':'synthetic','source_locator':'synthetic fixture','description':loc}],limitations=[]),
      'language_knowledge':dict(terms=[term],distinctions=[],limitations=[])}
    return {typ: copy.deepcopy(dict(id=f'BKC.{code}.TEST.SYNTHETIC',artifact_type=typ,version='0.1.0',schema_version='0.1.0',status='draft',title=loc,description=loc,languages=['en'],knowledge_layer='L3' if code=='A' else 'L2',scope={'domains':['test'],'limitations':['Structural fixture only']},provenance=[{'source_type':'other','title':'Synthetic source','locator':'test fixture'}],dependencies=[dep],validation={'reviews':[],'checks':[]},usage_policy={'runtime':False,'training':False,'evaluation':False},created_at=t,updated_at=t,**payloads[typ])) for typ,code in TYPES.items()}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--schema-dir',type=Path,default=Path(__file__).resolve().parents[1]/'schemas')
    args=p.parse_args(); validators=load_validators(args.schema_dir); records=fixtures(); passed=0
    def check(typ,label,record,valid):
        nonlocal passed
        errors=list(validators[typ].iter_errors(record))
        if (not errors)!=valid:
            raise AssertionError(f'{typ}/{label}: expected valid={valid}; errors={[e.message for e in errors]}')
        passed+=1; print(f'PASS {typ}/{label}')
    def change(record,path,value):
        record=copy.deepcopy(record); node=record
        for key in path[:-1]: node=node[key]
        node[path[-1]]=value; return record
    for typ,record in records.items():
        check(typ,'valid_draft',record,True)
        check(typ,'unknown_field',dict(record,unknown=True),False)
        check(typ,'inherited_usage',change(record,['usage_policy','training'],True),False)
        check(typ,'inherited_id',dict(record,id='INVALID'),False)
        check(typ,'inherited_timestamp',dict(record,created_at='2026-02-30T00:00:00Z'),False)
        check(typ,'inherited_provenance',dict(record,provenance=[]),False)
        check(typ,'missing_translation',dict(record,languages=['en','tr']),False)
        check(typ,'wrong_type',records[next(t for t in TYPES if t!=typ)],False)
        # Every required common and specialized field, removed individually.
        for field in dict.fromkeys(record.keys()):
            if field in ('measurement','methodology') and typ=='ontology': continue
            bad=copy.deepcopy(record); del bad[field]
            check(typ,'missing_'+field,bad,False)
        # Every pair of schemas must reject a foreign artifact type.
        for foreign in TYPES:
            if foreign!=typ: check(typ,'foreign_'+foreign,records[foreign],False)
    negatives={
      'ontology': [('predicate',['relationships',0,'predicate'],'invented'),('unpinned_target',['relationships',0,'target'],{'id':'BKC.O.TEST.OTHER'}),('blank_alias',['aliases','en'],[' ']),('unknown_nested',['measurement','other'],True),('invalid_concept_type',['concept_type'],'unknown'),('undeclared_alias_language',['aliases','tr'],['test'])],
      'domain_knowledge':[('no_concepts',['concepts'],[]),('empty_steps',['procedure'],[]),('blank_method',['methodology','en'],' '),('extra_step_field',['procedure',0,'extra'],1)],
      'intelligence_policy':[('no_rules',['rules'],[]),('invalid_rule_id',['rules',0,'rule_id'],' '),('unknown_rule_field',['rules',0,'execute'],True)],
      'intelligence_skill':[('no_safeguards',['safeguards'],[]),('path_traversal',['input_schema','path'],'../secret.json'),('absolute_path',['output_schema','path'],'/tmp/file.json'),('bad_file_hash',['input_schema','sha256'],'invalid'),('no_triggers',['triggers'],[])],
      'application_contract':[('bad_namespace',['bindings',0,'namespace'],'invented'),('no_bindings',['bindings'],[]),('bad_as_of',['as_of'],'2026-12-16T01:00:00+01:00'),('invalid_contract_kind',['contract_kind'],'unknown')],
      'language_knowledge':[('no_terms',['terms'],[]),('bad_role',['terms',0,'role'],'unknown'),('undeclared_term_language',['terms',0,'language'],'tr'),('blank_term',['terms',0,'term'],' ')]}
    for typ,cases in negatives.items():
        for label,path,value in cases: check(typ,label,change(records[typ],path,value),False)
    # A fully bilingual synthetic fixture, including nested prose.
    def bilingual(value):
        if isinstance(value,dict):
            if set(value)=={'en'} and isinstance(value['en'],str): return dict(value,tr='Sentetik')
            return {k:bilingual(v) for k,v in value.items()}
        if isinstance(value,list): return [bilingual(v) for v in value]
        return value
    for typ,record in records.items():
        d=bilingual(record); d['languages']=['en','tr']
        if typ=='ontology': d['aliases']['tr']=['sentetik']
        if typ=='language_knowledge': d['terms'].append(dict(d['terms'][0],term='sentetik',language='tr'))
        check(typ,'valid_bilingual',d,True)
    # An unregistered external schema reference must fail closed, not fetch.
    from referencing.exceptions import Unresolvable
    try: Registry().resolver().lookup('https://bkc.invalid/unregistered.json')
    except Unresolvable: passed+=1; print('PASS registry/unregistered_reference_rejected')
    else: raise AssertionError('Unknown reference unexpectedly resolved')
    print('jsonschema:',version('jsonschema'))
    print('Tests passed:',passed)
    print('BKSS E.04.C.3 ARTIFACT SCHEMAS: PASS')

if __name__=='__main__': main()
