# SQL Copilot - 数据分析 Agent

SQL 开发智能副驾驶，帮助数据分析师提升 SQL 开发效率。

## 功能特性

- **元数据智能检索**：快速查找相关表、字段，理解表关系
- **SQL 解释**：将复杂 SQL 翻译成业务语言
- **指标口径查询**：统一的指标定义库
- **错误诊断**：分析 SQL 报错，提供修复建议

## 项目结构

```
├── backend/                 # 后端服务 (Python + FastAPI)
│   ├── app/
│   │   ├── api/            # API 路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据模型
│   │   └── services/       # 业务服务
│   └── data/
│       └── metadata/       # 元数据文件
│
└── chrome-extension/       # Chrome 插件 (React + TypeScript)
    ├── public/             # 静态资源
    └── src/
        ├── background/     # Service Worker
        ├── content/        # Content Script
        ├── sidepanel/      # 侧边栏 UI
        └── utils/          # 工具函数
```

## 快速开始

### 后端服务

```bash
cd backend

# 创建虚拟环境
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows
# source .venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
copy .env.example .env
# 编辑 .env 配置 LLM 接口

# 启动服务
uvicorn app.main:app --reload --port 8000
```

### Chrome 插件

```bash
cd chrome-extension

# 安装依赖
npm install

# 构建
npm run build

# 在 Chrome 中加载
# 1. 打开 chrome://extensions/
# 2. 开启「开发者模式」
# 3. 点击「加载已解压的扩展程序」
# 4. 选择 chrome-extension/dist 目录
```

## API 接口

### 对话 API

```
POST /api/chat/
{
  "messages": [{"role": "user", "content": "用户下单相关的表有哪些？"}],
  "stream": false
}
```

### 元数据检索

```
POST /api/metadata/search
{
  "query": "订单",
  "limit": 10
}
```

### SQL 解释

```
POST /api/sql/explain
{
  "sql": "SELECT ...",
  "detailed": true
}
```

## 配置说明

### 环境变量 (.env)

| 变量 | 说明 | 默认值 |
|------|------|--------|
| LLM_API_BASE | LLM API 地址 | http://localhost:8080/v1 |
| LLM_API_KEY | API 密钥 | - |
| LLM_MODEL | 模型名称 | gpt-3.5-turbo |
| CHROMA_PERSIST_DIR | 向量库存储路径 | ./data/chroma |

## 示例元数据

项目包含电商场景的示例元数据：

| 表名 | 说明 |
|------|------|
| dwd.dwd_order_detail | 订单明细表 |
| dwd.dwd_user_action | 用户行为表 |
| dim.dim_user | 用户维表 |
| dim.dim_product | 商品维表 |
| dim.dim_category | 品类维表 |
| ads.ads_daily_gmv | 日 GMV 汇总表 |

## 技术栈

- **后端**: Python 3.10+, FastAPI, Chroma, sqlparse
- **前端**: React 18, TypeScript, Vite
- **插件**: Chrome Manifest V3, Side Panel API

## License

MIT
