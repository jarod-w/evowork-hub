# 模块设计的来源与改动

- 取自 [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/codebase-design) 的固定提交，保留原 `LICENSE`。
- 展示名称、简介和分类改为中文，写入 `interface.json`。名称和简介进入提示词目录，正文在选用时才加载（1.0.0-evowork.2 起）。
- 去掉只在其他宿主生效的 frontmatter：无。
- 不收录上游的 `agents/openai.yaml`。安装时由客户端按目录里的按需层标记写入启用策略。

## 2026-11-25

- 明确概念分析和假设样例的聊天交付边界，避免无关源码扫描与办公文档预读导致超时；保留深模块术语和设计原则。
