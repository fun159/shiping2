<script setup>
import left from "@/components/leftNavigation.vue"
import { useRoute } from 'vue-router'
import { computed } from 'vue'

const route = useRoute()

// 计算当前路由是否需要隐藏侧边栏
const hideSidebar = computed(() => route.meta.hideSidebar)
</script>

<template>
  <div class="app-container">
    <left v-if="!hideSidebar" class="left">
    </left>
    <div class="right" :class="{ 'full-width': hideSidebar }">
      <router-view/>
    </div>
  </div>
</template>

<style lang="scss" scoped>
.app-container {
  display: flex;
  width: 100vw;
  height: 100%;
  background-color: #f5f7fa;
  padding: 0;
  margin: 0;
}

.left {
  width: 180px;
}

.right {
  flex: 1;
  height: 100%;
  overflow-y: auto;
  background-color: #f5f7fa;
  transition: all 0.3s ease;
  
  // 添加全屏样式
  &.full-width {
    flex: 0 0 100%; // 占据全部宽度
    max-width: 100%; // 占据全部宽度
  }
}
</style>