// Apache-2.0 MiniLM weights, ONNX Runtime Web (MIT). See README for provenance.
// Only same-origin static model assets are loaded. No query or passage leaves this worker.
importScripts("ort.wasm.min.js");
ort.env.wasm.numThreads = 1;
ort.env.wasm.wasmPaths = new URL("./", self.location.href).href;
let vocab, session;
async function init() {
  const response = await fetch("vocab.txt");
  if (!response.ok) throw Error("Missing vocabulary");
  vocab = new Map(
    (await response.text())
      .trimEnd()
      .split(/\r?\n/)
      .map((t, i) => [t, i]),
  );
  session = await ort.InferenceSession.create(
    new URL("minilm.onnx", self.location.href).href,
    { executionProviders: ["wasm"] },
  );
}
function tokenize(text) {
  const words =
    text
      .toLowerCase()
      .normalize("NFD")
      .replace(/\p{M}/gu, "")
      .match(/[\p{L}\p{N}]+|[^\s]/gu) || [];
  const ids = [101];
  for (const word of words) {
    let start = 0,
      parts = [];
    if (word.length > 100) {
      ids.push(100);
      continue;
    }
    while (start < word.length) {
      let end = word.length,
        id;
      for (; end > start; end--) {
        id = vocab.get((start ? "##" : "") + word.slice(start, end));
        if (id !== undefined) break;
      }
      if (id === undefined) {
        parts = [100];
        break;
      }
      parts.push(id);
      start = end;
    }
    ids.push(...parts);
    if (ids.length >= 127) break;
  }
  return [...ids.slice(0, 127), 102];
}
async function embed(texts) {
  const rows = texts.map(tokenize),
    width = Math.max(...rows.map((r) => r.length));
  const ids = new BigInt64Array(width * rows.length),
    mask = new BigInt64Array(ids.length);
  rows.forEach((row, i) =>
    row.forEach((v, j) => {
      ids[i * width + j] = BigInt(v);
      mask[i * width + j] = 1n;
    }),
  );
  const tensor = (a) => new ort.Tensor("int64", a, [rows.length, width]);
  const feed = { input_ids: tensor(ids), attention_mask: tensor(mask) };
  if (session.inputNames.includes("token_type_ids"))
    feed.token_type_ids = tensor(new BigInt64Array(ids.length));
  const output = await session.run(feed);
  const hidden = output.last_hidden_state;
  const vectors = rows.map((row, i) => {
    const v = new Float32Array(384);
    for (let j = 0; j < row.length; j++)
      for (let k = 0; k < 384; k++)
        v[k] += hidden.data[(i * width + j) * 384 + k];
    const norm = Math.hypot(...v) || 1;
    return v.map((x) => x / norm);
  });
  Object.values(output).forEach((t) => t.dispose());
  return vectors;
}
let ready,
  indexed = [],
  cache = [];
self.onmessage = async ({ data: { query, passages } }) => {
  try {
    await (ready ||= init());
    const [q] = await embed([query]);
    if (
      passages.length !== indexed.length ||
      passages.some((s, i) => s !== indexed[i])
    ) {
      const vectors = [];
      for (let i = 0; i < passages.length; i += 6) {
        vectors.push(...(await embed(passages.slice(i, i + 6))));
        postMessage({ progress: vectors.length });
      }
      indexed = passages;
      cache = vectors;
    }
    const scores = cache.map((v) => v.reduce((sum, x, i) => sum + x * q[i], 0));
    postMessage({ scores });
  } catch (err) {
    console.error(err.message);
    postMessage({ error: true });
  }
};
