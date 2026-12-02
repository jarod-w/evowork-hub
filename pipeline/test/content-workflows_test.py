"""Observable regressions for the Hub's local workflow helpers; no model or network."""
import ast
from datetime import date
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]/'content'/'skills'
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);sys.modules[name]=value;spec.loader.exec_module(value);return value
citation=module('citation_workflow',ROOT/'academic-citation-manager'/'scripts'/'format_reference.py')
stats=module('stats_workflow',ROOT/'cn-stats'/'scripts'/'query_stats.py')
content=module('content_workflow',ROOT/'content-eval'/'scripts'/'build_report.py')
report=module('report_workflow',ROOT/'research-report'/'scripts'/'generate_report.py')

class CitationTests(unittest.TestCase):
    def test_apa_missing_optional_issue_is_omitted(self):
        result=citation.format_reference({'title':'Notes','authors':[{'given':'Ada','family':'Lovelace'}],'year':1843,'container_title':'Scientific Memoirs','volume':'3','page':'666-731'})
        self.assertEqual(result,'Lovelace, A. (1843). Notes. Scientific Memoirs, 3, 666-731.')
    def test_journal_optional_fields_are_not_literal_none_in_any_style(self):
        for style in citation.FORMATTERS:
            for metadata in ({'container_title':'Journal','volume':'3','page':'12-14'}, {'container_title':'Journal'}):
                with self.subTest(style=style,metadata=metadata):
                    result=citation.format_reference({'title':'Notes','authors':[{'given':'Ada','family':'Lovelace'}],'year':1843,**metadata},style)
                    self.assertIn('Journal',result)
                    self.assertIn('1843',result)
                    self.assertNotIn('None',result)
                    self.assertNotIn('()',result)
                    if 'volume' in metadata:self.assertIn('3',result)
    def test_default_library_writes_to_project_not_installed_package(self):
        manager_module=sys.modules['academic_citation_skill']
        installed_db=ROOT/'academic-citation-manager/reference_database.json'
        before=installed_db.read_bytes() if installed_db.exists() else None
        with tempfile.TemporaryDirectory() as directory,patch('os.getcwd',return_value=directory):
            manager=manager_module.AcademicCitationManager()
            manager.database.add_reference({'title':'Supplied metadata','year':1843,'authors':[],'type':'journal_article'})
            result=Path(directory)/'.citation-data/reference_database.json'
            self.assertTrue(result.is_file())
            self.assertIn('Supplied metadata',result.read_text())
            relative=manager_module.AcademicCitationManager(config_dir='relative-library')
            relative.database.add_reference({'title':'Relative metadata','year':1843,'authors':[],'type':'journal_article'})
            self.assertTrue((Path(directory)/'relative-library/reference_database.json').is_file())
        self.assertEqual(installed_db.read_bytes() if installed_db.exists() else None,before)
    def test_present_issue_is_preserved(self):
        result=citation.format_reference({'title':'Notes','authors':[{'given':'Ada','family':'Lovelace'}],'year':1843,'container_title':'Journal','volume':'3','issue':'2'})
        self.assertIn('Journal, 3(2).',result)
    def test_module_parses_on_supported_older_system_python(self):
        ast.parse((ROOT/'academic-citation-manager'/'academic_citation_skill.py').read_text(),feature_version=(3,9))
    def test_cli_writes_and_never_overwrites_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source=root/'input.json';output=root/'references.txt';source.write_text(json.dumps({'title':'Notes','authors':[{'given':'Ada','family':'Lovelace'}],'year':1843}))
            cmd=[sys.executable,str(ROOT/'academic-citation-manager/scripts/format_reference.py'),str(source),str(output)]
            first=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(first.returncode,0,first.stderr);old=output.read_bytes()
            second=subprocess.run(cmd,capture_output=True,text=True);self.assertNotEqual(second.returncode,0);self.assertEqual(output.read_bytes(),old)

class StatsTests(unittest.TestCase):
    def request(self,path,params=None,data=None):
        if path.endswith('queryIndexTreeAsync'):return {'data':[{'_id':'annual'}]}
        if path.endswith('queryIndicatorsByCid'):return {'data':{'list':[{'_id':'gdp','catalogid':'national','_name':'GDP'}]}}
        self.payload=data
        return {'data':[{'name':'2025年','values':[{'_id':'gdp','_name':'GDP','value':'123.4','du_name':'亿元','da_name':'全国'}]}]}
    def test_query_uses_live_category_and_array_dates(self):
        result=stats.query_annual('GDP',2025,self.request)
        self.assertEqual(self.payload['dts'],['2025YY']);self.assertEqual(self.payload['cid'],'national');self.assertEqual(result['rows'][0]['value'],'123.4');self.assertEqual(result['rows'][0]['unit'],'亿元')
    def test_empty_results_are_not_fabricated(self):
        def request(path,params=None,data=None):return {'data':[]} if path.endswith('esData') else self.request(path,params,data)
        with self.assertRaisesRegex(ValueError,'NO_DATA'):stats.query_annual('GDP',2025,request)
    def test_explicit_indicator_id_is_checked_against_live_metadata(self):
        result=stats.query_annual("GDP",2025,self.request,indicator_id="gdp")
        self.assertEqual(result["indicatorId"],"gdp")
        with self.assertRaisesRegex(ValueError,"AMBIGUOUS"):
            stats.query_annual("GDP",2025,self.request,indicator_id="wrong")
    def test_ambiguous_indicator_requires_a_choice(self):
        def request(path,params=None,data=None):
            if path.endswith('queryIndicatorsByCid'):return {'data':{'list':[{'_id':'1','_name':'GDP'},{'_id':'2','_name':'GDP'}]}}
            return self.request(path,params,data)
        with self.assertRaisesRegex(ValueError,'AMBIGUOUS'):stats.query_annual('GDP',2025,request)

