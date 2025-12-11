# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify
from flask_cors import CORS
from feedback_db_helper import FeedbackDBHelper

app = Flask(__name__)
CORS(app)  # 允许跨域
db_helper = FeedbackDBHelper()  # 初始化评论评分数据库助手

# 1. 提交评分接口
@app.route('/api/feedback/rating', methods=['POST'])
def submit_rating():
    data = request.json
    resource_id = data.get('resource_id')
    user_id = data.get('user_id')
    rating = data.get('rating')
    dimension = data.get('dimension', 'overall')
    
    if not all([resource_id, user_id, rating]):
        return jsonify({"success": False, "msg": "参数不全"}), 400
    
    success, msg = db_helper.add_rating(resource_id, user_id, rating, dimension)
    return jsonify({"success": success, "msg": msg})

# 2. 获取资源评分接口
@app.route('/api/feedback/rating/<int:resource_id>', methods=['GET'])
def get_resource_rating(resource_id):
    dimension = request.args.get('dimension', 'overall')
    success, result = db_helper.get_resource_rating(resource_id, dimension)
    return jsonify({"success": success, "data": result})

# 3. 提交评论接口
@app.route('/api/feedback/comment', methods=['POST'])
def submit_comment():
    data = request.json
    resource_id = data.get('resource_id')
    user_id = data.get('user_id')
    comment_content = data.get('comment_content')
    is_academic = data.get('is_academic_discussion', 0)
    
    if not all([resource_id, user_id, comment_content]):
        return jsonify({"success": False, "msg": "参数不全"}), 400
    
    success, msg = db_helper.add_comment(resource_id, user_id, comment_content, is_academic)
    return jsonify({"success": success, "data": {"comment_id": msg} if success else {"msg": msg}})

# 4. 获取资源评论列表接口
@app.route('/api/feedback/comment/<int:resource_id>', methods=['GET'])
def get_resource_comments(resource_id):
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    
    success, result = db_helper.get_resource_comments(resource_id, page, page_size)
    return jsonify({"success": success, "data": result})

# 健康检查接口
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'feedback_db': 'connected'})

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)