# -*- coding: utf-8 -*-
"""
学生成绩管理系统 —— Flask 后端
技术栈：Python (Flask) + pymysql + MySQL + HTML
功能对应作业任务 1-9：
  任务 1  连接 MySQL，页面显示连接状态与数据库名称
  任务 2  学生信息查询（全部 / 按专业 / 按学号）
  任务 3  成绩录入
  任务 4  成绩修改
  任务 5  成绩删除
  任务 6  三表连接查询
  任务 7  统计分析（学生均分 / 课程均分与最高最低分 / 平均分 TOP3）
  任务 8  不及格学生查询（成绩 < 60）
  任务 9  优秀学生分析（平均成绩 >= 90）
"""

import pymysql
from flask import Flask, render_template, request, redirect, url_for

# ============================================================
# 数据库连接配置：运行前请把 password 改成本机 MySQL 的 root 密码
# ============================================================
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "你的MySQL密码",   # TODO: 改成自己的密码
    "database": "student_grades",
    "charset": "utf8mb4",
}

app = Flask(__name__)


def get_db():
    """获取数据库连接（pymysql，每次请求新建连接，用完自动关闭）"""
    return pymysql.connect(**DB_CONFIG)


def query_all(sql, params=None):
    """执行查询，返回 (列名列表, 行数据列表)，方便模板统一渲染表格"""
    db = get_db()
    try:
        with db.cursor() as cursor:
            cursor.execute(sql, params or ())
            rows = cursor.fetchall()
            headers = [d[0] for d in cursor.description] if cursor.description else []
        return headers, [tuple(r) for r in rows]
    finally:
        db.close()


def execute_sql(sql, params=None):
    """执行写操作（INSERT / UPDATE / DELETE），返回受影响行数"""
    db = get_db()
    try:
        with db.cursor() as cursor:
            affected = cursor.execute(sql, params or ())
        db.commit()
        return affected
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def render(section, title=None, headers=None, rows=None, message=None, message_type="ok"):
    """统一渲染首页：section 表示当前功能区块，headers/rows 为结果表格，message 为操作提示"""
    ok, db_name = check_connection()
    stats = None
    if section == "stats" and ok:
        stats = {
            "student_avg": query_all(
                "SELECT s.student_id, s.name, ROUND(AVG(sc.score),2) AS 平均成绩 "
                "FROM students s JOIN scores sc ON s.student_id = sc.student_id "
                "GROUP BY s.student_id, s.name ORDER BY 平均成绩 DESC"),
            "course_avg": query_all(
                "SELECT c.course_name, ROUND(AVG(sc.score),2) AS 平均成绩, "
                "MAX(sc.score) AS 最高分, MIN(sc.score) AS 最低分 "
                "FROM courses c JOIN scores sc ON c.course_id = sc.course_id "
                "GROUP BY c.course_id, c.course_name"),
            "top3": query_all(
                "SELECT s.student_id, s.name, ROUND(AVG(sc.score),2) AS 平均成绩 "
                "FROM students s JOIN scores sc ON s.student_id = sc.student_id "
                "GROUP BY s.student_id, s.name ORDER BY 平均成绩 DESC LIMIT 3"),
        }
    return render_template(
        "index.html",
        connected=ok, db_name=db_name,
        section=section, title=title,
        headers=headers or [], rows=rows or [],
        message=message, message_type=message_type,
        stats=stats,
    )


def check_connection():
    """任务 1：检查数据库连接，返回 (是否成功, 数据库名称)"""
    try:
        db = get_db()
        name = db.get_server_info() and DB_CONFIG["database"]
        db.close()
        return True, name
    except Exception as e:
        return False, str(e)


# ------------------------------------------------------------
# 首页（任务 1：连接状态展示）
# ------------------------------------------------------------
@app.route("/")
def index():
    return render("home")


# ------------------------------------------------------------
# 任务 2：学生信息查询（全部 / 按专业 / 按学号）
# ------------------------------------------------------------
@app.route("/students", methods=["GET", "POST"])
def students():
    query_type = request.values.get("query_type", "all")
    keyword = (request.values.get("keyword") or "").strip()

    if query_type == "major" and keyword:
        headers, rows = query_all(
            "SELECT student_id, name, gender, major, class_name "
            "FROM students WHERE major LIKE %s", (f"%{keyword}%",))
        title = f"按专业查询：{keyword}"
    elif query_type == "id" and keyword:
        headers, rows = query_all(
            "SELECT student_id, name, gender, major, class_name "
            "FROM students WHERE student_id = %s", (keyword,))
        title = f"按学号查询：{keyword}"
    else:
        headers, rows = query_all(
            "SELECT student_id, name, gender, major, class_name FROM students")
        title = "查询全部学生"

    msg = None if rows else "没有查询到符合条件的学生信息"
    return render("students", title=title, headers=headers, rows=rows, message=msg, message_type="warn" if msg else "ok")


