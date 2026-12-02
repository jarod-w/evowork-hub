---
name: improve-codebase-architecture
description: 检查指定代码的模块深度、接缝与测试成本，交付可离线打开的架构候选 HTML 报告，并按需继续澄清方案。
---

# 架构加深

先限定用户指定的文件/模块；没有指定时从近期实际变更推断热点。只读取相关代码、存在的 GLOSSARY.md 和 ADR；不存在这些资料不阻塞分析，也不扩大到其他软件的安装目录。

使用 module（模块）、interface（调用者须知道的契约）、depth（契约背后的行为）、seam（行为验证或替换边界）的词汇。对可疑的浅模块做 deletion test：删掉它会降低总复杂度，还是把复杂度散到调用方？一个实际 adapter 不足以证明需要通用抽象。

## 普通报告的直接交付路径

普通本机评估默认使用包内 scripts/build_report.py，避免现场生成大段 CSS/HTML。只读相关源码与必要规范，合并检索；一个最小复现足以确认证据时，不重复执行等价检查。把分析写入任务临时 JSON：title、summary、evidence（每项 file、location、observation，可选 snippet）、sections（每项 heading 和非空字符串 items）、limitations。必须保留真实文件证据、module/interface/depth/seam 判断、删除测试、取舍和下一步；没有值得加深的候选就明确“不建议新抽象”，不为了填模板编造提案。

```bash
"$EVOWORK_OFFICE_PYTHON" "<本 SKILL.md 所在目录>/scripts/build_report.py" /abs/task-temp/architecture-input.json /abs/project/architecture-review.html
```

输出是内联 CSS 的完整离线 HTML，自动转义源码和文本，不加载网络资源。读回报告确认结论和证据即可，再直接调用真实文件登记/打开工具。用户明确要求自定义图示或复杂交互时才使用下面的手工报告分支及参考文件。

## 自定义报告（用户要求复杂图示时）

读取最少相关代码后形成一版候选，不为小任务反复全文阅读参考。报告默认保存在用户指定路径，未指定则在项目 architecture-review.html；已有文件按覆盖授权处理。

报告必须可离线打开：内联 CSS 和 SVG，不依赖 Tailwind、Mermaid、字体或脚本 CDN。如有实际改造建议，每项包含文件证据、问题、建议、收益、前后关系图、建议强度；末尾给出最优先的一项。普通模板报告可在 sections 的条目中写清当前关系与建议关系，不为图示重新手写整份 HTML。若没有值得重构的候选，写清 deletion test 的依据和不改的理由，这也是完整结果。不得仅因现有函数少就虚构复杂架构。

用本机文件工具登记并打开报告。不要依赖 shell 的 open/xdg-open 或不存在的 Skill 工具。只在用户明确要求子代理时委派，默认在当前任务完成分析。

## 用户选择候选后

围绕目标、约束、interface 与验收逐个追问；同意的领域定义可写入 GLOSSARY.md，有长期理由的决定再记录 ADR。codebase-design、grill-me、domain-modeling 如在当前已安装技能目录，可按其路径读取；没有时直接完成这些步骤，不伪装调用工具。复杂探索需要进一步原则时读 [references/deepening-workflow.md](references/deepening-workflow.md)，其中以本页的离线与工具约定为准。
