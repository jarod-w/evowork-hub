---
name: handoff
description: Compact the current conversation into a handoff document for another agent to pick up.
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save to the temporary directory of the user's OS (`$TMPDIR`, else `/tmp`; `%TEMP%` on Windows) - not the current workspace.

Include a "suggested skills" section in the document, naming relevant installed skills and their actual paths for the next agent to read.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.

## 本机交付范围

只使用当前已给出的技能清单和路径选择相关建议；没有合适的已安装技能时写明即可，不遍历其他会话或软件安装目录。

交接文件按本技能约定保留在系统临时目录。当前文件工具若只支持工作目录，不用它认领或打开临时目录文件；确认实际文件可读后直接返回绝对路径，并说明它在临时目录。不要为登记而伪造回执、反复执行空命令或额外搬回项目。
