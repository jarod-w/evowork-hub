import { execFileSync } from "node:child_process";
import { join } from "node:path";
import { expect, it } from "vitest";
import { HUB_ROOT } from "../evowork.ts";

it("Hub 内容工作流：实际格式化、统计请求、报告和可编辑 PPTX 的回归通过", () => {
  const output = execFileSync(
    process.env.EVOWORK_OFFICE_PYTHON ?? "python3",
    ["-s", join(HUB_ROOT, "pipeline/test/content-workflows_test.py")],
    {
      env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" },
      encoding: "utf8",
      timeout: 15_000,
      stdio: ["ignore", "pipe", "pipe"],
    },
  );
  expect(output).not.toContain("FAILED");
});
