<template>
<div class="page-container" ref="pageContainer">
  <div class="content">
    <!-- 页面头部 -->
   <div class="page-header">
    <div class="header-content">
      <!-- 标题 -->
      <h1 class="page-title">院级周报</h1>
      
      <!-- 周次选择 + 学院选择 - 始终显示在右侧 -->
      <div class="selectors" style="margin-left: auto;">
        <div class="week-selector">
          <select v-model="currentWeek" @change="filterDataByWeek">
            <option v-for="week in 18" :key="week" :value="week">第 {{ week }} 周</option>
          </select>
        </div>

        <div class="college-selector">
          <select v-model="selectedCollege" @change="filterDataByCollege">
            <option v-for="c in collegeOptions" :key="c" :value="c">{{ c }}</option>
          </select>
        </div>
      </div>
  </div>
</div>
    
    <!-- 标签页导航 -->
    <div class="tab-navigation">
      <button 
        class="tab-button" 
        :class="{ active: activeTab === 'weekly' }"
        @click="activeTab = 'weekly'"
      >
        本周统计
      </button>
      <button 
        class="tab-button" 
        :class="{ active: activeTab === 'history' }"
        @click="activeTab = 'history'"
      >
        历史趋势
      </button>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- 本周统计内容 -->
      <div v-if="activeTab === 'weekly'">
        <!-- 加载状态 -->
        <div v-if="loading" class="loading-container">
          <div class="loading-spinner"></div>
          <p>数据加载中...</p>
        </div>

        <!-- 错误状态 -->
        <div v-if="error" class="error-container">
          <h3>数据加载失败</h3>
          <p>{{ error }}</p>
          <button @click="fetchData">重试</button>
        </div>

        <!-- 模块1：本学院概况 -->
        <div class="module-card" v-if="!loading && !error">
          <div class="module-header">
            <h2 class="module-title">学院概况 </h2>
          </div>
          <div class="module-body">
            <div class="stats-grid">
              <!-- 1 出勤率 -->
              <div class="stat-card">
                <div class="card-header">
                  <span class="card-icon">📊</span>
                  <h3 class="card-title">出勤率</h3>
                </div>
                <div class="card-body">
                  <div class="stat-value">{{ overallStats.averageAttendanceRate !== null ? overallStats.averageAttendanceRate.toFixed(1) + '%' : '—' }}</div>
                  <div class="card-footer"><small>本学院第{{ currentWeek }}周平均出勤率</small></div>
                </div>
              </div>

              <!-- 2 出勤率排名 -->
              <div class="stat-card">
                <div class="card-header">
                  <span class="card-icon">🏅</span>
                  <h3 class="card-title">出勤率排名</h3>
                </div>
                <div class="card-body">
                  <div class="stat-value">{{ attendanceRankDisplay }}</div>
                  <div class="card-footer"><small>本学院在全校第{{ currentWeek }}周出勤率排名</small></div>
                </div>
              </div>
                
              <!-- 3 抬头率 -->
              <div class="stat-card">
                <div class="card-header">
                  <span class="card-icon">👀</span>
                  <h3 class="card-title">抬头率</h3>
                </div>
                <div class="card-body">
                  <div class="stat-value">{{ overallStats.averageHeadUpRate !== null ? overallStats.averageHeadUpRate.toFixed(1) + '%' : '—' }}</div>
                  <div class="card-footer"><small>本学院第{{ currentWeek }}周平均抬头率</small></div>
                </div>
              </div>

              <!-- 4 抬头率排名 -->
              <div class="stat-card">
                <div class="card-header">
                  <span class="card-icon">🎯</span>
                  <h3 class="card-title">抬头率排名</h3>
                </div>
                <div class="card-body">
                  <div class="stat-value">{{ headUpRankDisplay }}</div>
                  <div class="card-footer"><small>本学院在全校第{{ currentWeek }}周抬头率排名</small></div>
                </div>
              </div>

              <!-- 5 本学院优秀课程占比 -->
              <div class="stat-card">
                <div class="card-header">
                  <span class="card-icon">💎</span>
                  <h3 class="card-title">本学院优秀课程占比</h3>
                </div>
                <div class="card-body">
                  <div class="stat-value">{{ overallStats.collegeQualifiedRate !== null ? overallStats.collegeQualifiedRate.toFixed(1) + '%' : '—' }}</div>
                  <div class="card-footer"><small>出勤率≥80% 且 前三排率≥60%</small></div>
                </div>
              </div>

              <!-- 6 在全校中优秀课程占比 -->
              <div class="stat-card">
                <div class="card-header">
                  <span class="card-icon">🌐</span>
                  <h3 class="card-title">在全校中优秀课程占比</h3>
                </div>
                <div class="card-body">
                  <div class="stat-value">{{ overallStats.collegeQualifiedShare !== null ? overallStats.collegeQualifiedShare.toFixed(1) + '%' : '—' }}</div>
                  <div class="card-footer"><small>本学院优质课程占全校优质课程的比例</small></div>
                </div>
              </div>

              <!-- 7 课程数 -->
              <div class="stat-card">
                <div class="card-header">
                  <span class="card-icon">📚</span>
                  <h3 class="card-title">课程数</h3>
                </div>
                <div class="card-body">
                  <div class="stat-value">{{ overallStats.totalCourses }}</div>
                  <div class="card-footer"><small>本学院第{{ currentWeek }}周课程总数</small></div>
                </div>
              </div>

              <!-- 8 班级数 -->
              <div class="stat-card">
                <div class="card-header">
                  <span class="card-icon">👥</span>
                  <h3 class="card-title">班级数</h3>
                </div>
                <div class="card-body">
                  <div class="stat-value">{{ overallStats.classCount }}</div>
                  <div class="card-footer"><small>本学院第{{ currentWeek }}周涉及的班级数量</small></div>
                </div>
              </div>

              <!-- 9 教师数 -->
              <div class="stat-card">
                <div class="card-header">
                  <span class="card-icon">👨‍🏫</span>
                  <h3 class="card-title">教师数</h3>
                </div>
                <div class="card-body">
                  <div class="stat-value">{{ overallStats.totalTeachers }}</div>
                  <div class="card-footer"><small>本学院第{{ currentWeek }}周授课教师（去重）</small></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 模块2：院级表现（四个图表） -->
        <div class="module-card" v-if="!loading && !error">
          <div class="module-header">
            <h2 class="module-title">院级表现 </h2>
            <div class="chart-loading-indicator" v-if="chartLoading">
              <div class="mini-spinner"></div>
              <span>图表加载中...</span>
            </div>
          </div>
          <div class="module-body">
            <div class="charts-container">
              <!-- 第一排图表 -->
              <div class="chart-row">
                <!-- 同一学院不同专业的柱状对比图 -->
                <div class="chart-container">
                  <h3 class="chart-title">各专业出勤率对比</h3>
                  <div v-if="chartLoading" class="chart-loading">
                    <div class="loading-spinner"></div>
                  </div>
                  <div ref="majorBarChart" class="chart" style="width: 100%; height: 100%; min-height: 250px;"></div>
                </div>
                
                <!-- 同一专业不同年级的柱状对比图 -->
                <div class="chart-container">
                  <h3 class="chart-title">各年级抬头率对比</h3>
                  <div v-if="chartLoading" class="chart-loading">
                    <div class="loading-spinner"></div>
                  </div>
                  <div ref="gradeBarChart" class="chart" style="width: 100%; height: 100%; min-height: 250px;"></div>
                </div>
              </div>
              
              <!-- 第二排图表 -->
              <div class="chart-row">
                <!-- 不同周的折线成长趋势图 -->
                <div class="chart-container">
                  <h3 class="chart-title">所有周出勤率趋势</h3>
                  <div v-if="chartLoading" class="chart-loading">
                    <div class="loading-spinner"></div>
                  </div>
                  <div ref="weekTrendChart" class="chart" style="width: 100%; height: 100%; min-height: 250px;"></div>
                </div>
                
                <!-- 单节课抬头率变化趋势图部分 -->
                <div class="chart-container">
                  <h3 class="chart-title">
                    单节课抬头率变化趋势
                    <span v-if="lowestAttendanceDate && lowestAttendanceWeek" class="chart-subtitle">
                      ({{ lowestAttendanceWeek }} - {{ lowestAttendanceDate }})
                    </span>
                  </h3>
                  <div v-if="chartLoading" class="chart-loading">
                    <div class="loading-spinner"></div>
                  </div>
                  <div ref="lessonTrendChart" class="chart" style="width: 100%; height: 100%; min-height: 250px;"></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 模块3：问题课程追踪 -->
        <div class="module-card" v-if="!loading && !error">
          <div class="module-header">
            <h2 class="module-title">问题课程追踪 </h2>
          </div>
          <div class="module-body">
            <div class="tables-container top-tables">
              <!-- 低抬头率课程TOP10表格 -->
              <div class="data-table">
                <h3 class="table-title">低抬头率课程 TOP10（<60%）</h3>
                <table class="course-table" v-if="lowHeadUpCourses.length > 0">
                  <thead>
                    <tr>
                      <th>课程</th>
                      <th>教师</th>
                      <th>抬头率</th>
                      <th>出勤率</th>
                      <th>互动</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="course in lowHeadUpCourses" :key="course.id">
                      <td>{{ course.course_name }}</td>
                      <td>{{ course.teacher }}</td>
                      <td>
                        <span>{{ course.head_up }}%</span>
                        <span class="inline-status" :class="getStatusClass(course.head_up, 60, 60)">
                          {{ getStatusIndicator(course.head_up, 60, 60) }}
                        </span>
                      </td>
                      <td>{{ course.attendance_rate }}%</td>
                      <td class="interaction-indicator">{{ course.inter_time>0 ? '✓' : '✘' }}</td>
                    </tr>
                  </tbody>
                </table>
                <div class="no-data" v-else>第{{ currentWeek }}周没有低抬头率课程数据</div>
              </div>

              <!-- 低出勤率课程TOP10表格 -->
              <div class="data-table">
                <h3 class="table-title">低出勤率课程 TOP10（<70%）</h3>
                <table class="course-table" v-if="lowAttendanceCourses.length > 0">
                  <thead>
                    <tr>
                      <th>课程</th>
                      <th>教师</th>
                      <th>出勤率</th>
                      <th>抬头率</th>
                      <th>互动</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="course in lowAttendanceCourses" :key="course.id">
                      <td>{{ course.course_name }}</td>
                      <td>{{ course.teacher }}</td>
                      <td>
                        <span>{{ course.attendance_rate }}%</span>
                        <span class="inline-status" :class="getStatusClass(course.attendance_rate, 80, 80)">
                          {{ getStatusIndicator(course.attendance_rate, 80, 80) }}
                        </span>
                      </td>
                      <td>{{ course.head_up }}%</td>
                      <td class="interaction-indicator">{{ course.inter_time>0 ? '✓' : '✘' }}</td>
                    </tr>
                  </tbody>
                </table>
                <div class="no-data" v-else>第{{ currentWeek }}周没有低出勤率课程数据</div>
              </div>
            </div>

            <!-- 零互动课程清单表格 -->
            <div class="data-table bottom-table">
              <h3 class="table-title">零互动课程清单（零互动且抬头率低于40%的课程）</h3>
              <table class="course-table" v-if="zeroInteractionCourses.length > 0">
                <thead>
                  <tr>
                    <th>课程</th>
                    <th>上课日期</th>
                    <th>抬头率</th>
                    <th>出勤率</th>
                    <th>教师</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="course in zeroInteractionCourses" :key="course.id">
                    <td>{{ course.course_name }}</td>
                    <td>{{ course.date }}</td>
                    <td>{{ course.head_up }}%</td>
                    <td>{{ course.attendance_rate }}%</td>
                    <td>{{ course.teacher }}</td>
                  </tr>
                </tbody>
              </table>
              <div class="no-data" v-else>第{{ currentWeek }}周没有零互动课程数据</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 历史统计内容 -->
      <div v-if="activeTab === 'history'">
        <!-- 加载状态 -->
        <div v-if="loading" class="loading-container">
          <div class="loading-spinner"></div>
          <p>数据加载中...</p>
        </div>

        <!-- 错误状态 -->
        <div v-if="error" class="error-container">
          <h3>数据加载失败</h3>
          <p>{{ error }}</p>
          <button @click="fetchData">重试</button>
        </div>

          <!-- 历史统计图表 -->
  <div class="module-card" v-if="!loading && !error">
    <div class="module-header">
      <h2 class="module-title">
        历史趋势统计
      </h2>
    </div>
    <div class="module-body">
      <!-- 排名指标 -->
      <div class="history-rank-stats">
        <div class="history-rank-card">
          <div class="history-rank-header">
            <span class="history-rank-icon">🏅</span>
            <h3 class="history-rank-title">本学院在全校出勤率排名</h3>
          </div>
          <div class="history-rank-value">{{ attendanceRankDisplay }}</div>
          <div class="history-rank-footer">基于第{{ currentWeek }}周数据</div>
        </div>
        
        <div class="history-rank-card">
          <div class="history-rank-header">
            <span class="history-rank-icon">🎯</span>
            <h3 class="history-rank-title">本学院在全校抬头率排名</h3>
          </div>
          <div class="history-rank-value">{{ headUpRankDisplay }}</div>
          <div class="history-rank-footer">基于第{{ currentWeek }}周数据</div>
        </div>
      </div>
      
      <div class="charts-container">
        <div class="chart-row">
          <!-- 出勤率历史趋势图 -->
          <div class="chart-container">
            <h3 class="chart-title">出勤率历史趋势</h3>
            <div v-if="chartLoading" class="chart-loading">
              <div class="loading-spinner"></div>
            </div>
            <div ref="attendanceHistoryChart" class="chart" style="width: 100%; height: 100%; min-height: 250px;"></div>
          </div>
          
          <!-- 抬头率历史趋势图 -->
          <div class="chart-container">
            <h3 class="chart-title">抬头率历史趋势</h3>
            <div v-if="chartLoading" class="chart-loading">
              <div class="loading-spinner"></div>
            </div>
            <div ref="headUpHistoryChart" class="chart" style="width: 100%; height: 100%; min-height: 250px;"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
    </div>
  </div>
