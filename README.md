# 学生成绩管理系统

基于 **Python Flask + MySQL + HTML** 的简易网页版学生成绩管理系统，覆盖数据库连接、学生查询、成绩增删改、多表连接查询与统计分析等完整功能。

> 前端页面发起请求 → 后台 Python 处理 → 数据库返回结果

## 功能清单

| 编号 | 功能 | 说明 |
|---|---|---|
| 任务 1 | 数据库连接状态 | 页面显示连接成功提示与当前数据库名称 |
| 任务 2 | 学生信息查询 | 查询全部学生 / 按专业查询 / 按学号查询，表格展示 |
| 任务 3 | 成绩录入 | 输入学号、课程编号、成绩，插入 scores 表并提示结果 |
| 任务 4 | 成绩修改 | 按学号 + 课程编号修改成绩，给出结果提示 |
| 任务 5 | 成绩删除 | 按学号 + 课程编号删除成绩记录 |
| 任务 6 | 三表连接查询 | students × scores × courses 三表 JOIN，输出学号、姓名、专业、课程名称、成绩 |
| 任务 7 | 统计分析 | 每位学生平均成绩；每门课程平均分、最高/最低分；平均成绩排名 TOP3 |
| 任务 8 | 不及格学生查询 | 所有存在不及格课程（< 60 分）的学生及对应课程 |
| 任务 9 | 优秀学生分析 | 平均成绩 ≥ 90 分的学生名单 |

## 技术栈

- 前端：HTML（Jinja2 模板渲染）
- 后台：Python 3 + Flask
- 数据库：MySQL
- 数据库连接库：pymysql

## 目录结构

```
student-grade-system/
├── app.py               # Flask 后台程序（全部接口与页面路由）
├── templates/
│   └── index.html       # 前端页面（输入框、按钮、表格展示区域）
├── sql/
│   └── init.sql         # 建库建表语句 + 初始化数据（含外键约束）
├── requirements.txt     # Python 依赖
└── README.md
```

## 数据库设计

| 表 | 说明 | 关键字段 |
|---|---|---|
| `students` 学生表 | 学号为主键 | student_id, name, gender, major, class_name |
| `courses` 课程表 | 课程编号为主键 | course_id, course_name, credit, teacher |
| `scores` 成绩表 | 记录编号为主键 | id, student_id, course_id, score |

外键关联：

- `scores.student_id` → `students.student_id`
- `scores.course_id` → `courses.course_id`

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库

在 MySQL 中执行建表脚本（自动创建 `student_grades` 数据库、三张表及示例数据）：

```bash
mysql -u root -p < sql/init.sql
```

### 3. 修改数据库配置

打开 `app.py`，将 `DB_CONFIG` 中的 `password` 改为本机 MySQL 密码：

```python
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "你的MySQL密码",
    "database": "student_grades",
    "charset": "utf8mb4",
}
```

### 4. 启动系统

```bash
python app.py
```

浏览器访问 <http://127.0.0.1:5000> 即可使用。页面顶部会显示数据库连接状态与数据库名称，各功能区对应上方功能清单。

## 实现说明

- 所有数据库操作均使用 **pymysql 参数化查询**（`%s` 占位符），防止 SQL 注入。
- 写操作（录入/修改/删除）带有外键校验异常处理，学号或课程编号不存在时给出明确提示。
- 录入与修改成功后回显最新记录，便于确认操作结果。
- 统计分析使用 `GROUP BY` + 聚合函数（`AVG` / `MAX` / `MIN`）与 `HAVING` 过滤完成。

## License

[MIT](LICENSE)
