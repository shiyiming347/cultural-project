import { createRouter, createWebHistory } from 'vue-router';
// 导入资源详情页组件
import ResourceDetail from '@/views/ResourceDetail.vue';

const routes = [
  {
    path: '/',
    redirect: '/resource/1' // 默认跳转到测试资源页（id=1）
  },
  {
    path: '/resource/:id',
    name: 'ResourceDetail',
    component: ResourceDetail
  }
];

// 创建路由实例
const router = createRouter({
  history: createWebHistory(), // 路由模式（HTML5 History）
  routes // 路由规则
});

export default router;