</div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, computed, onUnmounted, watch } from 'vue';
import axios from 'axios';
import * as echarts from 'echarts';

// 导入配置文件
import config from '../../config'; // 根据您的实际路径调整

// 使用配置文件中的 API 基础 URL
const baseURL = config.apiBaseURL;


// ----------------- 类型定义 -----------------
interface RawCourseData {
  id: number;
  semester: string;
  teacher_college: string;
  course_name: string;
  teacher: string;
  teacher_id: string;
  class_name: string;
  date: string;
  attendance: number;
  attendance_rate: number;
  three_front_rate: number;
  head_up: number;
  inter_time: number;
  class_time?: string;
  [key: string]: any;
}

interface OverallStats {
  averageAttendanceRate: number | null;
  averageHeadUpRate: number | null;
  interactiveCourseRate: number | null;
  totalCourses: number;
  totalTeachers: number;
  qualifiedCourseRate: number | null;
  collegeQualifiedRate: number | null;
  collegeQualifiedShare: number | null;
  classCount: number;
}

// ----------------- 响应式变量 -----------------
const currentWeek = ref<number>(1); // 当前周次
const selectedCollege = ref<string>('计算机学院');
const loading = ref<boolean>(true);
const error = ref<string>('');
const chartLoading = ref<boolean>(false);

// 历史趋势新增变量
const activeTab = ref<string>('weekly'); // 当前激活的标签页
const historyCollege = ref<string>(''); // 历史统计选择的学院


// 调试信息
const debugInfo = ref({
  show: true,
  apiResponse: '',
  rawDataCount: 0,
  filteredDataCount: 0
});

// 学院选项（从数据中动态获取）
const collegeOptions = ref<string[]>([]);

// 原始数据存储
const allData = ref<RawCourseData[]>([]);
const filteredData = ref<RawCourseData[]>([]);

const overallStats = ref<OverallStats>({
  averageAttendanceRate: null,
  averageHeadUpRate: null,
  interactiveCourseRate: null,
  totalCourses: 0,
  totalTeachers: 0,
  qualifiedCourseRate: null,
  collegeQualifiedRate: null,
  collegeQualifiedShare: null,
  classCount: 0
});

// 排名显示文本
const attendanceRankDisplay = ref<string>('—');
const headUpRankDisplay = ref<string>('—');

// 问题课程追踪数据
const lowHeadUpCourses = ref<RawCourseData[]>([]);
const lowAttendanceCourses = ref<RawCourseData[]>([]);
const zeroInteractionCourses = ref<RawCourseData[]>([]);

// 图表引用
const majorBarChart = ref<HTMLElement | null>(null);
const gradeBarChart = ref<HTMLElement | null>(null);
const weekTrendChart = ref<HTMLElement | null>(null);
const lessonTrendChart = ref<HTMLElement | null>(null);
const attendanceHistoryChart = ref<HTMLElement | null>(null);
const headUpHistoryChart = ref<HTMLElement | null>(null);

// 存储找到的最低出勤率周次和日期
const lowestAttendanceWeek = ref<string>('');
const lowestAttendanceDate = ref<string>('');

// 页面容器引用
const pageContainer = ref<HTMLElement | null>(null);

// ----------------- 计算属性 -----------------
// 计算当前筛选后的数据
const currentFilteredData = computed(() => {
  return filteredData.value;
});


// ----------------- 历史趋势新增方法 -----------------
// 当历史统计学院改变时更新教师选项
const onHistoryCollegeChange = (): void => {
  // 延迟更新图表，确保DOM更新完成
  setTimeout(() => {
    updateHistoryCharts();
  }, 100);
};

// 更新历史统计图表
const updateHistoryCharts = (): void => {
  // 使用更可靠的方式更新历史图表
  nextTick(() => {
    setTimeout(() => {
      initAttendanceHistoryChart();
      initHeadUpHistoryChart();
    }, 150);
  });
};

// 获取历史统计筛选后的数据
const getHistoryFilteredData = (): RawCourseData[] => {
  let filtered = allData.value;
  
  // 按学院筛选
  if (historyCollege.value) {
    filtered = filtered.filter(item => item.teacher_college === historyCollege.value);
  }

  return filtered;
};

// ----------------- 筛选函数 -----------------
// 筛选数据（按周次和学院筛选）
const filterData = (): void => {
  console.log('筛选数据，周次:', currentWeek.value, '学院:', selectedCollege.value);
  
  // 按周次和学院筛选数据
  filteredData.value = allData.value.filter(item => {
    // 提取周次信息
    const weekMatch = item.date.match(/第(\d+)周/);
    const itemWeek = weekMatch ? parseInt(weekMatch[1]) : 0;
    
    // 同时满足周次和学院条件
    return itemWeek === currentWeek.value && item.teacher_college === selectedCollege.value;
  });
  
  debugInfo.value.filteredDataCount = filteredData.value.length;
  console.log('筛选后数据条数:', filteredData.value.length);
  
  processFilteredData();
};

// 按周次筛选数据
const filterDataByWeek = (): void => {
  console.log('按周次筛选数据:', currentWeek.value);
  filterData();
};

// 按学院筛选数据
const filterDataByCollege = (): void => {
  console.log('按学院筛选数据:', selectedCollege.value);
  filterData();
  // 确保历史趋势的排名也更新
  calculateRankings();
};

// ----------------- 数据处理函数 -----------------
// 处理筛选后的数据
const processFilteredData = (): void => {
  calculateOverallStats();
  calculateProblemCourses();
  calculateRankings();
  
  // 延迟更新图表，确保数据完全处理完成 - 使用更可靠的延迟
  setTimeout(() => {
    updateCharts();
  }, 100);
};

