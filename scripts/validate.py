#!/usr/bin/env python3
"""Validates load-order-rules.json (schema 1). Standard library only.

Usage:
  python scripts/validate.py                 # check the file
  python scripts/validate.py --fix           # rewrite it sorted and formatted
  python scripts/validate.py --base old.json # also require a higher revision if the data changed
"""
import json,re,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/'load-order-rules.json'
MAX_BYTES=262144
MAX_MODS=2000
ID=re.compile(r'^\d{8,12}$')
ALIAS=re.compile(r'^[a-z0-9][a-z0-9 ._-]{1,79}$')
DATE=re.compile(r'^\d{4}-\d{2}-\d{2}$')
MOD_KEYS={'id','name','category','aliases','after','note'}
TOP_KEYS={'schema','revision','updated','mods','rules'}
RULE_KEYS={'first','last','tail_block'}
TAIL_KEYS={'first','keep_order','follow','last'}

def canonical(data):
    data=dict(data)
    data['mods']=sorted(data['mods'],key=lambda m:(m['category'],m['name'].lower(),m['id']))
    for m in data['mods']:
        if 'aliases' in m:m['aliases']=sorted(m['aliases'])
    return json.dumps(data,indent=2,ensure_ascii=False)+'\n'

def check(data):
    errors=[]
    def err(text):errors.append(text)
    if not isinstance(data,dict):return ['Top level must be an object']
    for k in set(data)-TOP_KEYS:err(f'Unknown top-level key: {k}')
    for k in TOP_KEYS-set(data):err(f'Missing top-level key: {k}')
    if errors:return errors
    if data['schema']!=1:err('schema must be 1')
    if not isinstance(data['revision'],int) or isinstance(data['revision'],bool) or data['revision']<1:err('revision must be an integer >= 1')
    if not isinstance(data['updated'],str) or not DATE.match(data['updated']):err('updated must be YYYY-MM-DD')
    mods=data['mods']
    if not isinstance(mods,list) or not mods:return errors+['mods must be a non-empty list']
    if len(mods)>MAX_MODS:err(f'More than {MAX_MODS} mods')
    by_id={};aliases={}
    for n,m in enumerate(mods):
        where=f'mods[{n}]'
        if not isinstance(m,dict):err(f'{where} must be an object');continue
        for k in set(m)-MOD_KEYS:err(f'{where}: unknown key {k}')
        for k in ('id','name','category'):
            if k not in m:err(f'{where}: missing {k}')
        mid=m.get('id');where=f'mod {mid}'
        if not isinstance(mid,str) or not ID.match(mid):err(f'{where}: id must be the Workshop ID as an 8-12 digit string');continue
        if mid in by_id:err(f'{where}: duplicate id')
        by_id[mid]=m
        name=m.get('name')
        if not isinstance(name,str) or not name.strip() or len(name)>100 or any(ord(c)<32 for c in name):err(f'{where}: name must be 1-100 printable characters')
        cat=m.get('category')
        if not isinstance(cat,int) or isinstance(cat,bool) or not 1<=cat<=6:err(f'{where}: category must be an integer from 1 to 6')
        if 'note' in m and (not isinstance(m['note'],str) or len(m['note'])>300):err(f'{where}: note must be a string up to 300 characters')
        al=m.get('aliases',[])
        if not isinstance(al,list) or len(al)>10:err(f'{where}: aliases must be a list of up to 10 entries');al=[]
        for a in al:
            if not isinstance(a,str) or not ALIAS.match(a):err(f'{where}: alias {a!r} must be the lowercase .pak file name without extension')
            elif a in aliases and aliases[a]!=mid:err(f'{where}: alias {a!r} is already used by {aliases[a]}')
            else:aliases[a]=mid
    for a,mid in aliases.items():
        if a in by_id and a!=mid:err(f'alias {a!r} equals the id of another mod')
    for mid,m in by_id.items():
        p=m.get('after')
        if p is None:continue
        if p not in by_id:err(f'mod {mid}: "after" refers to unknown mod {p}');continue
        if p==mid:err(f'mod {mid}: "after" refers to itself');continue
        if by_id[p].get('category')!=m.get('category'):err(f'mod {mid}: "after" mod {p} must have the same category')
        seen={mid};cur=p
        while cur:
            if cur in seen:err(f'mod {mid}: "after" chain contains a cycle');break
            seen.add(cur);cur=by_id.get(cur,{}).get('after')
    rules=data['rules']
    if not isinstance(rules,dict):return errors+['rules must be an object']
    for k in set(rules)-RULE_KEYS:err(f'rules: unknown key {k}')
    for k in ('first','last'):
        v=rules.get(k)
        if v is not None and v not in by_id:err(f'rules.{k}: unknown mod {v}')
    tail=rules.get('tail_block')
    if tail is not None:
        if not isinstance(tail,dict):err('rules.tail_block must be an object')
        else:
            for k in set(tail)-TAIL_KEYS:err(f'rules.tail_block: unknown key {k}')
            members=[]
            for k in ('first','keep_order','last'):
                v=tail.get(k,[])
                if not isinstance(v,list):err(f'rules.tail_block.{k} must be a list');continue
                for x in v:
                    if x not in by_id:err(f'rules.tail_block.{k}: unknown mod {x}')
                    elif by_id[x].get('category')!=6:err(f'rules.tail_block.{k}: mod {x} must be in category 6')
                    members.append(x)
            if len(members)!=len(set(members)):err('rules.tail_block: a mod appears more than once')
            for child,parent in (tail.get('follow') or {}).items():
                if child not in by_id or parent not in by_id:err(f'rules.tail_block.follow: unknown mod in {child}->{parent}')
                elif by_id[child].get('after')!=parent:err(f'rules.tail_block.follow: {child} must also have "after": "{parent}"')
    return errors

def main(argv):
    if '--fix' in argv:
        data=json.loads(FILE.read_text(encoding='utf-8'));FILE.write_text(canonical(data),encoding='utf-8',newline='\n');print('Rewritten');return 0
    raw=FILE.read_bytes()
    if len(raw)>MAX_BYTES:print(f'File is larger than {MAX_BYTES} bytes');return 1
    try:data=json.loads(raw.decode('utf-8'))
    except (ValueError,UnicodeDecodeError) as e:print('Not valid UTF-8 JSON:',e);return 1
    errors=check(data)
    if not errors and raw.decode('utf-8')!=canonical(data):errors.append('File is not sorted/formatted. Run: python scripts/validate.py --fix')
    if '--base' in argv and not errors:
        base=Path(argv[argv.index('--base')+1])
        if base.exists():
            old=json.loads(base.read_text(encoding='utf-8'))
            strip=lambda d:{k:v for k,v in d.items() if k not in('revision','updated')}
            if strip(old)!=strip(data) and data['revision']<=old.get('revision',0):errors.append(f'Data changed: revision must be higher than {old.get("revision")}')
    for e in errors:print('ERROR:',e)
    if errors:return 1
    print(f'OK: {len(data["mods"])} mods, revision {data["revision"]}');return 0

if __name__=='__main__':sys.exit(main(sys.argv[1:]))
