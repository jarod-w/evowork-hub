# 离线 HTML 架构报告

使用一个完整 HTML 文件，内联样式与 SVG。不得加载 CDN、远程字体或脚本，不能依赖浏览器扩展；报告在没有网络时也能显示所有正文和关系图。

结构：标题/范围 → 候选卡片 → 最优先建议 → 已验证事实和未验证项。候选卡片包含文件证据、问题、建议、收益、建议强度和前后关系图。没有值得重构的候选时，展示 deletion test 的依据，不能为了填满页面虚构候选。

可用 CSS grid 在宽屏排双列、窄屏排单列。SVG 用带文本节点的 rect、line、path 表示模块和调用，图形关系不能只靠颜色区分。为 SVG 提供 title 或 aria-label；正文使用正常 HTML 标题和列表。用户没有要求动画时保持静态即可。

输出到用户指定位置或项目 architecture-review.html，使用实际文件工具交付。复杂设计补充原则在 references/deepening-workflow.md，工具调用和离线约定以当前 SKILL.md 为准。