// 计算总体统计
const calculateOverallStats = (): void => {
  const collegeData = currentFilteredData.value;
  console.log('当前筛选数据条数:', collegeData.length);
  
  if (collegeData.length === 0) {
    console.log('没有找到对应数据');
    resetStats();
    return;
  }

  const totalCourses = collegeData.length;
  const totalAttendance = collegeData.reduce((sum, item) => sum + item.attendance_rate, 0);
  const totalHeadUp = collegeData.reduce((sum, item) => sum + item.head_up, 0);
  const interactiveCourses = collegeData.filter(item => item.inter_time > 0).length;
  const uniqueTeachers = new Set(collegeData.map(item => item.teacher_id));
  const uniqueClasses = new Set(collegeData.map(item => item.class_name));
  
  // 优质课程：出勤率≥80% 且 前三排率≥60%
  const qualifiedCourses = collegeData.filter(item => 
    item.attendance_rate >= 80 && item.three_front_rate >= 60
  ).length;

  // 全校优质课程总数（当前周次的所有学院）
  const currentWeekAllData = allData.value.filter(item => {
    const weekMatch = item.date.match(/第(\d+)周/);
    const itemWeek = weekMatch ? parseInt(weekMatch[1]) : 0;
    return itemWeek === currentWeek.value;
  });
  
  const allQualifiedCourses = currentWeekAllData.filter(item => 
    item.attendance_rate >= 80 && item.three_front_rate >= 60
  ).length;

  // 更新总体统计
  overallStats.value = {
    averageAttendanceRate: totalCourses > 0 ? totalAttendance / totalCourses : 0,
    averageHeadUpRate: totalCourses > 0 ? totalHeadUp / totalCourses : 0,
    interactiveCourseRate: totalCourses > 0 ? (interactiveCourses / totalCourses) * 100 : 0,
    totalCourses,
    totalTeachers: uniqueTeachers.size,
    qualifiedCourseRate: totalCourses > 0 ? (qualifiedCourses / totalCourses) * 100 : 0,
    collegeQualifiedRate: totalCourses > 0 ? (qualifiedCourses / totalCourses) * 100 : 0,
    collegeQualifiedShare: allQualifiedCourses > 0 ? (qualifiedCourses / allQualifiedCourses) * 100 : 0,
    classCount: uniqueClasses.size
  };

  console.log('计算完成的总统计:', overallStats.value);
};

// 计算排名
const calculateRankings = (): void => {
  // 获取当前周次的所有学院数据
  const currentWeekData = allData.value.filter(item => {
    const weekMatch = item.date.match(/第(\d+)周/);
    const itemWeek = weekMatch ? parseInt(weekMatch[1]) : 0;
    return itemWeek === currentWeek.value;
  });
  
  console.log('当前周次所有学院数据:', currentWeekData.length);

  // 按学院分组计算平均出勤率和抬头率
  const collegeStats: Record<string, { attendance: number; headUp: number; count: number }> = {};
  
  currentWeekData.forEach(item => {
    const college = item.teacher_college;
    if (!collegeStats[college]) {
      collegeStats[college] = { attendance: 0, headUp: 0, count: 0 };
    }
    collegeStats[college].attendance += item.attendance_rate;
    collegeStats[college].headUp += item.head_up;
    collegeStats[college].count += 1;
  });

  console.log('各学院统计:', collegeStats);

  // 计算平均值并排序
  const attendanceRankings = Object.entries(collegeStats)
    .map(([college, stats]) => ({
      college,
      avgAttendance: stats.count > 0 ? stats.attendance / stats.count : 0
    }))
    .sort((a, b) => b.avgAttendance - a.avgAttendance);

  const headUpRankings = Object.entries(collegeStats)
    .map(([college, stats]) => ({
      college,
      avgHeadUp: stats.count > 0 ? stats.headUp / stats.count : 0
    }))
    .sort((a, b) => b.avgHeadUp - a.avgHeadUp);

  console.log('出勤率排名:', attendanceRankings);
  console.log('抬头率排名:', headUpRankings);

  // 设置当前学院的排名
  const currentCollege = selectedCollege.value;
  const attendanceRank = attendanceRankings.findIndex(item => item.college === currentCollege) + 1;
  const headUpRank = headUpRankings.findIndex(item => item.college === currentCollege) + 1;

  attendanceRankDisplay.value = attendanceRank > 0 ? `第 ${attendanceRank} 名` : '—';
  headUpRankDisplay.value = headUpRank > 0 ? `第 ${headUpRank} 名` : '—';
};

// 计算问题课程
const calculateProblemCourses = (): void => {
  const collegeData = currentFilteredData.value;
  console.log('计算问题课程，数据条数:', collegeData.length);

  // 低抬头率课程（<60%）
  lowHeadUpCourses.value = collegeData
    .filter(item => item.head_up < 60)
    .sort((a, b) => a.head_up - b.head_up)
    .slice(0, 10);

  // 低出勤率课程（<80%）
  lowAttendanceCourses.value = collegeData
    .filter(item => item.attendance_rate < 80)
    .sort((a, b) => a.attendance_rate - b.attendance_rate)
    .slice(0, 10);

  // 零互动课程（零互动且抬头率<40%）
  zeroInteractionCourses.value = collegeData
    .filter(item => item.inter_time === 0 && item.head_up < 40)
    .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime());

  console.log('低抬头率课程:', lowHeadUpCourses.value.length);
  console.log('低出勤率课程:', lowAttendanceCourses.value.length);
  console.log('零互动课程:', zeroInteractionCourses.value.length);
};

// 重置统计
const resetStats = (): void => {
  overallStats.value = {
    averageAttendanceRate: null,
    averageHeadUpRate: null,
    interactiveCourseRate: null,
    totalCourses: 0,
    totalTeachers: 0,
    qualifiedCourseRate: null,
    collegeQualifiedRate: null,
    collegeQualifiedShare: null,
    classCount: 0
  };
  lowHeadUpCourses.value = [];
  lowAttendanceCourses.value = [];
  zeroInteractionCourses.value = [];
  attendanceRankDisplay.value = '—';
  headUpRankDisplay.value = '—';
};

// ----------------- 数据获取函数 -----------------
// 从API获取数据
const fetchData = async (): Promise<void> => {
  try {
    loading.value = true;
    error.value = '';
    console.log('开始请求数据，URL:', `${baseURL}/home/home_info`);
    
    const response = await axios.get(`${baseURL}/home/home_info`);
    console.log('API完整响应:', response);
    
    debugInfo.value.apiResponse = JSON.stringify(response.data, null, 2);
    
    if (response.data && response.data.data) {
      allData.value = transformRawData(response.data.data);
      debugInfo.value.rawDataCount = allData.value.length;
      console.log('转换后的数据:', allData.value);
      console.log('总数据条数:', allData.value.length);
      
      
       // 动态获取学院选项
  const colleges = [...new Set(allData.value.map(item => item.teacher_college))].filter(Boolean);
  
  // 修改学院名称：将"中兴通信工程学院"改为"体育部"
  const modifiedColleges = colleges.map(college => 
    college === '中兴通信工程学院' ? '体育部' : college
  );
  
  collegeOptions.value = modifiedColleges.length > 0 ? modifiedColleges : ['计算机学院', '经济管理学院', '外国语学院'];
  
  console.log('学院选项:', collegeOptions.value);
      
      // 设置默认选中的学院
      if (colleges.length > 0) {
        selectedCollege.value = colleges[0]; // 使用第一个学院作为默认
        historyCollege.value = colleges[0]; // 历史统计也默认选择第一个学院
      }
      
      // 应用初始筛选
      filterData();
      
      // 额外确保图表初始化 - 添加额外的延迟确保DOM完全渲染
      setTimeout(() => {
        if (chartLoading.value) {
          console.log('数据加载后强制更新图表');
          chartLoading.value = false;
          updateCharts();
        }
      }, 500);
      
    } else {
      console.error('API返回数据格式错误:', response.data);
      error.value = 'API返回数据格式错误';
    }
  } catch (err: any) {
    console.error('数据获取失败:', err);
    error.value = `数据获取失败: ${err.message}`;
  } finally {
    loading.value = false;
  }
};

// 转换原始数据格式
const transformRawData = (rawData: any[]): RawCourseData[] => {
  console.log('原始数据条数:', rawData.length);
  console.log('原始数据样例:', rawData.slice(0, 3)); // 显示前3条数据
  
  return rawData.map((item, index) => {
    const transformed = {
      id: item.id || index + 1,
      semester: item.semester || '2024春',
      teacher_college: item.teacher_college || '未知学院',
      course_name: item.course_name || `课程${index + 1}`,
      teacher: item.teacher || `教师${index + 1}`,
      teacher_id: item.teacher_id || item.teacher || `T${index + 1}`,
      class_name: item.class_name || `班级${index + 1}`,
      date: item.date || `2024-05-20 第1周`,
      attendance: Number(item.attendance) || 40,
      attendance_rate: parsePercentage(item.attendance_rate),
      three_front_rate: parsePercentage(item.three_front_rate),
      head_up: parsePercentage(item.head_up),
      inter_time: Number(item.inter_time) || 0,
      class_time: item.class_time || ''
    };
    
    console.log(`转换第${index + 1}条数据:`, transformed);
    return transformed;
  });
};

// ----------------- 图表管理 -----------------
const chartInstances = new Map<string, echarts.ECharts>();
let resizeTimer: number;

// 防抖 resize 处理
const handleResize = (): void => {
  clearTimeout(resizeTimer);
  resizeTimer = window.setTimeout(() => {
    chartInstances.forEach((chart, key) => {
      try {
        chart.resize();
      } catch (error) {
        console.warn(`图表 ${key} resize失败:`, error);
      }
    });
  }, 200);
};

// 清理图表实例
const cleanupCharts = (): void => {
  console.log('清理图表实例...');
  chartInstances.forEach((chart, key) => {
    try {
      chart.dispose();
    } catch (error) {
      console.warn(`清理图表 ${key} 失败:`, error);
    }
  });
  chartInstances.clear();
};

