#!/usr/bin/env python3
"""Render all supplied research results, preserving evidence and excluding uncertain data."""
import argparse
import html
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/"vendor"))
import yaml

INTERNAL={"_source_file","uncertain"}
def text(value):return html.escape(str(value)).replace("|","\\|").replace("\n","<br>")
def uncertainty(value):
    result=set()
    if isinstance(value,dict):
        if isinstance(value.get("uncertain"),list):result.update(str(v) for v in value["uncertain"])
        for child in value.values():result.update(uncertainty(child))
    elif isinstance(value,list):
        for child in value:result.update(uncertainty(child))
    return result

def clean(value,uncertain,path=()):
    if value is None or value=="" or (isinstance(value,str) and "[不确定]" in value):return None
    if isinstance(value,dict):
        result={}
        for key,child in value.items():
            location=path+(str(key),)
            if key in INTERNAL or key in uncertain or ".".join(location) in uncertain:continue
            filtered=clean(child,uncertain,location)
            if filtered is not None:result[key]=filtered
        return result or None
    if isinstance(value,list):
        result=[filtered for child in value if (filtered:=clean(child,uncertain,path)) is not None]
        return result or None
    return value

def fields(value,prefix=()):
    if not isinstance(value,dict):return []
    result=[]
    for key,child in value.items():
        path=prefix+(str(key),)
        if isinstance(child,dict):result.extend(fields(child,path))
        else:result.append((path,child))
    return result

def lookup(value,name):
    if name in value:return value[name]
    matches=[child for path,child in fields(value) if ".".join(path)==name or path[-1]==name]
    return matches[0] if len(matches)==1 else None

def format_value(value):
    if isinstance(value,list):
        if all(isinstance(item,dict) for item in value):return "<br>".join(" | ".join(text(key)+": "+format_value(child) for key,child in item.items()) for item in value)
        return ("<br>" if len(value)>6 else ", ").join(format_value(item) for item in value)
    if isinstance(value,dict):return "; ".join(text(key)+": "+format_value(child) for key,child in value.items())
    return text(value)

def schema_groups(schema):
    result={}
    def walk(value,category="基本信息"):
        if isinstance(value,list):
            for item in value:
                if isinstance(item,str):result[item]=category
                elif isinstance(item,dict) and "fields" in item:walk(item["fields"],str(item.get("name",item.get("category",category))))
                elif isinstance(item,dict) and isinstance(item.get("name"),str):result[item["name"]]=category
                else:walk(item,category)
        elif isinstance(value,dict):
            if "fields" in value:walk(value["fields"],str(value.get("name",category)))
            else:
                for key,child in value.items():
                    if key!="uncertain":walk(child,str(key))
    walk(schema)
    return result

def generate(topic_dir,summary_fields):
    topic_dir=Path(topic_dir).resolve()
    outline=yaml.safe_load((topic_dir/"outline.yaml").read_text(encoding="utf-8-sig"))
    if not isinstance(outline,dict):raise ValueError("outline.yaml must be a mapping")
    execution=outline.get("execution") or {}
    relative=execution.get("output_dir",outline.get("output_dir","./results"))
    results=(topic_dir/relative).resolve()
    if not results.is_relative_to(topic_dir):raise ValueError("output_dir must stay within the topic directory")
    if not results.is_dir():raise ValueError("results directory does not exist: "+str(results))
    schema=yaml.safe_load((topic_dir/"fields.yaml").read_text(encoding="utf-8-sig")) if (topic_dir/"fields.yaml").is_file() else {}
    groups=schema_groups(schema)
    items=[]
    for source in sorted(results.rglob("*.json")):
        if not source.resolve().is_relative_to(results):raise ValueError("result symlink escapes the results directory")
        raw=json.loads(source.read_text(encoding="utf-8-sig"))
        if not isinstance(raw,dict):raise ValueError("each result must be an object: "+str(source))
        uncertain=uncertainty(raw)
        value=clean(raw,uncertain) or {}
        name=lookup(value,"name") or source.stem
        slug=re.sub(r"[\W_]+","-",str(name).lower()).strip("-") or "item"
        items.append({"name":str(name),"anchor":slug+"-"+str(len(items)+1),"value":value,"uncertain":sorted(uncertain),"source":str(source.relative_to(topic_dir))})
    if not items:raise ValueError("NO_RESULTS: no result JSON files found")
    lines=["# "+text(outline.get("topic",topic_dir.name))+" 调研汇总报告","","## 目录",""]
    for number,item in enumerate(items,1):
        summary=[]
        for field in summary_fields:
            value=lookup(item["value"],field)
            if value is not None:summary.append(text(field)+": "+format_value(value))
        lines.append(str(number)+". ["+text(item["name"])+"](#"+item["anchor"]+")"+(" — "+" | ".join(summary) if summary else ""))
    for item in items:
        lines += ["",'<a id="'+item["anchor"]+'"></a>',"## "+text(item["name"]),"来源文件："+text(item["source"])]
        categorized={}
        for path,value in fields(item["value"]):
            category=groups.get(path[-1],path[0] if len(path)>1 else "其他信息")
            categorized.setdefault(category,[]).append((".".join(path),value))
        for category,values in categorized.items():
            lines += ["","### "+text(category)]
            lines += ["- "+text(field)+": "+format_value(value) for field,value in values]
        if item["uncertain"]:lines += ["","### 已跳过的不确定字段",*["- "+text(field) for field in item["uncertain"]]]
    return "\n".join(lines)+"\n",len(items)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic_dir",type=Path)
    parser.add_argument("--summary-fields",default="")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    report,count=generate(args.topic_dir,[value.strip() for value in args.summary_fields.split(",") if value.strip()])
    output=args.output or args.topic_dir/"report.md"
    with output.open("x",encoding="utf-8") as stream:stream.write(report)
    print(json.dumps({"ok":True,"output":str(output.resolve()),"items":count,"networkUsed":False},ensure_ascii=False))
if __name__=="__main__":
    try:main()
    except (OSError,ValueError,TypeError,KeyError,yaml.YAMLError) as error:
        print(json.dumps({"ok":False,"error":str(error)},ensure_ascii=False),file=sys.stderr);sys.exit(2)
