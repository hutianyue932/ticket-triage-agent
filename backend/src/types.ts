// types.ts — 全局类型定义文件
// 负责：定义整个后端共用的 TypeScript 类型（Category 分类、Priority 优先级、RelatedDoc、TriageResult 分诊结果结构），相当于数据结构的合同。
export type Category = "bug" | "feature" | "question" | "other";
export type Priority = "P0" | "P1" | "P2" | "P3";

export interface RelatedDoc {
  id: string;
  title: string;
  category: Category;
  score: number;
}

export interface TriageResult {
  assignee: string;
  category: Category;
  checklist: string[];
  priority: Priority;
  relatedDocs: RelatedDoc[];
  source: "mock" | "llm";
  steps: string[];
  summary: string;
  truncated: boolean;
  /** 模型实际调用过的工具名（按调用顺序去重），mock 模式下为空。 */
  toolCalls?: string[];
}

export interface TriageRequest {
  text: string;
}
