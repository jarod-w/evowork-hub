#!/usr/bin/env python3
"""Render a bounded architecture assessment as a standalone offline HTML report."""
import argparse
from html import escape
import json
from pathlib import Path
import sys

STYLE = """body{font:17px/1.65 system-ui,sans-serif;margin:0;color:#172b3a;background:#f3f5f7}main{max-width:960px;margin:auto;padding:32px 20px}section,header{background:white;border:1px solid #ccd5dd;border-radius:12px;padding:22px;margin-bottom:18px;overflow-wrap:anywhere}h1,h2{line-height:1.3}h2{font-size:1.3em}pre{white-space:pre-wrap;background:#edf1f5;padding:14px;border-radius:6px}li{margin:8px 0}.label{font-weight:700}footer{font-size:.9em}nav a{margin-right:14px;color:#174e75}@media(max-width:600px){main{padding:16px 10px}section,header{padding:16px}}"""

def required(value, name):
    if not isinstance(value,str) or not value.strip():
        raise ValueError(name + " must be a non-empty string")
    return escape(value)

def render(data):
    if not isinstance(data,dict):raise ValueError("report must be an object")
    title=required(data.get("title"),"title")
    summary=required(data.get("summary"),"summary")
    evidence=data.get("evidence")
    if not isinstance(evidence,list) or not evidence:raise ValueError("at least one actual evidence item is required")
    sections=data.get("sections",[])
    if not isinstance(sections,list) or not 1 <= len(sections) <= 12:raise ValueError("sections must contain 1 to 12 sections")
    body=[]
    for item in evidence:
        if not isinstance(item,dict):raise ValueError("evidence items must be objects")
        file=required(item.get("file"),"evidence.file")
        observation=required(item.get("observation"),"evidence.observation")
        location=escape(str(item.get("location","")))
        snippet=('<pre>'+escape(str(item['snippet']))+'</pre>') if item.get('snippet') else ''
        body.append('<li><span class="label">'+file+' '+location+'</span><br>'+observation+snippet+'</li>')
    table='<section id="evidence"><h2>实际证据</h2><ul>'+''.join(body)+'</ul></section>'
    rendered=[]
    navigation=['<a href="#evidence">实际证据</a>']
    for number,section in enumerate(sections,1):
        if not isinstance(section,dict):raise ValueError("sections must be objects")
        heading=required(section.get('heading'),'section.heading')
        items=section.get('items')
        if not isinstance(items,list) or not items:raise ValueError('each section needs non-empty items')
        values=''.join('<li>'+required(item,'section.item')+'</li>' for item in items)
        identifier='section-'+str(number)
        navigation.append('<a href="#'+identifier+'">'+heading+'</a>')
        rendered.append('<section id="'+identifier+'"><h2>'+heading+'</h2><ul>'+values+'</ul></section>')
    limitations=escape(str(data.get('limitations','仅基于列出的本机证据，未执行未说明的外部验证。')))
    return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+title+'</title><style>'+STYLE+'</style><main><header><h1>'+title+'</h1><p>'+summary+'</p><nav aria-label="报告目录">'+''.join(navigation)+'</nav></header>'+table+''.join(rendered)+'<footer>'+limitations+'</footer></main></html>'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    body=render(json.loads(args.input.read_text(encoding='utf-8-sig')))
    with args.output.open('x',encoding='utf-8') as target:target.write(body)
    print(json.dumps({'ok':True,'output':str(args.output.resolve()),'networkUsed':False},ensure_ascii=False))
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,TypeError,KeyError) as error:
        print(json.dumps({'ok':False,'error':str(error)},ensure_ascii=False),file=sys.stderr)
        sys.exit(2)
