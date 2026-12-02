---
name: open-kimi-ppt
description: 创建、编辑和复刻演示文稿，在本机交付可编辑 PPTD 项目和 PPTX；支持普通文本流程与按需高级排版。
---

# Kimi 演示文稿

默认交付完整 PPTD 项目与可编辑 PPTX。本地导出不联网，不登录在线编辑器，也不上传项目。使用 EvoWork 办公 Python（EVOWORK_OFFICE_PYTHON）；不安装依赖。脚本里的 yaml/websocket 已随包提供，其他办公库由已声明的办公组件提供。

## 普通标题、要点、步骤：直接制作

用户给出主题、要点或流程且未要求模板/特殊版式时，先写最小内容 JSON，再执行 create_deck.py。这个路径无需读取完整 PPTD 格式、设计分类或全部脚本；不要在写出第一版前反复阅读参考。

```json
{"title":"预约流程","slides":[{"title":"预约流程","bullets":["创建预约","取消预约"]}]}
```

JSON 放任务临时目录；output 指向新的交付目录，不能覆盖已有目录。按用户要求的页数创建 slides，不为了套模板而增加页面。

```bash
"$EVOWORK_OFFICE_PYTHON" "<本 SKILL.md 所在目录>/scripts/create_deck.py" /abs/task-temp/content.json --output /abs/project/deck
```

脚本输出 project、manifest、pageCount、engine、networkUsed 等核验字段。直接读回结果，核对文件确实存在、页数及文本正确。一个页面最多 6 个要点，每条不超过 32 个全角字或 53 个拉丁字母；过长内容拆页、标题不超过 70 字；超出时先按用户页数约束精简或分组，不静默截断。

项目含 deck.pptd、pages/、media/、deck.pptx。使用实际 workspace_files 工具登记并打开 deck.pptx，并给出项目路径；不要将 JavaScript 工具调用交给 shell。文本数字必须来自用户或实际计算。字体不嵌入，结构校验不等于接收方软件的逐像素验收。

## 校验与进阶

- 默认完成离线检查。当前目录中存在随包 presentations 技能时，可用其同级 _shared/layout_check.py 检查最终 PPTX，并修复实际 warnings；不为寻找它扫描软件内部配置。
- 用户要求模板编辑、PPTX 转 PPTD、图表、表格、图片或自由排版时，才读 [reference/evowork-local-export.md](reference/evowork-local-export.md)，再按所需元素查阅 [reference/pptd.md](reference/pptd.md)。不要把不支持的元素伪装成已可编辑导出。
- 复杂设计与参考复刻再读 [reference/advanced-workflow.md](reference/advanced-workflow.md) 中的相应分支；普通单页不加载全套设计指南。
- 图片校验为可选联网步骤，只有用户明确同意加载 www.kimi.com、statics.moonshot.cn、statics.kimi.ai 的静态资源时才执行 export_images.py。网络审批卡不能代替该同意，不能使用用户浏览器登录态。离线时不声称做过图片视觉验收。
- 缺少组件时显示 runtime.py 的具体错误，让用户在设置中修复办公组件；导出错误时保留已生成的可编辑项目，报告未交付的部分，不反复换工具或调用其他付费 API。
