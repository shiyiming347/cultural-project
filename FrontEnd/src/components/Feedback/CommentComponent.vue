<template>
  <div class="comment-container">
    <!-- 评论输入框 -->
    <div class="comment-input">
      <textarea
        v-model="commentContent"
        placeholder="请输入评论内容..."
        rows="4"
        class="comment-textarea"
        :disabled="loading"
      ></textarea>
      <label class="academic-label">
        <input
          type="checkbox"
          v-model="isAcademic"
          :disabled="loading"
        >
        学术讨论
      </label>
      <button 
        class="submit-comment-btn"
        @click="submitComment"
        :disabled="!commentContent.trim() || loading || !props.userId"
      >
        {{ loading ? '提交中...' : '提交评论' }}
      </button>
    </div>

    <!-- 评论列表 -->
    <div class="comment-list">
      <h3>评论列表（{{ total }}条）</h3>
      <div v-if="loadingComment" class="loading">加载评论中...</div>
      <div v-else-if="comments.length === 0" class="no-comment">暂无评论</div>
      <div v-else class="comment-item" v-for="comment in comments" :key="comment.id">
        <div class="comment-header">
          <span class="username">{{ comment.username || '匿名用户' }}</span>
          <span class="time">{{ formatTime(comment.created_at) }}</span>
          <span v-if="comment.is_academic_discussion" class="academic-tag">学术讨论</span>
        </div>
        <div class="comment-content">{{ comment.comment_content }}</div>
      </div>

      <!-- 分页 -->
      <div class="pagination" v-if="total > pageSize">
        <button 
          @click="changePage(page - 1)"
          :disabled="page === 1 || loadingComment"
        >
          上一页
        </button>
        <span>第 {{ page }} 页 / 共 {{ totalPages }} 页</span>
        <button 
          @click="changePage(page + 1)"
          :disabled="page === totalPages || loadingComment"
        >
          下一页
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import axios from 'axios';

// 接收父组件参数
const props = defineProps({
  resourceId: {
    type: Number,
    required: true
  },
  userId: {
    type: Number,
    required: true
  }
});

// 评论内容
const commentContent = ref('');
// 是否学术讨论
const isAcademic = ref(false);
// 评论列表
const comments = ref([]);
// 分页参数
const page = ref(1);
const pageSize = ref(20);
const total = ref(0);
// 加载状态
const loading = ref(false);
const loadingComment = ref(false);

// 总页数
const totalPages = computed(() => {
  return Math.ceil(total.value / pageSize.value);
});

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return '';
  return new Date(timeStr).toLocaleString();
};

// 提交评论
const submitComment = async () => {
  if (!commentContent.value.trim()) return;

  loading.value = true;
  try {
    const res = await axios.post('http://127.0.0.1:5000/api/feedback/comment', {
      resource_id: props.resourceId,
      user_id: props.userId,
      comment_content: commentContent.value,
      is_academic_discussion: isAcademic.value ? 1 : 0
    });

    if (res.data.success) {
      commentContent.value = '';
      isAcademic.value = false;
      alert('评论提交成功！');
      // 重新加载评论列表
      getComments();
    } else {
      alert('提交失败：' + res.data.msg);
    }
  } catch (err) {
    alert('提交失败：' + (err.message || '请检查后端服务是否启动'));
  } finally {
    loading.value = false;
  }
};

// 获取评论列表
const getComments = async () => {
  loadingComment.value = true;
  try {
    const res = await axios.get(`http://127.0.0.1:5000/api/feedback/comment/${props.resourceId}`, {
      params: {
        page: page.value,
        page_size: pageSize.value
      }
    });

    if (res.data.success) {
      comments.value = res.data.data.comments;
      total.value = res.data.data.total;
      page.value = res.data.data.page;
      pageSize.value = res.data.data.page_size;
    }
  } catch (err) {
    console.log('获取评论失败：', err);
    alert('获取评论列表失败，请检查后端服务');
  } finally {
    loadingComment.value = false;
  }
};

// 切换分页
const changePage = (newPage) => {
  if (newPage < 1 || newPage > totalPages.value) return;
  page.value = newPage;
  getComments();
};

// 组件挂载时加载评论
onMounted(() => {
  getComments();
});
</script>

<style scoped>
.comment-container {
  margin: 20px 0;
  padding: 15px;
  border: 1px solid #eee;
  border-radius: 8px;
}
.comment-input {
  margin-bottom: 20px;
}
.comment-textarea {
  width: 100%;
  padding: 10px;
  border: 1px solid #dcdcdc;
  border-radius: 4px;
  box-sizing: border-box;
  font-size: 14px;
}
.academic-label {
  display: block;
  margin: 10px 0;
  color: #666;
  font-size: 14px;
}
.submit-comment-btn {
  padding: 8px 20px;
  background: #409eff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
.submit-comment-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}
.comment-list {
  border-top: 1px solid #eee;
  padding-top: 20px;
}
.comment-item {
  border-bottom: 1px solid #f5f5f5;
  padding: 15px 0;
}
.comment-header {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  font-size: 14px;
}
.username {
  font-weight: bold;
  color: #333;
  margin-right: 10px;
}
.time {
  color: #999;
  font-size: 12px;
  margin-right: 10px;
}
.academic-tag {
  background: #e1f5fe;
  color: #0288d1;
  font-size: 12px;
  padding: 2px 6px;
  border-radius: 3px;
}
.comment-content {
  color: #333;
  line-height: 1.6;
  font-size: 14px;
}
.pagination {
  margin-top: 20px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
}
.pagination button {
  padding: 4px 10px;
  border: 1px solid #dcdcdc;
  border-radius: 4px;
  cursor: pointer;
}
.pagination button:disabled {
  color: #ccc;
  cursor: not-allowed;
}
.loading, .no-comment {
  text-align: center;
  padding: 30px;
  color: #666;
  font-size: 14px;
}
</style>