// 创建图表实例
const createChart = (element: HTMLElement | null, chartKey: string): echarts.ECharts | null => {
  // 添加更严格的空值检查
  if (!element) {
    console.warn(`图表容器 ${chartKey} 未找到`);
    return null;
  }

  // 检查容器是否在 DOM 中
  if (!document.body.contains(element)) {
    console.warn(`图表容器 ${chartKey} 不在 DOM 中`);
    return null;
  }

  // 检查容器尺寸
  if (element.offsetWidth === 0 || element.offsetHeight === 0) {
    console.warn(`图表容器 ${chartKey} 尺寸为0: ${element.offsetWidth}x${element.offsetHeight}`);
    // 尝试设置最小尺寸
    element.style.minHeight = '250px';
    element.style.minWidth = '100px';
  }

  try {
    // 如果已有实例，先清理
    if (chartInstances.has(chartKey)) {
      const existingChart = chartInstances.get(chartKey);
      if (existingChart && !existingChart.isDisposed()) {
        existingChart.dispose();
      }
      chartInstances.delete(chartKey);
    }

    const chart = echarts.init(element);
    chartInstances.set(chartKey, chart);
    console.log(`图表 ${chartKey} 初始化成功，容器尺寸: ${element.offsetWidth}x${element.offsetHeight}`);
    return chart;
  } catch (error) {
    console.error(`初始化图表 ${chartKey} 失败:`, error);
    return null;
  }
};
// 显示空数据图表
const showNoDataChart = (chart: echarts.ECharts, message: string): void => {
  const option = {
    title: {
      text: message,
      left: 'center',
      top: 'center',
      textStyle: {
        color: '#999',
        fontSize: 14,
        fontWeight: 'normal'
      }
    },
    xAxis: { show: false },
    yAxis: { show: false },
    series: []
  };

  try {
    chart.setOption(option);
  } catch (error) {
    console.error('设置空数据图表失败:', error);
  }
};

// 检查图表容器是否准备好 - 优化版本
const isChartContainerReady = (): boolean => {
  // 根据当前标签页检查不同的图表容器
  let containers: { ref: HTMLElement | null; name: string }[] = [];
  
  if (activeTab.value === 'weekly') {
    containers = [
      { ref: majorBarChart.value, name: 'majorBarChart' },
      { ref: gradeBarChart.value, name: 'gradeBarChart' },
      { ref: weekTrendChart.value, name: 'weekTrendChart' },
      { ref: lessonTrendChart.value, name: 'lessonTrendChart' }
    ];
  } else {
    containers = [
      { ref: attendanceHistoryChart.value, name: 'attendanceHistoryChart' },
      { ref: headUpHistoryChart.value, name: 'headUpHistoryChart' }
    ];
  }

  const readyContainers = containers.filter(container => {
    // 加强空值检查
    if (!container.ref) {
      console.warn(`图表容器 ${container.name} 为 null`);
      return false;
    }

    // 检查是否在 DOM 中
    if (!document.body.contains(container.ref)) {
      console.warn(`图表容器 ${container.name} 不在 DOM 中`);
      return false;
    }

    // 放宽检查条件
    const isInDOM = document.body.contains(container.ref);
    const hasReasonableSize = container.ref.offsetWidth > 10;

    return isInDOM && hasReasonableSize;
  });

  console.log(`图表容器准备情况: ${readyContainers.length}/${containers.length}`);
  
  return readyContainers.length > 0;
};

// ----------------- 图表初始化函数 -----------------
// 初始化所有图表
const initAllCharts = (): void => {
  console.log('开始初始化所有图表...');
  console.log('当前数据量:', currentFilteredData.value.length);
  
  try {
    if (activeTab.value === 'weekly') {
      // 分别初始化每个图表，跳过失败的
      if (majorBarChart.value && majorBarChart.value.offsetWidth > 0) {
        initMajorBarChart();
      } else {
        console.warn('majorBarChart 容器未准备好，跳过');
      }
      
      if (gradeBarChart.value && gradeBarChart.value.offsetWidth > 0) {
        initGradeBarChart();
      } else {
        console.warn('gradeBarChart 容器未准备好，跳过');
      }
      
      if (weekTrendChart.value && weekTrendChart.value.offsetWidth > 0) {
        initWeekTrendChart();
      } else {
        console.warn('weekTrendChart 容器未准备好，跳过');
      }
      
      if (lessonTrendChart.value && lessonTrendChart.value.offsetWidth > 0) {
        initLessonTrendChart();
      } else {
        console.warn('lessonTrendChart 容器未准备好，跳过');
      }
      
      console.log('本周统计图表初始化尝试完成');
    } else {
      // 历史趋势图表初始化
      if (attendanceHistoryChart.value && attendanceHistoryChart.value.offsetWidth > 0) {
        initAttendanceHistoryChart();
      }
      if (headUpHistoryChart.value && headUpHistoryChart.value.offsetWidth > 0) {
        initHeadUpHistoryChart();
      }
      console.log('历史统计图表初始化尝试完成');
    }
  } catch (error) {
    console.error('图表初始化失败:', error);
  } finally {
    chartLoading.value = false;
  }
};

// 更新图表数据 - 自动刷新版本
const updateCharts = (): void => {
  if (chartLoading.value) {
    console.log('图表正在更新中，跳过重复更新');
    return;
  }
  
  chartLoading.value = true;
  console.log('开始更新图表...');
  
  // 使用更智能的延迟确保DOM完全渲染
  nextTick(() => {
    // 检查容器是否已经准备好
    if (isChartContainerReady()) {
      console.log('图表容器已准备好，直接初始化');
      cleanupCharts();
      setTimeout(() => {
        initAllCharts();
      }, 50);
    } else {
      console.log('图表容器未准备好，延迟初始化');
      // 延迟初始化，给DOM更多时间渲染
      setTimeout(() => {
        initChartsWithRetry();
      }, 200);
    }
  });
};

// 带重试机制的图表初始化 - 优化版本
const initChartsWithRetry = (retryCount = 0): void => {
  const maxRetries = 3; // 减少重试次数
  
  console.log(`尝试初始化图表，重试次数: ${retryCount}`);
  
  // 清理旧图表实例
  cleanupCharts();
  
  setTimeout(() => {
    try {
      if (isChartContainerReady()) {
        console.log('图表容器已准备好，开始初始化具体图表');
        initAllCharts();
      } else if (retryCount < maxRetries) {
        console.log(`图表容器未准备好，进行第${retryCount + 1}次重试`);
        initChartsWithRetry(retryCount + 1);
      } else {
        console.warn(`图表初始化失败，经过 ${maxRetries} 次重试后容器仍未准备好，将显示空状态`);
        // 即使容器未完全准备好，也尝试初始化图表
        forceInitCharts();
      }
    } catch (error) {
      console.error('图表初始化过程出错:', error);
      chartLoading.value = false;
    }
  }, 150 * (retryCount + 1)); // 递增延迟
};

// 强制初始化图表，即使容器条件不完全满足
const forceInitCharts = (): void => {
  console.log('强制初始化图表...');
  cleanupCharts();
  
  setTimeout(() => {
    try {
      if (activeTab.value === 'weekly') {
        // 强制初始化本周统计图表
        if (majorBarChart.value) initMajorBarChart();
        if (gradeBarChart.value) initGradeBarChart();
        if (weekTrendChart.value) initWeekTrendChart();
        if (lessonTrendChart.value) initLessonTrendChart();
      } else {
        // 强制初始化历史统计图表
        if (attendanceHistoryChart.value) initAttendanceHistoryChart();
        if (headUpHistoryChart.value) initHeadUpHistoryChart();
      }
      console.log('强制初始化完成');
    } catch (error) {
      console.error('强制初始化失败:', error);
    } finally {
      chartLoading.value = false;
    }
  }, 100);
};

// 各专业出勤率对比图
// 专业名称修正函数 - 按学院严格映射
const correctMajorName = (major: string, college: string): string => {
  if (!major || major === '其他') return '其他';
  
  // 按学院定义专业映射
  const collegeMajorMappings: Record<string, Record<string, string>> = {
    '计算机工程学院': {
      '计算机科学技术': '计算机科学技术',
      '软件工程': '软件工程', 
      '数据科学与大数据技术': '数据科学与大数据技术',
      '计算机': '计算机科学技术',
      '软件': '软件工程',
      '数据': '数据科学与大数据技术',
      '大数据': '数据科学与大数据技术'
    },
    '管理学院': {
      '工商管理': '工商管理',
      '人力资源管理': '人力资源管理',
      '会计学': '会计学',
      '财务管理': '财务管理',
      '市场营销': '市场营销',
      '电子商务': '电子商务',
      '供应链管理': '供应链管理',
      '大数据管理与应用': '大数据管理与应用',
      '工商': '工商管理',
      '人力': '人力资源管理',
      '会计': '会计学',
      '财务': '财务管理',
      '市场': '市场营销',
      '电商': '电子商务',
      '供应链': '供应链管理'
    },
    '珠宝学院': {
      '宝石及材料工艺学': '宝石及材料工艺学',
      '产品设计': '产品设计',
      '服装与服饰设计': '服装与服饰设计',
      '视觉传达设计': '视觉传达设计',
      '宝石': '宝石及材料工艺学',
      '产品': '产品设计',
      '服装': '服装与服饰设计',
      '视觉': '视觉传达设计'
    },
    '电子信息工程学院': {
      '电子信息工程': '电子信息工程',
      '自动化': '自动化',
      '通信工程': '通信工程',
      '人工智能': '人工智能',
      '集成电路设计与集成系统': '集成电路设计与集成系统',
      '电子': '电子信息工程',
      '通信': '通信工程',
      '人工': '人工智能',
      '集成': '集成电路设计与集成系统'
    },
    '电气工程学院': {
      '电气工程及其自动化': '电气工程及其自动化',
      '新能源科学及工程': '新能源科学及工程',
      '电气': '电气工程及其自动化',
      '新能源': '新能源科学及工程'
    },
    '经济学院': {
      '国际经济与贸易': '国际经济与贸易',
      '金融工程': '金融工程',
      '经济统计学': '经济统计学',
      '税收学': '税收学',
      '经济学': '经济学',
      '国际': '国际经济与贸易',
      '金融': '金融工程',
      '经济': '经济学',
      '统计': '经济统计学',
      '税收': '税收学'
    },
    '机械工程学院': {
      '工业设计': '工业设计',
      '机械工程': '机械工程',
      '机器人工程': '机器人工程',
      '机械电子工程': '机械电子工程',
      '智能制造': '智能制造',
      '工业': '工业设计',
      '机械': '机械工程',
      '机器人': '机器人工程',
      '机电': '机械电子工程',
      '智能': '智能制造'
    },
    '国际商学院': {
      '国际经济与贸易双语': '国际经济与贸易(双语)',
      '会计学审计': '会计学(ACCA审计)',
      '会计学注册': '会计学(注册会计师)',
      '投资学': '投资学',
      '国际': '国际经济与贸易(双语)',
      '会计': '会计学(ACCA审计)',
      '投资': '投资学'
    },
    '汽车与交通工程学院': {
      '车辆工程': '车辆工程',
      '物流工程': '物流工程',
      '交通工程': '交通工程',
      '新能源汽车工程': '新能源汽车工程',
      '车辆': '车辆工程',
      '物流': '物流工程',
      '交通': '交通工程',
      '汽车': '新能源汽车工程'
    },
    '土木工程学院': {
      '土木工程': '土木工程',
      '智能建造': '智能建造',
      '土木': '土木工程',
      '建造': '智能建造'
    },
    '建筑学院': {
      '建筑学': '建筑学',
      '风景园林': '风景园林',
      '建筑': '建筑学',
      '风景': '风景园林'
    }
  };

  // 获取当前学院的映射规则
  const currentCollegeMappings = collegeMajorMappings[college] || {};
  
  // 首先尝试精确匹配
  if (currentCollegeMappings[major]) {
    return currentCollegeMappings[major];
  }

  // 如果没有精确匹配，查找部分匹配
  for (const [partial, fullName] of Object.entries(currentCollegeMappings)) {
    if (major.includes(partial) || partial.includes(major)) {
      console.log(`专业名称映射 [${college}]: ${major} -> ${fullName}`);
      return fullName;
    }
  }

  // 如果不在当前学院的已知专业列表中，返回"其他"
  return '其他';
};

