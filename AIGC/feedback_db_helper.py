# -*- coding: utf-8 -*-
"""
用户评论评分功能数据库辅助工具
适配java_project数据库，提供评分/评论/回复的增删改查操作
"""
import pymysql
import traceback
from datetime import datetime

# 数据库配置（已适配你的本地MySQL：root账号 + 密码520347ily）
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",  # 你的MySQL用户名
    "password": "520347ily",  # 你的MySQL密码
    "database": "java_project",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor  # 返回字典格式的结果
}

class FeedbackDBHelper:
    """评论评分数据库操作类"""
    
    def __init__(self):
        self.conn = None
        self.cursor = None
        self._connect_db()

    def _connect_db(self):
        """建立数据库连接"""
        try:
            self.conn = pymysql.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()
            print("数据库连接成功")
        except pymysql.MySQLError as e:
            print(f"数据库连接失败: {e}")
            traceback.print_exc()

    def _reconnect_db(self):
        """重新连接数据库"""
        self.close()
        self._connect_db()

    def close(self):
        """关闭数据库连接"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

    def __del__(self):
        """析构函数，自动关闭连接"""
        self.close()

    # ------------------------------ 评分相关操作 ------------------------------
    def add_rating(self, resource_id, user_id, rating, rating_dimension="overall"):
        """
        添加用户评分
        :param resource_id: 文化资源ID（关联cultural_resources表）
        :param user_id: 用户ID（关联users表）
        :param rating: 评分（1-5分）
        :param rating_dimension: 评分维度（overall/accuracy/usefulness/completeness）
        :return: (是否成功, 消息)
        """
        try:
            # 检查评分范围
            if not 1 <= rating <= 5:
                return False, "评分必须为1-5分"
            
            # 检查是否已评过分（同一用户+资源+维度唯一）
            check_sql = """
                SELECT id FROM user_ratings 
                WHERE user_id = %s AND resource_id = %s AND rating_dimension = %s
            """
            self.cursor.execute(check_sql, (user_id, resource_id, rating_dimension))
            if self.cursor.fetchone():
                return False, f"你已对该资源的【{rating_dimension}】维度评过分，不可重复评分"
            
            # 插入评分数据
            insert_sql = """
                INSERT INTO user_ratings (resource_id, user_id, rating, rating_dimension, rated_at)
                VALUES (%s, %s, %s, %s, %s)
            """
            self.cursor.execute(insert_sql, (
                resource_id, user_id, rating, rating_dimension, datetime.now()
            ))
            self.conn.commit()
            return True, "评分提交成功"
        except pymysql.MySQLError as e:
            self.conn.rollback()
            error_msg = f"提交评分失败: {e}"
            print(error_msg)
            traceback.print_exc()
            return False, error_msg

    def get_resource_rating(self, resource_id, rating_dimension="overall"):
        """
        获取资源的平均评分
        :param resource_id: 文化资源ID
        :param rating_dimension: 评分维度
        :return: (是否成功, 平均评分/错误消息)
        """
        try:
            sql = """
                SELECT AVG(rating) as avg_rating, COUNT(*) as rating_count
                FROM user_ratings 
                WHERE resource_id = %s AND rating_dimension = %s
            """
            self.cursor.execute(sql, (resource_id, rating_dimension))
            result = self.cursor.fetchone()
            
            avg_rating = round(result["avg_rating"], 1) if result["avg_rating"] else 0.0
            rating_count = result["rating_count"] or 0
            return True, {"avg_rating": avg_rating, "rating_count": rating_count}
        except pymysql.MySQLError as e:
            error_msg = f"获取评分失败: {e}"
            print(error_msg)
            traceback.print_exc()
            return False, error_msg

    def get_user_rating(self, resource_id, user_id):
        """
        获取用户对某个资源的评分
        :param resource_id: 文化资源ID
        :param user_id: 用户ID
        :return: (是否成功, 评分数据/错误消息)
        """
        try:
            sql = """
                SELECT rating, rating_dimension, rated_at
                FROM user_ratings 
                WHERE resource_id = %s AND user_id = %s
            """
            self.cursor.execute(sql, (resource_id, user_id))
            result = self.cursor.fetchall()
            return True, result
        except pymysql.MySQLError as e:
            error_msg = f"获取用户评分失败: {e}"
            print(error_msg)
            traceback.print_exc()
            return False, error_msg

    # ------------------------------ 评论相关操作 ------------------------------
    def add_comment(self, resource_id, user_id, comment_content, is_academic_discussion=0):
        """
        添加用户评论
        :param resource_id: 文化资源ID
        :param user_id: 用户ID
        :param comment_content: 评论内容
        :param is_academic_discussion: 是否学术讨论（0/1）
        :return: (是否成功, 评论ID/错误消息)
        """
        try:
            if not comment_content.strip():
                return False, "评论内容不能为空"
            
            insert_sql = """
                INSERT INTO user_comments (
                    resource_id, user_id, comment_content, is_academic_discussion,
                    comment_status, created_at, updated_at
                ) VALUES (%s, %s, %s, %s, 'approved', %s, %s)
            """
            now = datetime.now()
            self.cursor.execute(insert_sql, (
                resource_id, user_id, comment_content, is_academic_discussion, now, now
            ))
            self.conn.commit()
            comment_id = self.cursor.lastrowid
            return True, comment_id
        except pymysql.MySQLError as e:
            self.conn.rollback()
            error_msg = f"提交评论失败: {e}"
            print(error_msg)
            traceback.print_exc()
            return False, error_msg

    def get_resource_comments(self, resource_id, page=1, page_size=20):
        """
        获取资源的评论列表（分页）
        :param resource_id: 文化资源ID
        :param page: 页码
        :param page_size: 每页条数
        :return: (是否成功, 评论列表+总数/错误消息)
        """
        try:
            # 计算分页偏移量
            offset = (page - 1) * page_size
            
            # 获取评论总数
            count_sql = """
                SELECT COUNT(*) as total FROM user_comments 
                WHERE resource_id = %s AND comment_status = 'approved'
            """
            self.cursor.execute(count_sql, (resource_id,))
            total = self.cursor.fetchone()["total"]
            
            # 获取评论列表（关联用户信息，需确保users表有username字段）
            list_sql = """
                SELECT uc.id, uc.resource_id, uc.user_id, uc.comment_content,
                       uc.is_academic_discussion, uc.created_at, u.username
                FROM user_comments uc
                LEFT JOIN users u ON uc.user_id = u.id
                WHERE uc.resource_id = %s AND uc.comment_status = 'approved'
                ORDER BY uc.created_at DESC
                LIMIT %s OFFSET %s
            """
            self.cursor.execute(list_sql, (resource_id, page_size, offset))
            comments = self.cursor.fetchall()
            
            # 为每条评论补充回复列表
            for comment in comments:
                comment["replies"] = self.get_comment_replies(comment["id"])[1]
            
            return True, {"comments": comments, "total": total, "page": page, "page_size": page_size}
        except pymysql.MySQLError as e:
            error_msg = f"获取评论列表失败: {e}"
            print(error_msg)
            traceback.print_exc()
            return False, error_msg

    def delete_comment(self, comment_id, user_id, is_admin=False):
        """
        删除评论（仅本人或管理员可删）
        :param comment_id: 评论ID
        :param user_id: 操作用户ID
        :param is_admin: 是否管理员
        :return: (是否成功, 消息)
        """
        try:
            # 检查评论归属
            check_sql = """
                SELECT user_id FROM user_comments WHERE id = %s
            """
            self.cursor.execute(check_sql, (comment_id,))
            comment = self.cursor.fetchone()
            if not comment:
                return False, "评论不存在"
            
            # 验证权限
            if not is_admin and comment["user_id"] != user_id:
                return False, "无权限删除该评论"
            
            # 删除评论（级联删除回复）
            delete_sql = "DELETE FROM user_comments WHERE id = %s"
            self.cursor.execute(delete_sql, (comment_id,))
            self.conn.commit()
            return True, "评论删除成功"
        except pymysql.MySQLError as e:
            self.conn.rollback()
            error_msg = f"删除评论失败: {e}"
            print(error_msg)
            traceback.print_exc()
            return False, error_msg

    # ------------------------------ 评论回复相关操作 ------------------------------
    def add_comment_reply(self, comment_id, reply_user_id, reply_content):
        """
        添加评论回复
        :param comment_id: 评论ID
        :param reply_user_id: 回复用户ID
        :param reply_content: 回复内容
        :return: (是否成功, 回复ID/错误消息)
        """
        try:
            if not reply_content.strip():
                return False, "回复内容不能为空"
            
            # 检查评论是否存在
            check_sql = "SELECT id FROM user_comments WHERE id = %s"
            self.cursor.execute(check_sql, (comment_id,))
            if not self.cursor.fetchone():
                return False, "原评论不存在"
            
            # 插入回复数据
            insert_sql = """
                INSERT INTO comment_replies (comment_id, reply_user_id, reply_content, created_at)
                VALUES (%s, %s, %s, %s)
            """
            self.cursor.execute(insert_sql, (
                comment_id, reply_user_id, reply_content, datetime.now()
            ))
            self.conn.commit()
            reply_id = self.cursor.lastrowid
            return True, reply_id
        except pymysql.MySQLError as e:
            self.conn.rollback()
            error_msg = f"提交回复失败: {e}"
            print(error_msg)
            traceback.print_exc()
            return False, error_msg

    def get_comment_replies(self, comment_id):
        """
        获取评论的回复列表
        :param comment_id: 评论ID
        :return: (是否成功, 回复列表/错误消息)
        """
        try:
            sql = """
                SELECT cr.id, cr.comment_id, cr.reply_user_id, cr.reply_content,
                       cr.created_at, u.username
                FROM comment_replies cr
                LEFT JOIN users u ON cr.reply_user_id = u.id
                WHERE cr.comment_id = %s
                ORDER BY cr.created_at ASC
            """
            self.cursor.execute(sql, (comment_id,))
            replies = self.cursor.fetchall()
            return True, replies
        except pymysql.MySQLError as e:
            error_msg = f"获取回复列表失败: {e}"
            print(error_msg)
            traceback.print_exc()
            return False, error_msg

    def delete_comment_reply(self, reply_id, user_id, is_admin=False):
        """
        删除评论回复（仅本人或管理员可删）
        :param reply_id: 回复ID
        :param user_id: 操作用户ID
        :param is_admin: 是否管理员
        :return: (是否成功, 消息)
        """
        try:
            # 检查回复归属
            check_sql = """
                SELECT reply_user_id FROM comment_replies WHERE id = %s
            """
            self.cursor.execute(check_sql, (reply_id,))
            reply = self.cursor.fetchone()
            if not reply:
                return False, "回复不存在"
            
            # 验证权限
            if not is_admin and reply["reply_user_id"] != user_id:
                return False, "无权限删除该回复"
            
            # 删除回复
            delete_sql = "DELETE FROM comment_replies WHERE id = %s"
            self.cursor.execute(delete_sql, (reply_id,))
            self.conn.commit()
            return True, "回复删除成功"
        except pymysql.MySQLError as e:
            self.conn.rollback()
            error_msg = f"删除回复失败: {e}"
            print(error_msg)
            traceback.print_exc()
            return False, error_msg

# ------------------------------ 测试代码 ------------------------------
if __name__ == "__main__":
    # 初始化数据库助手
    db_helper = FeedbackDBHelper()
    
    # 测试评分功能（请替换为实际的resource_id和user_id，需先在users/cultural_resources表加测试数据）
    # print("测试提交评分：", db_helper.add_rating(1, 1, 5, "overall"))
    # print("测试获取资源评分：", db_helper.get_resource_rating(1, "overall"))
    
    # 测试评论功能
    # print("测试提交评论：", db_helper.add_comment(1, 1, "这个资源很有价值！", 0))
    # print("测试获取评论列表：", db_helper.get_resource_comments(1))
    
    # 测试回复功能
    # print("测试提交回复：", db_helper.add_comment_reply(1, 2, "同意你的观点！"))
    # print("测试获取回复列表：", db_helper.get_comment_replies(1))
    
    # 关闭连接
    db_helper.close()