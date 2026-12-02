# 原型验证的来源与改动

- 取自 [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/prototype) 的固定提交，保留原 `LICENSE`。
- 展示名称、简介和分类改为中文，写入 `interface.json`。默认不进入提示词目录。
- 去掉只在其他宿主生效的 frontmatter：无。
- 不收录上游的 `agents/openai.yaml`。安装时由客户端按目录里的按需层标记写入启用策略。

## 2026-11-25

- 为已明确需求的小型任务增加有界默认流程，合并必要读写，保留实际交互/教学产物，减少无关预读及等待。

- 简单有限状态流使用离线模板和结构化转移定义，保留自由操作、重置、引导演练及非法动作反馈；复杂逻辑和 UI 变体仍走原分支。声明共享办公解释器依赖。
