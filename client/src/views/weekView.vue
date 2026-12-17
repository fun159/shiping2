<template>
  <div class="page-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">校级周报</h1>
        <div class="week-selector">
          <select v-model="currentWeek" @change="filterDataByWeek">
            <option v-for="week in 18" :key="week" :value="week">第 {{ week }} 周</option>
          </select>
        </div>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- 模块1：周期概况 -->
      <div class="module-card">
        <div class="module-header">
          <h2 class="module-title">本周期概况</h2>
        </div>
        <div class="module-body">
          <div class="stats-grid">
            <!-- 周均出勤率卡片 -->
            <div class="stat-card">
              <div class="card-header">
                <span class="card-icon">📊</span>
                <h3 class="card-title">周均出勤率</h3>
              </div>
              <div class="card-body">
                <div class="stat-value">{{ overallStats.averageAttendanceRate.toFixed(1) }}%</div>
                <div class="stat-status" :class="getStatusClass(overallStats.averageAttendanceRate, 90, 80)">
                  {{ getStatusIndicator(overallStats.averageAttendanceRate, 90, 80) }}
                </div>
              </div>
              <div class="card-footer">
                <small>计算公式：所有课程出勤率平均值</small>
              </div>
            </div>

            <!-- 周均抬头率卡片 -->
            <div class="stat-card">
              <div class="card-header">
                <span class="card-icon">👀</span>
                <h3 class="card-title">周均抬头率</h3>
              </div>
              <div class="card-body">
                <div class="stat-value">{{ overallStats.averageHeadUpRate.toFixed(1) }}%</div>
                <div class="stat-status" :class="getStatusClass(overallStats.averageHeadUpRate, 75, 60)">
                  {{ getStatusIndicator(overallStats.averageHeadUpRate, 75, 60) }}
                </div>
              </div>
              <div class="card-footer">
                <small>计算公式：所有课程抬头率平均值</small>
              </div>
            </div>

            <!-- 互动课程占比卡片 -->
            <div class="stat-card">
              <div class="card-header">
                <span class="card-icon">💬</span>
                <h3 class="card-title">互动课程占比</h3>
              </div>
              <div class="card-body">
                <div class="stat-value">{{ overallStats.interactiveCourseRate.toFixed(1) }}%</div>
                <div class="stat-status" :class="getStatusClass(overallStats.interactiveCourseRate, 70, 50)">
                  {{ getStatusIndicator(overallStats.interactiveCourseRate, 70, 50) }}
                </div>
              </div>
              <div class="card-footer">
                <small>计算公式：有互动课程数/总课程数</small>
              </div>
            </div>

            <!-- 本周课程数卡片 -->
            <div class="stat-card">
              <div class="card-header">
                <span class="card-icon">📚</span>
                <h3 class="card-title">本周课程数</h3>
              </div>
              <div class="card-body">
                <div class="stat-value">{{ overallStats.totalCourses }}</div>
                <div class="stat-status status-info">总计</div>
              </div>
              <div class="card-footer">
                <small>本周所有课程总数</small>
              </div>
            </div>

            <!-- 教师数量卡片 -->
            <div class="stat-card">
              <div class="card-header">
                <span class="card-icon">👨‍🏫</span>
                <h3 class="card-title">教师数量</h3>
              </div>
              <div class="card-body">
                <div class="stat-value">{{ overallStats.totalTeachers }}</div>
                <div class="stat-status status-info">去重统计</div>
              </div>
              <div class="card-footer">
                <small>参与授课的教师总数</small>
              </div>
            </div>

            <!-- 优质课程占比卡片 -->
            <div class="stat-card">
              <div class="card-header">
                <span class="card-icon">🏆</span>
                <h3 class="card-title">优质课程占比</h3>
              </div>
              <div class="card-body">
                <div class="stat-value">{{ overallStats.qualifiedCourseRate.toFixed(1) }}%</div>
                <div class="stat-status" :class="getStatusClass(overallStats.qualifiedCourseRate, 70, 50)">
                  {{ getStatusIndicator(overallStats.qualifiedCourseRate, 70, 50) }}
                </div>
              </div>
              <div class="card-footer">
                <small>出勤率≥80%且前排率≥60%的课程占比</small>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 模块2：学院表现 -->
      <div class="module-card">
        <div class="module-header">
          <h2 class="module-title">学院表现</h2>
        </div>
        <div class="module-body">
          <div class="colleges-grid">
            <div class="college-card" v-for="(college, index) in sortedColleges" :key="college.id">
              <div class="college-header">
                <h4 class="college-name">{{ college.name }}</h4>
                <div class="college-metrics">
                  <span class="metric-item">课程数: {{ college.courseCount }}</span>
                  <span class="metric-item">教师数: {{ college.teacherCount }}</span>
                </div>
              </div>
              <!-- 绑定数组ref的索引，确保DOM与数据一一对应 -->
              <div class="radar-chart-container">
                <div :ref="(el) => (radarChartRefs[index] = el as HTMLDivElement | null)" class="radar-chart"></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 模块3：问题课程追踪 -->
      <div class="module-card">
        <div class="module-header">
          <h2 class="module-title">问题课程追踪(按学院统计)</h2>
        </div>
        <div class="module-body">
          <!-- 修改点2：新增统计说明区域，明确各类问题课程的判定规则 -->
            <div class="stats-desc" style="margin-bottom: 16px; color: #595959; font-size: 14px;">
              <p>统计规则：</p>
              <ul style="margin: 8px 0 0 20px; line-height: 1.5;">
                <li>低抬头率课程：抬头率＜60% 的课程</li>
                <li>低出勤率课程：出勤率＜80% 的课程</li>
                <li>重点关注课程：零互动且抬头率＜40% 的课程</li>
              </ul>
            </div>
            <div class="data-table">
              <table class="college-stats-table" v-if="collegeProblemStats.length > 0">
                <thead>
                  <tr>
                    <!-- 修改点5：表头从“课程、教师”等明细字段改为学院统计维度 -->
                    <th>学院名称</th>
                    <th>总课程数</th>
                    <th>低抬头率课程数</th>
                    <th>低出勤率课程数</th>
                    <th>重点关注课程数</th>
                    <th>问题课程占比</th>
                  </tr>
                </thead>
                <tbody>
                  <!-- 修改点6：循环项从单个课程改为学院统计项 -->
                  <tr v-for="stat in collegeProblemStats" :key="stat.collegeId">
                    <td>{{ stat.collegeName }}</td>
                    <td>{{ stat.totalCourses }}</td>
                    <!-- 修改点7：为数值添加状态样式（根据数量是否为0显示不同颜色） -->
                    <td>
                      <span :class="stat.lowHeadUpCount > 0 ? 'count-warning' : 'count-normal'">
                        {{ stat.lowHeadUpCount }}
                      </span>
                    </td>
                    <td>
                      <span :class="stat.lowAttendanceCount > 0 ? 'count-warning' : 'count-normal'">
                        {{ stat.lowAttendanceCount }}
                      </span>
                    </td>
                    <td>
                      <span :class="stat.keyAttentionCount > 0 ? 'count-danger' : 'count-normal'">
                        {{ stat.keyAttentionCount }}
                      </span>
                    </td>
                    <!-- 修改点8：问题课程占比根据比例显示不同颜色（正常/警告/危险） -->
                    <td>
                      <span :class="getProblemRateClass(stat.problemCourseRate)">
                        {{ stat.problemCourseRate.toFixed(1) }}%
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
              <div class="no-data" v-else>本周没有问题课程统计数据</div>
            </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue';
