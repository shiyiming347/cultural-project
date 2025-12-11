// 导入Vue核心创建函数
import { createApp } from 'vue';
// 导入根组件App
import App from './App.vue';
// 导入路由实例（适配router/index.js路径）
import router from './router/index.js';

// 可选：导入全局样式（如果你的项目有main.css）
// import './assets/main.css';

// 创建Vue应用实例 → 注册路由 → 挂载到DOM
const app = createApp(App);
// 挂载路由插件（核心步骤）
app.use(router);
// 将应用挂载到页面中id为app的元素上
app.mount('#app');