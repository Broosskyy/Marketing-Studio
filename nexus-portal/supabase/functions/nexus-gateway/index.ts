// nexus-gateway: the only door to the tables np_* and to the private bucket nexus-media.
//
// - Every request needs "Authorization: Bearer <key>". The SHA-256 of the key is compared in constant time with the value
//   in np_gateway. That table is not on the list below, so the door cannot be used to change its own lock.
// - Tables, columns, operators and file paths come from fixed lists. Nothing from a request reaches SQL as text: the values
//   go through PostgREST, which passes them as parameters.
// - Deploy without the check for a Supabase JWT (verify_jwt = false), because the key above is not a JWT.
//
// The file has no imports. "createHandler" also runs under Node, that is how the tests reach it.

type Json = null | boolean | number | string | Json[] | { [key: string]: Json };
type Row = Record<string, Json>;
type Table = { key: string[]; columns: string[]; appendOnly?: boolean };
type Env = { url: string; serviceKey: string; fetch?: typeof fetch };

export const BUCKET = "nexus-media";

export const TABLES: Record<string, Table> = {
  np_items: {
    key: ["id"],
    columns: ["id", "section", "kind", "title", "summary", "body", "tags", "origin", "stage", "maturity", "version",
      "parent", "sort", "data", "rev", "captured_at", "created_at", "updated_at", "removed_at"],
  },
  np_revs: { key: ["item", "rev"], columns: ["item", "rev", "sha", "version", "files", "content", "note", "created_at"] },
  np_reviews: {
    key: ["id"],
    columns: ["id", "item", "rev", "status", "text", "spot", "by", "created_at"],
    appendOnly: true,
  },
  np_marks: { key: ["item", "kind"], columns: ["item", "kind", "created_at"] },
  np_packs: {
    key: ["token"],
    columns: ["token", "title", "text", "items", "created_at", "expires_at", "revoked_at", "opened", "last_opened"],
  },
  np_devices: { key: ["id"], columns: ["id", "name", "token_sha", "via", "created_at", "last_seen", "revoked_at"] },
  np_pairs: { key: ["code_sha"], columns: ["code_sha", "created_at", "expires_at", "used_at", "device"] },
  np_settings: { key: ["key"], columns: ["key", "value", "updated_at"] },
  np_runs: {
    key: ["id"],
    columns: ["id", "started_at", "finished_at", "created", "revised", "updated", "unchanged", "uploads", "bytes", "errors"],
  },
  np_tries: { key: ["id"], columns: ["id", "who", "at", "ok"] },
  np_links: { key: ["path"], columns: ["path", "url", "expires_at"] },
  np_traffic: { key: ["id"], columns: ["id", "month", "bytes", "updated_at"] },
};

const OPERATORS = ["gt", "gte", "lt", "lte", "neq"];
const PATH = /^[0-9a-f]{16}\/[a-z]{1,16}\.[a-z0-9]{2,5}$/;
const TYPES: Record<string, string> = {
  webp: "image/webp", jpg: "image/jpeg", jpeg: "image/jpeg", png: "image/png", mp4: "video/mp4",
  csv: "text/csv", json: "application/json", txt: "text/plain",
};
const MAX_BODY = 6 * 1024 * 1024;
const MAX_ROWS = 500;
const MAX_IN = 200;
const PAGE = 1000;
const DAY = 24 * 3600;

class Refused extends Error {
  status: number;
  constructor(message: string, status = 400) {
    super(message);
    this.status = status;
  }
}

const answer = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json", "cache-control": "no-store", "x-content-type-options": "nosniff" },
  });

async function sha256(text: string): Promise<Uint8Array> {
  return new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)));
}

function fromHex(text: string): Uint8Array {
  const out = new Uint8Array(32);
  for (let i = 0; i < 32; i += 1) out[i] = parseInt(text.slice(i * 2, i * 2 + 2), 16);
  return out;
}

