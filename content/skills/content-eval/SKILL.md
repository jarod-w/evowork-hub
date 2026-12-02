---
name: content-eval
description: 按用户受众、目标和给定素材生成或评估选题，交付可核对的评分、排名及四周内容计划。
---

# 内容评估

使用用户给定的受众、内容目标和品牌/团队背景。项目已有内容 brief 时读取相关部分；没有时从当前素材提取适当方向并把假设写清，不套用其他公司的 B2B 营销支柱，也不要求连接营销网关。

## 选题与评分

按用户指定数量和形式生成；仅评估已有创意时不新增无关候选。每项引用真实提供的素材 ID，说明面向谁、解决什么问题、为什么值得做。用户没有提供的竞品、历史发布和平台表现标为未验证，不虚构调研或自动注册外部服务。

七个评估维度见 [references/panel.md](references/panel.md)。这些是七种分析视角，不是已经聘请或调用七位真实专家。分数是有理由的主观判断；使用脚本计算均分、排名及阈值，不心算后手写数字。用户已有评分标准时使用其标准并说明映射。

## 写成完整本机报告

将目标、素材和候选写入任务临时目录的 JSON，再运行 scripts/build_report.py。输入结构：

- title、audience、goal：报告标题、实际受众、内容目标。
- sources：素材 ID 到用户提供内容的映射。
- threshold：0–100，通过阈值，未指定为 85。
- ideas：每项包含 title、format、pillar、source_ids、rationale、validation 和 scores。
- scores 必须恰有 relevance、clarity、evidence、usefulness、differentiation、format_fit、effort 七项 0–100 数字；effort 高分表示成本可控、易交付。
- limitations：没有做的验证与缺失数据。

```bash
"$EVOWORK_OFFICE_PYTHON" "<本 SKILL.md 所在目录>/scripts/build_report.py" /abs/task-temp/content-input.json /abs/project/content-report.md --start-date YYYY-MM-DD
```

报告自动包含候选明细、七维评分、排名、未通过原因、素材及四周安排。全部候选未通过时，四周安排标为验证计划，不把它们伪装成获批制作。读取实际输出核对候选数、来源和计算；使用真实文件工具登记并打开报告。默认 Markdown，无需额外包；用户明确要求 Word 时再用当前可用的文档技能排版。

内容支柱按 [references/pillars.md](references/pillars.md) 从当前场景提取，语言按用户受众调整。只有用户明确请求联网补充且有相应工具时才做竞品或趋势检索；缺少它们不阻塞给定素材的完整报告。
