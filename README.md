# 天奇AI命理师 (Tianqi AI Astrologer)

本项目是一个以大语言模型（LLM）为核心的现代AI命理分析与案例沉淀系统。项目采用**“历法计算（精准规则） + 命理分析（LLM驱动） + 案例与反馈存档”**的闭环架构，建立起真实反馈驱动的智能命理分析体系。

项目第一阶段（P0）基于 **Python全栈后台原型**，搭配 **Streamlit 管理后台** 与 **SQLite 本地存储**，保障极低的技术复杂度，方便快速迭代命理分析核心闭环。

---

## 一、 项目核心目录结构

```text
ai_astrologer/
├── README.md                         # 本说明文件
├── requirements.txt                  # 依赖声明文件 (Streamlit, Pydantic, SQLAlchemy 等)
├── .env.example                      # 环境变量模板
├── main.py                           # 应用启动导航入口
├── docs/                             # 核心设计与规范文档 (8个)
│   ├── 01_AI命理师产品定位.md
│   ├── 02_AI命理师功能需求文档.md
│   ├── 03_AI命理师系统架构与排盘分离设计.md # 【已更新】反映 Python/Streamlit 选型
│   ├── 04_AI分析提示词规范.md
│   ├── 05_案例反馈字段与数据库设计.md       # 【已更新】包含数据质量与隐私控制列
│   ├── 06_项目当前状态.md                 # 【已更新】用于开发同步
│   ├── 07_验收标准.md
│   └── 08_商业闭环与运营方案.md
├── prompts/                          # 提示词库
│   ├── bazi_analysis_v1.md           # 八字深度分析核心提示词
│   ├── feedback_collection_v1.md     # 反馈结构化提取提示词
│   └── correction_summary_v1.md      # 命理师纠偏提炼提示词
├── diagrams/                         # 设计图合集
│   └── diagrams.md                   # 流程图、架构图、ER图、报告结构图 (Mermaid)
├── data/                             # 数据存储与模板
│   ├── seed_cases.json               # 20个标准测试案例（case_source='mock'）
│   ├── astrologer.db                 # 初始化后的本地 SQLite 数据库文件
│   └── cases_export.csv              # 一键导出的 Google Sheets 兼容 CSV
├── scripts/                          # 运维辅助脚本
│   └── db_helper.py                  # 数据库管理辅助工具 (SQL schema 与 load/export 逻辑)
└── src/                              # 业务源码
    ├── core/                         # 基础配置 (config.py, database.py, logging.py)
    ├── models/                       # SQLAlchemy 数据表模型 (case.py, chart.py, report.py, feedback.py)
    ├── bazi/                         # 历法换算与真太阳时计算 (engine.py, solar_time.py)
    ├── llm/                          # 大模型 API 封装客户端与生成逻辑 (client.py)
    ├── services/                     # 增删改查服务层占位
    ├── cli/                          # 命令行交互工具占位
    └── app/                          # Streamlit 管理后台页面 (streamlit_app.py)
```

---

## 二、 快速上手与操作指令

### 1. 准备环境变量与安装依赖
```bash
pip install -r requirements.txt
cp .env.example .env
```

### 2. 初始化数据库与导入种子数据
创建 SQLite 数据库、创建表结构，并将 20 个已标注数据质量的测试样本一键导入：
```bash
python scripts/db_helper.py init
python scripts/db_helper.py load
```

### 3. 启动 Streamlit 本地管理后台
打开天奇专属的命理师工作台：
```bash
streamlit run src/app/streamlit_app.py
```
*启动后将在浏览器中自动弹出可视化管理后台，支持查看案例、模拟排盘、录入反馈、人工修正批注及一键导出 CSV。*

### 4. 导出 CSV 备份
关联打平所有表结构并导出为 CSV（Google Sheets 兼容）：
```bash
python scripts/db_helper.py export data/cases_export.csv
```

---

## 三、 禁止事项 (Red Lines)
- ❌ **禁止让 LLM 计算排盘**：历法转换与干支计算**必须由标准计算库在后端执行**，LLM 仅接受排盘好的文本/JSON 进行逻辑推理解析，严防大模型产生算命时间及盘口幻觉。
- ❌ **禁止在 P0 阶段开发 Web 前端 UI**：第一阶段完全基于本地 CLI 命令行或 Streamlit 脚本，快速验证商业与命理闭环。
- ❌ **禁止直接对接 Google Sheets API**：数据一律存在本地 SQLite 中，需要分析时通过脚本导出 CSV 作为平替，降低系统鉴权与网络依赖性。
- ❌ **禁止混淆八字与紫微斗数的排盘**：P0 阶段强聚焦**八字（Bazi）**，紫微斗数及合参顺延至 P1 阶段。
