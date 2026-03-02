# shenbit-db

MySQL Database Query & Analysis Tool

## 功能

- 多项目/多环境/多数据源配置管理
- 表结构查询（含中文注释）
- 索引分析
- 慢查询查看
- SQL历史记录
- 结果导出（CSV/JSON/Markdown）
- 高风险操作确认

## 安装

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 复制到OpenCode配置目录
mkdir -p ~/.config/opencode/skills
cp -r . ~/.config/opencode/skills/shenbit-db

# 或者运行安装脚本
bash install.sh
```

## 配置

### 1. 复制环境变量示例文件

```bash
cp .env.example .env
```

### 2. 编辑 .env 设置数据库连接

```
DB_MYPROJECT_MAIN_HOST=your_host
DB_MYPROJECT_MAIN_USER=your_user
DB_MYPROJECT_MAIN_PASSWORD=your_password
```

### 3. 复制项目配置模板

```bash
cp config/projects/myproject.yaml.example config/projects/myproject.yaml
```

然后编辑 `config/projects/myproject.yaml` 配置您的数据库连接。

## 使用

```bash
# 进入项目目录
cd ~/.config/opencode/skills/shenbit-db

# 设置环境变量
export DB_MYPROJECT_MAIN_HOST=your_host
export DB_MYPROJECT_MAIN_USER=your_user
export DB_MYPROJECT_MAIN_PASSWORD=your_password

# 列出所有表
python -m scripts tables

# 查看表结构
python -m scripts desc my_table

# 执行查询
python -m scripts query "SELECT * FROM my_table LIMIT 10"

# 查看历史记录
python -m scripts history
```

## 命令列表

| 命令 | 说明 |
|-----|------|
| `tables` | 列出所有表 |
| `desc <table>` | 查看表结构（含中文注释） |
| `indexes <table>` | 查看索引 |
| `create <table>` | 查看建表DDL |
| `size <table>` | 查看表大小 |
| `foreign <table>` | 查看外键关系 |
| `query <sql>` | 执行SELECT查询 |
| `explain <sql>` | 执行EXPLAIN |
| `slow` | 查看慢查询 |
| `analyze <table>` | 分析表 |
| `history` | 查看历史记录 |
| `exec <sql>` | 执行高风险SQL（需确认） |
| `drop <table>` | 删除表（需确认） |
| `truncate <table>` | 清空表（需确认） |

## 高风险操作

执行 UPDATE/DELETE/DROP 等高风险操作时需要确认：

| 操作 | 确认方式 |
|-----|---------|
| UPDATE | 输入 `yes` |
| DELETE（带条件）| 输入 `yes` |
| DELETE（全表）| 输入 `DELETE ALL` |
| TRUNCATE | 输入 `TRUNCATE` |
| DROP TABLE | 输入 `DROP TABLE` |

## 项目结构

```
shenbit-db/
├── SKILL.md              # Skill定义
├── README.md             # 使用文档
├── LICENSE               # MIT开源协议
├── install.sh            # 安装脚本
├── config/               # 配置目录
│   ├── settings.yaml     # 主配置
│   └── projects/       # 项目配置
├── scripts/             # Python模块
│   ├── config.py       # 配置管理
│   ├── connector.py    # 数据库连接
│   ├── executor.py      # SQL执行器
│   ├── analyzer.py     # 分析工具
│   ├── history.py      # 历史记录
│   └── exporter.py     # 结果导出
└── logs/               # 日志目录
```

## License

MIT
