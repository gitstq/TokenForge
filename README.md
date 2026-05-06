<div align="center">

# ⚡ TokenForge

**Lightweight LLM Token Intelligent Optimization Engine CLI**
**轻量级LLM Token智能优化引擎CLI工具**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/Platform-Cross--Platform-orange.svg)]()

[🌐 简体中文](#简体中文) | [繁體中文](#繁體中文) | [English](#english)

---

<p>
<img src="https://img.shields.io/badge/Token_Reduction-30%25~60%25-green" />
<img src="https://img.shields.io/badge/Models_Supported-12+-blue" />
<img src="https://img.shields.io/badge/Compression_Strategies-3-purple" />
<img src="https://img.shields.io/badge/Output_Formats-3-yellow" />
</p>

</div>

---

<a id="简体中文"></a>

## 🎉 项目介绍

**TokenForge** 是一款轻量级的LLM Token智能优化引擎CLI工具，专为AI编码助手用户设计。它能智能分析文本内容，自动识别可优化的部分（重复行、ANSI转义码、冗余注释、空白行等），并通过多种压缩策略显著减少Token消耗，帮助你**节省30%~60%的API调用成本**。

### 💡 灵感来源

在使用Claude Code、Cursor、Copilot等AI编码助手时，命令输出的Token消耗是开发者最大的成本痛点之一。TokenForge参考了这一痛点，通过独立自研的纯Python实现，提供了零依赖、跨平台的Token优化解决方案。

### ✨ 自研差异化亮点

- 🔧 **纯Python实现** — 零外部依赖，跨平台开箱即用，无需编译
- 📊 **智能内容分析** — 自动识别代码、日志、文档等不同内容类型
- 💰 **多模型成本估算** — 支持GPT-4、Claude 3.5、Gemini、DeepSeek等12+模型
- 🗜️ **三档压缩策略** — 保守/均衡/激进，适配不同场景需求
- 📈 **实时使用仪表盘** — 追踪Token用量趋势与成本分析
- 📝 **多格式输出** — 支持终端、JSON、Markdown三种报告格式

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智能内容分析** | 自动识别内容类型（代码/日志/文档/数据），提供精准优化建议 |
| 🗜️ **多策略压缩** | 7种压缩器组合为3种策略，覆盖从保守到激进的全场景需求 |
| 💰 **多模型成本估算** | 支持12+主流LLM模型的Token计费与成本预估 |
| 📊 **使用仪表盘** | 历史操作追踪，日/周级Token用量统计与趋势分析 |
| 🏁 **压缩基准测试** | 一键对比不同策略的压缩效果与性能表现 |
| 👁️ **实时监控模式** | 监控stdin输入，自动优化Token使用 |
| 📏 **自定义规则** | YAML驱动的压缩规则，灵活定制优化行为 |
| 🌍 **零依赖** | 纯Python标准库实现，Python 3.8+即可运行 |

---

## 🚀 快速开始

### 环境要求

- **Python** 3.8 或更高版本
- 无需任何外部依赖

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/TokenForge.git
cd TokenForge

# 安装（开发模式）
pip install -e .
```

### 快速使用

```bash
# 分析文件的Token使用情况
tokenforge analyze -f output.txt

# 压缩文件内容
tokenforge compress -f output.txt -o compressed.txt

# 使用激进策略压缩
tokenforge compress -f large_log.txt --strategy aggressive

# 估算多模型成本
tokenforge estimate -f code.py --all-models

# 基准测试对比
tokenforge benchmark -f big_file.txt

# 查看使用仪表盘
tokenforge dashboard --days 30

# 管理配置
tokenforge config show
```

---

## 📖 详细使用指南

### 1. 🔍 分析命令（analyze）

分析文本内容的Token使用情况和优化机会：

```bash
# 分析文件
tokenforge analyze -f output.txt

# 分析文本
tokenforge analyze -t "your text content here"

# 使用自定义规则
tokenforge analyze -f output.txt --rules ./rules/custom.yaml

# 输出JSON格式报告
tokenforge analyze -f output.txt --format json -o report.json

# 输出Markdown格式报告
tokenforge analyze -f output.txt --format markdown -o report.md

# 指定目标模型
tokenforge analyze -f output.txt --model claude-3.5-sonnet

# 详细输出
tokenforge analyze -f output.txt -v
```

### 2. 🗜️ 压缩命令（compress）

压缩文本内容以减少Token消耗：

```bash
# 基础压缩
tokenforge compress -f input.txt -o output.txt

# 指定压缩策略
tokenforge compress -f input.txt --strategy aggressive

# 限制最大Token数
tokenforge compress -f input.txt --max-tokens 50000

# 保留特定模式
tokenforge compress -f input.txt --preserve-patterns "https?://\S+" "def\s+\w+"

# 管道使用
cat large_file.txt | tokenforge compress --strategy balanced
```

**压缩策略对比：**

| 策略 | 移除注释 | 移除空白行 | 去重 | 截断长行 | 语义分组 | 适用场景 |
|------|---------|-----------|------|---------|---------|---------|
| 🟢 保守 | ❌ | ❌ | ✅ | ❌ | ❌ | 保留原始格式 |
| 🟡 均衡 | ✅ | ✅ | ✅ | ❌ | ✅ | 日常使用（推荐） |
| 🔴 激进 | ✅ | ✅ | ✅ | ✅ | ✅ | 最大程度压缩 |

### 3. 💰 估算命令（estimate）

估算文本在不同LLM模型上的Token成本：

```bash
# 单模型估算
tokenforge estimate -f code.py --model gpt-4

# 全模型对比
tokenforge estimate -f code.py --all-models

# 管道使用
echo "your text" | tokenforge estimate --all-models
```

### 4. 📊 仪表盘命令（dashboard）

查看Token使用统计：

```bash
# 最近7天
tokenforge dashboard

# 最近30天
tokenforge dashboard --days 30

# JSON格式
tokenforge dashboard --format json
```

### 5. 🏁 基准测试命令（benchmark）

对比不同压缩策略的效果：

```bash
tokenforge benchmark -f large_file.txt
```

### 6. ⚙️ 配置命令（config）

管理TokenForge配置：

```bash
# 查看配置
tokenforge config show

# 查看配置路径
tokenforge config path

# 重置配置
tokenforge config reset
```

### 7. 👁️ 监控命令（watch）

实时监控并优化Token使用：

```bash
# 监控stdin
tokenforge watch --source stdin --strategy balanced
```

---

## 💡 设计思路与迭代规划

### 设计理念

TokenForge遵循以下核心设计原则：

1. **零依赖** — 纯Python标准库实现，避免任何第三方依赖带来的兼容性问题
2. **智能优先** — 通过内容类型检测和模式识别，自动选择最优压缩策略
3. **渐进式压缩** — 三档策略让用户在信息保留和Token节省之间灵活权衡
4. **透明可控** — 所有压缩操作都有详细的统计报告，用户完全掌控优化过程

### 技术选型

- **语言**: Python 3.8+（最大兼容性）
- **架构**: 模块化管道设计，压缩器可独立使用也可组合
- **配置**: JSON格式，支持YAML规则文件
- **输出**: 终端彩色输出 + JSON + Markdown三种格式

### 后续迭代计划

- [ ] 🔄 ** Claude Code / Cursor 集成** — 作为钩子自动优化命令输出
- [ ] 📊 **团队级仪表盘** — 多用户Token配额管理与告警
- [ ] 🔌 **插件系统** — 支持自定义压缩器和分析器
- [ ] 🌐 **Web界面** — 可视化Token使用分析面板
- [ ] 📦 **pip发布** — 支持pip install tokenforge直接安装

---

## 📦 打包与部署指南

### 作为Python包安装

```bash
# 从源码安装
git clone https://github.com/gitstq/TokenForge.git
cd TokenForge
pip install -e .
```

### 作为独立脚本使用

```bash
# 直接运行（无需安装）
git clone https://github.com/gitstq/TokenForge.git
cd TokenForge
PYTHONPATH=src python -m tokenforge [command]
```

### 兼容环境

| 环境 | 版本要求 |
|------|---------|
| Python | 3.8+ |
| 操作系统 | Linux / macOS / Windows |
| 架构 | x86_64 / ARM64 |

---

## 🤝 贡献指南

欢迎社区贡献！请遵循以下规范：

### 提交规范

使用Angular提交规范：

```
feat: 新增XXX功能
fix: 修复XXX问题
docs: 更新XXX文档
refactor: 重构XXX模块
test: 新增XXX测试
chore: 更新XXX配置
```

### Issue反馈

- 使用清晰的标题描述问题
- 附上复现步骤和环境信息
- 提供期望行为与实际行为的对比

### PR流程

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 发起Pull Request

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

<div align="center">

**Made with ⚡ by TokenForge Team**

[⬆ 回到顶部](#tokenforge)

</div>

---

<a id="繁體中文"></a>

## 🎉 專案介紹

**TokenForge** 是一款輕量級的LLM Token智慧優化引擎CLI工具，專為AI編碼助手使用者設計。它能智慧分析文字內容，自動識別可優化的部分（重複行、ANSI轉義碼、冗餘註釋、空白行等），並透過多種壓縮策略顯著減少Token消耗，幫助你**節省30%~60%的API呼叫成本**。

### 💡 靈感來源

在使用Claude Code、Cursor、Copilot等AI編碼助手時，命令輸出的Token消耗是開發者最大的成本痛點之一。TokenForge參考了這一痛點，透過獨立自研的純Python實現，提供了零依賴、跨平台的Token優化解決方案。

### ✨ 自研差異化亮點

- 🔧 **純Python實現** — 零外部依賴，跨平台開箱即用，無需編譯
- 📊 **智慧內容分析** — 自動識別程式碼、日誌、文件等不同內容類型
- 💰 **多模型成本估算** — 支援GPT-4、Claude 3.5、Gemini、DeepSeek等12+模型
- 🗜️ **三檔壓縮策略** — 保守/均衡/激進，適配不同場景需求
- 📈 **即時使用儀表板** — 追蹤Token用量趨勢與成本分析
- 📝 **多格式輸出** — 支援終端、JSON、Markdown三種報告格式

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智慧內容分析** | 自動識別內容類型（程式碼/日誌/文件/資料），提供精準優化建議 |
| 🗜️ **多策略壓縮** | 7種壓縮器組合為3種策略，涵蓋從保守到激進的全場景需求 |
| 💰 **多模型成本估算** | 支援12+主流LLM模型的Token計費與成本預估 |
| 📊 **使用儀表板** | 歷史操作追蹤，日/週級Token用量統計與趨勢分析 |
| 🏁 **壓縮基準測試** | 一鍵對比不同策略的壓縮效果與效能表現 |
| 👁️ **即時監控模式** | 監控stdin輸入，自動優化Token使用 |
| 📏 **自訂規則** | YAML驅動的壓縮規則，靈活客製化優化行為 |
| 🌍 **零依賴** | 純Python標準庫實現，Python 3.8+即可運行 |

---

## 🚀 快速開始

### 環境要求

- **Python** 3.8 或更高版本
- 無需任何外部依賴

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/TokenForge.git
cd TokenForge

# 安裝（開發模式）
pip install -e .
```

### 快速使用

```bash
# 分析檔案的Token使用情況
tokenforge analyze -f output.txt

# 壓縮檔案內容
tokenforge compress -f output.txt -o compressed.txt

# 使用激進策略壓縮
tokenforge compress -f large_log.txt --strategy aggressive

# 估算多模型成本
tokenforge estimate -f code.py --all-models

# 基準測試對比
tokenforge benchmark -f big_file.txt

# 查看使用儀表板
tokenforge dashboard --days 30

# 管理設定
tokenforge config show
```

---

## 📖 詳細使用指南

### 1. 🔍 分析指令（analyze）

分析文字內容的Token使用情況和優化機會：

```bash
# 分析檔案
tokenforge analyze -f output.txt

# 分析文字
tokenforge analyze -t "your text content here"

# 使用自訂規則
tokenforge analyze -f output.txt --rules ./rules/custom.yaml

# 輸出JSON格式報告
tokenforge analyze -f output.txt --format json -o report.json

# 輸出Markdown格式報告
tokenforge analyze -f output.txt --format markdown -o report.md
```

### 2. 🗜️ 壓縮指令（compress）

壓縮文字內容以減少Token消耗：

```bash
# 基礎壓縮
tokenforge compress -f input.txt -o output.txt

# 指定壓縮策略
tokenforge compress -f input.txt --strategy aggressive

# 限制最大Token數
tokenforge compress -f input.txt --max-tokens 50000

# 管道使用
cat large_file.txt | tokenforge compress --strategy balanced
```

**壓縮策略對比：**

| 策略 | 移除註釋 | 移除空白行 | 去重 | 截斷長行 | 語義分組 | 適用場景 |
|------|---------|-----------|------|---------|---------|---------|
| 🟢 保守 | ❌ | ❌ | ✅ | ❌ | ❌ | 保留原始格式 |
| 🟡 均衡 | ✅ | ✅ | ✅ | ❌ | ✅ | 日常使用（推薦） |
| 🔴 激進 | ✅ | ✅ | ✅ | ✅ | ✅ | 最大程度壓縮 |

### 3. 💰 估算指令（estimate）

估算文字在不同LLM模型上的Token成本：

```bash
# 單模型估算
tokenforge estimate -f code.py --model gpt-4

# 全模型對比
tokenforge estimate -f code.py --all-models
```

### 4. 📊 儀表板指令（dashboard）

查看Token使用統計：

```bash
# 最近7天
tokenforge dashboard

# 最近30天
tokenforge dashboard --days 30
```

### 5. 🏁 基準測試指令（benchmark）

對比不同壓縮策略的效果：

```bash
tokenforge benchmark -f large_file.txt
```

---

## 💡 設計思路與迭代規劃

### 設計理念

TokenForge遵循以下核心設計原則：

1. **零依賴** — 純Python標準庫實現，避免任何第三方依賴帶來的相容性問題
2. **智慧優先** — 透過內容類型偵測和模式識別，自動選擇最優壓縮策略
3. **漸進式壓縮** — 三檔策略讓使用者在資訊保留和Token節省之間靈活權衡
4. **透明可控** — 所有壓縮操作都有詳細的統計報告，使用者完全掌控優化過程

### 後續迭代計劃

- [ ] 🔄 Claude Code / Cursor 整合 — 作為鉤子自動優化命令輸出
- [ ] 📊 團隊級儀表板 — 多使用者Token配額管理與告警
- [ ] 🔌 外掛系統 — 支援自訂壓縮器和分析器
- [ ] 🌐 Web介面 — 可視化Token使用分析面板
- [ ] 📦 pip發布 — 支援pip install tokenforge直接安裝

---

## 📦 打包與部署指南

### 作為Python套件安裝

```bash
git clone https://github.com/gitstq/TokenForge.git
cd TokenForge
pip install -e .
```

### 作為獨立腳本使用

```bash
git clone https://github.com/gitstq/TokenForge.git
cd TokenForge
PYTHONPATH=src python -m tokenforge [command]
```

### 相容環境

| 環境 | 版本要求 |
|------|---------|
| Python | 3.8+ |
| 作業系統 | Linux / macOS / Windows |
| 架構 | x86_64 / ARM64 |

---

## 🤝 貢獻指南

歡迎社群貢獻！請遵循以下規範：

### 提交規範

```
feat: 新增XXX功能
fix: 修復XXX問題
docs: 更新XXX文件
refactor: 重構XXX模組
test: 新增XXX測試
chore: 更新XXX設定
```

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<div align="center">

**Made with ⚡ by TokenForge Team**

[⬆ 回到頂部](#tokenforge)

</div>

---

<a id="english"></a>

## 🎉 Introduction

**TokenForge** is a lightweight LLM Token Intelligent Optimization Engine CLI tool, designed specifically for AI coding assistant users. It intelligently analyzes text content, automatically identifies optimizable parts (duplicate lines, ANSI escape codes, redundant comments, blank lines, etc.), and significantly reduces token consumption through multiple compression strategies, helping you **save 30%~60% on API costs**.

### 💡 Inspiration

When using AI coding assistants like Claude Code, Cursor, and Copilot, token consumption from command output is one of the biggest cost pain points for developers. TokenForge addresses this pain point through an independently developed pure Python implementation, providing a zero-dependency, cross-platform token optimization solution.

### ✨ Differentiation Highlights

- 🔧 **Pure Python** — Zero external dependencies, cross-platform out of the box, no compilation needed
- 📊 **Smart Content Analysis** — Automatically identifies code, logs, docs, and other content types
- 💰 **Multi-Model Cost Estimation** — Supports 12+ models including GPT-4, Claude 3.5, Gemini, DeepSeek
- 🗜️ **Three Compression Strategies** — Conservative / Balanced / Aggressive for different scenarios
- 📈 **Real-time Dashboard** — Track token usage trends and cost analysis
- 📝 **Multi-Format Output** — Terminal, JSON, and Markdown report formats

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔍 **Smart Content Analysis** | Auto-detect content type (code/log/docs/data) with precise optimization suggestions |
| 🗜️ **Multi-Strategy Compression** | 7 compressors combined into 3 strategies covering all scenarios |
| 💰 **Multi-Model Cost Estimation** | Token billing and cost estimation for 12+ mainstream LLM models |
| 📊 **Usage Dashboard** | Historical operation tracking with daily/weekly token usage statistics |
| 🏁 **Compression Benchmark** | One-click comparison of different strategies' effectiveness and performance |
| 👁️ **Real-time Watch Mode** | Monitor stdin input and auto-optimize token usage |
| 📏 **Custom Rules** | YAML-driven compression rules for flexible customization |
| 🌍 **Zero Dependencies** | Pure Python standard library, runs on Python 3.8+ |

---

## 🚀 Quick Start

### Requirements

- **Python** 3.8 or higher
- No external dependencies required

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/TokenForge.git
cd TokenForge

# Install (development mode)
pip install -e .
```

### Quick Usage

```bash
# Analyze token usage of a file
tokenforge analyze -f output.txt

# Compress file content
tokenforge compress -f output.txt -o compressed.txt

# Use aggressive compression
tokenforge compress -f large_log.txt --strategy aggressive

# Estimate costs across all models
tokenforge estimate -f code.py --all-models

# Benchmark compression strategies
tokenforge benchmark -f big_file.txt

# View usage dashboard
tokenforge dashboard --days 30

# Manage configuration
tokenforge config show
```

---

## 📖 Detailed Usage Guide

### 1. 🔍 Analyze Command

Analyze text content for token usage and optimization opportunities:

```bash
# Analyze a file
tokenforge analyze -f output.txt

# Analyze text directly
tokenforge analyze -t "your text content here"

# Use custom rules
tokenforge analyze -f output.txt --rules ./rules/custom.yaml

# Output as JSON report
tokenforge analyze -f output.txt --format json -o report.json

# Output as Markdown report
tokenforge analyze -f output.txt --format markdown -o report.md

# Specify target model
tokenforge analyze -f output.txt --model claude-3.5-sonnet

# Verbose output
tokenforge analyze -f output.txt -v
```

### 2. 🗜️ Compress Command

Compress text content to reduce token consumption:

```bash
# Basic compression
tokenforge compress -f input.txt -o output.txt

# Specify compression strategy
tokenforge compress -f input.txt --strategy aggressive

# Limit maximum tokens
tokenforge compress -f input.txt --max-tokens 50000

# Preserve specific patterns
tokenforge compress -f input.txt --preserve-patterns "https?://\S+" "def\s+\w+"

# Pipe usage
cat large_file.txt | tokenforge compress --strategy balanced
```

**Compression Strategy Comparison:**

| Strategy | Remove Comments | Remove Blanks | Dedup | Truncate Lines | Semantic Group | Best For |
|----------|:-:|:-:|:-:|:-:|:-:|---------|
| 🟢 Conservative | ❌ | ❌ | ✅ | ❌ | ❌ | Preserving original format |
| 🟡 Balanced | ✅ | ✅ | ✅ | ❌ | ✅ | Daily use (Recommended) |
| 🔴 Aggressive | ✅ | ✅ | ✅ | ✅ | ✅ | Maximum compression |

### 3. 💰 Estimate Command

Estimate token costs across different LLM models:

```bash
# Single model estimation
tokenforge estimate -f code.py --model gpt-4

# Compare all models
tokenforge estimate -f code.py --all-models

# Pipe usage
echo "your text" | tokenforge estimate --all-models
```

### 4. 📊 Dashboard Command

View token usage statistics:

```bash
# Last 7 days
tokenforge dashboard

# Last 30 days
tokenforge dashboard --days 30

# JSON format
tokenforge dashboard --format json
```

### 5. 🏁 Benchmark Command

Compare different compression strategies:

```bash
tokenforge benchmark -f large_file.txt
```

### 6. ⚙️ Config Command

Manage TokenForge configuration:

```bash
# Show configuration
tokenforge config show

# Show config path
tokenforge config path

# Reset configuration
tokenforge config reset
```

### 7. 👁️ Watch Command

Real-time monitoring and optimization:

```bash
# Monitor stdin
tokenforge watch --source stdin --strategy balanced
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

TokenForge follows these core design principles:

1. **Zero Dependencies** — Pure Python standard library implementation, avoiding compatibility issues
2. **Intelligence First** — Auto-select optimal compression strategy via content type detection
3. **Progressive Compression** — Three strategy tiers for flexible trade-offs between info retention and token savings
4. **Transparency** — Detailed statistics for all operations, giving users full control

### Roadmap

- [ ] 🔄 **Claude Code / Cursor Integration** — Auto-optimize command output as a hook
- [ ] 📊 **Team Dashboard** — Multi-user token quota management and alerts
- [ ] 🔌 **Plugin System** — Support custom compressors and analyzers
- [ ] 🌐 **Web Interface** — Visual token usage analysis panel
- [ ] 📦 **pip Release** — Support `pip install tokenforge` direct installation

---

## 📦 Packaging & Deployment

### Install as Python Package

```bash
git clone https://github.com/gitstq/TokenForge.git
cd TokenForge
pip install -e .
```

### Use as Standalone Script

```bash
git clone https://github.com/gitstq/TokenForge.git
cd TokenForge
PYTHONPATH=src python -m tokenforge [command]
```

### Compatible Environments

| Environment | Requirements |
|-------------|-------------|
| Python | 3.8+ |
| OS | Linux / macOS / Windows |
| Architecture | x86_64 / ARM64 |

---

## 🤝 Contributing

Community contributions are welcome! Please follow these guidelines:

### Commit Convention

```
feat: add XXX feature
fix: fix XXX issue
docs: update XXX documentation
refactor: refactor XXX module
test: add XXX test
chore: update XXX configuration
```

### Issue Reporting

- Use a clear title to describe the issue
- Include reproduction steps and environment info
- Provide expected vs actual behavior comparison

### PR Process

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'feat: add amazing feature'`)
4. Push the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

**Made with ⚡ by TokenForge Team**

[⬆ Back to Top](#tokenforge)

</div>
