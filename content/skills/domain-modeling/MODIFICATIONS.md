# 领域建模的来源与改动

- 取自 [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/domain-modeling) 的固定提交，保留原 `LICENSE`。
- 展示名称、简介和分类改为中文，写入 `interface.json`。默认不进入提示词目录。
- 去掉只在其他宿主生效的 frontmatter：无。
- 不收录上游的 `agents/openai.yaml`。安装时由客户端按目录里的按需层标记写入启用策略。

## 2026-11-25

- 为已明确上下文和术语的最小词表增加直接交付路径，避免无关代码扫描与重复预读；保留既有词表、多上下文、冲突核验和 ADR 原则。
