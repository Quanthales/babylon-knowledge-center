#!/usr/bin/env python3
"""Read-only BKSS repository checks. Not a financial truth or release approval engine."""
import argparse
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

TYPES = dict(ontology='ontology', domains='domain_knowledge', intelligence='intelligence_policy', skills='intelligence_skill', application='application_contract', language='language_knowledge')
BASE = 'https://bkc.invalid/schemas/0.1.0/'
SCHEMA_HASHES = {'common_metadata': 'd6e508d6e9bd0025f5191c944391ab693fd6863cdeb2439f7b488a786f427e2b', 'application_contract': '78eaad77a330b9e04f385c626d086a90f36e10f69507e11e6da92e7571eacd86', 'domain_knowledge': '4947d282c24da6a2e71426f852aca00e8580adb762f649215c8a54af185be05f', 'intelligence_policy': 'e82d184bbde4f1361e79f021aed553858aa3d9ff07a09cfee725647dc38bb851', 'intelligence_skill': '905162abdee0a9d257cbe92476932fd1b265988f9ba35f92cf00261fa1294ba6', 'language_knowledge': '1d0ad6d2a5ccba44565c4331c9df63cb03c93f2f9aa19a088cf158b854aedf11', 'ontology': '0d3fdac75ce766cf8a1018ed0cef2de8c0d5e972f0b965b8cc7f7c822179ba81'}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_json(path):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out: raise ValueError('duplicate JSON key: '+k)
            out[k] = v
        return out
    def bad(v): raise ValueError('non-finite JSON number: '+v)
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=pairs, parse_constant=bad)

def load_validators(root):
    checker = FormatChecker()
    if checker.conforms('not-a-date','date-time') or checker.conforms('2026-02-30','date') or not checker.conforms('2026-12-16T00:00:00Z','date-time'):
        raise ValueError('required date format checking unavailable')
    schemas = {}
    for name, expected in SCHEMA_HASHES.items():
        path = root/'schemas'/f'{name}.schema.json'
        if path.is_symlink() or path.parent.is_symlink() or digest(path)!=expected:
            raise ValueError('schema integrity: '+name)
        schema=read_json(path)
        if schema['$id']!=BASE+path.name: raise ValueError('schema identity: '+name)
        Draft202012Validator.check_schema(schema)
        schemas[name]=schema
    registry=Registry().with_resources((s['$id'],Resource.from_contents(s)) for s in schemas.values())
    return {name:Draft202012Validator(s,registry=registry,format_checker=checker) for name,s in schemas.items() if name!='common_metadata'}

def key(ref): return (ref['id'],ref['version'])
def ts(value): return datetime.fromisoformat(value.replace('Z','+00:00'))
def nodes(value,path=''):
    yield path,value
    if isinstance(value,dict):
        for k,v in value.items(): yield from nodes(v,path+'/'+k)
    elif isinstance(value,list):
        for i,v in enumerate(value): yield from nodes(v,path+'/'+str(i))

def cycle(graph):
    # Iterative topological elimination; residual nodes include cycle dependents.
    degree={v:0 for v in graph}
    for targets in graph.values():
        for target in targets: degree[target]=degree.get(target,0)+1
    queue=[v for v,d in degree.items() if not d]
    while queue:
        v=queue.pop()
        for target in graph.get(v,()):
            degree[target]-=1
            if degree[target]==0: queue.append(target)
    return sorted(v for v,d in degree.items() if d)