class ContentTests(unittest.TestCase):
    def idea(self,scores):return {'title':'附件自查','source_ids':['meeting'],'scores':dict(zip(content.DIMENSIONS,scores)),'rationale':'基于会议素材'}
    def test_arithmetic_ranking_and_four_week_plan(self):
        data={'sources':{'meeting':'新人漏发票附件'},'ideas':[self.idea([100,0,100,0,100,0,100]),{**self.idea([100]*7),'title':'最高分'}]}
        text,result=content.build_report(data,date(2026,11,25))
        self.assertEqual(result['ranked'][0]['title'],'最高分');self.assertEqual(result['ranked'][1]['mean'],'57.1');self.assertEqual(result['passed'],1)
        for day in ('2026-11-25','2026-12-02','2026-12-09','2026-12-16'):self.assertIn(day,text)
    def test_display_rounding_does_not_hide_the_higher_rank(self):
        first=self.idea([84.96]*7);second={**self.idea([85.01]*7),'title':'实际较高'}
        text,result=content.build_report({'sources':{'meeting':'证据'},'ideas':[first,second]},date(2026,11,25))
        self.assertEqual(result['ranked'][0]['title'],'实际较高')
        self.assertEqual([row['mean'] for row in result['ranked']],['85.0','85.0'])
        self.assertEqual(result['passed'],1)
    def test_rounding_does_not_turn_failure_into_pass(self):
        text,result=content.build_report({'sources':{'meeting':'证据'},'ideas':[self.idea([85,85,85,85,85,85,84.9])]},date(2026,11,25))
        self.assertEqual(result['passed'],0);self.assertIn('验证，未批准制作',text)
    def test_missing_sources_are_rejected(self):
        with self.assertRaisesRegex(ValueError,'source_ids'):content.build_report({'sources':{'other':'证据'},'ideas':[self.idea([90]*7)]},date(2026,11,25))
    def test_invalid_scores_are_rejected(self):
        with self.assertRaisesRegex(ValueError,'finite'):content.build_report({'sources':{'meeting':'证据'},'ideas':[self.idea([float('nan')]*7)]},date(2026,11,25))

class ResearchTests(unittest.TestCase):
    def test_nested_flat_extra_and_uncertain_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'results').mkdir();(root/'outline.yaml').write_text('topic: demo\nexecution:\n  output_dir: ./results\n');(root/'fields.yaml').write_text('基本信息:\n  - name\n性能指标:\n  - score\n')
            (root/'results'/'flat.json').write_text(json.dumps({'name':'Alpha','score':73,'unreliable':'[不确定] 999','uncertain':['unreliable'],'extra':'KNOWN_EXTRA'}))
            (root/'results'/'nested.json').write_text(json.dumps({'basic_info':{'name':'Beta'},'performance':{'score':82},'events':[{'year':2020,'value':'KNOWN_EVENT','secret':'MUST_NOT_APPEAR'}],'uncertain':['secret']}))
            text,count=report.generate(root,['score'])
            self.assertEqual(count,2)
            for value in ('Alpha','Beta','73','82','KNOWN_EXTRA','KNOWN_EVENT','基本信息','性能指标'):self.assertIn(value,text)
            self.assertNotIn('999',text);self.assertNotIn('MUST_NOT_APPEAR',text);self.assertNotIn('[不确定]',text)
    def test_output_directory_cannot_escape_topic(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'outline.yaml').write_text('execution:\n  output_dir: ../private\n')
            with self.assertRaisesRegex(ValueError,'within'):report.generate(root,[])

class ArchitectureTests(unittest.TestCase):
    def test_offline_report_preserves_evidence_and_escapes_source(self):
        renderer=module('architecture_workflow',ROOT/'improve-codebase-architecture/scripts/build_report.py')
        report=renderer.render({'title':'模块评估','summary':'不新增抽象','evidence':[{'file':'price.mjs','location':'1','observation':'空数组行为','snippet':'<script>alert(1)</script>'}],'sections':[{'heading':'Interface / deletion test','items':['一个公开函数；不增加 adapter。']}]})
        self.assertIn('price.mjs',report)
        self.assertIn('&lt;script&gt;',report)
        self.assertNotIn('<script>',report)
        self.assertNotIn('https://',report)
        self.assertIn('Interface / deletion test',report)
        with self.assertRaisesRegex(ValueError,'evidence'):renderer.render({'title':'空','summary':'空','evidence':[],'sections':[]})


