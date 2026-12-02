import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterEach, expect, it } from 'vitest';

import { discoverSkills } from '../collect.ts';
import { analyze } from '../run.ts';

const roots: string[] = [];
afterEach(() => roots.splice(0).forEach((root) => rmSync(root, { recursive: true, force: true })));

it('WorkBuddy 技能使用最近的插件级许可证，目录名 LICENSE 不当作文件读取', async () => {
  const root = mkdtempSync(join(tmpdir(), 'ew-workbuddy-collect-'));
  roots.push(root);
  const plugin = join(root, 'experts', 'sample');
  mkdirSync(join(plugin, '.codebuddy-plugin'), { recursive: true });
  mkdirSync(join(plugin, 'LICENSE'));
  mkdirSync(join(plugin, 'skills', 'sample'), { recursive: true });
  writeFileSync(join(plugin, '.codebuddy-plugin', 'plugin.json'), JSON.stringify({ license: 'MIT' }));
  writeFileSync(join(plugin, 'skills', 'sample', 'SKILL.md'), '---\nname: sample\ndescription: 资料归纳\n---\n归纳用户提供的资料。\n');
  const skills = discoverSkills(root);
  expect(skills).toHaveLength(1);
  expect(skills[0]?.pluginDir).toBe('experts/sample');
  const report = await analyze({ name: 'fixture', root, skills, evowork: 'fixture' });
  expect(report.skills[0]?.license).toMatchObject({ spdx: 'MIT', from: 'plugin-manifest' });
  expect(report.skills[0]?.decision.verdict).toBe('accept');

  writeFileSync(join(plugin, 'skills', 'sample', 'LICENSE'), 'All rights reserved. Proprietary.');
  const restricted = await analyze({ name: 'fixture', root, skills: discoverSkills(root), evowork: 'fixture' });
  expect(restricted.skills[0]?.decision).toMatchObject({ verdict: 'reject', gate: 'G2' });
});
