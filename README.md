# code-base

基于可执行物理代码与生成模型解耦的热红外（TIR）视频生成与编辑研究项目。

## 目录结构

```text
code/          # 项目源代码
data/          # 数据集（仅通过 .gitkeep 追踪目录存在，内容不入 Git）
weights/       # 模型权重（仅通过 .gitkeep 追踪目录存在，内容不入 Git）
results/       # 实验结果（仅通过 .gitkeep 追踪目录存在，内容不入 Git）
logs/          # 运行日志（仅通过 .gitkeep 追踪目录存在，内容不入 Git）
refs/          # 外部参考实现纯文件副本，不含嵌套 .git（仅追踪目录存在）
docs/
  adr/         # 架构决策记录（纳入 Git）
  handoff/     # 项目归档与交接记录（纳入 Git）
  agents/      # 本地 Agent 配置与服务器环境记录（不入 Git）
.scratch/      # 计划与工作文件（不入 Git）
CONTEXT.md     # 研究目的与领域术语表
```