import axios from 'axios';
import * as echarts from 'echarts';
import config from '../../config.ts';

// 类型定义
interface RawCourseData {
  id: number;
  semester: string;
  teacher_college: string; // 学院
  course_name: string;     // 课程名
  teacher: string;         // 教师
  teacher_id: string;      // 教师工号（关键：用于去重统计）
  class_name: string;      // 班级
  date: string;            // 日期，包含"第x周"信息
  attendance: number;      // 出勤人数
  attendance_rate: number; // 出勤率(%)
  three_front_rate: number;// 前三排率(%)
  head_up: number;         // 抬头率(%)
  inter_time: number;      // 互动次数
  [key: string]: any;      // 其他可能的字段
}

interface OverallStats {
  averageAttendanceRate: number; // 周均出勤率
  averageHeadUpRate: number;     // 周均抬头率
  interactiveCourseRate: number; // 互动课程占比
  totalCourses: number;          // 本周课程总数
  totalTeachers: number;         // 教师数量(去重)
  qualifiedCourseRate: number;   // 优质课程占比
}

interface CollegeData {
  id: number;
  name: string;
  averageAttendanceRate: number; // 平均出勤率
  averageThreeFrontRate: number; // 平均前排率
  averageHeadUpRate: number;     // 平均抬头率
  averageInteractionTime: number;// 平均互动次数
  courseCount: number;           // 课程数量
  teacherCount: number;          // 教师数量(去重)
}

