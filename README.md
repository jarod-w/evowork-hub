# evowork-hub

EvoWork 插件 Hub 的**源头仓库**：上游清单、筛选管道、我们托管的内容（技能 · 专家 · 连接器）。

设计的唯一真源是 evowork 仓库的 [13 · 插件 Hub](https://github.com/jarod-w/evowork/blob/ui_based_codex/docs/design/13-plugin-hub.md)。本仓库不重复它，只写「在这里怎么做」。

> **状态**：管道 G1–G4 与发布（G7）已实现，官方源 **`https://hub.nucleant.cn`**。2026-11-25 发布序号 **9**，共 **74 个条目：34 个技能、31 位专家、9 个连接器**。本轮新增 36 个 WorkBuddy 目录候选，全部通过真实界面安装；已从线上取回全部内容包并验证签名、哈希和客户端解包。本轮未执行真实模型业务试跑，通用 G5 / G6 管道仍未实现。详见 [本轮收录和验证](pipeline/workbuddy-expansion.md)；首个 Kimi 条目的历史记录见 [首次发布验收](pipeline/verification-open-kimi-ppt.md)。

---

2026-12-02 人工业务复测：修复内容后，同一 MiMo 模型与 Playwright 完整执行新增36项，35通过、1失败；海运日期/报价对应与AI工程师计数通过，管理层摘要顾问漏复述角色名称的失败保留。详见[产品仓库复测报告](https://github.com/jarod-w/evowork/blob/ui_based_codex/docs/verification/2026-12-02-hub-added-sea-date-mimo-playwright.md)。这不表示通用G5自动管道已经实现，也不表示本次补修包已发布到官方源。

## Hub 是什么形态

没有 Web 界面，就是一个静态目录，和 apt / rpm 仓库同一类：签过名的元数据 + 一堆包。

```
<cdn>/v1/<sourceId>/index.json                         签名信封（13 §4.1）；离线包用的长有效期版本是 index.offline.json
<cdn>/v1/<sourceId>/pkgs/<kind>/<id>/<version>.tar.gz  内容包（13 §4.2），sha256 写在索引里
```

- **本仓库是源头，CDN 上的目录是产物。**产物由 CI 生成，不回写进仓库。
- 用户在 EvoWork 桌面 App 的「插件」页浏览和安装，Hub 本身不提供任何页面。
- 我们发布内容的方式是：提交 / 提 PR → CI 跑管道 → 请求离线签名 → 上传 CDN。PR 评审就是管理后台。

## 目录

| 位置 | 内容 |
| --- | --- |
| [`sources.yaml`](sources.yaml) | 上游仓库清单，每个都钉死提交（G1） |
| [`pipeline/`](pipeline/) | 七道闸：采集 · 许可 · 安全 · 兼容 · 试跑 · 改写 · 签名发布（13 §7.1） |
| [`content/`](content/) | 我们托管的内容：自己写的，以及从上游收编、许可允许再分发的 |

## 许可边界

根目录的 [LICENSE](LICENSE)（MIT）**只覆盖我们自己写的代码与内容**。

从上游收编的第三方内容**各自保留原来的许可**：每个条目目录里都带着上游原 LICENSE，Apache-2.0 的同时保留 NOTICE，并在 `MODIFICATIONS.md` 里写明我们改了什么。它们不因为放进本仓库就变成 MIT。

上游**没写许可**的条目不会出现在本仓库里（13 HUB-Q5a=A：只做索引、不托管）。

## 问题反馈与下架

- 发现某个条目有问题，请提 issue。
- 你是某个条目的上游作者，希望我们下架，请提 issue。我们会在下一份索引里吊销它。
- **本仓库不接受第三方提交新条目**（13 N1）。