def validate(root):
    root=Path(root).resolve(strict=True)
    validators=load_validators(root)
    findings=[]; records={}; locations={}; support=set(); other=set(); candidates=0
    def issue(code,path,message): findings.append({'code':code,'path':str(path),'message':message})
    def rel(p): return p.relative_to(root).as_posix()
    for directory,typ in TYPES.items():
        start=root/directory
        if not start.is_dir() or start.is_symlink():
            issue('DISCOVERY',directory,'missing or symlinked knowledge directory'); continue
        for base,dirs,files in os.walk(start,followlinks=False):
            dirs.sort(); files.sort()
            for name in dirs[:]:
                p=Path(base)/name
                if p.is_symlink(): issue('SYMLINK',rel(p),'symlinked directory'); dirs.remove(name)
            for name in files:
                p=Path(base)/name; loc=rel(p)
                if p.is_symlink(): issue('SYMLINK',loc,'symlinked file'); continue
                if p.suffix.lower()!='.json': continue
                if not p.is_file(): issue('NONREGULAR_FILE',loc,'not a regular file'); continue
                try: d=read_json(p)
                except (ValueError,OSError) as exc: issue('JSON',loc,str(exc)); continue
                if not (name.endswith('.knowledge.json') or (isinstance(d,dict) and ('artifact_type' in d or 'id' in d))):
                    other.add(loc); continue
                candidates+=1
                if not isinstance(d,dict) or d.get('artifact_type')!=typ:
                    issue('TYPE_LOCATION',loc,f'expected {typ}'); continue
                errs=list(validators[typ].iter_errors(d))
                if errs:
                    for e in errs: issue('SCHEMA',loc,'/'+ '/'.join(map(str,e.absolute_path))+': '+e.message)
                    continue
                k=key(d)
                if k in records: issue('DUPLICATE',loc,f'{k} also in {locations[k]}'); continue
                records[k]=d; locations[k]=loc
    graphs={name:defaultdict(set) for name in ('dependency','taxonomy','composition','derivation','supersedes')}
    manual=set(); policy_ids=defaultdict(set)
    for k,d in records.items():
        if d['artifact_type']=='intelligence_policy': policy_ids[d['policy_id']].add(k[0])
    for pid,ids in policy_ids.items():
        if len(ids)>1: issue('POLICY_ID',pid,'policy identifier assigned to multiple artifact identities')
    for k,d in sorted(records.items()):
        loc=locations[k]; typ=d['artifact_type']; langs=set(d['languages']); status=d['status']
        def err(code,msg): issue(code,loc,msg)
        def ref(r,label,expected_type=None,graph=None):
            target=key(r)
            if target==k: err('SELF_REFERENCE',label); return None
            if target not in records: err('UNRESOLVED_REFERENCE',f'{label}: {target}'); return None
            dest=records[target]
            if expected_type and dest['artifact_type']!=expected_type: err('REFERENCE_TYPE',label)
            if status=='approved' and label!='supersedes' and dest['status']!='approved': err('DEPENDENCY_LIFECYCLE',f'{label}: {target} not approved')
            if graph: graphs[graph][k].add(target)
            return target
        for r in d['dependencies']: ref(r,'dependencies',graph='dependency')
        for r in d.get('relationships',[]):
            pred=r['predicate']; dest=ref(r['target'],pred,'ontology')
            if dest:
                graph={'is_a':'taxonomy','part_of':'composition','contains':'composition','derived_from':'derivation','depends_on':'dependency','requires':'dependency','supersedes':'supersedes'}.get(pred)
                if graph:
                    a,b=(dest,k) if pred=='contains' else (k,dest)
                    graphs[graph][a].add(b)
                if pred=='supersedes' and dest[0]==k[0] and tuple(map(int,dest[1].split('.'))) >= tuple(map(int,k[1].split('.'))): err('VERSION_ORDER','supersedes must point to an older version of the same identity')
        for r in d.get('concepts',[]): ref(r,'concepts','ontology')
        for term in d.get('terms',[]): ref(term['concept'],'terms.concept','ontology')
        for pid in d.get('policy_refs',[]):
            if pid not in policy_ids: manual.add(f'{loc}: policy reference {pid} requires authoritative policy verification')
        for path,v in nodes(d):
            if isinstance(v,dict) and v and set(v)<= {'en','tr'} and set(v)!=langs:
                err('LANGUAGE_COVERAGE',path)
        for field,idfield in [('rules','rule_id'),('procedure','step_id')]:
            counts=Counter(r[idfield] for r in d.get(field,[]))
            for name,count in counts.items():
                if count>1: err('DUPLICATE_LOCAL_ID',f'{field}: {name}')
        bindings=Counter((b['namespace'],b['identifier']) for b in d.get('bindings',[]))
        for name,count in bindings.items():
            if count>1: err('DUPLICATE_BINDING',str(name))
        created,updated=ts(d['created_at']),ts(d['updated_at'])
        if updated<created: err('CHRONOLOGY','updated_at precedes created_at')
        if 'as_of' in d and ts(d['as_of'])>updated: err('CHRONOLOGY','snapshot is newer than updated_at')
        for field,date in [('reviews','reviewed_at'),('checks','checked_at')]:
            for event in d['validation'][field]:
                if not created<=ts(event[date])<=updated: err('CHRONOLOGY',field+' evidence outside artifact timestamps')
        if status in ('reviewed','validated','approved') and any(r['outcome']!='accepted' for r in d['validation']['reviews']): err('REVIEW_CONFLICT','unresolved nonaccepted review evidence')
        if status in ('validated','approved') and any(c['outcome']=='fail' for c in d['validation']['checks']): err('CHECK_CONFLICT','unresolved failed check evidence')
        if status=='approved':
            for gate in [f'V{i:02}' for i in range(1,11)]:
                checks=[c for c in d['validation']['checks'] if c['gate']==gate]
                allowed={'pass','not_applicable'} if gate in ('V06','V07') else {'pass'}
                if not checks or any(c['outcome'] not in allowed for c in checks): err('APPROVAL_EVIDENCE',gate+' missing or unacceptable evidence')
        for item in d['provenance']:
            if 'verified_at' not in item: manual.add(f'{loc}: source verification date missing')
            elif ts(item['verified_at'])>updated: err('CHRONOLOGY','source verification newer than updated_at')
        files=[(f,d[f]) for f in ('input_schema','output_schema','examples_file') if f in d]+[('contract_files',x) for x in d.get('contract_files',[])]
        for label,f in files:
            p=root/f['path']; parts=Path(f['path']).parts
            # Only repository-local support files; no templates, tests, manifests or datasets.
            if not parts or parts[0] not in {'schemas','skills','application'} or any(x in ('.','..') for x in parts) or any((root.joinpath(*parts[:i])).is_symlink() for i in range(1,len(parts)+1)) or not p.is_file():
                err('FILE_REFERENCE',f'{label}: {f["path"]} unavailable or prohibited'); continue
            if digest(p)!=f['sha256']: err('FILE_HASH',f['path']); continue
            if label in ('input_schema','output_schema'):
                try: Draft202012Validator.check_schema(read_json(p))
                except Exception as exc: err('SUPPORT_SCHEMA',f'{f["path"]}: {exc}'); continue
            support.add(f['path'])
        manual.add(f'{loc}: financial/semantic correctness, source authority, translation, compatibility and leakage require substantive review')
    for path in sorted(other-support): issue('UNCLASSIFIED_JSON',path,'not a knowledge artifact or fingerprinted support file')
    for graph,edges in graphs.items():
        remaining=cycle(edges)
        if remaining: issue('GRAPH_CYCLE',graph,f'cycle or cycle-affected nodes: {remaining}')
    return {'status':'FAIL' if findings else 'PASS','knowledge_candidates':candidates,'registered_artifacts':len(records),'artifact_types':dict(Counter(d['artifact_type'] for d in records.values())), 'support_files':len(support),'findings':findings,'manual_review':sorted(manual),'release_authorized':False}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]); p.add_argument('--json',action='store_true'); a=p.parse_args()
    try: result=validate(a.root)
    except Exception as exc: print('ABORT:',exc,file=sys.stderr); return 2
    if a.json: print(json.dumps(result,indent=2,ensure_ascii=False))
    else:
        print('Knowledge candidates:',result['knowledge_candidates']); print('Registered artifacts:',result['registered_artifacts']); print('Automated findings:',len(result['findings'])); print('Manual review items:',len(result['manual_review']))
        for f in result['findings']: print(f"FAIL {f['code']} {f['path']}: {f['message']}")
        for m in result['manual_review']: print('REVIEW:',m)
        print('Release authorization: NOT GRANTED'); print('BKSS E.04.C.5 REPOSITORY VALIDATION:',result['status'])
    return int(result['status']!='PASS')
if __name__=='__main__': sys.exit(main())
