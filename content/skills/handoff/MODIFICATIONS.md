# 交接摘要的来源与改动

- 取自 [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/productivity/handoff) 的固定提交，保留原 `LICENSE`。
- 展示名称、简介和分类改为中文，写入 `interface.json`。默认不进入提示词目录。
- 去掉只在其他宿主生效的 frontmatter：argument-hint、disable-model-invocation。
- 不收录上游的 `agents/openai.yaml`。安装时由客户端按目录里的按需层标记写入启用策略。

## 2026-11-25 · 真实宿主适配

- 组合指导改为读取已安装技能的真实文件路径，不依赖其他宿主的 Skill 工具。

- 明确系统临时目录交接与工作目录文件工具的边界，直接交付真实绝对路径，不强行认领范围外文件。
