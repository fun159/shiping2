<template>
  <div>
    <el-header class="selectbar">
      <div class="filter-bar">
        <!-- 学期选择器 -->
        <div class="filter-item" v-if="visibleFields.includes('selectedSemester')">
          <el-select 
            v-model="filters.selectedSemester" 
            placeholder="📅 学期"
            clearable
          >
            <el-option 
              v-for="(semester, index) in uniqueSemesters" 
              :key="index" 
              :value="semester" 
              :label="semester" 
            />
          </el-select>
        </div>
        
        <!-- 课程名输入框 -->
        <div class="filter-item" v-if="visibleFields.includes('courseFilter')">
          <el-input 
            v-model="filters.courseFilter" 
            type="text"
            placeholder="🔍 课程名" 
            clearable 
          />
        </div>
        
        <!-- 班级输入框 -->
        <div class="filter-item" v-if="visibleFields.includes('classFilter')">
          <el-input 
            v-model="filters.classFilter" 
            type="text"
            placeholder="👩‍🎓 班级" 
            clearable 
          />
        </div>

        <!-- 周次选择器 -->
        <div class="filter-item" v-if="visibleFields.includes('weekFilter')">
          <el-select 
            v-model="filters.weekFilter" 
            placeholder="🕛 周次" 
            clearable
          >
            <el-option 
              v-for="(week, index) in weeks" 
              :key="index" 
              :value="week" 
            />
          </el-select>
        </div>
      </div>
    </el-header>
    <div>
      <slot name="filteredData" :filteredData="filteredData"></slot>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, defineProps, reactive, computed, PropType } from "vue";
import type { Filters } from '../types';

// 定义筛选所需数据接口
interface FilterableItem {
  semester: string;
  course_name: string;
  teacher?: string;   // 可选
  class_name: string;
  date: string;
  [key: string]: any;
}

type FilterField = keyof Filters;

// 定义组件属性
const props = defineProps({
  sourceData: {
    type: Array as PropType<FilterableItem[]>,
    default: () => []
  },
  visibleFields: {
    type: Array as PropType<FilterField[]>,
    default: () => Object.keys({
      selectedSemester: "",
      courseFilter: "",
      teacherFilter: "",
      classFilter: "",
      weekFilter: ""
    }) as FilterField[]
  }
});

// 从源数据中提取唯一学期
const uniqueSemesters = computed(() => {
  if (!props.sourceData || props.sourceData.length === 0) return [];
  const semesters = new Set<string>();
  props.sourceData.forEach(item => item.semester && semesters.add(item.semester));
  return Array.from(semesters).sort().reverse();
});

// 周次数据（生成1-18周）
const weeks = Array.from({ length: 18 }, (_, index) => `第${index + 1}周`);

// 筛选器状态
const filters = reactive<Filters>({
  selectedSemester: "",
  courseFilter: "",
  teacherFilter: "",
  classFilter: "",
  weekFilter: ""
});

// 计算筛选后的数据
const filteredData = computed(() => {
  if (!props.sourceData || props.sourceData.length === 0) return [];

  return props.sourceData.filter(item => {
    // 从日期中提取周次（格式：2025-03-05 第2周星期三 -> 第2周）
    const weekFromDate = item.date.split(" ")[1].match(/第\d+周/)?.[0] || '';
    
    return (
      (!filters.selectedSemester || item.semester.includes(filters.selectedSemester)) &&
      (!filters.courseFilter || item.course_name.toLowerCase().includes(filters.courseFilter.toLowerCase())) &&
      (!filters.teacherFilter || (item.teacher && item.teacher.toLowerCase().includes(filters.teacherFilter.toLowerCase()))) &&
      (!filters.classFilter || item.class_name.includes(filters.classFilter)) &&
      (!filters.weekFilter || weekFromDate.includes(filters.weekFilter))
    );
  });
});

// 自动设置默认学期
watch([() => props.sourceData, uniqueSemesters], () => {
  if (props.sourceData.length > 0 && 
      !filters.selectedSemester && 
      uniqueSemesters.value.length > 0) {
    filters.selectedSemester = uniqueSemesters.value[0];
  }
}, { immediate: true });

// 将筛选结果发送给父组件
const emit = defineEmits(['filter-data']);
watch(filteredData, (newVal) => {
  emit('filter-data', newVal);
});


// 暴露筛选器状态给父组件
defineExpose({
  getFilters: () => ({ ...filters })
});

</script>

<style scoped>
.selectbar {
  display: flex;
  align-items: center;
  padding: 15px 0;
  height: auto !important;
  background-color: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 20px;
}

.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  flex-wrap: wrap;
  gap: 10px;
}

.filter-item {
  flex: 1;
  min-width: 180px;
}

.filter-item .el-input,
.filter-item .el-select {
  width: 100%;
}

@media (max-width: 1200px) {
  .filter-bar { gap: 8px; }
  .filter-item { min-width: 48%; }
}

@media (max-width: 768px) {
  .filter-item { min-width: 100%; }
}
</style>