---
name: prototype
description: Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like.
---

## 简单有限状态流：直接生成

只有一个有限状态值、用户已给出状态与按钮转移时，优先用包内生成器，直接定义题设，不扫描无关业务文件，也不先读完整 LOGIC/UI 参考或手写整页 CSS。生成一个可双击运行的离线 HTML，包含自由操作、状态显示、重置、引导演练与非法动作反馈；只在内存存储状态。输入 JSON 放本任务临时目录，output 必须为新的交付文件：

```json
{"title":"预约状态原型","question":"这个三态流程是否符合预期？","assumption":"样例只包含给定转移；重置不代表真实业务操作。","initial":"available","states":[{"id":"available","label":"可预约"},{"id":"booked","label":"已预约"},{"id":"cancelled","label":"已取消"}],"actions":[{"id":"book","label":"预约","from":["available"],"to":"booked"},{"id":"cancel","label":"取消预约","from":["booked"],"to":"cancelled"}],"walkthroughs":[{"id":"normal","label":"正常预约与取消","actions":["book","cancel"]},{"id":"invalid","label":"先取消未预约","actions":["cancel"]}]}
```

```bash
"$EVOWORK_OFFICE_PYTHON" "<本 SKILL.md 所在目录>/scripts/create_state_prototype.py" /abs/task-temp/state.json /abs/project/prototype-appointment-state.html
```

按用户实际状态、动作和路径改写 JSON，不把预约示例当作其他场景的固定模型。未知字段或转移会明确报错；存在复杂数据、计算、条件 guard、多实体并发或需要 UI 变体时，才走下面 LOGIC/UI 分支。生成后核对文件和转移表，直接调用真实文件工具登记并打开，交付后结束；不扩展无关页面。未经用户要求不提交、建分支或写外部工单。

# Prototype

A prototype is **throwaway code that answers a question**. The question decides the shape.

## Pick a branch

Identify which question is being answered, using the user's prompt, the surrounding code, or by asking if the user is around:

- **"Does this logic / state model feel right?"** → [LOGIC.md](LOGIC.md). Build a single shareable HTML file (free-play buttons plus tabbed guided walkthroughs) that pushes the state machine through cases that are hard to reason about on paper, and that a non-developer can drive.
- **"What should this look like?"** → [UI.md](UI.md). Generate several radically different UI variations on a single route, switchable via a URL search param and a floating bottom bar.

The two branches produce very different artifacts, so getting this wrong wastes the whole prototype. If the question is genuinely ambiguous and the user isn't reachable, default to whichever branch better matches the surrounding code (a backend module → logic; a page or component → UI) and state the assumption at the top of the prototype.

## Rules that apply to both

1. **Throwaway from day one, and clearly marked as such.** Locate the prototype code close to where it will actually be used (next to the module or page it's prototyping for) so context is obvious, but name it so a casual reader can see it's a prototype, not production. For throwaway UI routes, obey whatever routing convention the project already uses; don't invent a new top-level structure.
2. **Trivial to run.** A UI prototype starts from one command in the project's task runner: `pnpm <name>`, `python <path>`, `bun <path>`, etc. A logic demo is a single HTML file the user double-clicks. Either way, no thinking required to start it.
3. **No persistence by default.** State lives in memory. Persistence is the thing the prototype is _checking_, not something it should depend on. If the question explicitly involves a database, hit a scratch DB or a local file with a clear "PROTOTYPE, wipe me" name.
4. **Skip the polish.** No tests, no error handling beyond what makes the prototype _runnable_, no abstractions. The point is to learn something fast.
5. **Surface the state.** After every action (logic) or on every variant switch (UI), print or render the full relevant state so the user can see what changed.
6. **Capture it when done.** Record the question, assumptions and observed verdict in the prototype or an accompanying local note. Fold a validated decision into real code only when that implementation is in scope. Create commits, throwaway branches or external issue links only when the user requested those actions.
