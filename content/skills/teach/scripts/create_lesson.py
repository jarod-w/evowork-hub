#!/usr/bin/env python3
"""Create one bounded first lesson; preserve existing courses and shared assets."""
import argparse
from html import escape
import json
from pathlib import Path
import shutil
import sys
from urllib.parse import quote, urlsplit

def string(value,name):
    if not isinstance(value,str) or not value.strip():raise ValueError(name+' is required')
    return value

def strings(value,name):
    if not isinstance(value,list) or not value or any(not isinstance(item,str) or not item.strip() for item in value):raise ValueError(name+' needs non-empty strings')
    return value

def create(data,output):
    if not isinstance(data,dict):raise ValueError('lesson input must be an object')
    if set(data)-{'topic','title','mission','prior_knowledge','success','explanations','reference_items','questions','sources','example','practice','constraints','out_of_scope'}:raise ValueError('unsupported lesson fields; use the advanced workflow for custom content')
    for key in ('topic','title','mission','prior_knowledge'):string(data.get(key),key)
    success=strings(data.get('success'),'success')
    explanations=data.get('explanations');reference=data.get('reference_items');questions=data.get('questions')
    if not isinstance(explanations,list) or not explanations or not isinstance(reference,list) or not reference or not isinstance(questions,list) or not questions:raise ValueError('explanations, reference_items and questions are required')
    for section in explanations:
        if not isinstance(section,dict) or set(section)-{'heading','text'}:raise ValueError('unsupported explanation fields')
        string(section.get('heading'),'heading');string(section.get('text'),'text')
    for item in reference:
        if not isinstance(item,dict) or set(item)-{'term','definition'}:raise ValueError('unsupported reference fields')
        string(item.get('term'),'term');string(item.get('definition'),'definition')
    for question in questions:
        if not isinstance(question,dict) or set(question)-{'question','explanation','choices','answer'}:raise ValueError('unsupported question fields')
        string(question.get('question'),'question');string(question.get('explanation'),'explanation');choices=strings(question.get('choices'),'choices')
        answer=question.get('answer')
        if not 2<=len(choices)<=5 or not isinstance(answer,int) or isinstance(answer,bool) or not 0<=answer<len(choices):raise ValueError('answer must index 2 to 5 choices')
    output=Path(output).resolve()
    raw_sources=data.get('sources',[])
    if not isinstance(raw_sources,list):raise ValueError('sources must be a list')
    sources=[]
    for value in raw_sources:
        if not isinstance(value,dict):raise ValueError('source must be an object')
        source=dict(value)
        string(source.get('title'),'source.title');string(source.get('note'),'source.note')
        if ('url' in source)==('path' in source):raise ValueError('each source needs exactly one url or path')
        if 'path' in source:
            local=(output/string(source['path'],'source.path')).resolve()
            if not local.is_relative_to(output) or not local.is_file():raise ValueError('local source must exist within the learning workspace')
            source['url']=quote(local.relative_to(output).as_posix(),safe='/')
            source['local']=True
        else:
            url=urlsplit(string(source.get('url'),'source.url'))
            if url.scheme!='https' or not url.hostname or url.username or url.password:raise ValueError('source URLs must be public HTTPS URLs without credentials')
        if not isinstance(source.get('verified'),bool):raise ValueError('sources need an explicit verified flag')
        sources.append(source)
    example=data.get('example');example_name=None
    if example is not None:
        if not isinstance(example,dict) or set(example)-{'code','language','expected_output'}:raise ValueError('unsupported example fields')
        string(example.get('code'),'example.code');language=string(example.get('language'),'example.language')
        if language not in ('javascript','python'):raise ValueError('use the advanced workflow for other executable examples')
        strings(example.get('expected_output'),'expected_output')
        example_name='examples/0001-example.'+('mjs' if language=='javascript' else 'py')
    if data.get('practice') not in (None,'counter'):raise ValueError('unsupported practice component; use the advanced workflow')
    output=Path(output).resolve()
    assets=Path(__file__).resolve().parent.parent/'assets'
    lesson_name='lessons/0001-first-concept.html';reference_name='reference/0001-quick-reference.html'
    paths=['MISSION.md','RESOURCES.md','learning-records/0001-starting-point.md','assets/lesson-base.css','assets/lesson-quiz.js',lesson_name,reference_name]+([example_name] if example_name else [])
    if any(not (output/path).resolve().is_relative_to(output) for path in paths):raise ValueError('output symlinks must stay within the learning workspace')
    if any((output/path).exists() for path in paths):raise FileExistsError('existing learning workspace: reuse its assets and follow the advanced workflow; no files overwritten')
    for path in paths:(output/path).parent.mkdir(parents=True,exist_ok=True)
    def text(value):return escape(str(value))
    def page(title,body,interactive=False):
        return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+text(title)+'</title><link rel="stylesheet" href="../assets/lesson-base.css"><main><header><h1>'+text(title)+'</h1><nav><a href="../MISSION.md">学习目标</a><a href="../RESOURCES.md">来源</a><a href="../'+reference_name+'">速查页</a></nav></header>'+body+'<footer>有不清楚的地方，请把你的推理和尝试结果发给老师，先反馈再进入下一课。</footer></main>'+('<script src="../assets/lesson-quiz.js"></script>' if interactive else '')+'</html>'
    body='<section><h2>这次要做到</h2><p>'+text(data['mission'])+'</p><ul>'+''.join('<li>'+text(item)+'</li>' for item in success)+'</ul></section>'
    body+=''.join('<section><h2>'+text(section['heading'])+'</h2><p>'+text(section['text'])+'</p></section>' for section in explanations)
    if example:
        body+='<section><h2>先预测，再运行</h2><pre><code>'+text(example['code'])+'</code></pre><p><a href="../'+example_name+'">可运行示例文件</a></p><details><summary>查看待实际运行核对的预期输出</summary><pre>'+text('\n'.join(example['expected_output']))+'</pre></details></section>'
    if data.get('practice')=='counter':body+='<section><h2>练习：同一个闭包连续计数</h2><output id="counter-value" aria-label="计数值">0</output><p><button id="counter-next">计数 +1</button><button id="counter-reset">重置计数器</button></p></section>'
    for index,question in enumerate(questions):
        choices=question['choices'];rotation=(question['answer']-index%len(choices))%len(choices);ordered=choices[rotation:]+choices[:rotation];answer=(question['answer']-rotation)%len(choices)
        body+='<fieldset data-question data-answer="'+str(answer)+'" data-explanation="'+text(question['explanation'])+'"><legend>'+text(question['question'])+'</legend>'+''.join('<button data-choice="'+str(number)+'">'+text(choice)+'</button>' for number,choice in enumerate(ordered))+'<p class="feedback" role="status"></p></fieldset>'
    source_html='<section><h2>一手资料与核验状态</h2><ul>'+''.join('<li><a href="'+text(('../' if source.get('local') else '')+source['url'])+'" target="_blank" rel="noopener">'+text(source['title'])+'</a>：'+text(source['note'])+'（'+('已读取核对' if source['verified'] else '待核验')+'）</li>' for source in sources)+'</ul>'+('' if sources else '<p>本轮尚未取得外部一手资料，资源有待补充；可运行示例仅证明这里展示的行为。</p>')+'</section>'
    body+=source_html
    reference_body='<section><h2>核心概念</h2><dl>'+''.join('<dt><strong>'+text(item['term'])+'</strong></dt><dd>'+text(item['definition'])+'</dd>' for item in reference)+'</dl></section><p><a href="../'+lesson_name+'">返回第一课</a></p>'+source_html
    mission='# Mission: '+data['topic']+'\n\n## Why\n'+data['mission']+'\n\n## Success looks like\n'+''.join('- '+item+'\n' for item in success)+'\n## Constraints\n- 已有基础（用户自述）：'+data['prior_knowledge']+'\n- '+str(data.get('constraints','本轮只交付第一课，等待学习者反馈。'))+'\n\n## Out of scope\n- '+str(data.get('out_of_scope','后续主题待本课反馈后选择。'))+'\n'
    resources='# '+data['topic']+' Resources\n\n## Knowledge\n'+''.join('- ['+source['title']+']('+source['url']+')：'+source['note']+'（'+('已读取核对' if source['verified'] else '待核验')+'）\n' for source in sources)+'\n## Wisdom (Communities)\n尚未选择社区；按用户偏好后续补充。\n\n## Gaps\n'+('需继续验证未标为已读取的资料，并根据学习者实际表现调整后续内容。' if sources else '尚未取得外部一手资料；当前示例行为须实际运行核对。')+'\n'
    record='# 学习起点\n\n用户自述已具备：'+data['prior_knowledge']+'。当前目标：'+data['mission']+'。本次只建立起点；闭包等新概念尚待学习者练习反馈验证，未将材料覆盖记为已掌握。\n'
    contents={'MISSION.md':mission,'RESOURCES.md':resources,'learning-records/0001-starting-point.md':record,lesson_name:page(data['title'],body,True),reference_name:page(data['topic']+'速查',reference_body)}
    if example_name:contents[example_name]=example['code']+'\n'
    for path,content in contents.items():
        with (output/path).open('x',encoding='utf-8') as target:target.write(content)
    for name in ('lesson-base.css','lesson-quiz.js'):
        with (output/'assets'/name).open('xb') as target:target.write((assets/name).read_bytes())
    return {'ok':True,'lesson':str(output/lesson_name),'reference':str(output/reference_name),'example':str(output/example_name) if example_name else None,'exampleExecuted':False,'networkUsed':False,'files':paths}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('input',type=Path);parser.add_argument('--output',required=True,type=Path);args=parser.parse_args();print(json.dumps(create(json.loads(args.input.read_text(encoding='utf-8-sig')),args.output),ensure_ascii=False))
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,TypeError,KeyError) as error:
        print(json.dumps({'ok':False,'error':str(error)},ensure_ascii=False),file=sys.stderr);sys.exit(2)
