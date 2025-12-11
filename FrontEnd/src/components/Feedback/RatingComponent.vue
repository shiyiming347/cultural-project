<template>
  <div class="rating-container">
    <div class="rating-stars">
      <span 
        v-for="star in 5" 
        :key="star"
        class="star"
        :class="{ active: star <= currentRating }"
        @click="setRating(star)"
      >
        ★
      </span>
    </div>
    <p class="rating-tip">{{ ratingTip }}</p>
    <button 
      class="submit-rating-btn"
      @click="submitRating"
      :disabled="!currentRating || loading"
    >
      {{ loading ? '提交中...' : '提交评分' }}
    </button>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import axios from 'axios';

// 接收父组件传递的资源ID、用户ID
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

// 当前选中的评分
const currentRating = ref(0);
// 提示文字
const ratingTip = ref('请选择评分（1-5星）');
// 加载状态
const loading = ref(false);

// 设置评分
const setRating = (star) => {
  currentRating.value = star;
  const tips = ['', '很差', '一般', '良好', '优秀', '极佳'];
  ratingTip.value = tips[star];
};

// 提交评分到后端
const submitRating = async () => {
  if (!currentRating.value) {
    ratingTip.value = '请先选择评分！';
    return;
  }

  loading.value = true;
  try {
    // 调用后端评分接口
    const res = await axios.post('http://127.0.0.1:5000/api/feedback/rating', {
      resource_id: props.resourceId,
      user_id: props.userId,
      rating: currentRating.value,
      dimension: 'overall'
    });

    if (res.data.success) {
      ratingTip.value = '评分提交成功！';
      // 重置评分
      setTimeout(() => {
        currentRating.value = 0;
        ratingTip.value = '请选择评分（1-5星）';
        // 重新获取平均评分
        getAvgRating();
      }, 1500);
    } else {
      ratingTip.value = '提交失败：' + res.data.msg;
    }
  } catch (err) {
    ratingTip.value = '网络错误：' + (err.message || '请检查后端服务是否启动');
  } finally {
    loading.value = false;
  }
};

// 获取当前资源的平均评分
const getAvgRating = async () => {
  try {
    const res = await axios.get(`http://127.0.0.1:5000/api/feedback/rating/${props.resourceId}`);
    if (res.data.success) {
      ratingTip.value = `当前平均评分：${res.data.data.avg_rating}星（${res.data.data.rating_count}人评分）`;
    }
  } catch (err) {
    console.log('获取平均评分失败：', err);
  }
};

// 组件挂载时加载平均评分
onMounted(() => {
  getAvgRating();
});
</script>

<style scoped>
.rating-container {
  margin: 20px 0;
  padding: 15px;
  border: 1px solid #eee;
  border-radius: 8px;
}
.rating-stars {
  font-size: 28px;
  cursor: pointer;
  margin-bottom: 10px;
}
.star {
  color: #dcdcdc;
  margin-right: 8px;
  transition: color 0.2s;
}
.star.active {
  color: #ffd700;
}
.star:hover {
  color: #ffc107;
}
.submit-rating-btn {
  padding: 8px 20px;
  background: #409eff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  margin-top: 10px;
}
.submit-rating-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}
.rating-tip {
  color: #666;
  margin: 0;
  line-height: 1.5;
}
</style>