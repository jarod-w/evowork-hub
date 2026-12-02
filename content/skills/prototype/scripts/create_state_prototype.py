#!/usr/bin/env python3
"""Create a portable finite-state prototype with free play and guided scenarios."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import sys

def validate(data):
    if not isinstance(data,dict) or set(data)-{'title','question','assumption','states','initial','actions','walkthroughs'}:raise ValueError('unsupported prototype fields; use the advanced workflow for custom logic')
    for key in ('title','question','assumption'):
        if key in data and not isinstance(data[key],str):raise ValueError(key+' must be a string')
    if not data.get('title','').strip():raise ValueError('title is required')
    states=data.get('states',[]);actions=data.get('actions',[]);scenarios=data.get('walkthroughs',[])
    def entries(items,fields,kind,maximum):
        if not isinstance(items,list) or len(items)>maximum:raise ValueError(kind+' exceeds supported size')
        ids=set()
        for item in items:
            if not isinstance(item,dict) or set(item)-fields:raise ValueError('unsupported '+kind+' fields')
            identifier=item.get('id');label=item.get('label')
            if not isinstance(identifier,str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,63}',identifier) or identifier in ids:raise ValueError(kind+' ids must be unique tokens')
            if not isinstance(label,str) or not label.strip():raise ValueError(kind+' label is required')
            ids.add(identifier)
        return ids
    state_ids=entries(states,{'id','label'},'state',40)
    action_ids=entries(actions,{'id','label','from','to'},'action',60)
    scenario_ids=entries(scenarios,{'id','label','actions'},'walkthrough',20)
    if not state_ids or data.get('initial') not in state_ids:raise ValueError('initial must name a declared state')
    if not action_ids:raise ValueError('at least one action is required')
    if 'free' in scenario_ids:raise ValueError('free is reserved for free play')
    for action in actions:
        origins=action.get('from')
        if not isinstance(origins,list) or not origins or any(origin not in state_ids for origin in origins) or action.get('to') not in state_ids:raise ValueError('actions must reference declared states')
    for scenario in scenarios:
        ids=scenario.get('actions')
        if not isinstance(ids,list) or not 1 <= len(ids) <= 40 or any(identifier not in action_ids for identifier in ids):raise ValueError('walkthrough actions must exist')
    return {**data,'walkthroughs':scenarios}

def render(data):
    data=validate(data)
    serialized=json.dumps(data,ensure_ascii=False).replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
    template=(Path(__file__).resolve().parent.parent/'assets/state-prototype.html').read_text(encoding='utf-8')
    replacements={'TITLE':escape(data['title']),'MACHINE':serialized}
    return re.sub(r'__(TITLE|MACHINE)__',lambda match:replacements[match.group(1)],template)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('input',type=Path);parser.add_argument('output',type=Path);args=parser.parse_args()
    data=json.loads(args.input.read_text(encoding='utf-8-sig'));body=render(data)
    with args.output.open('x',encoding='utf-8') as target:target.write(body)
    print(json.dumps({'ok':True,'output':str(args.output.resolve()),'networkUsed':False},ensure_ascii=False))
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,TypeError,KeyError) as error:
        print(json.dumps({'ok':False,'error':str(error)},ensure_ascii=False),file=sys.stderr);sys.exit(2)