// 新增：学院问题课程统计类型
interface CollegeProblemStats {
  collegeId: number;          // 学院ID
  collegeName: string;        // 学院名称
  totalCourses: number;       // 学院总课程数
  lowHeadUpCount: number;     // 低抬头率课程数（<60%）
  lowAttendanceCount: number; // 低出勤率课程数（<80%）
  keyAttentionCount: number;  // 重点关注课程数（零互动+抬头率<40%）
  problemCourseRate: number;  // 问题课程占比
}

// 响应式数据
const currentWeek = ref<number>(1);
const sidebarWidth = ref<string>('220px');
const allData = ref<RawCourseData[]>([]);
const filteredData = ref<RawCourseData[]>([]);
const overallStats = ref<OverallStats>({
  averageAttendanceRate: 0,
  averageHeadUpRate: 0,
  interactiveCourseRate: 0,
  totalCourses: 0,
  totalTeachers: 0,
  qualifiedCourseRate: 0
});
// const lowHeadUpCourses = ref<RawCourseData[]>([]);
// const lowAttendanceCourses = ref<RawCourseData[]>([]);
// const zeroInteractionCourses = ref<RawCourseData[]>([]);
// 移除原有的单课程列表，新增学院统计数据
const collegeProblemStats = ref<CollegeProblemStats[]>([]);
const collegesData = ref<CollegeData[]>([]);
const sortedColleges = ref<CollegeData[]>([]);

// 关键修复：用数组存储雷达图ref，确保与v-for索引匹配
const radarChartRefs = ref<(HTMLDivElement | null)[]>([]);

// 工具函数：百分比转换
const parsePercentage = (value: string): number => {
  return parseFloat(value.replace('%', '')) || 0;
};

// 数据转换
const transformRawData = (rawData:any[]): RawCourseData[] => {
  return rawData.map(item => ({
    ...item,
    attendance_rate: parsePercentage(item.attendance_rate),
    three_front_rate: parsePercentage(item.three_front_rate),
    head_up: parsePercentage(item.head_up),
    inter_time: Number(item.inter_time) || 0,
    // teacher_id: item.teacher_id || item.teacher, // 兼容可能的字段缺失
    id: item.ccid || item.c_c_instance_id, // 兼容不同ID字段（原仅用item.id）
    teacher_id: item.teacher_number || item.teacher_id || item.teacher // 兼容教师ID字段
  }));
};