class PrototypeTests(unittest.TestCase):
    def test_state_contract_and_embedded_config_are_safe(self):
        renderer=module('prototype_workflow',ROOT/'prototype/scripts/create_state_prototype.py')
        data={'title':'<unsafe>','initial':'available','states':[{'id':'available','label':'</script><img src=x>'},{'id':'booked','label':'已预约'}],'actions':[{'id':'book','label':'预约','from':['available'],'to':'booked'}],'walkthroughs':[{'id':'normal','label':'演练','actions':['book']}]}
        html=renderer.render(data)
        self.assertIn('&lt;unsafe&gt;',html)
        self.assertNotIn('</script><img',html)
        self.assertIn('role="tablist"',html)
        with self.assertRaisesRegex(ValueError,'declared states'):renderer.validate({**data,'actions':[{'id':'x','label':'x','from':['missing'],'to':'booked'}]})
        with self.assertRaisesRegex(ValueError,'unsupported'):renderer.validate({**data,'guard':'unsupported'})


class TeachTests(unittest.TestCase):
    def test_new_course_has_working_files_without_claiming_learning_or_running_code(self):
        teacher=module('teach_workflow',ROOT/'teach/scripts/create_lesson.py')
        data={'topic':'闭包','title':'计数器','mission':'实现独立计数器','prior_knowledge':'函数和变量','success':['创建计数器'],'explanations':[{'heading':'闭包','text':'保留外层变量。'}],'reference_items':[{'term':'闭包','definition':'函数与其词法环境。'}],'questions':[{'question':'输出是什么？','choices':['一','二'],'answer':0,'explanation':'同一闭包保留状态。'}],'example':{'language':'javascript','code':'console.log(1)','expected_output':['1']},'sources':[],'practice':'counter'}
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError,'unsupported'):teacher.create({**data,'custom_html':'ignored'},directory)
            self.assertEqual(list(Path(directory).iterdir()),[])
            result=teacher.create(data,directory)
            self.assertFalse(result['exampleExecuted']);self.assertFalse(result['networkUsed'])
            for name in result['files']:self.assertTrue((Path(directory)/name).is_file(),name)
            self.assertIn('尚待', (Path(directory)/'learning-records/0001-starting-point.md').read_text())
            self.assertIn('console.log(1)',Path(result['example']).read_text())
            before=(Path(directory)/'MISSION.md').read_bytes()
            with self.assertRaises(FileExistsError):teacher.create(data,directory)
            self.assertEqual((Path(directory)/'MISSION.md').read_bytes(),before)
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'source.mjs';source.write_text('console.log(1)')
            result=teacher.create({**data,'sources':[{'title':'本机实验','path':'source.mjs','note':'用户材料','verified':True}]},directory)
            self.assertIn('../source.mjs',Path(result['lesson']).read_text())
            self.assertEqual(source.read_text(),'console.log(1)')
        with tempfile.TemporaryDirectory() as directory,tempfile.TemporaryDirectory() as outside:
            try:(Path(directory)/'assets').symlink_to(Path(outside),target_is_directory=True)
            except OSError:self.skipTest('symlink creation unavailable on this host')
            with self.assertRaisesRegex(ValueError,'within'):teacher.create(data,directory)
            self.assertEqual(list(Path(outside).iterdir()),[])


class PptTests(unittest.TestCase):
    def test_simple_deck_is_editable_and_has_no_network(self):
        sys.path.insert(0,str(ROOT/'open-kimi-ppt'/'scripts'))
        ppt=module('simple_ppt_workflow',ROOT/'open-kimi-ppt'/'scripts'/'create_deck.py')
        from pptx import Presentation
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'deck'
            with patch('socket.socket',side_effect=AssertionError('no network')),patch('subprocess.Popen',side_effect=AssertionError('no browser')):
                result=ppt.create_deck({'title':'预约流程','slides':[{'title':'预约流程','bullets':['创建预约','取消预约']}]},output)
            self.assertFalse(result['networkUsed']);self.assertEqual(result['pageCount'],1)
            presentation=Presentation(output/'deck.pptx');self.assertEqual(len(presentation.slides),1)
            actual='\n'.join(shape.text for shape in presentation.slides[0].shapes if shape.has_text_frame)
            for value in ('预约流程','创建预约','取消预约'):self.assertIn(value,actual)
            self.assertTrue((output/'pages'/'1.page').is_file());self.assertTrue((output/'deck.pptd').is_file())
            with self.assertRaisesRegex(ValueError,'single-line'):
                ppt.create_deck({'title':'长','slides':[{'title':'长','bullets':['很长'*40]}]},Path(directory)/'long')
            with self.assertRaisesRegex(ValueError,'unsupported'):
                ppt.create_deck({'title':'图','slides':[{'title':'图','image':'ignored.png'}]},Path(directory)/'ignored')
            (output/'user.txt').write_text('keep')
            with self.assertRaises(FileExistsError):ppt.create_deck({'title':'新','slides':[{'title':'新'}]},output)
            self.assertEqual((output/'user.txt').read_text(),'keep')

if __name__=='__main__':unittest.main()
