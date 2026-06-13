# AI 命理师项目设计图合集

本文件汇集了本项目的四张核心设计图，使用 Mermaid 格式进行声明渲染，便于前端查看与开发人员理解。

---

## 1. 产品闭环总流程图
本图描述了从用户输入，到排盘、LLM生成、用户反馈，最后通过人工复盘优化 Prompt 形成闭环的完整过程。

```mermaid
graph TD
    A["用户输入公历出生时间与地点"] --> B["换算经度与真太阳时"]
    B --> C["排盘算法引擎生成精密干支盘"]
    C --> D["拼装排盘上下文与Prompt模板"]
    D --> E["LLM命理深度分析生成报告"]
    E --> F["用户查看报告并提交反馈"]
    F --> G["案例入库 (本地 SQLite)"]
    G --> H["命理师 (天奇) 抽检案例与人工修正"]
    H --> I["提炼通用命理规律并存入经验表"]
    I --> J["优化 Prompt 提示词与大语言模型策略"]
    J --> D
```

---

## 2. 系统架构图
本图体现了“排盘引擎（精密规则）”与“分析引擎（LLM）”的完全分离，以及本地 SQLite 与 Google Sheets 通过 CSV 同步的轻量级整合设计。

```mermaid
graph TB
    subgraph "前端界面层 (CLI / P1/P2 管理后台)"
        UI["命盘输入与分析报告展示界面"]
        FB["用户反馈与人工修正输入表单"]
    end

    subgraph "核心业务逻辑层"
        InputParser["输入解析与真太阳时计算 (平太阳时 -> 真太阳时)"]
        BaziEngine["精密排盘引擎 (lunar-javascript 历法转换)"]
        PromptBuilder["Prompt与上下文组装器 (Bazi JSON -> Markdown Context)"]
    end

    subgraph "数据与AI集成层"
        LLMClient["LLM 客户端 API (Gemini/DeepSeek/GPT-4o)"]
        SQLiteDB[("SQLite 本地数据库")]
        CSVTool["CSV 导入导出引擎"]
    end

    subgraph "协同分析平台"
        Sheets[("Google Sheets / Excel 案例库")]
    end

    UI --> InputParser
    InputParser --> BaziEngine
    BaziEngine --> PromptBuilder
    PromptBuilder --> LLMClient
    LLMClient --> UI
    FB --> SQLiteDB
    BaziEngine -- "存储命盘数据" --> SQLiteDB
    LLMClient -- "存储原始AI报告" --> SQLiteDB
    SQLiteDB <--> CSVTool
    CSVTool <--> Sheets
```

---

## 3. 数据表关系图 (ER Diagram)
描述了本地 SQLite 数据库中六张核心表的物理结构、字段类型以及主外键关联。

```mermaid
erDiagram
    cases ||--|| charts : "has"
    cases ||--o{ ai_reports : "generates"
    ai_reports ||--o| feedbacks : "collects"
    cases ||--o{ corrections : "notes"
    ai_reports ||--o{ corrections : "corrects"
    corrections ||--o{ insights : "inspires"

    cases {
        string case_id PK
        string nickname
        string gender
        string birth_time_raw
        string birth_place
        float longitude
        string birth_time_solar
        int is_paid
        float fee_amount
        timestamp created_at
    }
    charts {
        string chart_id PK
        string case_id FK
        string bazi_year
        string bazi_month
        string bazi_day
        string bazi_hour
        string day_master_strength
        string useful_deity
        string raw_chart_json
    }
    ai_reports {
        string report_id PK
        string case_id FK
        string model_name
        string prompt_version
        string raw_analysis
        int tokens_used
        timestamp created_at
    }
    feedbacks {
        string feedback_id PK
        string report_id FK
        int rating_character
        int rating_career
        int rating_wealth
        int rating_love
        int rating_health
        string user_comment
        timestamp created_at
    }
    corrections {
        string correction_id PK
        string case_id FK
        string report_id FK
        string practitioner_notes
        string corrected_rating_character
        string corrected_rating_career
        string corrected_rating_wealth
        string corrected_rating_love
        string accuracy_evaluation
        timestamp created_at
    }
    insights {
        string insight_id PK
        string tags
        string pattern_description
        string llm_deviation_notes
        string rules_for_prompt
        timestamp created_at
    }
```

---

## 4. AI 分析报告结构图
展示了最终呈献给用户的 Markdown 分析报告的模块组织方式，突出尾部的用户反馈闭环入口。

```mermaid
graph TD
    Report["AI 命理深度分析报告"]
    Report --> Sec1["一、 命盘结构与喜忌概览 (格局、日元状态、喜用五行)"]
    Report --> Sec2["二、 现代性格与行为模式 (闪光点、认知局限、成长建议)"]
    Report --> Sec3["三、 职业方向与事业格局 (适合行业、角色定位、上升瓶颈)"]
    Report --> Sec4["四、 财运机制与财富模式 (挣钱风格、守恒风控建议)"]
    Report --> Sec5["五、 感情婚姻与现代相处 (情感特质、沟通雷区、相处建议)"]
    Report --> Sec6["六、 健康预警与五行调理 (易损器官、生活作息建议、免责声明)"]
    Report --> Sec7["七、 核心大运流年提示 (大运简评、未来3年运势点睛)"]
    Report --> Sec8["八、 天奇命理现实规避建议 (3条具体落地行动建议)"]
    Report --> Sec9["九、 用户反馈通道 (五维打分、准/不准细节、存档入口)"]
```