// 数据获取
const dataFetch = async () => {
  try {
    const baseURL = config.apiBaseURL;
    const res = await axios.get(`${baseURL}/home/home_info`);
    // 1. 转换原始数据格式
    allData.value = transformRawData(res.data.data);
    // 2. 新增：计算最大周次（最后一周）并更新默认选中周
    const lastWeek = getMaxWeek(allData.value);
    currentWeek.value = lastWeek; // 将默认周次设为最后一周
    // 3. 按最后一周筛选数据并渲染页面
    filterDataByWeek();
  } catch (error) {
    console.error("数据获取失败:", error);
  }
};

// 新增：从所有课程数据中提取最大有效周次（1-18周）
const getMaxWeek = (data: RawCourseData[]): number => {
  if (data.length === 0) return 1; // 无数据时默认显示第1周
  const weekReg = /第(\d+)周/; // 匹配日期中的“第x周”格式（如“2024-05-20 第10周”）
  const validWeeks: number[] = [];

  data.forEach(item => {
    const matchResult = item.date.match(weekReg);
    if (matchResult && matchResult[1]) {
      const week = Number(matchResult[1]);
      // 仅保留1-18周的有效数据（与下拉框选项范围一致）
      if (!isNaN(week) && week >= 1 && week <= 18) {
        validWeeks.push(week);
      }
    }
  });

  // 有有效周次则返回最大值，无则默认第1周
  return validWeeks.length > 0 ? Math.max(...validWeeks) : 1;
};

// 周次筛选
const filterDataByWeek = () => {
  const weekPattern = new RegExp(`第${currentWeek.value}周`);
  filteredData.value = allData.value.filter(item => weekPattern.test(item.date));
  processFilteredData();
};

// 数据处理
const processFilteredData = () => {
  if (filteredData.value.length === 0) {
    resetStats();
    return;
  }
  
  calculateOverallStats();
  // findLowHeadUpCourses();
  // findLowAttendanceCourses();
  // findZeroInteractionCourses();
  calculateCollegesData();
  calculateCollegeProblemStats(); // 新增：计算学院问题课程统计
  
  // 确保DOM更新后再初始化图表
  nextTick(() => {
    initRadarCharts();
  });
};

// 全局统计计算
const calculateOverallStats = () => {
  const totalCourses = filteredData.value.length;
  const totalAttendance = filteredData.value.reduce((sum, item) => sum + item.attendance_rate, 0);
  const totalHeadUp = filteredData.value.reduce((sum, item) => sum + item.head_up, 0);
  const interactiveCourses = filteredData.value.filter(item => item.inter_time > 0).length;
  const uniqueTeachers = new Set(filteredData.value.map(item => item.teacher_id));
  const qualifiedCourses = filteredData.value.filter(item => item.attendance_rate >= 80 && item.three_front_rate >= 60).length;
  
  overallStats.value = {
    averageAttendanceRate: totalAttendance / totalCourses,
    averageHeadUpRate: totalHeadUp / totalCourses,
    interactiveCourseRate: (interactiveCourses / totalCourses) * 100,
    totalCourses,
    totalTeachers: uniqueTeachers.size,
    qualifiedCourseRate: (qualifiedCourses / totalCourses) * 100
  };
};

