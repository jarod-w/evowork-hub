# 内容评估的来源与改动

- 取自 [https://github.com/ericosiu/ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills/tree/c715f900e3a7c1f4274976ca851849d9a7c3fe55/content-eval) 的固定提交，保留原 `LICENSE`。
- 展示名称、简介和分类改为中文，写入 `interface.json`。名称和简介进入提示词目录，正文在选用时才加载（1.0.0-evowork.2 起）。
- 去掉只在其他宿主生效的 frontmatter：无。
- `README.md` 里的特定宿主名称改成通用说法。
- 不收录上游的 `agents/openai.yaml`。安装时由客户端按目录里的按需层标记写入启用策略。

## 2026-11-25 · 本机业务流程修复

- 删除重复 frontmatter、固定品牌支柱和网关推广依赖；按当前受众七维评估，新增确定性均分/排名与四周计划 Markdown 生成器，默认完整交付文件。

- 排名与通过阈值采用未舍入均分，避免展示值相同时把较低分排在前面；显示仍为一位小数。
