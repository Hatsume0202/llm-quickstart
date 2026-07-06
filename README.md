# 🦙 LLM Quickstart

> 一键体验热门本地大模型项目 | One-click setup and run for popular LLM projects

[![Python](https://img.shields.io/badge/Python-3.8+-00d4ff?style=flat&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-00d4ff?style=flat)](LICENSE)
[![GitHub Pages](https://img.shields.io/badge/GitHub-Pages-00d4ff?style=flat&logo=github&logoColor=white)](https://hatsume0202.github.io/llm-quickstart)

---

## ✨ 功能特性

- **📋 内置热门项目** - 收录8个2026年热门本地LLM项目，涵盖推理框架、AI Agent、Web界面等类别
- **🔍 智能环境检测** - 自动检测 CUDA、内存、Python 版本、操作系统，智能推荐适配项目
- **🚀 一键启动体验** - 一条命令完成环境检测 → 项目克隆 → 依赖安装 → 启动运行
- **🌐 Web 管理界面** - 内置 Web 仪表盘，可视化查看项目状态、系统资源、运行日志
- **📦 零配置上手** - 安装即用，无需繁琐的配置流程

## 📥 安装

```bash
# 方式一：pip 安装
pip install llm-quickstart

# 方式二：源码安装
git clone https://github.com/Hatsume0202/llm-quickstart.git
cd llm-quickstart
bash install.sh
```

## 🎯 快速使用

```bash
# 检测系统环境
llm-quickstart detect

# 列出所有支持的项目
llm-quickstart list

# 查看项目详情
llm-quickstart info vllm-desktop

# 一键体验（检测+安装+启动+预览）
llm-quickstart quick vllm-desktop

# 启动 Web 管理界面
llm-quickstart web

# 查看运行状态
llm-quickstart status
```

## 📋 支持项目

| 项目 | 类别 | ⭐ Stars | 最低内存 | CUDA |
|------|------|---------|---------|------|
| LocalLLM-Runtime | 推理框架 | 28k+ | 8GB | ✅ |
| OpenDevin-Next | AI Agent | 45k+ | 16GB | ✅ |
| Ollama-Lite | 推理框架 | 12k+ | 4GB | ❌ |
| Llama.cpp-WebUI | Web界面 | 35k+ | 8GB | ✅ |
| LocalRAG-Server | RAG | 18k+ | 8GB | ✅ |
| MLX-Models-Hub | 推理框架 | 22k+ | 8GB | ❌(MPS) |
| vLLM-Desktop | 推理引擎 | 55k+ | 16GB | ✅ |
| TextGen-WebUI | Web界面 | 62k+ | 8GB | ✅ |

## 🏗️ 项目架构

![架构图](docs/architecture.png)

## 📊 项目对比

![对比图](docs/comparison.png)

## 📝 命令列表

| 命令 | 说明 |
|------|------|
| `llm-quickstart list` | 列出所有支持的项目 |
| `llm-quickstart info <project>` | 查看项目详情 |
| `llm-quickstart detect` | 检测系统环境 |
| `llm-quickstart install <project>` | 安装项目 |
| `llm-quickstart run <project>` | 启动项目 |
| `llm-quickstart stop <project>` | 停止项目 |
| `llm-quickstart status [project]` | 查看运行状态 |
| `llm-quickstart logs <project>` | 查看项目日志 |
| `llm-quickstart web` | 启动 Web 预览界面 |
| `llm-quickstart quick <project>` | 一键体验 |

## 🔧 技术栈

- **Python** - 核心开发语言
- **Click** - CLI 框架
- **Rich** - 终端美化输出
- **psutil** - 系统信息检测
- **http.server** - 内置 Web 服务器

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE)

## 🌐 相关链接

- [GitHub 仓库](https://github.com/Hatsume0202/llm-quickstart)
- [Demo 网站](https://hatsume0202.github.io/llm-quickstart)
- [PyPI 包](https://pypi.org/project/llm-quickstart/) (待发布)