// 学院数据计算（增加数据容错）
const calculateCollegesData = () => {
  const collegeGroups: Record<string, { 
    totalAttendance: number;
    totalThreeFront: number;
    totalHeadUp: number;
    totalInteraction: number;
    courseCount: number;
    teachers: Set<string>;
  }> = {};
  
  filteredData.value.forEach(item => {
    const college = item.teacher_college || '未知学院'; // 容错：避免空学院名
    if (!collegeGroups[college]) {
      collegeGroups[college] = {
        totalAttendance: 0,
        totalThreeFront: 0,
        totalHeadUp: 0,
        totalInteraction: 0,
        courseCount: 0,
        teachers: new Set()
      };
    }
    
    collegeGroups[college].totalAttendance += item.attendance_rate;
    collegeGroups[college].totalThreeFront += item.three_front_rate;
    collegeGroups[college].totalHeadUp += item.head_up;
    collegeGroups[college].totalInteraction += item.inter_time;
    collegeGroups[college].courseCount += 1;
    collegeGroups[college].teachers.add(item.teacher_id);
  });
  
  // 转换为数组并排序，确保数据非NaN
  collegesData.value = Object.entries(collegeGroups)
    .map(([name, data], index) => ({
      id: index + 1,
      name,
      averageAttendanceRate: data.courseCount > 0 ? Number((data.totalAttendance / data.courseCount).toFixed(0)) : 0,
      averageThreeFrontRate: data.courseCount > 0 ? Number((data.totalThreeFront / data.courseCount).toFixed(0)) : 0,
      averageHeadUpRate: data.courseCount > 0 ? Number((data.totalHeadUp / data.courseCount).toFixed(0)) : 0,
      averageInteractionTime: data.courseCount > 0 ? Number((data.totalInteraction / data.courseCount).toFixed(0)) : 0,
      courseCount: data.courseCount,
      teacherCount: data.teachers.size
    }))
    .sort((a, b) => a.name.localeCompare(b.name));
  
  sortedColleges.value = [...collegesData.value];
};

// 新增：计算学院问题课程统计
// 新增：计算学院问题课程统计（修复占比异常）
const calculateCollegeProblemStats = () => {
  // 1. 按学院分组统计（新增Set存储问题课程ID，用于去重）
  const collegeProblemGroups: Record<string, {
    totalCourses: number;
    problemCourseIds: Set<string>; // 存储有问题的课程ID（去重）
    lowHeadUpCount: number;        // 低抬头率课程数（可能重复）
    lowAttendanceCount: number;    // 低出勤率课程数（可能重复）
    keyAttentionCount: number;     // 重点关注课程数（可能重复）
  }> = {};

  filteredData.value.forEach(item => {
    const college = item.teacher_college || '未知学院';
    // 初始化学院数据（确保每个学院有唯一的问题课程ID集合）
    if (!collegeProblemGroups[college]) {
      collegeProblemGroups[college] = {
        totalCourses: 0,
        problemCourseIds: new Set(), // 用Set自动去重
        lowHeadUpCount: 0,
        lowAttendanceCount: 0,
        keyAttentionCount: 0
      };
    }

    // 累加总课程数（每门课计1次）
    collegeProblemGroups[college].totalCourses += 1;
    // 假设课程有唯一标识（如course_id），用于去重
    const courseId = item.course_id; 

    // 统计低抬头率课程（<60%）
    if (item.head_up < 60) {
      collegeProblemGroups[college].lowHeadUpCount += 1;
      // 将课程ID加入问题集合（重复ID会被Set自动去重）
      collegeProblemGroups[college].problemCourseIds.add(courseId);
    }

    // 统计低出勤率课程（<80%）
    if (item.attendance_rate < 80) {
      collegeProblemGroups[college].lowAttendanceCount += 1;
      collegeProblemGroups[college].problemCourseIds.add(courseId);
    }

    // 统计重点关注课程（零互动且抬头率<40%）
    if (item.inter_time === 0 && item.head_up < 40) {
      collegeProblemGroups[college].keyAttentionCount += 1;
      collegeProblemGroups[college].problemCourseIds.add(courseId);
    }
  });

  // 2. 转换为统计数组（使用去重后的问题课程数计算占比）
  collegeProblemStats.value = Object.entries(collegeProblemGroups)
    .map(([collegeName, stats], index) => {
      // 关键修复：问题课程总数 = 去重后的课程ID数量
      const uniqueProblemCourseCount = stats.problemCourseIds.size;
      // 计算占比（确保不超过100%）
      const problemCourseRate = stats.totalCourses > 0 
        ? (uniqueProblemCourseCount / stats.totalCourses) * 100 
        : 0;

      return {
        collegeId: index + 1,
        collegeName,
        totalCourses: stats.totalCourses,
        // 保留各类问题的原始计数（用于明细展示）
        lowHeadUpCount: stats.lowHeadUpCount,
        lowAttendanceCount: stats.lowAttendanceCount,
        keyAttentionCount: stats.keyAttentionCount,
        uniqueProblemCourseCount, // 去重后的问题课程总数
        problemCourseRate         // 占比（0-100%之间）
      };
    })
    .sort((a, b) => b.problemCourseRate - a.problemCourseRate);
};

