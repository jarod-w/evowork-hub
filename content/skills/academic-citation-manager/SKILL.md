---
name: academic-citation-manager
description: 将给定或已核验的文献元数据整理成参考文献，并按需查询 DOI、ISBN 和检查引用。
---

# 文献引用

本包使用 EvoWork 管理的办公 Python（环境变量 EVOWORK_OFFICE_PYTHON）。只读取该运行时路径，不查看凭据或完整环境；不要遍历软件安装目录或安装依赖。

## 已有元数据：先完成离线格式化

把用户给出的字段写成任务临时目录内的 JSON，然后直接执行脚本，不需要先通读实现文件或创建文献数据库：

```json
{"type":"journal_article","title":"给定标题","authors":[{"given":"Ada","family":"Lovelace"}],"year":1843,"container_title":"给定期刊","volume":"3","page":"666-731"}
```

```bash
"$EVOWORK_OFFICE_PYTHON" "<本 SKILL.md 所在目录>/scripts/format_reference.py" /abs/task-temp/reference.json /abs/project/references.txt --style apa
```

style 支持 apa、mla、chicago、ieee、gbt7714、harvard。output 必须是新文件；用户要求替换时按宿主的覆盖授权处理。缺少期号等可选字段就省略，不补造数字或输出 None。脚本接受实际数据，不把上面的演示元数据当作核验事实。

运行成功后读回输出，核对作者、年份、标题和已提供的字段。用工具目录中真实的文件登记/打开工具交付 references.txt；不要将 JavaScript 工具调用交给 shell。

## 检索或批量管理

只有需要补充元数据且允许联网时，再使用 academic_citation_skill.py 的 --fetch-doi / --fetch-isbn / --search 等实际 CLI。请求仅发往已声明的 Crossref/OpenLibrary 地址；失败就保留未核验状态，不编造引用。需要高级参数时先运行 --help 或查阅 [references/advanced-usage.md](references/advanced-usage.md)；高级入口的文献库默认保存在当前项目 .citation-data，可用 --data-dir 指定目录；不会修改技能安装包。不要调用包中不存在的模块。未联网的格式化输出须说明“仅整理给定元数据，未核验来源”。
