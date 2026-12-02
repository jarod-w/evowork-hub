---
name: research-report
description: 将已有 JSON 调研记录和字段定义汇总为可追溯 Markdown 报告，覆盖已知字段并排除不确定值。
---

# 调研报告

在用户指定目录或当前项目中定位包含 outline.yaml、fields.yaml 和结果 JSON 的主题目录。outline 的 execution.output_dir 优先于顶层 output_dir，默认为主题内的 ./results。读取必要配置和少量结果样例即可，不必重写转换脚本。

用户已给出摘要字段就直接使用；未给出时，可从真实结果中选择简短指标并说明选择，或在该选择会改变需求时问一个问题。不调用不存在的 AskUserQuestion 或 Skill 工具。

```bash
"$EVOWORK_OFFICE_PYTHON" "<本 SKILL.md 所在目录>/scripts/generate_report.py" /abs/project/topic --summary-fields score,release_date --output /abs/project/topic/report.md
```

脚本附带纯 Python YAML 依赖，不联网、不安装包。输出为新文件；它覆盖扁平/嵌套记录、复杂列表和未在 fields.yaml 声明的额外字段，跳过 [不确定]、uncertain 列出的字段及空值。来源文件与跳过项在报告中保留，避免伪造完整性。

执行后读回报告，核对每个输入 item 都有目录项、摘要来自真实字段、已知的额外字段没有丢失、不确定数据没有写入。需要更细格式约定时再读 [references/report-contract.md](references/report-contract.md)。

最后用工具目录中实际的 workspace_files.register_file 和 workspace_files.open_file 工具登记并展示 report.md。这是原生工具调用，不是 shell 代码；工具请求的 path 参数填写真实报告路径，不把调用语句作为终端命令执行，不用打印文字代替工具请求。工具当前不可用时保留真实文件，明确说明未完成的展示步骤。