// 重置统计
const resetStats = () => {
  overallStats.value = {
    averageAttendanceRate: 0,
    averageHeadUpRate: 0,
    interactiveCourseRate: 0,
    totalCourses: 0,
    totalTeachers: 0,
    qualifiedCourseRate: 0
  };
  
  // lowHeadUpCourses.value = [];
  // lowAttendanceCourses.value = [];
  // zeroInteractionCourses.value = [];
  collegesData.value = [];
  sortedColleges.value = [];
  radarChartRefs.value = [];
  collegeProblemStats.value = []; // 重置学院问题统计
  
  // 清除已存在的图表实例
  radarChartRefs.value.forEach(chartRef => {
    if (chartRef) {
      const chart = echarts.getInstanceByDom(chartRef);
      if (chart) chart.dispose();
    }
  });
};

// 状态判断
const getStatusClass = (value: number, goodThreshold: number, warningThreshold: number) => {
  if (value >= goodThreshold) return 'status-good';
  if (value >= warningThreshold) return 'status-warning';
  return 'status-bad';
};

const getStatusIndicator = (value: number, goodThreshold: number, warningThreshold: number) => {
  if (value >= goodThreshold) return '✅';
  if (value >= warningThreshold) return '⚠️';
  return '❌';
};

// 新增：问题课程占比状态类
const getProblemRateClass = (rate: number) => {
  if (rate === 0) return 'rate-normal';
  if (rate <= 10) return 'rate-warning';
  return 'rate-danger';
};

// 关键修复：雷达图初始化（与数组ref索引匹配）
const initRadarCharts = () => {
  // 清空旧图表实例
  radarChartRefs.value.forEach(chartRef => {
    if (chartRef) {
      const existingChart = echarts.getInstanceByDom(chartRef);
      if (existingChart) existingChart.dispose();
    }
  });
  
  // 遍历学院数据，初始化对应雷达图
  sortedColleges.value.forEach((college, index) => {
    const chartRef = radarChartRefs.value[index];
    if (!chartRef) return; // 确保DOM存在
    
    const chart = echarts.init(chartRef);
    
    // 雷达图配置（优化指标范围，确保数据正常显示）
    const option = {
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c}'
      },
      legend: {
        show: false
      },
      radar: {
        indicator: [
          { name: '出勤率', max: 100 },
          { name: '前排率', max: 100 },
          { name: '抬头率', max: 100 },
          { name: '互动', max: Math.max(10, Math.ceil(college.averageInteractionTime * 2)) }
        ],
        radius: '60%', // 进一步减小半径，为竖向文字留出空间
        center: ['50%', '50%'],
        splitArea: { areaStyle: { color: ['rgba(255,255,255,0.3)'] } },
        axisLine: { lineStyle: { color: '#666' } },
        splitLine: { lineStyle: { color: '#666' } },
        nameGap: 20, // 增加名称与雷达图的距离
        nameTextStyle: { 
          fontSize: 11,
          color: '#333',
          rotate: 90, // 文字旋转90度变为竖向显示
          align: 'center', // 文字居中对齐
          verticalAlign: 'middle' // 垂直方向居中
        }
      },
      series: [
        {
          name: college.name,
          type: 'radar',
          data: [
            {
              value: [
                college.averageAttendanceRate,
                college.averageThreeFrontRate,
                college.averageHeadUpRate,
                college.averageInteractionTime
              ],
              name: college.name
            }
          ],
          itemStyle: { color: '#4096ff' },
          lineStyle: { width: 2, color: '#4096ff' },
          areaStyle: { color: 'rgba(64, 150, 255, 0.2)' },
          label: {
            show: true,
            formatter: function(params:any) {
              const index = params.dataIndex;
              return index < 3 ? `${params.value}` : params.value;
            },
            fontSize: 12,
            color: '#333'
          },
          symbolSize: 6,
          emphasis: {
            symbolSize: 8
          }
        }
      ]
    };

    chart.setOption(option);
    
    // 窗口 resize 适配
    const handleResize = () => chart.resize();
    window.addEventListener('resize', handleResize);
    
    // 组件卸载时移除监听（避免内存泄漏）
    chartRef.addEventListener('beforeunload', () => {
      window.removeEventListener('resize', handleResize);
    });
  });
};