const initMajorBarChart = (): void => {
  console.log('初始化专业柱状图...');
  const chart = createChart(majorBarChart.value, 'majorBarChart');
  if (!chart) {
    console.error('专业柱状图创建失败');
    return;
  }
  
  const collegeData = currentFilteredData.value;
  console.log('专业柱状图数据:', collegeData.length);
  
  if (!collegeData || collegeData.length === 0) {
    console.log('专业柱状图: 无数据，显示空状态');
    showNoDataChart(chart, '暂无专业数据');
    return;
  }
  
  // 专业统计
  const majorStats: Record<string, { total: number; count: number }> = {};
  
  collegeData.forEach((item) => {
  let major = '其他';
  
  if (item.class_name) {
    // 主要提取逻辑
    const pattern = /^\d{4}([\u4e00-\u9fa5]{2,})/;
    const match = item.class_name.match(pattern);
    
    if (match && match[1]) {
      major = match[1].trim();
      console.log(`从班级名称提取: ${item.class_name} -> ${major}`);
    } else {
      // 备用提取
      const chineseMatch = item.class_name.match(/[\u4e00-\u9fa5]{2,}/g);
      if (chineseMatch) {
        const filtered = chineseMatch.filter(word => !['班', '级', '年'].includes(word));
        if (filtered.length > 0) {
          major = filtered[0];
        }
      }
    }
    
    // 专业名称修正 - 传入当前学院参数
    major = correctMajorName(major, selectedCollege.value);
  }
  
  if (!majorStats[major]) {
    majorStats[major] = { total: 0, count: 0 };
  }
  majorStats[major].total += item.attendance_rate;
  majorStats[major].count += 1;
});


// 定义各学院对应的正确专业
const collegeValidMajors: Record<string, string[]> = {
  '计算机工程学院': ['计算机科学技术', '软件工程', '数据科学与大数据技术'],
  '管理学院': ['工商管理', '人力资源管理', '会计学', '财务管理', '市场营销', '电子商务', '供应链管理', '大数据管理与应用'],
  '珠宝学院': ['宝石及材料工艺学', '产品设计', '服装与服饰设计', '视觉传达设计'],
  '电子信息工程学院': ['电子信息工程', '自动化', '通信工程', '人工智能', '集成电路设计与集成系统'],
  '电气工程学院': ['电气工程及其自动化', '新能源科学及工程'],
  '经济学院': ['国际经济与贸易', '金融工程', '经济统计学', '税收学', '经济学'],
  '机械工程学院': ['工业设计', '机械工程', '机器人工程', '机械电子工程', '智能制造'],
  '国际商学院': ['国际经济与贸易(双语)', '会计学(ACCA审计)', '会计学(注册会计师)', '投资学'],
  '汽车与交通工程学院': ['车辆工程', '物流工程', '交通工程', '新能源汽车工程'],
  '土木工程学院': ['土木工程', '智能建造'],
  '建筑学院': ['建筑学', '风景园林']
};

// 过滤掉不属于当前学院的专业
const currentCollegeValidMajors = collegeValidMajors[selectedCollege.value] || [];
const filteredMajors = Object.keys(majorStats).filter(major => 
  currentCollegeValidMajors.includes(major) || major === '其他'
);

console.log('=== 学院专业验证 ===');
console.log('当前学院:', selectedCollege.value);
console.log('学院应有专业:', currentCollegeValidMajors);
console.log('提取到的专业:', Object.keys(majorStats));
console.log('过滤后的专业:', filteredMajors);

// 使用过滤后的专业
const validMajors = filteredMajors.filter(major => major !== '其他');


if (validMajors.length === 0) {
  console.log('没有找到有效专业数据');
  showNoDataChart(chart, '暂无专业数据');
  return;
}

// 将变量定义移到 return 之前 - 修复变量名错误
const majors = validMajors;  // 这里修复：validMajates -> validMajors
const attendanceRates = majors.map((major: string) => 
  Number((majorStats[major].total / majorStats[major].count).toFixed(1))
);

console.log('最终显示的专业:', majors);
console.log('对应的出勤率:', attendanceRates);
  
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: (params: any) => {
        const data = params[0];
        return `${data.name}<br/>平均出勤率: ${data.value}%<br/>课程数量: ${majorStats[data.name].count}门`;
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '1%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: majors,
      axisLabel: {
        interval: 0,
        rotate: majors.some((major: string) => major.length > 4) ? 30 : 0,
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      name: '出勤率(%)',
      min: Math.floor(Math.max(0, Math.min(...attendanceRates) - 5) / 10) * 10,
      max: 100,
      axisLabel: {
        formatter: '{value}%'
      }
    },
    series: [
      {
        name: '出勤率',
        type: 'bar',
        data: attendanceRates,
        itemStyle: {
          borderRadius: [6, 6, 0, 0],
          color: (params: any) => {
            const colors = ['#5470c6', '#91cc75'];
            return colors[params.dataIndex % colors.length];
          }
        },
        label: {
          show: true,
          position: 'top',
          formatter: '{c}%',
          fontSize: 12
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }
    ]
  };
  
  try {
    chart.setOption(option);
  } catch (error) {
    console.error('设置专业对比图选项失败:', error);
    showNoDataChart(chart, '图表渲染失败');
  }
};

// 各年级抬头率对比图
const initGradeBarChart = (): void => {
  console.log('初始化年级柱状图...');
  const chart = createChart(gradeBarChart.value, 'gradeBarChart');
  if (!chart) {
    console.error('年级柱状图创建失败');
    return;
  }
  
  const collegeData = currentFilteredData.value;
  if (!collegeData || collegeData.length === 0) {
    showNoDataChart(chart, '暂无年级数据');
    return;
  }
  
  // 添加详细调试信息
  console.log('=== 年级抬头率图表调试信息 ===');
  console.log('当前筛选数据总数:', collegeData.length);
  console.log('当前周次:', currentWeek.value);
  console.log('当前学院:', selectedCollege.value);
  
  // 检查所有班级名称
  const classNames = collegeData.map(item => item.class_name).slice(0, 10);
  console.log('部分班级名称:', classNames);
  
  // 动态计算当前年份对应的大三到大一
  const currentYear = new Date().getFullYear();
  const currentMonth = new Date().getMonth() + 1; // 1-12月
  
  console.log('当前日期信息:', {
    年份: currentYear,
    月份: currentMonth
  });
  
  // 判断当前学期：9月到次年1月为第一学期，2月到8月为第二学期
  const isFirstSemester = currentMonth >= 9 || currentMonth <= 1;
  console.log('当前学期:', isFirstSemester ? '第一学期' : '第二学期');
  
  // 计算当前大三到大一的入学年份 - 修正逻辑
  let seniorYear, juniorYear, freshmanYear;
  
  if (isFirstSemester) {
    // 第一学期：大三=currentYear-2, 大二=currentYear-1, 大一=currentYear
    seniorYear = currentYear - 2;
    juniorYear = currentYear - 1;
    freshmanYear = currentYear;
  } else {
    // 第二学期：大三=currentYear-2, 大二=currentYear-1, 大一=currentYear
    seniorYear = currentYear - 2;
    juniorYear = currentYear - 1;
    freshmanYear = currentYear;
  }
  
  console.log('计算出的年级对应关系:', {
    大三: `${seniorYear}级`,
    大二: `${juniorYear}级`, 
    大一: `${freshmanYear}级`
  });
  
  // 横坐标显示大三到大一的级数
  const fixedGrades = [`${seniorYear}级`, `${juniorYear}级`, `${freshmanYear}级`];
  const gradeMapping: Record<string, string> = {
    [`${seniorYear}级`]: '大三',
    [`${juniorYear}级`]: '大二',
    [`${freshmanYear}级`]: '大一'
  };
  
  console.log(`当前年级对应关系: ${seniorYear}级(大三), ${juniorYear}级(大二), ${freshmanYear}级(大一)`);
  
  // 动态计算各年级抬头率
  const gradeStats: Record<string, { total: number; count: number }> = {
    [`${seniorYear}级`]: { total: 0, count: 0 },
    [`${juniorYear}级`]: { total: 0, count: 0 },
    [`${freshmanYear}级`]: { total: 0, count: 0 }
  };
  
  // 统计各年级匹配情况
  let matchedCount = 0;
  let unmatchedClasses: string[] = [];
  let yearDistribution: Record<number, number> = {};
  
  collegeData.forEach((item) => {
    let grade = '';
    let matchedYear = null;
    
    if (item.class_name) {
      // 更宽松的班级名称匹配
      let year = null;
      
      // 格式1: 2023计算机1班
      let match = item.class_name.match(/^(\d{4})/);
      if (match) {
        year = parseInt(match[1]);
      } else {
        // 格式2: 2023级计算机1班
        match = item.class_name.match(/(\d{4})级/);
        if (match) {
          year = parseInt(match[1]);
        } else {
          // 格式3: 直接查找4位数字
          match = item.class_name.match(/\b(\d{4})\b/);
          if (match) {
            year = parseInt(match[1]);
          }
        }
      }
      
      if (year) {
        matchedYear = year;
        
        // 统计年份分布
        yearDistribution[year] = (yearDistribution[year] || 0) + 1;
        
        // 根据入学年份确定当前年级
        if (year === seniorYear) {
          grade = `${seniorYear}级`;
        } else if (year === juniorYear) {
          grade = `${juniorYear}级`;
        } else if (year === freshmanYear) {
          grade = `${freshmanYear}级`;
        }
      }
    }
    
    // 只统计当前大三到大一的数据
    if (grade && gradeStats[grade]) {
      gradeStats[grade].total += item.head_up;
      gradeStats[grade].count += 1;
      matchedCount++;
    } else {
      if (item.class_name && matchedYear) {
        unmatchedClasses.push(`${item.class_name} (${matchedYear}级)`);
      }
    }
  });

  // 打印匹配统计
  console.log('年级匹配统计:');
  console.log(`总数据条数: ${collegeData.length}`);
  console.log(`匹配到的数据条数: ${matchedCount}`);
  console.log('班级年份分布:', yearDistribution);
  console.log(`未匹配的班级:`, unmatchedClasses.slice(0, 10)); // 只显示前10个
  
  Object.entries(gradeStats).forEach(([grade, stats]) => {
    console.log(`${grade}: 课程数=${stats.count}, 总抬头率=${stats.total}`);
  });

  // 计算各年级平均抬头率
  const headUpRates = fixedGrades.map(grade => {
    const stats = gradeStats[grade];
    const avgRate = stats && stats.count > 0 ? Number((stats.total / stats.count).toFixed(1)) : 0;
    console.log(`${grade} 平均抬头率: ${avgRate}%`);
    return avgRate;
  });
  
  // 如果没有找到大一数据，检查数据中是否有当前年份的班级
  if (gradeStats[`${freshmanYear}级`].count === 0) {
    console.log(`警告: 没有找到${freshmanYear}级(大一)的数据`);
    console.log('数据中存在的年份:', Object.keys(yearDistribution));
    
    // 检查是否有当前年份的数据
    if (yearDistribution[currentYear]) {
      console.log(`发现${currentYear}级数据，但未匹配到大一`);
    }
  }
  
  // 计算y轴的最小值，确保图表显示合理
  const validRates = headUpRates.filter(rate => rate > 0);
  const yMin = validRates.length > 0 ? 
    Math.max(0, Math.floor(Math.min(...validRates) / 10) * 10 - 10) : 0;
  
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: (params: any) => {
        const data = params[0];
        const grade = data.name;
        const stats = gradeStats[grade];
        const courseCount = stats ? stats.count : 0;
        
        // 在提示框中显示对应的年级信息
        const gradeInfo = gradeMapping[grade] ? `(${gradeMapping[grade]})` : '';
        
        return `${data.name}${gradeInfo}<br/>平均抬头率: ${data.value}%<br/>课程数量: ${courseCount}门`;
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: fixedGrades,
      axisLabel: {
        fontSize: 14,
      }
    },
    yAxis: {
      type: 'value',
      name: '抬头率(%)',
      min: yMin,
      max: 100,
      axisLabel: {
        formatter: '{value}%'
      }
    },
    series: [
      {
        name: '抬头率',
        type: 'bar',
        data: headUpRates,
        itemStyle: {
          borderRadius: [6, 6, 0, 0], // 圆角设置：左上、右上、右下、左下
          color: (params: any) => {
            // 为不同年级设置不同的颜色
            const colors = ['#5470c6', '#91cc75', '#fac858']; // 大三、大二、大一
            return colors[params.dataIndex % colors.length];
          }
        },
        label: {
          show: true,
          position: 'top',
          formatter: '{c}%',
          fontSize: 12,
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }
    ]
  };
  
  try {
    chart.setOption(option);
  } catch (error) {
    console.error('设置年级对比图选项失败:', error);
    showNoDataChart(chart, '图表渲染失败');
  }
};


// 所有周出勤率趋势图
const initWeekTrendChart = (): void => {
  console.log('初始化周趋势图...');
  const chart = createChart(weekTrendChart.value, 'weekTrendChart');
  if (!chart) {
    console.error('周趋势图创建失败');
    return;
  }
  
  // 获取所有周次的数据，不受当前筛选限制
  const allWeeksData = allData.value.filter(item => 
    item.teacher_college === selectedCollege.value
  );
  
  if (allWeeksData.length === 0) {
    showNoDataChart(chart, '暂无周次数据');
    return;
  }
  
  // 提取所有可用的周次
  const weekStats: Record<string, { total: number; count: number; weekNum: number }> = {};
  
  allWeeksData.forEach((item) => {
    const weekMatch = item.date.match(/第(\d+)周/);
    
    if (weekMatch && weekMatch[1]) {
      const weekNum = parseInt(weekMatch[1]);
      const weekKey = `第${weekNum}周`;
      
      if (!weekStats[weekKey]) {
        weekStats[weekKey] = { total: 0, count: 0, weekNum };
      }
      weekStats[weekKey].total += item.attendance_rate;
      weekStats[weekKey].count += 1;
    }
  });

  // 获取所有周次并按数字排序
  const allWeeks = Object.keys(weekStats)
    .map(weekKey => ({
      weekKey,
      weekNum: weekStats[weekKey].weekNum
    }))
    .sort((a, b) => a.weekNum - b.weekNum);

  if (allWeeks.length === 0) {
    showNoDataChart(chart, '暂无周次数据');
    return;
  }

  // 显示所有周次
  const displayWeeks = allWeeks.map(w => w.weekKey);
  const displayWeekNums = allWeeks.map(w => w.weekNum);

  // 计算每个周次的平均出勤率
  const attendanceTrend = displayWeeks.map(weekKey => {
    const stats = weekStats[weekKey];
    if (stats && stats.count > 0) {
      return Number((stats.total / stats.count).toFixed(1));
    } else {
      return 0;
    }
  });

  // 找到出勤率最低的周次（用于后续的单节课趋势图）
  if (attendanceTrend.length > 0 && attendanceTrend.some(rate => rate > 0)) {
    let minRate = Infinity;
    let minWeekIndex = -1;
    
    attendanceTrend.forEach((rate, index) => {
      if (rate > 0 && rate < minRate) {
        minRate = rate;
        minWeekIndex = index;
      }
    });
    
    if (minWeekIndex !== -1) {
      lowestAttendanceWeek.value = displayWeeks[minWeekIndex];
      findLowestAttendanceDateInWeek();
    }
  }

  // 计算y轴的最小值和合适的刻度间隔
  const validRates = attendanceTrend.filter(rate => rate > 0);
  const yMin = validRates.length > 0 ? Math.max(0, Math.floor(Math.min(...validRates) / 10) * 10 - 10) : 0;
  
  // 计算合适的y轴刻度间隔
  const calculateYAxisInterval = () => {
    const range = 100 - yMin;
    if (range <= 20) return 5;
    if (range <= 40) return 10;
    return 20;
  };
  
  const yInterval = calculateYAxisInterval();

  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        const data = params[0];
        const weekKey = data.name;
        const stats = weekStats[weekKey];
        const courseCount = stats ? stats.count : 0;
        return `${data.name}<br/>平均出勤率: ${data.value}%<br/>课程数量: ${courseCount}门`;
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: displayWeeks.length > 8 ? '15%' : '10%',
      top: displayWeeks.length > 6 ? '15%' : '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: displayWeeks,
      axisLabel: {
        rotate: displayWeeks.length > 8 ? 45 : 0,
        fontSize: displayWeeks.length > 10 ? 10 : 12,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: '出勤率',
      min: yMin,
      max: 100,
      interval: yInterval,
      axisLabel: {
        formatter: '{value}%'
      }
    },
    series: [
      {
        name: '出勤率',
        type: 'line',
        data: attendanceTrend,
        symbol: 'circle',
        symbolSize: 6,
        itemStyle: {
          color: '#91CC75'
        },
        lineStyle: {
          width: 2,
          color: '#91CC75'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: "rgba(145,204,117,0.4)" },
            { offset: 1, color: "rgba(145,204,117,0.1)" },
          ])
        },
        markPoint: displayWeeks.length > 1 ? {
          data: [
            { type: 'max', name: '最高值' },
            { type: 'min', name: '最低值' }
          ]
        } : undefined,
        markLine: displayWeeks.length > 1 ? {
          data: [
            { type: 'average', name: '平均值' }
          ]
        } : undefined
      }
    ]
  };
  
  try {
    chart.setOption(option);
  } catch (error) {
    console.error('设置周趋势图选项失败:', error);
    showNoDataChart(chart, '图表渲染失败');
  }
};

