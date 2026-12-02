# 国家统计局数据的来源与改动

- 取自 [https://github.com/aahl/skills](https://github.com/aahl/skills/tree/47edd621dff44253677d2ed14c223393ca020407/skills/cn-stats) 的固定提交，保留原 `LICENSE`。
- 展示名称、简介和分类改为中文，写入 `interface.json`。名称和简介进入提示词目录，正文在选用时才加载（1.0.0-evowork.2 起）。
- 去掉只在其他宿主生效的 frontmatter：无。
- 不收录上游的 `agents/openai.yaml`。安装时由客户端按目录里的按需层标记写入启用策略。

## 2026-11-25 · 本机业务流程修复

- 统计请求统一使用数组 dts；新增标准库客户端，依据实时 catalogid 解析年度指标，明确歧义、HTTP 失败和空数据。

- 明确 CLI 查询需走宿主的网络审批；区分沙箱内 DNS 失败与上游服务错误，最多按授权重跑一次。
