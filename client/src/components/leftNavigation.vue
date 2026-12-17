<script setup lang="ts">
import { reactive, computed } from "vue";
import { useRoute, useRouter } from 'vue-router';

const router = useRouter();
const route = useRoute();

const menuItems = {
  "🏠 首页": "main",
  "👥 学生出勤": "attendance",
  "👥 学生前排率": "front",
  "👥 学生抬头率": "headup",
  "👀 班级分析": "classes",
  "📊 周报": "week",
  "⏳ 进度": "task",
  "💾 数据": "data",
  "💾 院级周报": "weeklyreport",
  "💾 班级周报": "classreport",
  "💾 个人周报": "personalreport"

};

// 计算当前激活的路由名称
const activeRoute = computed(() => route.name);

// 为item参数添加类型注解
const change = (item: string) => router.push({ name: item });

// 为routeName参数添加类型注解
const isActive = (routeName: string) => activeRoute.value === routeName;
</script>

<template>
  <div class="sidebar">
    <div v-for="(item, index) in menuItems" :key="index" class="menu-item" :class="{ 'active': isActive(item) }"
      @click="change(item)">
      {{ index }}
    </div>
  </div>
</template>

<style scoped>
.sidebar {
  width: 180px;
  height: 100vh;
  padding-top: 40px;
  position: fixed;
  left: 0;
  top: 0;
  background-color: #005bac;
  /* 移除 z-index，除非有特殊需求 */
  box-sizing: border-box;
  /* 包含 padding 计算 */
}

.menu-item {
  padding: 15px 25px;
  /* 调整内边距 */
  text-align: left;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  /* 为选中指示器定位 */
  color: #e0e0e0;
  /* 默认文字颜色 */
}

.menu-item:hover {
  background-color: rgba(255, 255, 255, 0.1);
  border-radius: 6px;
}

/* 选中状态样式 */
.menu-item.active {
  background-color: rgba(255, 255, 255, 0.2);
  color: white;
  font-weight: bold;
}

/* 左侧选中指示器 */
.menu-item.active::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  height: 100%;
  width: 5px;
  background-color: #ffcc00;
  /* 亮黄色指示条 */
  border-radius: 0 3px 3px 0;
}

/* 图标选中状态 */
.menu-item.active::after {
  position: absolute;
  right: 15px;
  top: 50%;
  transform: translateY(-50%);
  color: #ffcc00;
  font-weight: bold;
}
</style>