// 找到最低出勤率周次中出勤率最低的日期（修改为使用所有数据）
const findLowestAttendanceDateInWeek = (): void => {
  if (!lowestAttendanceWeek.value) return;
  
  const targetWeek = lowestAttendanceWeek.value.match(/第(\d+)周/)[1];
  
  // 过滤出目标周次的所有数据（不受当前筛选限制）
  const weekData = allData.value.filter(item => {
    const weekMatch = item.date.match(/第(\d+)周/);
    return weekMatch && weekMatch[1] === targetWeek && item.teacher_college === selectedCollege.value;
  });
  
  // 按日期分组计算平均出勤率
  const dateStats: Record<string, { total: number; count: number; dateStr: string }> = {};
  
  weekData.forEach(item => {
    const dateMatch = item.date.match(/^(\d{4}-\d{2}-\d{2})/);
    if (dateMatch) {
      const dateStr = dateMatch[1];
      
      if (!dateStats[dateStr]) {
        dateStats[dateStr] = { total: 0, count: 0, dateStr };
      }
      dateStats[dateStr].total += item.attendance_rate;
      dateStats[dateStr].count += 1;
    }
  });
  
  // 找到平均出勤率最低的日期
  let minDateRate = Infinity;
  let targetDate = '';
  
  Object.values(dateStats).forEach(stats => {
    if (stats.count > 0) {
      const avgRate = stats.total / stats.count;
      if (avgRate < minDateRate) {
        minDateRate = avgRate;
        targetDate = stats.dateStr;
      }
    }
  });
  
  if (targetDate) {
    lowestAttendanceDate.value = targetDate;
  }
};