// Always looks at all 32 bytes.
function sameBytes(a: Uint8Array, b: Uint8Array): boolean {
  let diff = a.length ^ b.length;
  for (let i = 0; i < 32; i += 1) diff |= (a[i] ?? 0) ^ (b[i] ?? 0);
  return diff === 0;
}

const isObject = (v: unknown): v is Record<string, unknown> => v !== null && typeof v === "object" && !Array.isArray(v);

function tableOf(name: unknown): [string, Table] {
  if (typeof name !== "string" || !Object.hasOwn(TABLES, name)) throw new Refused("unknown table");
  return [name, TABLES[name]];
}

function columnsOf(table: Table, names: unknown): string[] {
  if (!Array.isArray(names)) throw new Refused("columns must be a list");
  for (const name of names) if (typeof name !== "string" || !table.columns.includes(name)) throw new Refused("unknown column");
  return names as string[];
}

function plain(value: unknown): string {
  if (typeof value === "boolean") return String(value);
  if (typeof value === "number" && Number.isFinite(value)) return String(value);
  if (typeof value === "string" && value.length <= 4000) return value;
  throw new Refused("bad value");
}

const quoted = (value: unknown) => `"${plain(value).replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;

function filters(table: Table, where: unknown, needed = false): [string, string][] {
  if (where === undefined || where === null) where = {};
  if (!isObject(where)) throw new Refused("where must be an object");
  const out: [string, string][] = [];
  for (const [name, cond] of Object.entries(where)) {
    if (!table.columns.includes(name)) throw new Refused("unknown column");
    if (cond === null) out.push([name, "is.null"]);
    else if (Array.isArray(cond)) {
      if (cond.length > MAX_IN) throw new Refused("too many values");
      out.push([name, `in.(${cond.map(quoted).join(",")})`]);
    } else if (isObject(cond)) {
      const ops = Object.entries(cond);
      if (!ops.length) throw new Refused("empty condition");
      for (const [op, value] of ops) {
        if (!OPERATORS.includes(op)) throw new Refused("unknown operator");
        out.push([name, `${op}.${plain(value)}`]);
      }
    } else out.push([name, `eq.${plain(cond)}`]);
  }
  if (needed && !out.length) throw new Refused("a condition is needed");
  return out;
}

function rowsOf(table: Table, rows: unknown): Row[] {
  if (!Array.isArray(rows) || !rows.length || rows.length > MAX_ROWS) throw new Refused(`1 to ${MAX_ROWS} rows`);
  for (const row of rows) {
    if (!isObject(row)) throw new Refused("a row must be an object");
    columnsOf(table, Object.keys(row));
    for (const key of table.key) if (row[key] === undefined || row[key] === null) throw new Refused(`${key} is missing`);
  }
  return rows as Row[];
}

function pathsOf(paths: unknown, most: number): string[] {
  if (!Array.isArray(paths) || paths.length > most) throw new Refused(`at most ${most} paths`);
  for (const path of paths) if (typeof path !== "string" || !PATH.test(path)) throw new Refused("bad path");
  return paths as string[];
}

export function createHandler(env: Env) {
  const send = env.fetch ?? fetch;
  const base = env.url.replace(/\/+$/, "");
  let lock: { hash: Uint8Array; until: number } | null = null;

  const inside = async (path: string, init: RequestInit = {}) => {
    const response = await send(`${base}${path}`, {
      ...init,
      headers: { apikey: env.serviceKey, authorization: `Bearer ${env.serviceKey}`, "content-type": "application/json", ...init.headers },
    });
    if (!response.ok) {
      // The reason stays in the log of the function, the caller only learns the status.
      console.error(`${init.method ?? "GET"} ${path.split("?")[0]} -> ${response.status}`, (await response.text()).slice(0, 400));
      if (response.status === 409) throw new Refused("exists already", 409);
      throw new Refused("database or storage refused the request", response.status >= 500 ? 502 : 400);
    }
    const text = await response.text();
    return text ? JSON.parse(text) : null;
  };

  async function mayEnter(request: Request): Promise<boolean> {
    const given = /^Bearer (.{20,400})$/.exec(request.headers.get("authorization") ?? "")?.[1];
    if (!given) return false;
    const hash = await sha256(given);
    // The copy is good for a minute: a changed key counts after that, and wrong keys do not reach the database each time.
    if (lock && lock.until > Date.now()) return sameBytes(hash, lock.hash);
    const rows = await inside("/rest/v1/np_gateway?select=key_sha256&limit=1") as { key_sha256: string }[];
    if (!rows?.length || !/^[0-9a-f]{64}$/.test(rows[0].key_sha256)) return false;
    lock = { hash: fromHex(rows[0].key_sha256), until: Date.now() + 60_000 };
    return sameBytes(hash, lock.hash);
  }

  const query = (pairs: [string, string][]) => new URLSearchParams(pairs).toString();

  // PostgREST wants the same columns in every row of one request.
  function alike(rows: Row[]): Row[][] {
    const groups = new Map<string, Row[]>();
    for (const row of rows) {
      const shape = Object.keys(row).sort().join(",");
      groups.set(shape, [...(groups.get(shape) ?? []), row]);
    }
    return [...groups.values()];
  }

  const operations: Record<string, (body: Record<string, unknown>) => Promise<unknown>> = {
    async select(body) {
      const [name, table] = tableOf(body.table);
      const pairs = filters(table, body.where);
      pairs.push(["select", body.columns ? columnsOf(table, body.columns).join(",") : "*"]);
      const order = (Array.isArray(body.order) ? body.order : []).map(String);
      columnsOf(table, order.map((o) => o.replace(/^-/, "")));
      // The key at the end makes the order complete, otherwise pages could overlap.
      const keys = table.key.filter((k) => !order.some((o) => o.replace(/^-/, "") === k));
      pairs.push(["order", [...order, ...keys].map((o) => (o.startsWith("-") ? `${o.slice(1)}.desc` : `${o}.asc`) + ".nullslast").join(",")]);
      const limit = body.limit === undefined || body.limit === null ? Infinity : Number(body.limit);
      if (!(limit >= 0)) throw new Refused("bad limit");
      const rows: Row[] = [];
      while (rows.length < limit) {
        const want = Math.min(PAGE, limit - rows.length);
        const part = await inside(`/rest/v1/${name}?${query([...pairs, ["limit", String(want)], ["offset", String(rows.length)]])}`) as Row[];
        rows.push(...part);
        if (part.length < want) break;
      }
      return rows;
    },
    async insert(body) {
      const [name, table] = tableOf(body.table);
      const out: Row[] = [];
      for (const rows of alike(rowsOf(table, body.rows))) {
        out.push(...await inside(`/rest/v1/${name}`, {
          method: "POST", body: JSON.stringify(rows), headers: { prefer: "return=representation" },
        }));
      }
      return out;
    },
    async upsert(body) {
      const [name, table] = tableOf(body.table);
      if (table.appendOnly) throw new Refused("this table is only added to");
      const out: Row[] = [];
      for (const rows of alike(rowsOf(table, body.rows))) {
        out.push(...await inside(`/rest/v1/${name}?${query([["on_conflict", table.key.join(",")]])}`, {
          method: "POST", body: JSON.stringify(rows), headers: { prefer: "resolution=merge-duplicates,return=representation" },
        }));
      }
      return out;
    },
    async update(body) {
      const [name, table] = tableOf(body.table);
      if (table.appendOnly) throw new Refused("this table is only added to");
      if (!isObject(body.values) || !Object.keys(body.values).length) throw new Refused("values are missing");
      columnsOf(table, Object.keys(body.values));
      return await inside(`/rest/v1/${name}?${query(filters(table, body.where, true))}`, {
        method: "PATCH", body: JSON.stringify(body.values), headers: { prefer: "return=representation" },
      });
    },
    async remove(body) {
      const [name, table] = tableOf(body.table);
      if (table.appendOnly) throw new Refused("this table is only added to");
      return await inside(`/rest/v1/${name}?${query(filters(table, body.where, true))}`, {
        method: "DELETE", headers: { prefer: "return=representation" },
      });
    },
    async signUploads(body) {
      return await Promise.all(pathsOf(body.paths, 100).map(async (path) => {
        const { url } = await inside(`/storage/v1/object/upload/sign/${BUCKET}/${path}`, {
          method: "POST", body: "{}", headers: { "x-upsert": "true" },
        }) as { url: string };
        return {
          path,
          url: `/storage/v1${url}`,
          headers: {
            "content-type": TYPES[path.split(".").pop() ?? ""] ?? "application/octet-stream",
            // The path belongs to the content, the file behind it never changes.
            "cache-control": "max-age=31536000",
            "x-upsert": "true",
          },
        };
      }));
    },
    async signUrls(body) {
      const paths = pathsOf(body.paths, 200);
      const seconds = Math.round(Number(body.seconds));
      if (!(seconds >= 1 && seconds <= DAY)) throw new Refused("1 second to 24 hours");
      if (!paths.length) return {};
      const list = await inside(`/storage/v1/object/sign/${BUCKET}`, {
        method: "POST", body: JSON.stringify({ expiresIn: seconds, paths }),
      }) as { path: string; signedURL: string | null; error: string | null }[];
      return Object.fromEntries(list.filter((e) => e.signedURL).map((e) => [e.path, `/storage/v1${e.signedURL}`]));
    },
    async stat(body) {
      const rows = await inside("/rest/v1/rpc/np_stat", {
        method: "POST", body: JSON.stringify({ paths: pathsOf(body.paths, 500) }),
      }) as { path: string; bytes: number }[];
      return Object.fromEntries(rows.map((r) => [r.path, Number(r.bytes)]));
    },
    async deleteFiles(body) {
      const paths = pathsOf(body.paths, 100);
      if (paths.length) await inside(`/storage/v1/object/${BUCKET}`, { method: "DELETE", body: JSON.stringify({ prefixes: paths }) });
      return null;
    },
    async usage() {
      const [row] = await inside("/rest/v1/rpc/np_usage", { method: "POST", body: "{}" }) as Record<string, number>[];
      return { files: Number(row.files), bytes: Number(row.bytes), database: Number(row.database) };
    },
  };

  return async (request: Request): Promise<Response> => {
    try {
      if (request.method !== "POST") return answer(405, { error: "only POST" });
      if (!await mayEnter(request)) return answer(401, { error: "not allowed" });
      if (Number(request.headers.get("content-length") ?? 0) > MAX_BODY) return answer(413, { error: "too large" });
      const text = await request.text();
      if (text.length > MAX_BODY) return answer(413, { error: "too large" });
      let body: unknown;
      try {
        body = JSON.parse(text);
      } catch {
        return answer(400, { error: "not JSON" });
      }
      if (!isObject(body) || typeof body.op !== "string" || !Object.hasOwn(operations, body.op)) {
        return answer(400, { error: "unknown operation" });
      }
      return answer(200, { data: await operations[body.op](body) ?? null });
    } catch (error) {
      if (error instanceof Refused) return answer(error.status, { error: error.message });
      console.error("nexus-gateway", error);
      return answer(500, { error: "failed" });
    }
  };
}

// deno-lint-ignore no-explicit-any
const runtime = (globalThis as any).Deno;
if (runtime?.serve) {
  runtime.serve(createHandler({
    url: runtime.env.get("SUPABASE_URL"),
    serviceKey: runtime.env.get("SUPABASE_SERVICE_ROLE_KEY"),
  }));
}
