/** 本机 E2E 验证包：临时密钥只驻内存，输出公钥与真实源码包；不用于正式发布。 */
import {
  cpSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  writeFileSync,
} from "node:fs";
import { generateEs256KeyPair } from "../../../evowork/packages/account/src/jwt.ts";
import {
  signHubIndex,
  verifyHubIndex,
  type HubIndexPayload,
} from "../../../evowork/packages/hub-protocol/src/index.ts";
import { publish } from "../publish.ts";
import { OFFICIAL_HUB_KEYS } from "../../../evowork/apps/desktop/src/main/hub-config.ts";
import { HUB_ROOT } from "../evowork.ts";
import { join, resolve } from "node:path";
import { tmpdir } from "node:os";
const root = process.argv[2]
  ? resolve(process.argv[2])
  : mkdtempSync(join(tmpdir(), "evowork-hub-validation-"));
if (process.argv[2]) mkdirSync(root, { recursive: false });
const now = Math.floor(Date.now() / 1000);
// 可选第三参数为 {kind,id} 数组：固定回归范围，避免后续扩量改变已有矩阵。
const scopeFile = process.argv[3];
let contentDir = HUB_ROOT + "/content";
let upstreamFile: string | undefined;
if (scopeFile) {
  const scope: unknown = JSON.parse(readFileSync(resolve(scopeFile), "utf8"));
  if (!Array.isArray(scope) || scope.length === 0)
    throw Error("scope must be a nonempty array");
  const seen = new Set<string>();
  const entries: { kind: string; id: string }[] = [];
  for (const item of scope) {
    if (
      !item ||
      !["skill", "expert", "connector"].includes(item.kind) ||
      typeof item.id !== "string" ||
      !/^[a-z0-9][a-z0-9-]*$/.test(item.id)
    )
      throw Error("invalid scoped item");
    const key = `${item.kind}:${item.id}`;
    if (seen.has(key)) throw Error(`duplicate scoped item: ${key}`);
    seen.add(key);
    entries.push({ kind: item.kind, id: item.id });
  }
  contentDir = join(root, "scoped-content");
  for (const { kind, id } of entries) {
    cpSync(
      join(HUB_ROOT, "content", `${kind}s`, id),
      join(contentDir, `${kind}s`, id),
      {
        recursive: true,
      },
    );
  }
  upstreamFile = join(root, "scoped-upstream.yaml");
  writeFileSync(upstreamFile, "items: []\n");
  writeFileSync(join(root, "scope.json"), JSON.stringify(entries, null, 2));
}
const published = await publish({
  contentDir,
  outDir: root + "/dist",
  sequence: 9,
  now,
  ...(upstreamFile ? { upstreamFile } : {}),
});
const payload = JSON.parse(
  readFileSync(root + "/dist/payload.online.json", "utf8"),
) as HubIndexPayload;
const { privatePem, publicPem } = generateEs256KeyPair(); // ephemeral, never persisted
const kid = "evowork-hub-local-validation";
const keys = [{ kid, publicPem }];
const envelope = signHubIndex(privatePem, payload, kid);
if (!verifyHubIndex(envelope, keys).ok) throw Error("local signature failed");
if (verifyHubIndex(envelope, OFFICIAL_HUB_KEYS).ok)
  throw Error("production trust unexpectedly accepted test key");
if (
  verifyHubIndex({ ...envelope, payloadJson: envelope.payloadJson + " " }, keys)
    .ok
)
  throw Error("tampered signature accepted");
cpSync(root + "/dist/v1/evowork", root + "/bundle", { recursive: true });
writeFileSync(root + "/bundle/index.json", JSON.stringify(envelope));
writeFileSync(
  root + "/bundle/MANIFEST.json",
  JSON.stringify({ builtAt: now, sourceId: "evowork", sequence: 9 }),
);
writeFileSync(root + "/public-keys.json", JSON.stringify(keys));
writeFileSync(
  root + "/verification.json",
  JSON.stringify(
    {
      published,
      productionRejectsTestSignature: true,
      tamperedSignatureRejected: true,
      ephemeralPrivateKeyPersisted: false,
      items: payload.items.map((i) => ({
        id: i.id,
        kind: i.kind,
        version: i.version,
        sha256: "sha256" in i.package ? i.package.sha256 : undefined,
      })),
      revoked: payload.revoked,
    },
    null,
    2,
  ),
);
console.log(JSON.stringify({ root, published, revoked: payload.revoked }));
