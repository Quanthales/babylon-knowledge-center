#!/usr/bin/env python3
"""Offline structural validation of BKSS authoring scaffolds, not actual knowledge."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from test_artifact_schemas import fixtures, load_validators, TYPES

ANCHORS = {'schemas/application_contract.schema.json': '78eaad77a330b9e04f385c626d086a90f36e10f69507e11e6da92e7571eacd86', 'schemas/common_metadata.schema.json': 'd6e508d6e9bd0025f5191c944391ab693fd6863cdeb2439f7b488a786f427e2b', 'schemas/domain_knowledge.schema.json': '4947d282c24da6a2e71426f852aca00e8580adb762f649215c8a54af185be05f', 'schemas/intelligence_policy.schema.json': 'e82d184bbde4f1361e79f021aed553858aa3d9ff07a09cfee725647dc38bb851', 'schemas/intelligence_skill.schema.json': '905162abdee0a9d257cbe92476932fd1b265988f9ba35f92cf00261fa1294ba6', 'schemas/language_knowledge.schema.json': '1d0ad6d2a5ccba44565c4331c9df63cb03c93f2f9aa19a088cf158b854aedf11', 'schemas/ontology.schema.json': '0d3fdac75ce766cf8a1018ed0cef2de8c0d5e972f0b965b8cc7f7c822179ba81', 'validation/test_artifact_schemas.py': '724e8f141cce838ca75f9323c82e15eb5e520d850b38603f51b3754d66c5c0d8'}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def bilingual(value):
    if isinstance(value, dict):
        if set(value) == {'en'} and isinstance(value['en'], str):
            return dict(value, tr='Sentetik yapısal test')
        return {k: bilingual(v) for k,v in value.items()}
    if isinstance(value, list):
        return [bilingual(v) for v in value]
    return value


def fill(scaffold, fixture):
    # Only replace nulls. Never add keys or silently fix incorrect defaults.
    if scaffold is None:
        return copy.deepcopy(fixture)
    if isinstance(scaffold, dict):
        need(isinstance(fixture, dict) and set(scaffold)==set(fixture), 'Scaffold field mismatch')
        return {k: fill(v, fixture[k]) for k,v in scaffold.items()}
    if isinstance(scaffold, list):
        need(isinstance(fixture,list) and len(scaffold)==len(fixture), 'Scaffold list mismatch')
        return [fill(a,b) for a,b in zip(scaffold,fixture)]
    need(scaffold==fixture, 'Scaffold fixed value differs from fixture')
    return scaffold


def no_null(value):
    if isinstance(value,dict): return all(no_null(v) for v in value.values())
    if isinstance(value,list): return all(no_null(v) for v in value)
    return value is not None


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    root=parser.parse_args().root.resolve()
    count=0
    def check(label,condition):
        nonlocal count
        need(condition,label); count+=1; print('PASS',label)
    for name,digest in ANCHORS.items():
        check('fingerprint/'+name,hashlib.sha256((root/name).read_bytes()).hexdigest()==digest)
    validators=load_validators(root/'schemas')
    directory=root/'templates'
    expected={'README.md'} | {f'{typ}.{ext}' for typ in TYPES for ext in ('md','template.json')}
    check('template_inventory', {p.name for p in directory.iterdir()}==expected and all(p.is_file() and not p.is_symlink() for p in directory.iterdir()))
    check('common_guide', 'not knowledge artifacts' in (directory/'README.md').read_text(encoding='utf-8'))
    for typ,record in fixtures().items():
        template=json.loads((directory/f'{typ}.template.json').read_text(encoding='utf-8'))
        check(typ+'/guide',f'{typ}.template.json' in (directory/f'{typ}.md').read_text(encoding='utf-8'))
        check(typ+'/draft_disabled',template['status']=='draft' and template['usage_policy']=={'runtime':False,'training':False,'evaluation':False} and template['validation']=={'reviews':[],'checks':[]})
        check(typ+'/identity_unassigned',template['id'] is None and template['created_at'] is None and template['updated_at'] is None)
        check(typ+'/provenance_unassigned',template['provenance']==[{'source_type':None,'title':None,'locator':None}])
        check(typ+'/incomplete_rejected',not validators[typ].is_valid(template))
        target=bilingual(record); target['languages']=['en','tr']
        if typ=='ontology': target['aliases']['tr']=['sentetik']
        if typ=='language_knowledge': target['terms'].append(dict(target['terms'][0],term='sentetik',language='tr'))
        completed=fill(template,target)
        check(typ+'/synthetic_completion',completed==target and no_null(completed) and validators[typ].is_valid(completed))
        check(typ+'/single_language_fixture',validators[typ].is_valid(record))
        for use in ('runtime','training','evaluation'):
            bad=copy.deepcopy(completed); bad['usage_policy'][use]=True
            check(typ+'/draft_'+use+'_rejected',not validators[typ].is_valid(bad))
        # Completed synthetic records are held only in process memory.
    print('Tests passed:',count)
    print('BKSS E.04.C.4 AUTHORING TEMPLATES: PASS')

if __name__=='__main__': main()
