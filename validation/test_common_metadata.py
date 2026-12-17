#!/usr/bin/env python3
"""Offline BKSS common metadata contract tests. All records are synthetic."""
import argparse
import copy
import hashlib
import json
from importlib.metadata import version
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--schema', type=Path, default=Path(__file__).resolve().parents[1] / 'schemas/common_metadata.schema.json')
    args = p.parse_args()
    raw = args.schema.read_bytes()
    schema = json.loads(raw)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    # Ensure date-time checking is actually active in this environment.
    if FormatChecker().conforms('not-a-date', 'date-time'):
        raise SystemExit('ABORT: date-time format checker unavailable')
    t = '2026-12-16T00:00:00Z'
    base = dict(id='BKC.O.TEST.SYNTHETIC', artifact_type='ontology', version='0.1.0',
                schema_version='0.1.0', status='draft', title={'en':'Synthetic fixture'},
                description={'en':'Structural test only'}, languages=['en'], knowledge_layer='L2',
                scope={'domains':['test'], 'limitations':['Not financial knowledge']},
                provenance=[{'source_type':'other','title':'Synthetic source','locator':'test fixture'}],
                dependencies=[], validation={'reviews':[], 'checks':[]},
                usage_policy={'runtime':False,'training':False,'evaluation':False},
                created_at=t, updated_at=t)
    reviewed = copy.deepcopy(base)
    reviewed['status'] = 'reviewed'
    reviewed['validation']['reviews'] = [dict(reviewer='synthetic reviewer', reviewed_at=t, outcome='accepted', evidence='test only')]
    validated = copy.deepcopy(reviewed)
    validated['status'] = 'validated'
    validated['validation']['checks'] = [dict(gate='V01', outcome='pass', checked_at=t, evidence='test only')]
    approved = copy.deepcopy(validated)
    approved['status'] = 'approved'
    approved['usage_policy']['runtime'] = True
    passed = 0
    def check(label, instance, valid, v=validator):
        nonlocal passed
        errors = list(v.iter_errors(instance))
        if bool(errors) == valid:
            raise AssertionError(f'{label}: expected valid={valid}; errors={[e.message for e in errors]}')
        passed += 1
        print(f'PASS {label}')
    def change(src, path, value):
        d = copy.deepcopy(src); node = d
        for key in path[:-1]: node = node[key]
        node[path[-1]] = value
        return d
    for typ, code in [('ontology','O'),('domain_knowledge','D'),('intelligence_policy','I'),('intelligence_skill','S'),('application_contract','A'),('language_knowledge','L')]:
        d = copy.deepcopy(base); d.update(artifact_type=typ,id=f'BKC.{code}.TEST.SYNTHETIC',knowledge_layer='L3' if code=='A' else 'L2')
        check(f'type_{typ}',d,True)
    bilingual = copy.deepcopy(base); bilingual['languages'].append('tr'); bilingual['title']['tr']='Sentetik'; bilingual['description']['tr']='Yapısal test'
    check('bilingual', bilingual, True)
    for x in [reviewed,validated,approved]: check(x['status'],x,True)
    deprecated = copy.deepcopy(approved); deprecated['status']='deprecated'; deprecated['usage_policy']['runtime']=False
    check('deprecated_disabled',deprecated,True)
    # The common schema intentionally leaves artifact payload open. Verify closure in a local composition.
    composition={'$schema':schema['$schema'],'allOf':[schema,{'type':'object','properties':{'payload':{'type':'string'}},'required':['payload']}],'unevaluatedProperties':False}
    Draft202012Validator.check_schema(composition)
    composed=Draft202012Validator(composition,format_checker=FormatChecker())
    check('composable_payload',dict(base,payload='test'),True,composed)
    check('composed_rejects_unknown',dict(base,payload='test',typo=True),False,composed)
    for name,src,path,value in [
        ('id_invalid',base,['id'],'FIN.ROE'),('id_type_mismatch',base,['id'],'BKC.S.TEST.SYNTHETIC'),
        ('layer_mismatch',base,['knowledge_layer'],'L3'),('version_invalid',base,['version'],'01.2.3'),
        ('schema_version_invalid',base,['schema_version'],'0.2.0'),('status_invalid',base,['status'],'published'),
        ('language_invalid',base,['languages'],['de']),('language_duplicate',base,['languages'],['en','en']),
        ('language_missing_translation',base,['languages'],['en','tr']),('undeclared_translation',base,['title'],{'en':'Test','tr':'Test'}),
        ('blank_title',base,['title','en'],'  '),('empty_domains',base,['scope','domains'],[]),
        ('no_provenance',base,['provenance'],[]),('invalid_source_hash',base,['provenance',0,'sha256'],'invalid'),
        ('invalid_dependency',base,['dependencies'],[{'id':'BKC.O.TEST.OTHER'}]),
        ('invalid_date',base,['created_at'],'2026-02-31T00:00:00Z'),('non_utc',base,['updated_at'],'2026-12-16T01:00:00+01:00'),
        ('draft_runtime',base,['usage_policy','runtime'],True),('draft_training',base,['usage_policy','training'],True),
        ('draft_evaluation',base,['usage_policy','evaluation'],True),('deprecated_runtime',deprecated,['usage_policy','runtime'],True),
        ('reviewed_without_review',base,['status'],'reviewed'),('validated_without_v01',reviewed,['status'],'validated'),
        ('approved_without_evidence',base,['status'],'approved'),('invalid_gate',approved,['validation','checks',0,'gate'],'V11'),
        ('v01_failed',approved,['validation','checks',0,'outcome'],'fail')]:
        check(name,change(src,path,value),False)
    for field in schema['required']:
        d=copy.deepcopy(base); del d[field]; check('missing_'+field,d,False)
    print(f'jsonschema: {version("jsonschema")}')
    print(f'Schema SHA-256: {hashlib.sha256(raw).hexdigest()}')
    print(f'Tests passed: {passed}')
    print('BKSS E.04.C.2 COMMON METADATA: PASS')

if __name__ == '__main__':
    main()