# ------------------------------------------------------------
# 任务 3：成绩录入
# ------------------------------------------------------------
@app.route("/score/add", methods=["POST"])
def score_add():
    student_id = request.form.get("student_id", "").strip()
    course_id = request.form.get("course_id", "").strip()
    score = request.form.get("score", "").strip()

    if not (student_id and course_id and score):
        return render("score_add", message="学号、课程编号、成绩均不能为空", message_type="warn")

    try:
        affected = execute_sql(
            "INSERT INTO scores (student_id, course_id, score) VALUES (%s, %s, %s)",
            (student_id, course_id, score))
        # 录入成功后展示该学号的最新成绩记录，便于确认
        headers, rows = query_all(
            "SELECT sc.id, sc.student_id, s.name, c.course_name, sc.score "
            "FROM scores sc JOIN students s ON sc.student_id = s.student_id "
            "JOIN courses c ON sc.course_id = c.course_id "
            "WHERE sc.student_id = %s ORDER BY sc.id DESC", (student_id,))
        return render("score_add", title=f"学号 {student_id} 的成绩记录",
                      headers=headers, rows=rows,
                      message="插入成功" if affected else "未插入任何记录")
    except pymysql.errors.IntegrityError:
        return render("score_add", message="插入失败：学号或课程编号不存在（外键校验未通过）", message_type="warn")
    except Exception as e:
        return render("score_add", message=f"插入失败：{e}", message_type="warn")


# ------------------------------------------------------------
# 任务 4：成绩修改
# ------------------------------------------------------------
@app.route("/score/update", methods=["POST"])
def score_update():
    student_id = request.form.get("student_id", "").strip()
    course_id = request.form.get("course_id", "").strip()
    new_score = request.form.get("new_score", "").strip()

    if not (student_id and course_id and new_score):
        return render("score_update", message="学号、课程编号、新成绩均不能为空", message_type="warn")

    affected = execute_sql(
        "UPDATE scores SET score = %s WHERE student_id = %s AND course_id = %s",
        (new_score, student_id, course_id))
    if affected:
        headers, rows = query_all(
            "SELECT sc.student_id, s.name, c.course_name, sc.score "
            "FROM scores sc JOIN students s ON sc.student_id = s.student_id "
            "JOIN courses c ON sc.course_id = c.course_id "
            "WHERE sc.student_id = %s AND sc.course_id = %s",
            (student_id, course_id))
        return render("score_update", title="修改后的记录", headers=headers, rows=rows, message="修改成功")
    return render("score_update", message="修改失败：未找到该学生该课程的成绩记录", message_type="warn")


# ------------------------------------------------------------
# 任务 5：成绩删除
# ------------------------------------------------------------
@app.route("/score/delete", methods=["POST"])
def score_delete():
    student_id = request.form.get("student_id", "").strip()
    course_id = request.form.get("course_id", "").strip()

    if not (student_id and course_id):
        return render("score_delete", message="学号与课程编号均不能为空", message_type="warn")

    affected = execute_sql(
        "DELETE FROM scores WHERE student_id = %s AND course_id = %s",
        (student_id, course_id))
    if affected:
        return render("score_delete", message=f"删除成功（共删除 {affected} 条记录）")
    return render("score_delete", message="删除失败：未找到该学生该课程的成绩记录", message_type="warn")


# ------------------------------------------------------------
# 任务 6：三表连接查询
# ------------------------------------------------------------
@app.route("/scores/join")
def scores_join():
    headers, rows = query_all(
        "SELECT s.student_id AS 学号, s.name AS 姓名, s.major AS 专业, "
        "c.course_name AS 课程名称, sc.score AS 成绩 "
        "FROM students s "
        "JOIN scores sc ON s.student_id = sc.student_id "
        "JOIN courses c ON sc.course_id = c.course_id "
        "ORDER BY s.student_id, c.course_id")
    return render("join", title="三表连接查询（students × scores × courses）",
                  headers=headers, rows=rows)


# ------------------------------------------------------------
# 任务 7：统计分析
# ------------------------------------------------------------
@app.route("/stats")
def stats():
    return render("stats", title="统计分析")


# ------------------------------------------------------------
# 任务 8：不及格学生查询（成绩 < 60）
# ------------------------------------------------------------
@app.route("/failing")
def failing():
    headers, rows = query_all(
        "SELECT s.student_id AS 学号, s.name AS 姓名, s.major AS 专业, "
        "c.course_name AS 课程名称, sc.score AS 成绩 "
        "FROM students s "
        "JOIN scores sc ON s.student_id = sc.student_id "
        "JOIN courses c ON sc.course_id = c.course_id "
        "WHERE sc.score < 60 ORDER BY s.student_id")
    return render("failing", title="不及格学生查询（成绩 < 60 分）",
                  headers=headers, rows=rows,
                  message="暂无不及格记录" if not rows else None)


# ------------------------------------------------------------
# 任务 9：优秀学生分析（平均成绩 >= 90）
# ------------------------------------------------------------
@app.route("/excellent")
def excellent():
    headers, rows = query_all(
        "SELECT s.student_id AS 学号, s.name AS 姓名, s.major AS 专业, "
        "ROUND(AVG(sc.score), 2) AS 平均成绩, COUNT(sc.course_id) AS 修课门数 "
        "FROM students s "
        "JOIN scores sc ON s.student_id = sc.student_id "
        "GROUP BY s.student_id, s.name, s.major "
        "HAVING AVG(sc.score) >= 90 ORDER BY 平均成绩 DESC")
    return render("excellent", title="优秀学生分析（平均成绩 ≥ 90 分）",
                  headers=headers, rows=rows,
                  message="暂无平均成绩 90 分及以上的学生" if not rows else None)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
