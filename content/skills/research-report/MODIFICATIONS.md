# 调研报告的来源与改动

- 取自 [https://github.com/Weizhena/Deep-Research-skills](https://github.com/Weizhena/Deep-Research-skills/tree/6ce38f60e3f8b22502c29873f96503a4e0c5addb/skills/research-zh/research-report) 的固定提交，保留原 `LICENSE`。
- 展示名称、简介和分类改为中文，写入 `interface.json`。默认不进入提示词目录。
- 去掉只在其他宿主生效的 frontmatter：user-invocable、allowed-tools。
- 不收录上游的 `agents/openai.yaml`。安装时由客户端按目录里的按需层标记写入启用策略。

## 2026-11-25 · 确定性汇总和交付

- 增加包内转换器，支持 execution.output_dir、扁平/嵌套字段、额外字段和递归不确定值过滤；不再让模型每次重写脚本。
- 纯 Python YAML 来自已随 Kimi 技能保留的 PyYAML 6.0.2，连同 LICENSE 与 UPSTREAM 一起保留，不安装依赖。
- 摘要字段直接采纳用户已确认选择，文件登记明确使用实际原生工具，移除特定宿主的问答工具名。
