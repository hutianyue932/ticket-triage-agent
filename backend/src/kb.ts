// kb.ts — 知识库检索文件
// 负责：读取 data/tickets.json 里的历史工单，用 TF-IDF + 余弦相似度做字面检索，返回最相关的几条作为 relatedDocs（还不是语义/向量检索，课程第 9 节再升级）。
import { readFileSync } from "fs";
import { join } from "path";
import type { Category, RelatedDoc } from "./types";

interface KbEntry {
  id: string;
  title: string;
  category: Category;
  keywords: string[];
  body: string;
}

const kb: KbEntry[] = JSON.parse(
  readFileSync(join(__dirname, "..", "..", "data", "tickets.json"), "utf-8")
);

/**
 * 向量检索（课程第 9、10、11 节的无依赖版：先 TF-IDF 稀疏向量 + 余弦取前三）。
 * 零新增依赖、不用调外部向量模型；等第 9 节定好向量模型后，再把这里换成真正的 embedding。
 * 标题权重 3、关键词权重 2、正文权重 1；向量没命中时留关键词兜底。
 * 注意：这版只能算“能跑通的向量检索”，不是语义检索——同义词（六位数=验证码、钱要回来=退款）
 * 靠字面重叠还进不了第一名，实测数据见 searchKnowledgeBase 下方的注释。
 */
function tokenize(text: string): string[] {
  const s = text.toLowerCase().replace(/\s+/g, "");
  const tokens: string[] = [];
  // 拉丁/数字连续串当一个词（"PDF"、"60" 能整词命中），其余按单字 + 字二元组切分。
  const parts = s.match(/[a-z0-9]+|[^a-z0-9]/g) ?? [];
  for (const p of parts) {
    tokens.push(p);
  }
  for (let i = 0; i < s.length - 1; i++) {
    const pair = s.slice(i, i + 2);
    if (/[a-z0-9]{2}/.test(pair)) continue; // 拉丁词内部不再拆二元组
    tokens.push(pair);
  }
  return tokens;
}

interface DocVector {
  entry: KbEntry;
  norm: number;
  weights: Map<string, number>;
}

const N = kb.length;
const df = new Map<string, number>();
const docs: DocVector[] = kb.map((entry) => {
  const tf = new Map<string, number>();
  const add = (text: string, weight: number) => {
    for (const t of tokenize(text)) tf.set(t, (tf.get(t) ?? 0) + weight);
  };
  add(entry.title, 3);
  add(entry.keywords.join(" "), 2);
  add(entry.body, 1);
  for (const t of tf.keys()) df.set(t, (df.get(t) ?? 0) + 1);
  return { entry, norm: 0, weights: tf };
});

const idf = (t: string) => Math.log((N + 1) / ((df.get(t) ?? 0) + 0.5)) + 1;

for (const d of docs) {
  let sum = 0;
  for (const [t, c] of d.weights) {
    const v = c * idf(t);
    d.weights.set(t, v);
    sum += v * v;
  }
  d.norm = Math.sqrt(sum);
}

function cosine(query: string): { entry: KbEntry; score: number }[] {
  const qtf = new Map<string, number>();
  for (const t of tokenize(query)) qtf.set(t, (qtf.get(t) ?? 0) + 1);
  const q = new Map<string, number>();
  let qSum = 0;
  for (const [t, c] of qtf) {
    const v = c * idf(t);
    q.set(t, v);
    qSum += v * v;
  }
  const qNorm = Math.sqrt(qSum);
  if (qNorm === 0) return [];
  return docs
    .map((d) => {
      let dot = 0;
      for (const [t, v] of q) {
        const dv = d.weights.get(t);
        if (dv) dot += v * dv;
      }
      return { entry: d.entry, score: d.norm ? dot / (qNorm * d.norm) : 0 };
    })
    .filter((r) => r.score > 0)
    .sort((a, b) => b.score - a.score);
}

/** 旧关键词检索，作向量没命中时的兜底（签名和返回结构不变）。 */
function keywordFallback(text: string, limit: number): RelatedDoc[] {
  const lower = text.toLowerCase();
  return kb
    .map((entry) => {
      const score = entry.keywords.filter((k) => lower.includes(k.toLowerCase())).length;
      return { entry, score };
    })
    .filter(({ score }) => score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, limit)
    .map(({ entry, score }) => ({
      category: entry.category,
      id: entry.id,
      score,
      title: entry.title,
    }));
}

export function searchKnowledgeBase(text: string, limit = 3): RelatedDoc[] {
  const ranked = cosine(text);
  if (ranked.length > 0) {
    return ranked.slice(0, limit).map(({ entry, score }) => ({
      category: entry.category,
      id: entry.id,
      score: Math.round(score * 1000) / 1000,
      title: entry.title,
    }));
  }
  return keywordFallback(text, limit);
}