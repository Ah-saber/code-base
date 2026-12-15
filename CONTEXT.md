---
updated: "2026-12-15"
timezone: "Asia/Shanghai"
---

# CONTEXT.md — code-base 领域术语与研究目的

本文件随研究推进增量维护：仅记录已明确的概念、研究目的与边界，不预写未经论证的方案。

## Research purpose

研究基于可执行物理代码与生成模型解耦的热红外（TIR）视频生成与编辑方法：由可执行代码显式计算几何、运动、传热演化、辐射传输与反射关系，由生成模型负责将物理状态映射为具有真实红外相机纹理与噪声特征的观测视频，同时保持原有物理演化规律不被破坏。

当前阶段处于选题细化、数据准备与方法设计阶段，具体实验预算与产物随 `.scratch/<plan-name>/` 计划记录。

## Core Concepts

### 带温度的红外数据（标定辐射 TIR 数据）
- **Definition**：逐像素提供物理温度值（摄氏度或开尔文），或提供完整辐射标定参数以换算为绝对表观温度的热红外图像或视频数据。
- **Boundaries**：与两类数据区分——(1) 关闭 AGC 但未标定温度换算系数的 14/16-bit 原始传感器计数；(2) 经 AGC 压缩或伪彩映射的 8-bit 相对灰度数据。单波段热像仪的标定温度是在假设发射率与环境反射温下的表观辐射温度，不等同于物体真实热力学温度。
- **Code mapping**：`data`、`code`。

### 物理状态与成像外观解耦
- **Definition**：将红外视频形成过程划分为两部分——由可执行物理代码确定的宏观物理演化（几何轮廓、温度场、发射率与反射），以及由生成模型合成的真实相机外观（表面微观纹理、环境杂波与传感器噪声）。
- **Boundaries**：区别于端到端从文本或可见光直接预测红外像素的黑盒映射。
- **Code mapping**：`code`。

## Term Mapping

| Domain Term | English | Code Naming |
|---|---|---|
| 带温度的红外数据 | Radiometric / temperature-calibrated TIR data | radiometric_tir |
| 表观辐射温度 | Apparent radiometric temperature | temp_c / temp_k |
| 原始辐射计数 | Uncalibrated raw digital number (DN) | raw_dn |
| 自动增益控制 | Automatic Gain Control | agc |

## 约定

- 讨论与汇报沿用已约定的术语，禁止自行改名、缩写或编造未约定词汇。
- 引入新概念或修改既定设计决策时，同步更新本文件或在 `docs/adr/` 记录 ADR。
