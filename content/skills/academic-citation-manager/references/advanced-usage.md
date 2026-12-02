# 检索与文献库的实际入口

主入口仍是 SKILL.md 中的离线 format_reference.py。只有用户需要检索、导入或管理文献库时才读本页；所有实现都在包内 academic_citation_skill.py，不导入其他名称的假想模块。

先用办公解释器读取当前帮助：

```bash
"$EVOWORK_OFFICE_PYTHON" "<技能目录>/academic_citation_skill.py" --help
```

## 数据目录

CLI 默认将数据库放在当前项目 .citation-data，或使用 --data-dir 指定用户希望保留的目录。不会把用户文献库写进已安装的技能包。数据目录可以新建，已有数据库的导入/更新会改变其内容，按用户任务范围操作。旧版本技能目录中的文献库保留原样、不自动迁移；需要继续使用时，先复制用户数据到项目目录，再用 --data-dir 指向该目录。

```bash
"$EVOWORK_OFFICE_PYTHON" "<技能目录>/academic_citation_skill.py" --data-dir /abs/project/citations --stats
```

## 联网检索

实际入口为 --fetch-doi DOI、--fetch-isbn ISBN、--search 标题；搜索可加 --author、--year 和 --max-results。参数使用用户提供的真实标识；示例标识不能当作事实。需要联网审批时按宿主提供的网络权限选项发起请求，不修改 TLS 校验。失败保留未核验状态，不用内部知识补造 DOI 或书目信息。

```bash
"$EVOWORK_OFFICE_PYTHON" "<技能目录>/academic_citation_skill.py" --data-dir /abs/project/citations --fetch-doi "<用户给出的 DOI>"
```

## 已有文献库

真实命令包括 --import-json FILE、--export-json FILE、--import-bibtex FILE、--export-bibtex FILE、--generate-bib、--check FILE。使用前用 --help 核对当前参数；导入前保留用户原文件，生成/导出使用新目标路径，已有文件按覆盖授权处理。

```bash
"$EVOWORK_OFFICE_PYTHON" "<技能目录>/academic_citation_skill.py" --data-dir /abs/project/citations --generate-bib --style apa --sort alphabetical --output /abs/project/references.txt
```

style 支持 apa、mla、chicago、ieee、gbt7714、harvard；sort 支持 alphabetical、citation_order、year。--convert 还接受 --from-style、--to-style、--input；该入口是文本规则转换，不等于对来源、引用完整性或所有复杂格式作出核验保证。重要参考文献以原始元数据和目标出版物规范复核。

执行后读取实际文件、核对数量和关键字段，再通过当前真实文件工具交付；不能把退出码或日志中的“成功”当成文献事实已核验。