// 侧边栏监听
const setupSidebarListener = () => {
  document.documentElement.style.setProperty('--sidebar-width', sidebarWidth.value);
  const handleResize = () => {
    // 窗口变化时重新调整图表大小
    radarChartRefs.value.forEach(chartRef => {
      if (chartRef) {
        const chart = echarts.getInstanceByDom(chartRef);
        if (chart) chart.resize();
      }
    });
  };
  window.addEventListener('resize', handleResize);
};

// 页面挂载初始化
onMounted(async () => {
  setupSidebarListener();
  await dataFetch();
});
</script>

<style scoped>
/* 全局CSS变量定义 */
:root {
  --sidebar-width: 220px;
  --content-padding: 24px;
}

/* 页面容器 */
.page-container {
  margin-left: var(--sidebar-width);
  transition: margin-left 0.3s ease;
  background-color: #f5f7fa;
  min-height: 100vh;
  box-sizing: border-box;
}

/* 页面头部样式 */
.page-header {
  padding: 20px var(--content-padding);
  background-color: #fff;
  border-bottom: 1px solid #e8e8e8;
}

.header-content {
  display: flex;
  align-items: center;
  width: 100%;
  max-width: 1200px;
}

.page-title {
  margin: 0;
  font-size: 18px;
  color: #1f2329;
  font-weight: 600;
  margin-right: 20px;
}

.week-selector select {
  padding: 6px 12px;
  border-radius: 4px;
  border: 1px solid #d9d9d9;
  font-size: 14px;
  background-color: white;
  outline: none;
  transition: all 0.2s;
}

.week-selector select:focus {
  border-color: #1890ff;
}

/* 主要内容区域样式 */
.main-content {
  padding: var(--content-padding);
  box-sizing: border-box;
  width: 100%;
}

/* 模块卡片通用样式 */
.module-card {
  background-color: #fff;
  border-radius: 2px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  margin-bottom: 24px;
  overflow: hidden;
}

.module-header {
  padding: 16px 24px;
  border-bottom: 1px solid #e8e8e8;
}

.module-title {
  margin: 0;
  font-size: 16px;
  color: #1f2329;
  font-weight: 600;
}

.module-body {
  padding: 24px;
}

/* 全校概况模块样式 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 24px;
}

.stat-card {
  background-color: #fafafa;
  border-radius: 2px;
  padding: 16px;
  border: 1px solid #f0f0f0;
  transition: all 0.3s ease;
}

.stat-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.card-header {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.card-icon {
  font-size: 20px;
  margin-right: 8px;
  color: #4096ff;
}

.card-title {
  font-size: 14px;
  color: #595959;
  margin: 0;
  font-weight: 500;
}

.card-body {
  margin-bottom: 12px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1f2329;
  margin-bottom: 8px;
  line-height: 1.2;
}

.stat-status {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  color: white;
}

.status-good {
  background-color: #52c41a;
}

.status-warning {
  background-color: #faad14;
}

.status-bad {
  background-color: #ff4d4f;
}

.status-info {
  background-color: #4096ff;
}

.card-footer {
  color: #8c8c8c;
  font-size: 12px;
}

/* 学院统计表样式 */
.college-stats-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.college-stats-table th,
.college-stats-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid #f0f0f0;
  color: #1f2329;
}

