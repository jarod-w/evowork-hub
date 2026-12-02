#!/usr/bin/env python3
"""Aggregate seven explicitly supplied heuristic scores and write a content plan."""
import argparse
from datetime import date,timedelta
from decimal import Decimal,ROUND_HALF_UP
import html
import json
from pathlib import Path
import sys

DIMENSIONS=("relevance","clarity","evidence","usefulness","differentiation","format_fit","effort")
def text(value):return html.escape(str(value)).replace("|","\\|").replace("\n"," ")

def build_report(data,start):
    if not isinstance(data,dict):raise ValueError("report must be an object")
    sources=data.get("sources")
    ideas=data.get("ideas")
    if not isinstance(sources,dict) or not sources or not isinstance(ideas,list) or not ideas:
        raise ValueError("sources (id -> supplied material) and a non-empty ideas list are required")
    threshold=Decimal(str(data.get("threshold",85)))
    if not threshold.is_finite() or not 0<=threshold<=100:raise ValueError("threshold must be between 0 and 100")
    ranked=[]
    for idea in ideas:
        scores=idea.get("scores",{})
        if set(scores)!=set(DIMENSIONS):raise ValueError("each idea needs exactly these seven scores: "+", ".join(DIMENSIONS))
        values=[]
        for key in DIMENSIONS:
            raw=scores[key]
            if not isinstance(raw,(int,float)) or isinstance(raw,bool):raise ValueError("scores must be numeric")
            score=Decimal(str(raw))
            if not score.is_finite() or not 0<=score<=100:raise ValueError("scores must be finite and between 0 and 100")
            values.append(score)
        ids=idea.get("source_ids",[])
        if not ids or any(identifier not in sources for identifier in ids):raise ValueError("every idea must cite existing source_ids")
        raw_mean=sum(values)/Decimal(7)
        mean=raw_mean.quantize(Decimal("0.1"),rounding=ROUND_HALF_UP)
        ranked.append({**idea,"mean":mean,"raw_mean":raw_mean,"passed":raw_mean>=threshold})
    ranked.sort(key=lambda idea:idea["raw_mean"],reverse=True)
    passed=[idea for idea in ranked if idea["passed"]]
    lines=["# "+text(data.get("title","内容评估报告")),"","## 目标与依据",text(data.get("audience","按用户提供的场景")),"",text(data.get("goal","整理可执行内容")),"","评分是基于给定素材的七维主观判断，不代表外部专家访谈或真实平台表现。均分、排名和通过判断由脚本计算；排名和阈值使用未舍入均分，展示保留一位小数。","","## 汇总",f"候选 {len(ranked)}；通过 {len(passed)}；阈值 {threshold}。","","| 排名 | 候选 | 均分 | 判断 |","|---|---|---:|---|"]
    for number,idea in enumerate(ranked,1):lines.append(f"| {number} | {text(idea['title'])} | {idea['mean']} | {'PASS' if idea['passed'] else 'FAIL'} |")
    lines += ["","## 候选明细"]
    for idea in ranked:
        lines += ["","### "+text(idea["title"]),"受众/内容方向："+text(idea.get("pillar","按给定素材")),"形式："+text(idea.get("format","未指定")),"素材依据："+", ".join(text(identifier) for identifier in idea["source_ids"]),"","| 维度 | 分数 |","|---|---:|"]
        lines.extend(f"| {key} | {idea['scores'][key]} |" for key in DIMENSIONS)
        lines += ["","理由："+text(idea.get("rationale","未提供，需补充评估依据")),"验证动作："+text(idea.get("validation","用目标读者小范围核对"))]
    lines += ["","## 四周执行安排","","| 周次 | 周起始 | 类型 | 任务 |","|---|---|---|---|"]
    for week in range(4):
        begin=start+timedelta(days=7*week)
        if passed:
            selected=passed[week::4]
            task="；".join(text(idea["title"]) for idea in selected) if selected else "复核已排内容反馈与事实依据"
            kind="制作/复核"
        else:
            task=("补充缺失证据并核对目标受众","用小范围读者反馈修订候选","重新评分并决定是否制作","复核验证记录，保留或关闭候选")[week]
            kind="验证，未批准制作"
        lines.append(f"| {week+1} | {begin.isoformat()} | {kind} | {task} |")
    lines += ["","## 未通过候选与改进"]
    lines.extend("- "+text(idea["title"])+"："+text(idea.get("rationale","未达到阈值")) for idea in ranked if not idea["passed"])
    if len(passed)==len(ranked):lines.append("无。")
    lines += ["","## 素材与未验证范围"]
    lines.extend("- "+text(key)+"："+text(value) for key,value in sources.items())
    lines += ["",text(data.get("limitations","未提供竞品、历史发布或平台数据，未对其作事实判断。")),""]
    return "\n".join(lines),{"ideas":len(ranked),"passed":len(passed),"ranked":[{"title":i["title"],"mean":str(i["mean"]),"passed":i["passed"]} for i in ranked]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path);parser.add_argument("output",type=Path)
    parser.add_argument("--start-date",type=date.fromisoformat,default=date.today())
    args=parser.parse_args()
    report,summary=build_report(json.loads(args.input.read_text(encoding="utf-8-sig")),args.start_date)
    with args.output.open("x",encoding="utf-8") as stream:stream.write(report)
    print(json.dumps({"ok":True,"output":str(args.output.resolve()),**summary},ensure_ascii=False))
if __name__ == "__main__":
    try:main()
    except (OSError,ValueError,TypeError,KeyError) as error:
        print(json.dumps({"ok":False,"error":str(error)},ensure_ascii=False),file=sys.stderr);sys.exit(2)