// 单节课抬头率变化趋势图
const initLessonTrendChart = (): void => {
  console.log('初始化课程趋势图...');
  const chart = createChart(lessonTrendChart.value, 'lessonTrendChart');
  if (!chart) {
    console.error('课程趋势图创建失败');
    return;
  }
  
  let headUpTrend: number[] = [];
  let lessons: string[] = [];
  
  if (lowestAttendanceDate.value) {
    // 使用找到的最低出勤率日期的数据
    const targetDateData = currentFilteredData.value.filter(item => {
      const dateMatch = item.date.match(/^(\d{4}-\d{2}-\d{2})/);
      return dateMatch && dateMatch[1] === lowestAttendanceDate.value;
    });
    
    if (targetDateData.length > 0) {
      // 按课程节次分组计算平均抬头率
      const lessonStats: Record<string, { total: number; count: number }> = {};
      
      targetDateData.forEach(item => {
        const lessonMatch = item.class_time?.match(/第(\d+)节/);
        if (lessonMatch) {
          const lesson = `第${lessonMatch[1]}节`;
          
          if (!lessonStats[lesson]) {
            lessonStats[lesson] = { total: 0, count: 0 };
          }
          lessonStats[lesson].total += item.head_up;
          lessonStats[lesson].count += 1;
        }
      });
      
      // 按节次排序
      lessons = Object.keys(lessonStats)
        .map(lesson => {
          const lessonNum = parseInt(lesson.match(/第(\d+)节/)[1]);
          return { lesson, lessonNum };
        })
        .sort((a, b) => a.lessonNum - b.lessonNum)
        .map(item => item.lesson);
      
      headUpTrend = lessons.map(lesson => {
        const stats = lessonStats[lesson];
        return stats && stats.count > 0 ? Number((stats.total / stats.count).toFixed(1)) : 0;
      });
    }
  }
  
  // 如果没有找到数据，使用默认数据
  if (headUpTrend.length === 0) {
    lessons = ['第1节', '第2节', '第3节', '第4节', '第5节', '第6节', '第7节', '第8节'];
    headUpTrend = [85, 80, 75, 70, 65, 60, 70, 80];
  }
  
  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        const data = params[0];
        return `${lowestAttendanceDate.value || '示例'} ${data.name}<br/>平均抬头率: ${data.value}%`;
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: lessons
    },
    yAxis: {
      type: 'value',
      name: '抬头率(%)',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%'
      }
    },
    series: [
      {
        name: '抬头率',
        type: 'line',
        data: headUpTrend,
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: {
          color: '#5470C6'
        },
        lineStyle: {
          width: 3,
          color: '#5470C6'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: "rgba(84,112,198,0.4)" },
            { offset: 1, color: "rgba(84,112,198,0.1)" },
          ])
        },
        markPoint: headUpTrend.length > 0 ? {
          data: [
            { type: 'max', name: '最高值' },
            { type: 'min', name: '最低值' }
          ]
        } : undefined
      }
    ]
  };
  
  try {
    chart.setOption(option);
  } catch (error) {
    console.error('设置课程趋势图选项失败:', error);
    showNoDataChart(chart, '图表渲染失败');
  }
};

// ----------------- 历史趋势新增图表函数 -----------------
// 初始化出勤率历史趋势图
const initAttendanceHistoryChart = (): void => {
  console.log('初始化出勤率历史趋势图...');
  const chart = createChart(attendanceHistoryChart.value, 'attendanceHistoryChart');
  if (!chart) {
    console.error('出勤率历史趋势图创建失败');
    return;
  }
  
  // 只使用当前筛选学院的数据
  const currentCollege = selectedCollege.value;
  
  if (!currentCollege) {
    showNoDataChart(chart, '请选择学院');
    return;
  }
  
  // 获取该学院的所有数据
  const collegeData = allData.value.filter(item => item.teacher_college === currentCollege);
  
  if (collegeData.length === 0) {
    showNoDataChart(chart, '暂无出勤率历史数据');
    return;
  }
  
  // 按周统计出勤率
  const weekStats: Record<number, { total: number; count: number }> = {};
  
  // 初始化1-18周
  for (let week = 1; week <= 18; week++) {
    weekStats[week] = { total: 0, count: 0 };
  }
  
  // 统计每周数据
  collegeData.forEach(item => {
    const weekMatch = item.date.match(/第(\d+)周/);
    if (weekMatch && weekMatch[1]) {
      const weekNum = parseInt(weekMatch[1]);
      if (weekNum >= 1 && weekNum <= 18) {
        weekStats[weekNum].total += item.attendance_rate;
        weekStats[weekNum].count += 1;
      }
    }
  });
  
  // 计算每周平均出勤率
  const attendanceRates = Array.from({ length: 18 }, (_, i) => {
    const stats = weekStats[i + 1];
    return stats.count > 0 ? Number((stats.total / stats.count).toFixed(1)) : null;
  });
  
  const weeks = Array.from({ length: 18 }, (_, i) => `第${i + 1}周`);
  
  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        const data = params[0];
        return `${data.name}<br/>${currentCollege} 平均出勤率: ${data.value}%`;
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: weeks,
      axisLabel: {
        interval: 0,
        rotate: 45,
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      name: '出勤率(%)',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%',
        fontSize: 12
      },
      nameTextStyle: {
        fontSize: 12
      }
    },
    series: [
      {
        name: currentCollege,
        type: 'line',
        data: attendanceRates,
        symbol: 'circle',
        symbolSize: 6,
        itemStyle: {
          color: '#5470c6'
        },
        lineStyle: {
          width: 3,
          color: '#5470c6'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: "rgba(84,112,198,0.4)" },
            { offset: 1, color: "rgba(84,112,198,0.1)" },
          ])
        },
        emphasis: {
          lineStyle: {
            width: 4
          }
        },
        connectNulls: true
      }
    ]
  };
  
  try {
    chart.setOption(option);
  } catch (error) {
    console.error('设置出勤率历史趋势图选项失败:', error);
    showNoDataChart(chart, '图表渲染失败');
  }
};

// 初始化抬头率历史趋势图
const initHeadUpHistoryChart = (): void => {
  console.log('初始化抬头率历史趋势图...');
  const chart = createChart(headUpHistoryChart.value, 'headUpHistoryChart');
  if (!chart) {
    console.error('抬头率历史趋势图创建失败');
    return;
  }
  
  // 只使用当前筛选学院的数据
  const currentCollege = selectedCollege.value;
  
  if (!currentCollege) {
    showNoDataChart(chart, '请选择学院');
    return;
  }
  
  // 获取该学院的所有数据
  const collegeData = allData.value.filter(item => item.teacher_college === currentCollege);
  
  if (collegeData.length === 0) {
    showNoDataChart(chart, '暂无抬头率历史数据');
    return;
  }
  
  // 按周统计抬头率
  const weekStats: Record<number, { total: number; count: number }> = {};
  
  // 初始化1-18周
  for (let week = 1; week <= 18; week++) {
    weekStats[week] = { total: 0, count: 0 };
  }
  
  // 统计每周数据
  collegeData.forEach(item => {
    const weekMatch = item.date.match(/第(\d+)周/);
    if (weekMatch && weekMatch[1]) {
      const weekNum = parseInt(weekMatch[1]);
      if (weekNum >= 1 && weekNum <= 18) {
        weekStats[weekNum].total += item.head_up;
        weekStats[weekNum].count += 1;
      }
    }
  });
  
  // 计算每周平均抬头率
  const headUpRates = Array.from({ length: 18 }, (_, i) => {
    const stats = weekStats[i + 1];
    return stats.count > 0 ? Number((stats.total / stats.count).toFixed(1)) : null;
  });
  
  const weeks = Array.from({ length: 18 }, (_, i) => `第${i + 1}周`);
  
  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        const data = params[0];
        return `${data.name}<br/>${currentCollege} 平均抬头率: ${data.value}%`;
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: weeks,
      axisLabel: {
        interval: 0,
        rotate: 45,
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      name: '抬头率(%)',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%',
        fontSize: 12
      },
      nameTextStyle: {
        fontSize: 12
      }
    },
    series: [
      {
        name: currentCollege,
        type: 'line',
        data: headUpRates,
        symbol: 'circle',
        symbolSize: 6,
        itemStyle: {
          color: '#91cc75'
        },
        lineStyle: {
          width: 3,
          color: '#91cc75'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: "rgba(145,204,117,0.4)" },
            { offset: 1, color: "rgba(145,204,117,0.1)" },
          ])
        },
        emphasis: {
          lineStyle: {
            width: 4
          }
        },
        connectNulls: true
      }
    ]
  };
  
  try {
    chart.setOption(option);
  } catch (error) {
    console.error('设置抬头率历史趋势图选项失败:', error);
    showNoDataChart(chart, '图表渲染失败');
  }
};
    

// ----------------- 工具函数 -----------------
const parsePercentage = (value: string | number): number => {
  if (typeof value === 'string') {
    const num = parseFloat(value.replace('%', '').replace(' ', ''));
    return isNaN(num) ? 0 : num;
  }
  return Number(value) || 0;
};

// 学院颜色生成函数
const getCollegeColor = (college: string, allColleges: string[]): string => {
  const colors = [
    '#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', 
    '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc', '#5490c6',
    '#84cc75', '#fad458', '#ee8888', '#73a0de', '#3b8272',
    '#fc9452', '#9a70b4', '#ea8ccc', '#5490a6', '#84a075'
  ];
  
  const index = allColleges.indexOf(college);
  return colors[index % colors.length];
};


// 状态判断函数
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

// ----------------- 布局调整函数 -----------------
// 调整页面布局的函数
const adjustLayout = (): void => {
  nextTick(() => {
    const container = pageContainer.value;
    if (!container) return;
    
    // 确保页面容器正确定位
    container.style.marginLeft = '220px'; // 与侧边栏宽度一致
    container.style.width = 'calc(100% - 220px)';
    container.style.position = 'relative';
    container.style.zIndex = '1';
    
    console.log('页面布局调整完成');
  });
};