.college-stats-table th {
  background-color: #f5f5f5;
  color: #595959;
  font-weight: 500;
  white-space: nowrap; /* 表头不换行 */
}

.college-stats-table tr:last-child td {
  border-bottom: none;
}

/* 统计数字状态样式（区分问题严重程度） */
.count-normal {
  color: #52c41a; /* 正常：绿色 */
  font-weight: 500;
}

.count-warning {
  color: #faad14; /* 警告：橙色 */
  font-weight: 500;
}

.count-danger {
  color: #ff4d4f; /* 危险：红色 */
  font-weight: 500;
}

/* 问题课程占比样式 */
.rate-normal {
  color: #52c41a;
  font-weight: 500;
}

.rate-warning {
  color: #faad14;
  font-weight: 500;
}

.rate-danger {
  color: #ff4d4f;
  font-weight: 500;
}
.data-table {
  background-color: #fafafa;
  border-radius: 2px;
  border: 1px solid #f0f0f0;
  overflow: hidden;
  overflow-x: auto;
}

.table-title {
  font-size: 14px;
  color: #595959;
  margin: 0;
  padding: 12px 16px;
  border-bottom: 1px solid #f0f0f0;
  font-weight: 500;
}

.course-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.course-table th,
.course-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid #f0f0f0;
  color: #1f2329;
}

.course-table th {
  background-color: #f5f5f5;
  color: #595959;
  font-weight: 500;
}

.course-table tr:last-child td {
  border-bottom: none;
}

/* .inline-status {
  margin-left: 8px;
  padding: 1px 6px;
  border-radius: 10px;
  font-size: 12px;
}

.interaction-indicator {
  text-align: center;
  font-weight: bold;
} */

.interaction-indicator.✓ {
  color: #52c41a;
}

.interaction-indicator.✘ {
  color: #ff4d4f;
}

.no-data {
  padding: 24px;
  text-align: center;
  color: #8c8c8c;
  font-size: 14px;
  border-bottom: 1px solid #f0f0f0;
}

/* 学院表现模块样式（关键：确保图表容器有明确尺寸） */
.ranking-title {
  font-size: 16px;
  color: #595959;
  margin: 0 0 24px 0;
  font-weight: 600;
}

.colleges-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 24px;
}

.college-card {
  background-color: #fafafa;
  border-radius: 6px;
  border: 1px solid #f0f0f0;
  padding: 16px;
  transition: all 0.3s ease;
}

.college-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.college-header {
  margin-bottom: 16px;
}

.college-name {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #1f2329;
  font-weight: 600;
}

.college-metrics {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #595959;
}

.metric-item {
  display: flex;
  align-items: center;
}

.metric-item::before {
  content: "•";
  margin-right: 4px;
  font-size: 14px;
}

/* 关键：雷达图容器必须有明确宽高 */
.radar-chart-container {
  width: 100%;
  height: 280px; /* 增加高度，确保图表可见 */
  position: relative;
}

.radar-chart {
  width: 100%;
  height: 100%;
}

/* 响应式适配 */
@media (max-width: 992px) {
  :root {
    --sidebar-width: 80px;
  }
  
  .colleges-grid {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  }
}

@media (max-width: 768px) {
  :root {
    --sidebar-width: 0;
    --content-padding: 16px;
  }
  
  .tables-container {
    grid-template-columns: 1fr;
  }
  
  .header-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .week-selector {
    margin-left: 0;
    width: 100%;
  }
  
  .week-selector select {
    width: 100%;
  }
  
  .colleges-grid {
    grid-template-columns: 1fr;
  }
  
  .radar-chart-container {
    height: 250px; /* 移动端适配高度 */
  }
}


body.sidebar-collapsed {
  --sidebar-width: 80px;
}

body.sidebar-hidden {
  --sidebar-width: 0;
}
</style>