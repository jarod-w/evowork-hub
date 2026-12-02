# 问题分拣的来源与改动

- 取自 [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/triage) 的固定提交，保留原 `LICENSE`。
- 展示名称、简介和分类改为中文，写入 `interface.json`。默认不进入提示词目录。
- 去掉只在其他宿主生效的 frontmatter：disable-model-invocation。
- 不收录上游的 `agents/openai.yaml`。安装时由客户端按目录里的按需层标记写入启用策略。

## 2026-11-25 · 真实宿主适配

- 加入独立本机分拣记录与可执行简报；直接追问替代不存在的 grilling 调用，外部工单操作独立授权。