// 监听侧边栏变化（如果有的话）
const observeSidebarChanges = (): void => {
  // 如果侧边栏有特定的类名或ID，可以监听其变化
  const sidebar = document.querySelector('.sidebar, [class*="sidebar"], [id*="sidebar"]');
  if (sidebar) {
    // 可以添加 MutationObserver 来监听侧边栏变化
    console.log('侧边栏元素找到:', sidebar);
  }
};

// ----------------- 生命周期 -----------------
onMounted(() => {
  console.log('组件挂载完成');
  
  // 延迟调整布局，确保DOM完全渲染
  setTimeout(() => {
    adjustLayout();
    observeSidebarChanges();
  }, 100);
  
  // 监听窗口变化
  window.addEventListener('resize', handleResize);
  window.addEventListener('resize', adjustLayout);
  
  nextTick(() => {
    fetchData();
  });
});

onUnmounted(() => {
  console.log('组件卸载，清理资源');
  cleanupCharts();
  window.removeEventListener('resize', handleResize);
  window.removeEventListener('resize', adjustLayout);
  if (resizeTimer) {
    clearTimeout(resizeTimer);
  }
});

// 监听标签页切换
watch(activeTab, (newTab) => {
  if (newTab === 'history') {
    // 切换到历史统计标签页时，重新计算排名并初始化图表
    nextTick(() => {
      calculateRankings(); // 确保排名数据是最新的
      setTimeout(() => {
        console.log('切换到历史统计标签页，初始化图表和排名');
        updateCharts();
      }, 300);
    });
  } else {
    // 切换回本周统计时也更新图表
    nextTick(() => {
      setTimeout(() => {
        console.log('切换到本周统计标签页，初始化图表');
        updateCharts();
      }, 300);
    });
  }
});
</script>

<style scoped>
/* 页面头部布局 */
.page-header {
  padding: 20px var(--content-padding);
  background-color: #fff;
  border-bottom: 1px solid #e8e8e8;
  position: relative;
  z-index: 2;
}
.content {
  width: 100%;
  max-width: none;
}
.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  max-width: none;
  width: 100%;
  margin: 0 auto;
}

/* 页面标题 */
.page-title {
  margin: 0;
  font-size: 20px;
  color: #1f2329;
  font-weight: 600;
  white-space: nowrap;
  flex-shrink: 0;
}

/* 终极方案 - 使用绝对定位 */
.header-top-row {
  display: flex;
  align-items: center;
  width: 100%;
  position: relative;
  min-height: 40px; /* 确保有足够高度 */
}

.page-title {
  margin: 0;
  font-size: 18px;
  color: #1f2329;
  font-weight: 600;
  margin-right: 20px;
}

.filters-area {
  position: absolute;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
  z-index: 10;
}

.selectors {
  display: flex;
  gap: 16px;
  align-items: center;
}

/* 其他样式保持不变 */
.week-selector select,
.college-selector select {
  padding: 8px 12px;
  border-radius: 4px;
  border: 1px solid #d9d9d9;
  font-size: 14px;
  background-color: white;
  transition: all 0.2s ease;
  min-width: 120px;
}

/* 历史趋势排名指标样式 */
.history-rank-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.history-rank-card {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 8px;
  padding: 20px;
  border: 1px solid #e9ecef;
  text-align: center;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.history-rank-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.history-rank-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-bottom: 12px;
}

.history-rank-icon {
  font-size: 20px;
}

.history-rank-title {
  margin: 0;
  font-size: 14px;
  color: #595959;
  font-weight: 500;
}

.history-rank-value {
  font-size: 28px;
  font-weight: 700;
  color: #1890ff;
  margin: 8px 0;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.history-rank-footer {
  font-size: 12px;
  color: #8c8c8c;
  margin-top: 4px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .history-rank-stats {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .history-rank-card {
    padding: 16px;
  }
  
  .history-rank-value {
    font-size: 24px;
  }
}
/* 响应式 */
@media (max-width: 768px) {
  .filters-area {
    position: absolute;
    right: 0;
    top: 50%;
    transform: translateY(-50%);
  }
  
  .selectors {
    gap: 8px;
  }
  
  .week-selector select,
  .college-selector select {
    min-width: 100px;
    font-size: 13px;
  }
}

/* 标签页导航样式 */
.tab-navigation {
  display: flex;
  border-bottom: 2px solid #e8e8e8;
  background: #fafafa;
  border-radius: 8px 8px 0 0;
}

.tab-button {
  padding: 12px 32px;
  background: none;
  border: none;
  border-bottom: 3px solid transparent;
  font-size: 16px;
  font-weight: 500;
  color: #666;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: -2px;
}

.tab-button:hover {
  color: #1890ff;
  background: rgba(24, 144, 255, 0.05);
}

.tab-button.active {
  color: #1890ff;
  border-bottom-color: #1890ff;
  background: white;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-top-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
  
  .selectors {
    width: 100%;
    justify-content: flex-start;
  }
  
  .week-selector,
  .college-selector {
    flex: 1;
    min-width: 140px;
  }
  
  .week-selector select,
  .college-selector select {
    flex: 1;
    min-width: 0;
  }
}

@media (max-width: 480px) {
  .selectors {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
    width: 100%;
  }
  
  .week-selector,
  .college-selector {
    width: 100%;
  }
  
  .week-selector select,
  .college-selector select {
    width: 100%;
  }
}

/* 原有其他样式保持不变 */
.debug-info {
  background: #fff3cd;
  border: 1px solid #ffeaa7;
  border-radius: 4px;
  padding: 16px;
  margin: 16px 0;
  font-family: monospace;
  font-size: 12px;
}

.debug-info h3 {
  margin: 0 0 8px 0;
  color: #856404;
}

.debug-btn {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 4px;
  padding: 4px 8px;
  font-size: 12px;
  cursor: pointer;
}

.error-container {
  background: #f8d7da;
  border: 1px solid #f5c6cb;
  border-radius: 4px;
  padding: 16px;
  margin: 16px 0;
  text-align: center;
}

.error-container h3 {
  margin: 0 0 8px 0;
  color: #721c24;
}

.error-container button {
  background: #dc3545;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
}

.chart-subtitle {
  font-size: 12px;
  color: #666;
  font-weight: normal;
  margin-left: 8px;
}

/* 图表加载状态 */
.chart-loading-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #666;
}

.mini-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid #f3f3f3;
  border-top: 2px solid #4096ff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.chart-loading {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 10;
}

.chart-loading p {
  margin: 8px 0 0 0;
  font-size: 14px;
  color: #666;
}

.chart-container {
  background-color: #fafafa;
  border-radius: 6px;
  border: 1px solid #f0f0f0;
  padding: 16px;
  height: 380px;
  min-height: 380px;
  position: relative;
  display: flex;
  flex-direction: column;
}

/* 原有样式保持不变 */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 0;
  color: #666;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #4096ff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

:root {
  --sidebar-width: 220px;
  --content-padding: 24px;
}

.page-container {
  font-family: 'Segoe UI', Arial, sans-serif;
  margin-left: 200px;
  background-color: #f5f7fa;
  min-height: 100vh;
  padding: 8px;
  box-sizing: border-box;
  overflow-x: hidden;
}

.module-card {
  background-color: #fff;
  border-radius: 2px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05);
  margin: 20px var(--content-padding);
  overflow: hidden;
  position: relative;
  z-index: 1;
}

.module-header {
  padding: 16px 24px;
  border-bottom: 1px solid #e8e8e8;
  display: flex;
  justify-content: space-between;
  align-items: center;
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
}

.stat-card {
  background-color: #fafafa;
  border-radius: 2px;
  padding: 5px;
  border: 1px solid #f0f0f0;
}
.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}
.card-header {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-bottom: 12px;
}

.card-icon { font-size: 14px; color: #4096ff; }
.card-title { font-size: 14px; color: #595959; font-weight: 500; }

.card-body { display: flex; flex-direction: column; gap: 5px; }
.stat-value { font-size: 26px; font-weight: 700; color: #1f2329; }
.card-footer { color: #8c8c8c; font-size: 12px; }

.charts-container {
  display: grid;
  grid-template-rows: repeat(2, 1fr);
  gap: 24px;
}

.chart-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.chart-title {
  font-size: 16px;
  color: #1f2329;
  margin: 0 0 16px 0;
  font-weight: 600;
  text-align: center;
  flex-shrink: 0;
}

.chart {
  width: 100%;
  height: 100%;
  min-height: 250px;
  flex: 1;
}

.tables-container { 
  display: grid; 
  grid-template-columns: 1fr 1fr;
  gap: 24px; 
  margin-bottom: 24px;
}

.top-tables {
  margin-bottom: 24px;
}

.bottom-table {
  width: 100%;
}

.data-table { 
  background-color: #fafafa; 
  border-radius: 2px; 
  border: 1px solid #f0f0f0; 
  overflow: hidden;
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

.course-table th, .course-table td { 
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

.inline-status {
  margin-left: 8px;
  padding: 1px 6px;
  border-radius: 10px;
  font-size: 12px;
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

.interaction-indicator {
  text-align: center;
  font-weight: bold;
}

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

@media (max-width: 768px) {
  .chart-row {
    grid-template-columns: 1fr;
  }
  .chart-container {
    height: 280px;
  }
  .tables-container {
    grid-template-columns: 1fr;
  }
  
  /* 移动端标签页调整 */
  .tabs {
    width: 100%;
  }
  
  .tab-button {
    flex: 1;
    text-align: center;
  }
}
/* 历史趋势排名指标样式 */
.history-rank-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.history-rank-card {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 8px;
  padding: 20px;
  border: 1px solid #e9ecef;
  text-align: center;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.history-rank-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.history-rank-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-bottom: 12px;
}

.history-rank-icon {
  font-size: 20px;
}

.history-rank-title {
  margin: 0;
  font-size: 14px;
  color: #595959;
  font-weight: 500;
}

.history-rank-value {
  font-size: 28px;
  font-weight: 700;
  color: #1890ff;
  margin: 8px 0;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.history-rank-footer {
  font-size: 12px;
  color: #8c8c8c;
  margin-top: 4px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .history-rank-stats {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .history-rank-card {
    padding: 16px;
  }
  
  .history-rank-value {
    font-size: 24px;
  }
}
</style>