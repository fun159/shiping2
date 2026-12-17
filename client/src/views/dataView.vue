<script setup lang="ts">
import { onMounted, reactive } from "vue";
import axios from 'axios'
import { ElMessage } from 'element-plus'
import FilterCom from '../components/filterCom.vue';
import DataTableCom from '../components/dataTableCom.vue';
import config from '../../config.ts';

// 列配置
const columns = {
  "semester": '学期',
  "teacher_college": '学院',
  "course_name": '课程名',
  "teacher_number": '教师工号',
  "teacher": '任课教师',
  "date": '日期',
  "class_time": '上课时间',
  "class_name": '班级',
  "enrollment": '选课人数',
  "attendance": '出勤人数',
  "attendance_rate": '出勤率',
  "three_front": '前三排人数',
  "head_up": '抬头率',
  "fixed_time": '教师固定讲台时间占比',
  "writing_time": '教师板书时间占比',
  "inter_time": '教师互动次数'
}

// 类型定义
interface classInfo {
  attendance: number;
  attendance_rate: string;
  class_time: string;
  classroom: string;
  course_name: string;
  date: string;
  enrollment: number;
  semester: string;
  teacher: string;
  class_name: string;
  [key: string]: any;
}

// 响应式数据
const data = reactive({
  data: [] as classInfo[],
})

// 方法
const dataFetch = async () => {
  try {
    const baseURL = config.apiBaseURL;
    const res = await axios.get(`${baseURL}/home/home_info`);
    data.data = res.data.data
  } catch (error) {
    ElMessage.error('数据加载失败')
  }
}

// 生命周期
onMounted(async () => {
  await dataFetch();
});
</script>

<template>
  <div class="container">
    <el-container class="content">
      <el-header height="auto">
        <FilterCom 
          :source-data="data.data"
          :visible-fields="['selectedSemester','courseFilter','teacherFilter','classFilter', 'weekFilter']"
        >
          <template v-slot:filteredData="{ filteredData }">
            <el-main class="levels">
              <DataTableCom
                :columns="columns"
                :table-data="filteredData"
                :export-file-name="'出勤数据'"
              />
            </el-main>
          </template>
        </FilterCom>
      </el-header>
    </el-container>
  </div>
</template>

<style scoped>
.container {
  font-family: 'Segoe UI', Arial, sans-serif;
  margin-left: 200px;
  background: white;
  min-height: 100vh;
}
.levels {
  padding: 0;
}
</style>