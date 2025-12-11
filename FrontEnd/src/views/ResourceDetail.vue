<template>
  <div class="resource-detail-page">
    <!-- 资源基本信息 -->
    <div class="resource-header">
      <h1>{{ resource.title }}</h1>
      <div class="resource-meta">
        <span>资源类型：{{ resource.resource_type }}</span>
        <span>来源：{{ resource.source_from }}</span>
        <span>创建时间：{{ formatTime(resource.created_at) }}</span>
      </div>
    </div>

    <!-- 资源内容 -->
    <div class="resource-content">
      <p>{{ resource.content || '暂无资源详情' }}</p>
    </div>

    <!-- 评分组件 -->
    <div class="feedback-section">
      <h2>评分</h2>
      <RatingComponent 
        :resource-id="resource.id"
        :user-id="currentUser.id"
      />
    </div>

    <!-- 评论组件 -->
    <div class="feedback-section">
      <h2>评论</h2>
      <CommentComponent 
        :resource-id="resource.id"
        :user-id="currentUser.id"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import axios from 'axios';
// 导入评分和评论组件
import RatingComponent from '@/components/Feedback/RatingComponent.vue';
import CommentComponent from '@/components/Feedback/CommentComponent.vue';

// 模拟当前登录用户（实际项目中从登录态/接口获取）
const currentUser = ref({
  id: 1, // 和测试数据的user_id=1匹配
  username: 'test_user'
});

// 模拟资源数据（实际项目中可通过接口获取，这里固定为测试资源id=1）
const resource = ref({
  id: 1,
  title: 'Spring Festival Culture', // 和测试数据的资源标题匹配
  resource_type: 'text',
  source_from: 'test data',
  created_at: new Date().toISOString(),
  content: '这是春节文化资源的详细内容，包含传统习俗、历史渊源等信息。'
});

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return '';
  return new Date(timeStr).toLocaleString();
};

// （可选）实际项目中从接口获取资源详情
const getResourceDetail = async () => {
  try {
    // 示例：调用资源详情接口
    // const res = await axios.get(`http://127.0.0.1:5000/api/resource/${resource.id}`);
    // resource.value = res.data.data;
  } catch (err) {
    console.log('获取资源详情失败：', err);
  }
};

onMounted(() => {
  // getResourceDetail(); // 实际项目中启用
});
</script>

<style scoped>
.resource-detail-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  font-family: "Microsoft Yahei", sans-serif;
}
.resource-header {
  border-bottom: 2px solid #f5f5f5;
  padding-bottom: 20px;
  margin-bottom: 20px;
}
.resource-header h1 {
  color: #333;
  margin: 0 0 10px 0;
}
.resource-meta {
  display: flex;
  gap: 20px;
  color: #666;
  font-size: 14px;
}
.resource-content {
  padding: 20px 0;
  color: #333;
  line-height: 1.8;
  font-size: 15px;
  border-bottom: 2px solid #f5f5f5;
  margin-bottom: 30px;
}
.feedback-section {
  margin-bottom: 40px;
}
.feedback-section h2 {
  font-size: 18px;
  color: #333;
  margin-bottom: 15px;
  padding-bottom: 5px;
  border-bottom: 1px solid #eee;
}
</style>