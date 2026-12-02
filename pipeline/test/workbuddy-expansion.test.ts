import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { expect, it } from 'vitest';

import { generateEs256KeyPair } from '../../../evowork/packages/account/src/jwt.ts';
import { sha256Hex, signHubIndex, unpackTarGz, verifyHubIndex } from '../../../evowork/packages/hub-protocol/src/index.ts';
import { parseConnectorStore } from '../../../evowork/services/catalog/src/connectors.ts';
import { parseAgentToml } from '../../../evowork/services/catalog/src/index.ts';
import { HUB_ROOT } from '../evowork.ts';
import { publish } from '../publish.ts';

interface Candidate { kind: 'skill' | 'expert' | 'connector'; id: string; toolCount?: number }
const selection = JSON.parse(readFileSync(join(HUB_ROOT, 'pipeline/workbuddy-expansion.json'), 'utf8')) as { items: Candidate[] };

it('新增资源经过真实发布、验签和客户端解包，专家与连接器使用现有解析器', async () => {
  const tmp = mkdtempSync(join(tmpdir(), 'ew-workbuddy-expansion-'));
  try {
    for (const item of selection.items) {
      const relative = join(`${item.kind}s`, item.id);
      cpSync(join(HUB_ROOT, 'content', relative), join(tmp, 'content', relative), { recursive: true });
    }
    const upstreamFile = join(tmp, 'upstream.yaml');
    writeFileSync(upstreamFile, 'items: []\n');
    await publish({ contentDir: join(tmp, 'content'), outDir: join(tmp, 'dist'), sequence: 1, now: 1_800_000_000, upstreamFile });
    const payload = JSON.parse(readFileSync(join(tmp, 'dist/payload.online.json'), 'utf8'));
    const keys = generateEs256KeyPair();
    const verified = verifyHubIndex(signHubIndex(keys.privatePem, payload, 'test'), [{ kid: 'test', publicPem: keys.publicPem }]);
    if (!verified.ok) throw new Error(verified.reason);
    expect(verified.payload.items).toHaveLength(selection.items.length);
    for (const item of verified.payload.items) {
      if (!('path' in item.package)) throw new Error('新增条目应由 Hub 托管');
      const archive = readFileSync(join(tmp, 'dist/v1/evowork', item.package.path));
      expect(sha256Hex(archive)).toBe(item.package.sha256);
      const unpacked = unpackTarGz(archive);
      if (!unpacked.ok) throw new Error(unpacked.reason);
      const files = new Map(unpacked.files.map((f) => [f.path, Buffer.from(f.bytes).toString('utf8')]));
      expect(files.has('LICENSE')).toBe(true);
      expect(files.has('MODIFICATIONS.md')).toBe(true);
      expect(files.has('hub.json')).toBe(false);
      expect(item.interface.displayName).toMatch(/[\u3400-\u9fff]/);
      expect(JSON.stringify(item.interface)).not.toMatch(/Codex|OpenAI|ChatGPT|Claude/i);
      expect(item.audit.level).not.toBe('p2');
      if (item.kind === 'skill') {
        expect(item.promptVisible).toBe(false);
        expect(files.get('SKILL.md')).toContain('license: Apache-2.0');
      } else if (item.kind === 'expert') {
        const role = parseAgentToml(files.get(`${item.id}.toml`) ?? '', `${item.id}.toml`, 'local');
        expect(role).toBeDefined();
        expect(item.interface.sampleTasks?.length).toBeGreaterThanOrEqual(2);
      } else {
        const connector = JSON.parse(files.get('connector.json') ?? '{}');
        const store = parseConnectorStore(JSON.stringify({ connectors: [{ id: item.id, name: item.interface.displayName, kind: 'hub', ...connector, trusted: false, toolPolicy: {} }] }));
        expect(store.connectors[0]).toMatchObject({ transport: 'http', trusted: false, toolPolicy: {} });
        expect(store.connectors[0]?.url).toMatch(/^https:\/\//);
        expect(connector).not.toHaveProperty('headers');
        expect(connector).not.toHaveProperty('command');
      }
    }
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});
