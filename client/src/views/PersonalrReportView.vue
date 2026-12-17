<template>
  <div class="container">
    <div class="content">
      <!-- 页面头部 -->
      <div class="page-header">
        <div class="header-content">
          <h1 class="page-title">教师周报</h1>

          <!-- 周次选择 + 学院选择 + 教师选择 -->
          <div class="selectors">
            <div class="week-selector">
              <select v-model="currentWeek" @change="filterDataByWeek" :disabled="isLoading || !hasColleges">
                <option v-for="week in 18" :key="week" :value="week">第 {{ week }} 周</option>
              </select>
            </div>

            <div class="college-selector">
              <select v-model="selectedCollege" @change="onCollegeChange" :disabled="isLoading || !hasColleges">
                <option v-for="c in collegeOptions" :key="c" :value="c">{{ c }}</option>
              </select>
            </div>

            <div class="teacher-selector">
              <el-select 
                v-model="selectedTeacher" 
                placeholder="请输入教师姓名搜索" 
                filterable 
                remote 
                clearable
                :remote-method="searchTeachers"
                :loading="teacherLoading"
                @change="filterDataByWeek"
                :disabled="isLoading || !hasTeachers"
              >
                <el-option 
                  v-for="t in searchedTeacherOptions" 
                  :key="t.id" 
                  :label="t.name" 
                  :value="t.id" 
                />
              </el-select>
            </div>
          </div>
        </div>
      </div>

      <!-- 标签页导航 -->
      <div class="tab-navigation" v-if="!isLoading && !dataLoadError && hasColleges">
        <button 
          class="tab-button" 
          :class="{ active: activeTab === 'current' }"
          @click="switchTab('current')"
        >
          本周数据
        </button>
        <button 
          class="tab-button" 
          :class="{ active: activeTab === 'history' }"
          @click="switchTab('history')"
        >
          历史趋势
        </button>
      </div>

      <!-- 主要内容区域 -->
      <div class="main-content">
        <!-- 加载状态 -->
        <div v-if="isLoading" class="loading-container">
          <div class="loading-spinner"></div>
          <p>数据加载中...</p>
        </div>

        <!-- 404/请求错误提示 -->
        <div v-if="!isLoading && dataLoadError" class="no-data-container">
          <div class="no-data-message">
            <h3>数据请求失败 ({{ errorStatusCode }})</h3>
            <p class="error-url">请求地址: {{ errorUrl }}</p>
            <p class="error-tip">请检查：1.接口路径是否正确 2.后端服务是否启动 3.基础地址配置是否正确</p>
            <button @click="dataFetch" class="retry-btn">重新加载</button>
          </div>
        </div>

        <!-- 本周数据标签页 -->
        <div v-show="activeTab === 'current' && !isLoading && !dataLoadError && hasColleges">
          <!-- 模块1：顶部小卡片 -->
          <div v-if="hasData" class="module-card">
             <div class="module-header">
              <h2 class="module-title">教师概况 </h2>
             </div>
            <div class="module-body">
              <div class="stats-cards-row">
                <!-- 小卡片1：教师平均出勤率 -->
                <div class="stat-card small">
                  <div class="card-header">
                    <span class="card-icon">📊</span>
                    <h3 class="card-title">教师平均<br>出勤率</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ teacherStats.attendanceRate !== null ? teacherStats.attendanceRate.toFixed(1) + '%' : '—' }}</div>
                  </div>
                </div>

                <!-- 小卡片2：教师平均抬头率 -->
                <div class="stat-card small">
                  <div class="card-header">
                    <span class="card-icon">👀</span>
                    <h3 class="card-title">教师平均<br>抬头率</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ teacherStats.headUpRate !== null ? teacherStats.headUpRate.toFixed(1) + '%' : '—' }}</div>
                  </div>
                </div>

                <!-- 小卡片3：教师前三排入座率 -->
                <div class="stat-card small">
                  <div class="card-header">
                    <span class="card-icon">🪑</span>
                    <h3 class="card-title">教师平均<br>前三排入座率</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ teacherStats.threeFrontRate !== null ? teacherStats.threeFrontRate.toFixed(1) + '%' : '—' }}</div>
                  </div>
                </div>

                <!-- 大卡片1：学院最优出勤率对比 -->
                <div class="stat-card large">
                  <div class="card-header">
                    <span class="card-icon">🏫</span>
                    <h3 class="card-title">学院最优出勤率</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ collegeBestStats.attendanceRate !== null ? collegeBestStats.attendanceRate.toFixed(1) + '%' : '—' }}</div>
                    <div class="card-footer">
                      <small v-if="teacherStats.attendanceRate !== null && collegeBestStats.attendanceRate !== null">
                        {{ getComparisonText(teacherStats.attendanceRate, collegeBestStats.attendanceRate, '出勤率') }}
                      </small>
                      <small v-else>—</small>
                    </div>
                  </div>
                </div>

                <!-- 大卡片2：学院最优抬头率对比 -->
                <div class="stat-card large">
                  <div class="card-header">
                    <span class="card-icon">🎯</span>
                    <h3 class="card-title">学院最优抬头率</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ collegeBestStats.headUpRate !== null ? collegeBestStats.headUpRate.toFixed(1) + '%' : '—' }}</div>
                    <div class="card-footer">
                      <small v-if="teacherStats.headUpRate !== null && collegeBestStats.headUpRate !== null">
                        {{ getComparisonText(teacherStats.headUpRate, collegeBestStats.headUpRate, '抬头率') }}
                      </small>
                      <small v-else>—</small>
                    </div>
                  </div>
                </div>

                <!-- 大卡片3：学院最优前三排入座率对比 -->
                <div class="stat-card large">
                  <div class="card-header">
                    <span class="card-icon">📌</span>
                    <h3 class="card-title">学院最优前三排入座率</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ collegeBestStats.threeFrontRate !== null ? collegeBestStats.threeFrontRate.toFixed(1) + '%' : '—' }}</div>
                    <div class="card-footer">
                      <small v-if="teacherStats.threeFrontRate !== null && collegeBestStats.threeFrontRate !== null">
                        {{ getComparisonText(teacherStats.threeFrontRate, collegeBestStats.threeFrontRate, '前三排入座率') }}
                      </small>
                      <small v-else>—</small>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 模块2：出勤和专注度图表 -->
          <div v-if="hasData" class="module-card">
            <div class="module-body">
              <div class="charts-row">
                <!-- 双环对比图：出勤情况 -->
                <div class="chart-container">
                  <h3 class="chart-title">出勤情况对比</h3>
                  <div ref="doubleRingChart" class="chart"></div>
                </div>

                <!-- 仪表盘：课堂专注度分析 -->
                <div class="chart-container">
                  <h3 class="chart-title">课堂专注度分析</h3>
                  <div ref="dashboardChart" class="chart"></div>
                </div>
              </div>
            </div>
          </div>

          <!-- 模块3：三率条形图 -->
          <div v-if="hasData" class="module-card">
            <div class="module-body">
              <div class="charts-row">
                <!-- 出勤率横向条形图 -->
                <div class="chart-container">
                  <div class="chart-header">
                    <h3 class="chart-title">出勤率</h3>
                    <div class="chart-controls">
                      <div class="sort-buttons">
                        <button @click="sortAttendance('asc')" class="sort-btn">降序</button>
                        <button @click="sortAttendance('desc')" class="sort-btn">升序</button>
                      </div>
                    </div>
                  </div>
                  <!-- 添加滚动包装 -->
                  <div class="chart-wrapper">
                    <div ref="attendanceBarChart" class="chart"></div>
                  </div>
                </div>

                <!-- 抬头率横向条形图 -->
                <div class="chart-container">
                  <div class="chart-header">
                    <h3 class="chart-title">抬头率</h3>
                    <div class="chart-controls">
                      <div class="sort-buttons">
                        <button @click="sortHeadUp('asc')" class="sort-btn">降序</button>
                        <button @click="sortHeadUp('desc')" class="sort-btn">升序</button>
                      </div>
                    </div>
                  </div>
                  <!-- 添加滚动包装 -->
                  <div class="chart-wrapper">
                    <div ref="headUpBarChart" class="chart"></div>
                  </div>
                </div>

                <!-- 前三排入座率横向条形图 -->
                <div class="chart-container">
                  <div class="chart-header">
                    <h3 class="chart-title">前三排入座率</h3>
                    <div class="chart-controls">
                      <div class="sort-buttons">
                        <button @click="sortThreeFront('asc')" class="sort-btn">降序</button>
                        <button @click="sortThreeFront('desc')" class="sort-btn">升序</button>
                      </div>
                    </div>
                  </div>
                  <!-- 添加滚动包装 -->
                  <div class="chart-wrapper">
                    <div ref="threeFrontBarChart" class="chart"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 模块4：问题课程 -->
          <div v-if="hasData" class="module-card">
            <div class="module-body">
              <div class="problem-courses-row">
                <!-- 低抬头率课程 -->
                <div class="problem-courses-column">
                  <h3 class="column-title">低抬头率（<60%的课程）</h3>
                  <div class="courses-list-container">
                    <ul class="courses-list">
                      <li v-for="(course, index) in lowHeadUpCourses" :key="index" class="course-item">
                        {{ course }}
                      </li>
                    </ul>
                    <div class="no-data" v-if="lowHeadUpCourses.length === 0">暂无低抬头率课程</div>
                  </div>
                </div>

                <!-- 低出勤率课程 -->
                <div class="problem-courses-column">
                  <h3 class="column-title">低出勤率（<80%的课程）</h3>
                  <div class="courses-list-container">
                    <ul class="courses-list">
                      <li v-for="(course, index) in lowAttendanceCourses" :key="index" class="course-item">
                        {{ course }}
                      </li>
                    </ul>
                    <div class="no-data" v-if="lowAttendanceCourses.length === 0">暂无低出勤率课程</div>
                  </div>
                </div>

                <!-- 低入座率课程 -->
                <div class="problem-courses-column">
                  <h3 class="column-title">低入座率（<60%的课程）</h3>
                  <div class="courses-list-container">
                    <ul class="courses-list">
                      <li v-for="(course, index) in lowThreeFrontCourses" :key="index" class="course-item">
                        {{ course }}
                      </li>
                    </ul>
                    <div class="no-data" v-if="lowThreeFrontCourses.length === 0">暂无低入座率课程</div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 无数据提示（非错误场景） -->
          <div v-if="!hasData" class="no-data-container">
            <div class="no-data-message">
              <h3>暂无数据</h3>
              <p>当前选择的周次、学院和教师暂无课程数据，请尝试其他选项</p>
            </div>
          </div>
        </div>

        <div v-show="activeTab === 'history' && !isLoading && !dataLoadError && hasColleges" class="history-tab">
          <!-- 历史趋势选择器 -->
          <div class="history-selectors">
            <div class="history-class-selector">
              <label>选择班级：</label>
              <select v-model="selectedHistoryClass" @change="updateHistoryCharts">
                <option value="">全部班级</option>
                <option v-for="classItem in classOptions" :key="classItem" :value="classItem">{{ classItem }}</option>
              </select>
            </div>
          </div>
          <!-- 历史趋势图表 - 优化布局 -->
          <div class="history-charts-container">
            <div class="history-chart-card">
              <div class="chart-header">
                <h3 class="chart-title">出勤率历史趋势</h3>
              </div>
              <div ref="attendanceHistoryChart" class="history-chart"></div>
            </div>
            <div class="history-chart-card">
              <div class="chart-header">
                <h3 class="chart-title">抬头率历史趋势</h3>
              </div>
              <div ref="headUpHistoryChart" class="history-chart"></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, computed, watch } from 'vue';
import axios from 'axios';
import * as echarts from 'echarts';
import config from '../../config.ts';

// ----------------- 类型定义 -----------------
interface RawCourseData {
  ccid: number;
  c_c_instance_id: number;
  semester: string;
  course_name: string;
  teacher_number: string;
  teacher: string;
  classroom: string;
  date: string;
  class_time: string;
  enrollment: number;
  attendance: number;
  attendance_rate: number;
  class_name: string;
  teacher_college: string;
  three_front: number;
  head_up: number;
  fixed_time: string;
  writing_time: string;
  inter_time: number;
  three_front_rate: number;
  teacher_id?: string;
}

interface TeacherStats {
  attendanceRate: number | null;
  headUpRate: number | null;
  threeFrontRate: number | null;
}

interface CollegeBestStats {
  attendanceRate: number | null;
  headUpRate: number | null;
  threeFrontRate: number | null; 
}

interface CourseData {
  name: string;
  value: number;
  rawData: RawCourseData;
  fullName: string;
  date: string;
  weekday: string;
  fullDate: string;
}

interface TeacherOption {
  id: string;
  name: string;
}

// ----------------- 响应式数据 -----------------
const currentWeek = ref<number>(1);
const selectedCollege = ref<string>('');
const selectedTeacher = ref<string>('');
const allData = ref<RawCourseData[]>([]);
const filteredData = ref<RawCourseData[]>([]);
const isLoading = ref<boolean>(false);
const dataLoadError = ref<boolean>(false);
const errorStatusCode = ref<number | string>('未知');
const errorUrl = ref<string>('');

// -----------------新增： 修改响应式数据 -----------------
const selectedHistoryClass = ref('');
const activeTab = ref('current');
// ----------------- 新增响应式数据 -----------------
const teacherLoading = ref(false);
const searchedTeacherOptions = ref<TeacherOption[]>([]);

// 学院选项
const collegeOptions = ref<string[]>([]);
// 教师选项
const teacherOptions = ref<TeacherOption[]>([]);
// 所有教师数据（用于缓存）
const allTeachersData = ref<TeacherOption[]>([]);

// 教师统计数据
const teacherStats = ref<TeacherStats>({
  attendanceRate: null,
  headUpRate: null,
  threeFrontRate: null
});

// 学院最优统计数据
const collegeBestStats = ref<CollegeBestStats>({
  attendanceRate: null,
  headUpRate: null,
  threeFrontRate: null
});

// 横向条形图数据
const attendanceData = ref<CourseData[]>([]);
const headUpData = ref<CourseData[]>([]);
const threeFrontData = ref<CourseData[]>([]);

// 问题课程数据
const lowHeadUpCourses = ref<string[]>([]);
const lowAttendanceCourses = ref<string[]>([]);
const lowThreeFrontCourses = ref<string[]>([]);

// 图表引用
const doubleRingChart = ref<HTMLElement | null>(null);
const dashboardChart = ref<HTMLElement | null>(null);
const attendanceBarChart = ref<HTMLElement | null>(null);
const headUpBarChart = ref<HTMLElement | null>(null);
const threeFrontBarChart = ref<HTMLElement | null>(null);
//新增
// 历史图表引用保持不变
const attendanceHistoryChart = ref<HTMLElement | null>(null);
const headUpHistoryChart = ref<HTMLElement | null>(null);

// ----------------- 分页相关变量 -----------------
const pageSize = ref<number>(20);
const currentPages = ref<{
  attendance: number;
  headUp: number;
  threeFront: number;
}>({
  attendance: 0,
  headUp: 0,
  threeFront: 0
});

// ----------------- 计算属性 -----------------
const totalCourses = computed(() => filteredData.value.length);
const hasData = computed(() => filteredData.value.length > 0);
const hasColleges = computed(() => collegeOptions.value.length > 0);
const hasTeachers = computed(() => teacherOptions.value.length > 0);

// 计算分页后的数据
const paginatedAttendanceData = computed(() => {
  const start = currentPages.value.attendance * pageSize.value;
  const end = start + pageSize.value;
  return attendanceData.value.slice(start, end);
});

const paginatedHeadUpData = computed(() => {
  const start = currentPages.value.headUp * pageSize.value;
  const end = start + pageSize.value;
  return headUpData.value.slice(start, end);
});

const paginatedThreeFrontData = computed(() => {
  const start = currentPages.value.threeFront * pageSize.value;
  const end = start + pageSize.value;
  return threeFrontData.value.slice(start, end);
});

// 班级选项计算属性
const classOptions = computed(() => {
  const baseData = getBaseDataForHistory();
  const classes = new Set<string>();
  
  for (const item of baseData) {
    if (item.class_name?.trim()) {
      classes.add(item.class_name);
    }
  }
  
  return Array.from(classes).sort();
});

// ----------------- 教师搜索方法（调用实际接口）-----------------
const searchTeachers = async (query: string) => {
  if (query) {
    teacherLoading.value = true;
    
    try {
      // 调用实际的教师搜索接口
      const baseURL = config.apiBaseURL;
      const response = await axios.get(`${baseURL}/teacher/search`, {
        params: {
          keyword: query,
          college: selectedCollege.value, // 可选：按学院筛选
          page: 1,
          pageSize: 50
        }
      });
      
      // 假设接口返回格式为 { data: { teachers: [{id, name}, ...] } }
      searchedTeacherOptions.value = response.data.data.teachers.map((teacher: any) => ({
        id: teacher.id,
        name: teacher.name
      }));
      
    } catch (error) {
      console.error('搜索教师失败:', error);
      // 如果搜索接口失败，使用本地过滤作为降级方案
      searchedTeacherOptions.value = teacherOptions.value.filter(teacher =>
        teacher.name.toLowerCase().includes(query.toLowerCase())
      );
    } finally {
      teacherLoading.value = false;
    }
  } else {
    // 如果没有输入查询，显示当前筛选条件下的所有教师
    searchedTeacherOptions.value = teacherOptions.value;
  }
};

// ----------------- 工具函数 -----------------
const parsePercentage = (value: string): number => {
  return parseFloat(value.replace('%', '')) || 0;
};

// ----------------- 数据转换 -----------------
const transformRawData = (rawData: any[]): RawCourseData[] => {
  return rawData.map(item => ({
    ...item,
    // 确保数值字段正确转换
    ccid: Number(item.ccid) || 0,
    c_c_instance_id: Number(item.c_c_instance_id) || 0,
    enrollment: Number(item.enrollment) || 0,
    attendance: Number(item.attendance) || 0,
    three_front: Number(item.three_front) || 0,
    inter_time: Number(item.inter_time) || 0,
    // 百分比字段转换 - 确保返回数字类型
    attendance_rate: parsePercentage(item.attendance_rate),
    head_up: parsePercentage(item.head_up),
    three_front_rate: parsePercentage(item.three_front_rate),
    // 教师ID使用teacher_number字段
    teacher_id: item.teacher_number
  }));
};

// ----------------- 新增：从日期字符串提取日期和星期的工具函数 -----------------
const extractDateAndWeekday = (dateString: string): { date: string, weekday: string, fullDate: string } => {
  if (!dateString) return { date: '', weekday: '', fullDate: '' };
  
  // 解析格式："2025-08-25 第1周 星期一"
  const parts = dateString.split(' ');
  if (parts.length >= 3) {
    const datePart = parts[0]; // "2025-08-25"
    const weekdayPart = parts[2]; // "星期一"
    
    // 从完整日期中提取月日 "08-25"
    const monthDay = datePart.substring(5);
    
    return {
      date: monthDay,
      weekday: weekdayPart,
      fullDate: `${monthDay} ${weekdayPart}`
    };
  }
  
  // 如果格式不匹配，返回默认值
  return { date: '', weekday: '', fullDate: '' };
};

// ----------------- 数据获取 -----------------
const dataFetch = async () => {
  try {
    isLoading.value = true;
    dataLoadError.value = false;
    
    const baseURL = config.apiBaseURL;
    const res = await axios.get(`${baseURL}/home/home_info`);
    
    // 转换原始数据格式
    allData.value = transformRawData(res.data.data);
    
    // 计算最大周次并更新默认选中周
    const lastWeek = getMaxWeek(allData.value);
    currentWeek.value = lastWeek;
    
    // 提取学院列表和教师列表
    extractCollegesFromData(allData.value);
    extractTeachersFromData(allData.value);
    
    // 筛选数据
    filterDataByWeek();
    
  } catch (error: any) {
    console.error("数据获取失败:", error);
    dataLoadError.value = true;
    errorStatusCode.value = error.response?.status || '网络错误';
    errorUrl.value = error.config?.url || '未知地址';
  } finally {
    isLoading.value = false;
  }
};

// ----------------- 新增函数：从数据中提取最大周次 -----------------
const getMaxWeek = (data: RawCourseData[]): number => {
  if (data.length === 0) return 1;
  const weekReg = /第(\d+)周/;
  const validWeeks: number[] = [];

  data.forEach(item => {
    const matchResult = item.date.match(weekReg);
    if (matchResult && matchResult[1]) {
      const week = Number(matchResult[1]);
      if (!isNaN(week) && week >= 1 && week <= 18) {
        validWeeks.push(week);
      }
    }
  });

  return validWeeks.length > 0 ? Math.max(...validWeeks) : 1;
};

// ----------------- 新增函数：从数据中提取学院列表 -----------------
const extractCollegesFromData = (data: RawCourseData[]) => {
  const uniqueColleges = Array.from(
    new Set(
      data.map(item => item.teacher_college.trim())
        .filter(college => college && college !== '')
    )
  );

  if (uniqueColleges.length > 0) {
    collegeOptions.value = uniqueColleges;
    selectedCollege.value = uniqueColleges[0];
  }
};

// ----------------- 新增函数：从数据中提取教师列表 -----------------
const extractTeachersFromData = (data: RawCourseData[]) => {
  // 使用Map来去重，key为teacher_number，value为teacher
  const teacherMap = new Map();
  
  data.forEach(item => {
    if (item.teacher_number && item.teacher) {
      teacherMap.set(item.teacher_number, {
        id: item.teacher_number, // 使用teacher_number作为ID
        name: item.teacher
      });
    }
  });
  
  // 转换为数组
  allTeachersData.value = Array.from(teacherMap.values());
  
  // 默认显示所有教师
  teacherOptions.value = allTeachersData.value;
};

// ----------------- 学院变更处理 -----------------
const onCollegeChange = () => {
  // 当学院改变时，更新教师选项
  updateTeacherOptions();
  // 重置教师选择
  selectedTeacher.value = '';
  searchedTeacherOptions.value = teacherOptions.value;
  // 筛选数据
  filterDataByWeek();
};

// ----------------- 更新教师选项 -----------------
const updateTeacherOptions = () => {
  if (!selectedCollege.value) {
    teacherOptions.value = allTeachersData.value;
  } else {
    const collegeTeachers = new Map();
    
    allData.value.forEach(item => {
      if (item.teacher_college === selectedCollege.value && item.teacher_number && item.teacher) {
        collegeTeachers.set(item.teacher_number, {
          id: item.teacher_number,
          name: item.teacher
        });
      }
    });
    
    teacherOptions.value = Array.from(collegeTeachers.values());
  }
 // 同时更新搜索选项
  searchedTeacherOptions.value = teacherOptions.value;
};

// ----------------- 数据筛选 -----------------
const filterDataByWeek = () => {
  const weekPattern = new RegExp(`第${currentWeek.value}周`);
  let filtered = allData.value.filter(item => weekPattern.test(item.date));

  // 按学院筛选
  if (selectedCollege.value) {
    filtered = filtered.filter(item => item.teacher_college === selectedCollege.value);
  }

  // 按教师筛选 - 使用teacher_number字段
  if (selectedTeacher.value) {
    filtered = filtered.filter(item => item.teacher_number === selectedTeacher.value);
  }

  filteredData.value = filtered;
  processFilteredData();
};

// ----------------- 数据处理 -----------------
const processFilteredData = () => {
  if (filteredData.value.length === 0) {
    resetAllData();
    return;
  }
  
  calculateTeacherStats();
  calculateCollegeBestStats();
  generateBarChartData();
  generateProblemCourses();
  
  nextTick(() => {
    updateAllCharts();
  });
};

// ----------------- 重置数据 -----------------
const resetAllData = () => {
  teacherStats.value = {
    attendanceRate: null,
    headUpRate: null,
    threeFrontRate: null
  };

  collegeBestStats.value = {
    attendanceRate: null,
    headUpRate: null,
    threeFrontRate: null
  };

  attendanceData.value = [];
  headUpData.value = [];
  threeFrontData.value = [];

  lowHeadUpCourses.value = [];
  lowAttendanceCourses.value = [];
  lowThreeFrontCourses.value = [];
  
  // 重置分页
  currentPages.value = {
    attendance: 0,
    headUp: 0,
    threeFront: 0
  };
};

// ----------------- 教师统计计算 -----------------
const calculateTeacherStats = () => {
  const data = filteredData.value;
  const totalCourses = data.length;
  
  if (totalCourses === 0) {
    resetAllData();
    return;
  }

  const totalAttendance = data.reduce((sum: number, item: RawCourseData) => sum + (item.attendance_rate || 0), 0);
  const totalHeadUp = data.reduce((sum: number, item: RawCourseData) => sum + (item.head_up || 0), 0);
  const totalThreeFront = data.reduce((sum: number, item: RawCourseData) => sum + (item.three_front_rate || 0), 0);

  teacherStats.value = {
    attendanceRate: totalAttendance / totalCourses,
    headUpRate: totalHeadUp / totalCourses,
    threeFrontRate: totalThreeFront / totalCourses
  };
};

// ----------------- 学院最优统计计算 -----------------
const calculateCollegeBestStats = () => {
  if (!selectedCollege.value) {
    collegeBestStats.value = {
      attendanceRate: null,
      headUpRate: null,
      threeFrontRate: null
    };
    return;
  }

  const weekPattern = new RegExp(`第${currentWeek.value}周`);
  const collegeData = allData.value.filter(item => 
    weekPattern.test(item.date) && item.teacher_college === selectedCollege.value
  );

  if (collegeData.length === 0) {
    collegeBestStats.value = {
      attendanceRate: null,
      headUpRate: null,
      threeFrontRate: null
    };
    return;
  }

  // 按教师分组计算每位教师的三率
  const teacherGroups: Record<string, {
    totalAttendance: number;
    totalHeadUp: number;
    totalThreeFront: number;
    courseCount: number;
  }> = {};

  collegeData.forEach(item => {
    const teacherId = item.teacher_number;
    if (!teacherGroups[teacherId]) {
      teacherGroups[teacherId] = {
        totalAttendance: 0,
        totalHeadUp: 0,
        totalThreeFront: 0,
        courseCount: 0
      };
    }
    
    // 确保使用数字类型
    teacherGroups[teacherId].totalAttendance += Number(item.attendance_rate) || 0;
    teacherGroups[teacherId].totalHeadUp += Number(item.head_up) || 0;
    teacherGroups[teacherId].totalThreeFront += Number(item.three_front_rate) || 0;
    teacherGroups[teacherId].courseCount += 1;
  });

  // 计算每位教师的三率平均值
  const teacherAverages = Object.values(teacherGroups).map(data => ({
    attendanceRate: data.courseCount > 0 ? data.totalAttendance / data.courseCount : 0,
    headUpRate: data.courseCount > 0 ? data.totalHeadUp / data.courseCount : 0,
    threeFrontRate: data.courseCount > 0 ? data.totalThreeFront / data.courseCount : 0
  }));

  // 找出最优的三率
  collegeBestStats.value = {
    attendanceRate: Math.max(...teacherAverages.map(t => t.attendanceRate)),
    headUpRate: Math.max(...teacherAverages.map(t => t.headUpRate)),
    threeFrontRate: Math.max(...teacherAverages.map(t => t.threeFrontRate))
  };
};

// ----------------- 获取对比文本 -----------------
const getComparisonText = (teacherValue: number, collegeBestValue: number, metricName: string): string => {
  const difference = teacherValue - collegeBestValue;
  
  if (Math.abs(difference) < 0.1) {
    return `${metricName}持平`;
  } else if (difference > 0) {
    return `领先学院最优 ${difference.toFixed(1)}%`;
  } else {
    return `落后学院最优 ${Math.abs(difference).toFixed(1)}%`;
  }
};

// ----------------- 生成条形图数据 -----------------
const generateBarChartData = () => {
  const data = filteredData.value;

  // 修改：使用课程名称作为纵坐标，并在数据中添加日期和星期信息
  attendanceData.value = data.map(item => {
    const dateInfo = extractDateAndWeekday(item.date);
    return {
      name: item.course_name, // 只使用课程名称
      value: Number(item.attendance_rate) || 0,
      rawData: item,
      fullName: `${item.class_name}《${item.course_name}》`,
      date: dateInfo.date,
      weekday: dateInfo.weekday,
      fullDate: dateInfo.fullDate
    };
  });

  headUpData.value = data.map(item => {
    const dateInfo = extractDateAndWeekday(item.date);
    return {
      name: item.course_name, // 只使用课程名称
      value: Number(item.head_up) || 0,
      rawData: item,
      fullName: `${item.class_name}《${item.course_name}》`,
      date: dateInfo.date,
      weekday: dateInfo.weekday,
      fullDate: dateInfo.fullDate
    };
  });

  threeFrontData.value = data.map(item => {
    const dateInfo = extractDateAndWeekday(item.date);
    return {
      name: item.course_name, // 只使用课程名称
      value: Number(item.three_front_rate) || 0,
      rawData: item,
      fullName: `${item.class_name}《${item.course_name}》`,
      date: dateInfo.date,
      weekday: dateInfo.weekday,
      fullDate: dateInfo.fullDate
    };
  });
};

// ----------------- 生成问题课程 -----------------
const generateProblemCourses = () => {
  const data = filteredData.value;

  lowHeadUpCourses.value = data
    .filter(item => (item.head_up || 0) < 60)
    .map(item => formatCourseInfo(item));

  lowAttendanceCourses.value = data
    .filter(item => (item.attendance_rate || 0) < 80)
    .map(item => formatCourseInfo(item));

  lowThreeFrontCourses.value = data
    .filter(item => (item.three_front_rate || 0) < 60)
    .map(item => formatCourseInfo(item));
};

// ----------------- 排序函数 -----------------
const sortChartData = (data: CourseData[], order: 'asc' | 'desc'): CourseData[] => {
  return [...data].sort((a, b) => {
    return order === 'asc' ? a.value - b.value : b.value - a.value;
  });
};

// 修复：添加缺失的排序函数
const sortAttendance = (order: 'asc' | 'desc') => {
  attendanceData.value = sortChartData(attendanceData.value, order);
  currentPages.value.attendance = 0;
  nextTick(() => {
    initAttendanceBarChart();
  });
};

const sortHeadUp = (order: 'asc' | 'desc') => {
  headUpData.value = sortChartData(headUpData.value, order);
  currentPages.value.headUp = 0;
  nextTick(() => {
    initHeadUpBarChart();
  });
};

const sortThreeFront = (order: 'asc' | 'desc') => {
  threeFrontData.value = sortChartData(threeFrontData.value, order);
  currentPages.value.threeFront = 0;
  nextTick(() => {
    initThreeFrontBarChart();
  });
};

// ----------------- 分页函数 -----------------
const prevPage = (type: 'attendance' | 'headUp' | 'threeFront') => {
  if (currentPages.value[type] > 0) {
    currentPages.value[type]--;
    updateChart(type);
  }
};

const nextPage = (type: 'attendance' | 'headUp' | 'threeFront') => {
  const totalPages = Math.ceil(
    type === 'attendance' ? attendanceData.value.length / pageSize.value :
    type === 'headUp' ? headUpData.value.length / pageSize.value :
    threeFrontData.value.length / pageSize.value
  );
  
  if (currentPages.value[type] < totalPages - 1) {
    currentPages.value[type]++;
    updateChart(type);
  }
};

// 更新图表数据
const updateChart = (type: 'attendance' | 'headUp' | 'threeFront') => {
  nextTick(() => {
    if (type === 'attendance') {
      initAttendanceBarChart();
    } else if (type === 'headUp') {
      initHeadUpBarChart();
    } else if (type === 'threeFront') {
      initThreeFrontBarChart();
    }
  });
};

// ----------------- 工具函数 -----------------
const formatCourseInfo = (item: RawCourseData): string => {
  const dateInfo = extractDateAndWeekday(item.date);
  return `${item.class_name}《${item.course_name}》${dateInfo.fullDate}（${item.teacher}）`;
};

// ----------------- 图表初始化与更新 -----------------
const initAllCharts = () => {
  initDoubleRingChart();
  initDashboardChart();
  initAttendanceBarChart();
  initHeadUpBarChart();
  initThreeFrontBarChart();
};

const updateAllCharts = () => {
  nextTick(() => {
    initAllCharts();
  });
};

//出勤情况对比图
const initDoubleRingChart = () => {
  if (!doubleRingChart.value) return;
  const chart = echarts.init(doubleRingChart.value);
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c}%'
    },
    legend: {
      top: 'bottom',
      data: ['教师出勤率', '学院最优出勤率']
    },
    series: [
      {
        name: '出勤率',
        type: 'pie',
        radius: ['60%', '80%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2,
          color: '#81c784'  // 外环改为绿色
        },
        label: { show: false, position: 'center' },
        labelLine: { show: false },
        data: [
          { value: teacherStats.value.attendanceRate || 0, name: '教师出勤率' },
          { value: 100 - (teacherStats.value.attendanceRate || 0), name: '', itemStyle: { color: '#f5f5f5' } }
        ]
      },
      {
        name: '出勤率',
        type: 'pie',
        radius: ['30%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2,
          color: '#5A6FC0'  // 内环改为蓝色
        },
        label: { show: false, position: 'center' },
        labelLine: { show: false },
        data: [
          { value: collegeBestStats.value.attendanceRate || 0, name: '学院最优出勤率' },
          { value: 100 - (collegeBestStats.value.attendanceRate || 0), name: '', itemStyle: { color: '#f5f5f5' } }
        ]
      }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

//仪表盘
const initDashboardChart = () => {
  if (!dashboardChart.value) return;
  const chart = echarts.init(dashboardChart.value);
  
  const option = {
    legend: {
      orient: 'horizontal',
      bottom: '2%',
      left: 'center',
      itemWidth: 12,
      itemHeight: 12,
      textStyle: { fontSize: 12, color: '#333' },
      data: [
        { name: '教师抬头率', itemStyle: { color: '#81c784' } },  // 改为绿色
        { name: '学院最优抬头率', itemStyle: { color: '#5A6FC0' } }  // 改为蓝色
      ]
    },
    tooltip: { trigger: 'item', formatter: '{b}: {c}%' },
    series: [
      {
        name: '教师抬头率',
        type: 'gauge',
        center: ['50%', '55%'],
        radius: '85%',
        z: 10,
        startAngle: 225,
        endAngle: -45,
        min: 0,
        max: 100,
        splitNumber: 10,
        axisLine: {
          lineStyle: {
            width: 15,
            color: [[0.3, '#c8e6c9'], [0.7, '#9ECA7E'], [1, '#81c784']]  // 外环改为绿色系
          }
        },
        splitLine: { lineStyle: { width: 2, color: '#000' } },
        axisTick: { show: true, length: 10, lineStyle: { color: '#000' } },
        pointer: { width: 5, length: '70%', itemStyle: { color: '#81c784' } },  // 指针改为绿色
        title: { show: false },
        detail: { show: false },
        data: [{ value: teacherStats.value.headUpRate || 0, name: '教师抬头率' }]
      },
      {
        name: '学院最优抬头率',
        type: 'gauge',
        center: ['50%', '55%'],
        radius: '50%',
        z: 5,
        startAngle: 225,
        endAngle: -45,
        min: 0,
        max: 100,
        splitNumber: 5,
        axisLine: {
          lineStyle: {
            width: 10,
            color: [[0.3, '#A8B4E0'], [0.7, '#7E8FD4'], [1, '#5A6FC0']]  // 内环改为蓝色系
          }
        },
        splitLine: { lineStyle: { width: 1, color: '#000' } },
        axisTick: { show: true, length: 8, lineStyle: { color: '#000' } },
        pointer: { width: 3, length: '70%', itemStyle: { color: '#5A6FC0' } },  // 指针改为蓝色
        title: { show: false },
        detail: { show: false },
        data: [{ value: collegeBestStats.value.headUpRate || 0, name: '学院最优抬头率' }]
      }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

// 出勤率条形图 - 修改为课程名称纵坐标并显示完整日期信息
const initAttendanceBarChart = () => {
  if (!attendanceBarChart.value) return;
  const chart = echarts.init(attendanceBarChart.value);
  
  const option = {
    tooltip: { 
      trigger: 'axis', 
      axisPointer: { type: 'shadow' },
      formatter: function(params: any) {
        const data = params[0];
        const fullName = data.data.fullName || data.name;
        const dateInfo = data.data.fullDate || '';
        return `${fullName}<br/>日期: ${dateInfo}<br/>出勤率: ${data.value}%`;
      }
    },
    grid: {
      left: '0%', 
      right: '30%', // 增加右边距，给日期标签更多空间
      bottom: '4%', 
      top: '8%', 
      containLabel: true 
    },
    xAxis: {
      type: 'value',
      position: 'bottom',
      min: 0,
      max: 100,
      interval: 20,
      axisLabel: { formatter: '{value}%' },
      splitLine: { show: true, lineStyle: { color: '#f0f0f0' } }
    },
    yAxis: {
      type: 'category',
      data: paginatedAttendanceData.value.map(item => item.name), // 直接使用课程名称
      axisLabel: {
        fontSize: 12,
        interval: 0,
        formatter: function(value: string) {
          // 课程名称可能较长，进行适当截断
          if (value.length > 10) {
            return value.substring(0, 8) + '...';
          }
          return value;
        }
      },
      axisLine: { show: false },
      axisTick: { show: false }
    },
    series: [
      {
        name: '出勤率',
        type: 'bar',
        barWidth: 20,
        barCategoryGap: '40%',
        data: paginatedAttendanceData.value.map(item => ({
          value: item.value,
          fullName: item.fullName,
          date: item.date,
          weekday: item.weekday,
          fullDate: item.fullDate // 添加完整日期信息
        })),
        itemStyle: {
          color: '#5A6FC0',
          borderRadius: [0, 4, 4, 0]
        },
        label: {
          show: true,
          position: 'right',
          formatter: function(params: any) {
            // 显示百分比和完整日期信息，格式：72.9% 08-25 星期一
            const percentage = params.data.value.toFixed(1) + '%';
            const dateInfo = params.data.fullDate || '';
            return `${percentage} ${dateInfo}`;
          },
          fontSize: 11,
          fontWeight: 'bold',
          color: '#333',
          backgroundColor: 'rgba(255, 255, 255, 0.8)', // 添加背景色确保文字清晰
          borderColor: '#e8e8e8',
          borderWidth: 1,
          borderRadius: 4,
          padding: [2, 4]
        }
      }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

// 抬头率条形图 - 修改为课程名称纵坐标并显示完整日期信息
const initHeadUpBarChart = () => {
  if (!headUpBarChart.value) return;
  const chart = echarts.init(headUpBarChart.value);
  
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: function(params: any) {
        const data = params[0];
        const fullName = data.data.fullName || data.name;
        const dateInfo = data.data.fullDate || '';
        return `${fullName}<br/>日期: ${dateInfo}<br/>抬头率: ${data.value}%`;
      }
    },
    grid: { 
      left: '0%', 
      right: '30%', // 增加右边距
      bottom: '4%', 
      top: '8%', 
      containLabel: true 
    },
    xAxis: { 
      type: 'value', 
      min: 0, 
      max: 100,
      axisLabel: { formatter: '{value}%' } 
    },
    yAxis: { 
      type: 'category', 
      data: paginatedHeadUpData.value.map(item => item.name), // 直接使用课程名称
      axisLabel: { 
        interval: 0, 
        fontSize: 12,
        formatter: function(value: string) {
          // 课程名称可能较长，进行适当截断
          if (value.length > 10) {
            return value.substring(0, 8) + '...';
          }
          return value;
        }
      }
    },
    series: [
      {
        name: '抬头率',
        type: 'bar',
        data: paginatedHeadUpData.value.map(item => ({
          value: item.value,
          fullName: item.fullName,
          date: item.date,
          weekday: item.weekday,
          fullDate: item.fullDate
        })),
        itemStyle: {
          color: '#81c784'
        },
        label: { 
          show: true, 
          position: 'right', 
          formatter: function(params: any) {
            // 显示百分比和完整日期信息
            const percentage = params.data.value.toFixed(1) + '%';
            const dateInfo = params.data.fullDate || '';
            return `${percentage} ${dateInfo}`;
          },
          fontSize: 11,
          fontWeight: 'bold',
          color: '#333',
          backgroundColor: 'rgba(255, 255, 255, 0.8)',
          borderColor: '#e8e8e8',
          borderWidth: 1,
          borderRadius: 4,
          padding: [2, 4]
        },
        barWidth: 20
      }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

// 前三排入座率条形图 - 修改为课程名称纵坐标并显示完整日期信息
const initThreeFrontBarChart = () => {
  if (!threeFrontBarChart.value) return;
  const chart = echarts.init(threeFrontBarChart.value);
  
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: function(params: any) {
        const data = params[0];
        const fullName = data.data.fullName || data.name;
        const dateInfo = data.data.fullDate || '';
        return `${fullName}<br/>日期: ${dateInfo}<br/>前三排入座率: ${data.value}%`;
      }
    },
    grid: { 
      left: '0%', 
      right: '30%', // 增加右边距
      bottom: '4%', 
      top: '8%', 
      containLabel: true 
    },
    xAxis: { 
      type: 'value', 
      min: 0, 
      max: 100,
      axisLabel: { formatter: '{value}%' } 
    },
    yAxis: { 
      type: 'category', 
      data: paginatedThreeFrontData.value.map(item => item.name), // 直接使用课程名称
      axisLabel: { 
        interval: 0, 
        fontSize: 12,
        formatter: function(value: string) {
          // 课程名称可能较长，进行适当截断
          if (value.length > 10) {
            return value.substring(0, 8) + '...';
          }
          return value;
        }
      }
    },
    series: [
      {
        name: '前三排入座率',
        type: 'bar',
        data: paginatedThreeFrontData.value.map(item => ({
          value: item.value,
          fullName: item.fullName,
          date: item.date,
          weekday: item.weekday,
          fullDate: item.fullDate
        })),
        itemStyle: {
          color: '#ffa726'
        },
        label: { 
          show: true, 
          position: 'right', 
          formatter: function(params: any) {
            // 显示百分比和完整日期信息
            const percentage = params.data.value.toFixed(1) + '%';
            const dateInfo = params.data.fullDate || '';
            return `${percentage} ${dateInfo}`;
          },
          fontSize: 11,
          fontWeight: 'bold',
          color: '#333',
          backgroundColor: 'rgba(255, 255, 255, 0.8)',
          borderColor: '#e8e8e8',
          borderWidth: 1,
          borderRadius: 4,
          padding: [2, 4]
        },
        barWidth: 20
      }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

// ----------------- 历史趋势相关函数 -----------------
const getBaseDataForHistory = () => {
  return allData.value.filter(item => {
    if (selectedCollege.value && item.teacher_college !== selectedCollege.value) return false;
    if (selectedTeacher.value && item.teacher_number !== selectedTeacher.value) return false;
    return true;
  });
};

// 获取历史趋势数据（按课程分组）
const getClassCourseHistoryData = () => {
  let filtered = getBaseDataForHistory();
  
  // 如果选择了班级，筛选该班级的数据
  if (selectedHistoryClass.value) {
    filtered = filtered.filter(item => item.class_name === selectedHistoryClass.value);
  }
  
  if (filtered.length === 0) {
    return { 
      courses: [], 
      attendanceData: [], 
      headUpData: [],
      weeks: Array.from({ length: 18 }, (_, i) => `第${i + 1}周`)
    };
  }

  // 获取该班级的所有课程
  const courseSet = new Set<string>();
  filtered.forEach(item => {
    if (item.course_name) {
      courseSet.add(item.course_name);
    }
  });
  
  const courses = Array.from(courseSet);
  
  // 初始化数据结构：每个课程18周的数据
  const courseAttendanceData: { [course: string]: (number | null)[] } = {};
  const courseHeadUpData: { [course: string]: (number | null)[] } = {};
  
  courses.forEach(course => {
    courseAttendanceData[course] = Array(18).fill(null);
    courseHeadUpData[course] = Array(18).fill(null);
  });

  // 填充数据
  const weekRegex = /第(\d+)周/;
  
  filtered.forEach(item => {
    const weekMatch = String(item.date || '').match(weekRegex);
    if (!weekMatch || !item.course_name) return;
    
    const weekNum = parseInt(weekMatch[1]);
    if (weekNum < 1 || weekNum > 18) return;
    
    const courseName = item.course_name;
    const weekIndex = weekNum - 1;
    
    // 使用数字类型
    if (courseAttendanceData[courseName]) {
      courseAttendanceData[courseName][weekIndex] = Number(item.attendance_rate) || 0;
    }
    
    if (courseHeadUpData[courseName]) {
      courseHeadUpData[courseName][weekIndex] = Number(item.head_up) || 0;
    }
  });

  return {
    courses,
    attendanceData: courseAttendanceData,
    headUpData: courseHeadUpData,
    weeks: Array.from({ length: 18 }, (_, i) => `第${i + 1}周`)
  };
};

// 修改 createHistoryChartOption 函数中的数据处理
const createAttendanceHistoryChartOption = (historyData: any) => {
  const { courses, attendanceData, weeks } = historyData;
  
  if (courses.length === 0) {
    return {
      title: {
        text: '暂无数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 14 }
      },
      xAxis: { show: false },
      yAxis: { show: false },
      series: []
    };
  }

  // 生成系列数据
  const series = courses.map((course: string, index: number) => {
    const color = getCourseColor(index);
    return {
      name: course,
      type: 'line',
      data: attendanceData[course],
      symbol: 'circle',
      symbolSize: 8,
      smooth: true,
      lineStyle: { width: 3, color },
      itemStyle: { color }
    };
  });

  return {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        let result = `${params[0].axisValue}<br/>`;
        params.forEach((param: any) => {
          const value = param.data;
          result += `${param.seriesName}: ${value !== null ? value.toFixed(1) + '%' : '无数据'}<br/>`;
        });
        return result;
      }
    },
    legend: {
      type: 'scroll',
      bottom: 10,
      textStyle: { fontSize: 12 },
      itemWidth: 10,
      itemHeight: 10,
      itemGap: 12,
      selectedMode: 'multiple',
      pageButtonPosition: 'end',
      pageButtonGap: 15,
      pageIconSize: 14,
      showPageButton: true 
    },
    grid: {
      left: '2%',
      right: '15%',
      bottom: '15%',
      top: '8%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: weeks,
      axisLabel: { rotate: 45, fontSize: 10 }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: { formatter: '{value}%' }
    },
    series
  };
};

const createHeadUpHistoryChartOption = (historyData: any) => {
  const { courses, headUpData, weeks } = historyData;
  
  if (courses.length === 0) {
    return {
      title: {
        text: '暂无数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 14 }
      },
      xAxis: { show: false },
      yAxis: { show: false },
      series: []
    };
  }

  // 生成系列数据
  const series = courses.map((course: string, index: number) => {
    const color = getCourseColor(index);
    return {
      name: course,
      type: 'line',
      data: headUpData[course],
      symbol: 'circle',
      symbolSize: 8,
      smooth: true,
      lineStyle: { width: 3, color },
      itemStyle: { color }
    };
  });

  return {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        let result = `${params[0].axisValue}<br/>`;
        params.forEach((param: any) => {
          const value = param.data;
          result += `${param.seriesName}: ${value !== null ? value.toFixed(1) + '%' : '无数据'}<br/>`;
        });
        return result;
      }
    },
    legend: {
     type: 'scroll',
      bottom: 10,
      textStyle: { fontSize: 12 },
      itemWidth: 10,
      itemHeight: 10,
      itemGap: 12,
      selectedMode: 'multiple',
      pageButtonPosition: 'end',
      pageButtonGap: 15,
      pageIconSize: 14
    },
    grid: {
      left: '2%',
      right: '10%',
      bottom: '15%',
      top: '8%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: weeks,
      axisLabel: { rotate: 45, fontSize: 10 }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: { formatter: '{value}%' }
    },
    series
  };
};

// 生成课程颜色
const getCourseColor = (index: number): string => {
  const colors = [
    '#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de',
    '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc', '#1e90ff',
    '#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57',
    '#ff9ff3', '#54a0ff', '#5f27cd'
  ];
  return colors[index % colors.length];
};

// ----------------- 修改初始化图表函数 -----------------
const initAttendanceHistoryChart = () => {
  if (!attendanceHistoryChart.value) return;
  
  const existingInstance = echarts.getInstanceByDom(attendanceHistoryChart.value);
  if (existingInstance) {
    existingInstance.dispose();
  }
  
  const chart = echarts.init(attendanceHistoryChart.value);
  const historyData = getClassCourseHistoryData();
  const option = createAttendanceHistoryChartOption(historyData);
  
  chart.setOption(option);
  
  // 添加窗口大小调整监听
  window.addEventListener('resize', () => {
    chart.resize();
  });
};

const initHeadUpHistoryChart = () => {
  if (!headUpHistoryChart.value) return;
  
  const existingInstance = echarts.getInstanceByDom(headUpHistoryChart.value);
  if (existingInstance) {
    existingInstance.dispose();
  }
  
  const chart = echarts.init(headUpHistoryChart.value);
  const historyData = getClassCourseHistoryData();
  const option = createHeadUpHistoryChartOption(historyData);
  
  chart.setOption(option);
  
  // 添加窗口大小调整监听
  window.addEventListener('resize', () => {
    chart.resize();
  });
};

// ----------------- 更新历史图表函数保持不变 -----------------
const updateHistoryCharts = () => {
  nextTick(() => {
    initAttendanceHistoryChart();
    initHeadUpHistoryChart();
  });
};

// ----------------- 监听器和响应式数据保持不变 -----------------
watch(selectedHistoryClass, () => {
  if (activeTab.value === 'history') {
    updateHistoryCharts();
  }
});

watch([selectedCollege, selectedTeacher], () => {
  if (activeTab.value === 'history') {
    selectedHistoryClass.value = '';
    nextTick(updateHistoryCharts);
  }
});

// ----------------- 简化标签页切换 -----------------
const switchTab = (tab: 'current' | 'history') => {
  activeTab.value = tab;
  nextTick(() => {
    if (tab === 'history') {
      selectedHistoryClass.value = '';
      setTimeout(updateHistoryCharts, 100);
    }
  });
};

// ----------------- 生命周期 -----------------
onMounted(() => {
  dataFetch();
});
</script>

<style scoped>
/* 基础容器样式 */
.container {
  font-family: 'Segoe UI', Arial, sans-serif;
  margin-left: 200px;
  background-color: #f5f7fa;
  min-height: 100vh;
  padding: 10px;
  box-sizing: border-box;
  overflow-x: hidden;
}

.content {
  width: 100%;
  max-width: none;
}

/* 变量定义 */
:root {
  --sidebar-width: 220px;
  --content-padding: 16px;
  --card-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  --border-radius: 6px;
  --primary-color: #1890ff;
}

/* 页面头部样式 */
.page-header {
  padding: 16px var(--content-padding);
  background-color: #fff;
  border-bottom: 1px solid #e8e8e8;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  max-width: none;
  width: 100%;
  margin: 0 auto;
}

.page-title {
  margin: 0;
  font-size: 18px;
  color: #1f2329;
  font-weight: 600;
  margin-right: 20px;
}

.selectors {
  display: flex;
  gap: 16px;
  align-items: center;
}

.week-selector select,
.college-selector select,
.teacher-selector select {
  padding: 8px 12px;
  border-radius: 4px;
  border: 1px solid #d9d9d9;
  font-size: 14px;
  background-color: white;
  transition: all 0.2s ease;
}

.week-selector select:disabled,
.college-selector select:disabled,
.teacher-selector select:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
  opacity: 0.7;
  color: #8c8c8c;
}

.week-selector select:focus,
.college-selector select:focus,
.teacher-selector select:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
}

/* 主要内容卡片样式 */
.main-content {
  background-color: #fff;
  border-radius: var(--border-radius);
  padding: 16px;
  margin: 0;
}

.module-card {
  background-color: #fff;
  border-radius: var(--border-radius);
  box-shadow: var(--card-shadow);
  margin: 16px 0;
  overflow: hidden;
  max-width: none;
  width: 100%;
}
.module-header {
  padding: 8px 8px;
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
  padding: 20px;
}

/* 加载状态样式 */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px;
  text-align: center;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 错误/无数据提示样式 */
.no-data-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 60px;
}

.no-data-message {
  text-align: center;
  color: #8c8c8c;
  max-width: 500px;
}

.no-data-message h3 {
  margin-bottom: 8px;
  font-size: 18px;
  color: #f5222d;
}

.error-url {
  word-break: break-all;
  margin: 8px 0;
  font-size: 13px;
  color: #666;
}

.error-tip {
  font-size: 13px;
  line-height: 1.6;
  margin-bottom: 16px;
}

/* 重试按钮样式 */
.retry-btn {
  padding: 8px 16px;
  background-color: var(--primary-color);
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.2s;
}

.retry-btn:hover {
  background-color: #096dd9;
}

/* 顶部统计卡片样式 */
.stats-cards-row {
  display: flex;
  flex-wrap: nowrap;
  gap: 12px;
  overflow-x: auto;
  padding-bottom: 6px;
  scrollbar-width: thin;
  justify-content: space-between;
}

.stats-cards-row::-webkit-scrollbar {
  height: 6px;
}

.stats-cards-row::-webkit-scrollbar-thumb {
  background-color: #e8e8e8;
  border-radius: 3px;
}

.stat-card {
  flex-shrink: 0;
  background-color: #fafafa;
  border-radius: var(--border-radius);
  padding: 10px;
  border: 1px solid #f0f0f0;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-card.small {
  width: 140px;
  text-align: center;
}

.stat-card.large {
  flex-grow: 1;
  min-width: 160px;
}

.card-header {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  justify-content: center;
  width: 100%;
}

.card-icon {
  font-size: 14px;
  color: var(--primary-color);
  margin-right: 6px;
}

.card-title {
  font-size: 14px;
  color: #595959;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  text-align: center;
  width: 100%;
}

.card-body {
  display: flex;
  flex-direction: column;
  gap: 5px;
  align-items: center;
  width: 100%;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #1f2329;
  text-align: center;
  width: 100%;
}

.card-footer {
  color: #8c8c8c;
  font-size: 14px;
  text-align: center;
  width: 100%;
  margin-top: 8px;
}

/* 图表区域样式 */
.charts-row {
  display: flex;
  gap: 16px;
  width: 100%;
  flex-wrap: wrap;
}

.chart-container {
  flex: 1;
  min-width: 320px;
  background-color: #fafafa;
  border-radius: var(--border-radius);
  border: 1px solid #f0f0f0;
  padding: 16px;
  min-height: 350px;
  display: flex;
  flex-direction: column;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}

.chart-controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: flex-end;
}

.sort-buttons {
  display: flex;
  gap: 8px;
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.page-btn {
  padding: 4px 8px;
  border: 1px solid #d9d9d9;
  background-color: #fff;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.2s ease;
  min-width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.page-btn:hover:not(:disabled) {
  background-color: #f5f5f5;
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.page-btn:disabled {
  background-color: #f5f5f5;
  color: #d9d9d9;
  cursor: not-allowed;
}


.sort-btn {
  padding: 4px 10px;
  border-radius: 4px;
  border: 1px solid #d9d9d9;
  background-color: #fff;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.sort-btn:hover {
  background-color: #f5f5f5;
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.sort-btn:active {
  background-color: #e8f3ff;
}

.chart-title {
  font-size: 16px;
  color: #1f2329;
  margin: 0 0 2px 0;
  font-weight: 600;
  text-align: center;
}

/* 修改：取消横向滚动，只保留纵向滚动 */
.chart-wrapper {
  width: 100%;
  height: 270px;
  overflow-y: auto; /* 只保留纵向滚动 */
  overflow-x: hidden; /* 取消横向滚动 */
  padding-right: 10px;
  box-sizing: border-box;
}

/* 图表样式调整 */
.chart {
  width: 100%;
  height: calc(100% - 10px);
}

/* 优化滚动条样式 */
.chart-wrapper::-webkit-scrollbar {
  width: 6px;
}

.chart-wrapper::-webkit-scrollbar-thumb {
  background-color: #e8e8e8;
  border-radius: 3px;
}

.chart-wrapper::-webkit-scrollbar-track {
  background-color: #f1f1f1;
  border-radius: 3px;
}

/* 问题课程区域样式 */
.problem-courses-row {
  display: flex;
  gap: 16px;
  width: 100%;
  flex-wrap: wrap;
}

.problem-courses-column {
  flex: 1;
  min-width: 300px;
  background-color: #fafafa;
  border-radius: var(--border-radius);
  border: 1px solid #f0f0f0;
  padding: 16px;
}

.column-title {
  font-size: 16px;
  color: #1f2329;
  margin: 0 0 16px 0;
  font-weight: 600;
  padding-bottom: 8px;
  border-bottom: 1px solid #e8e8e8;
}

.courses-list-container {
  max-height: 300px;
  overflow-y: auto;
  scrollbar-width: thin;
}

.courses-list-container::-webkit-scrollbar {
  width: 6px;
}

.courses-list-container::-webkit-scrollbar-thumb {
  background-color: #e8e8e8;
  border-radius: 3px;
}

.courses-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.course-item {
  padding: 10px 0;
  border-bottom: 1px dashed #e8e8e8;
  font-size: 14px;
  color: #595959;
  line-height: 1.5;
}

.course-item:last-child {
  border-bottom: none;
}

.no-data {
  padding: 24px;
  text-align: center;
  color: #8c8c8d;
  font-size: 14px;
}

/* 响应式设计：适配小屏幕 */
@media (max-width: 1200px) {
  .container {
    margin-left: 180px;
    padding: 8px;
  }
  
  .charts-row,
  .problem-courses-row {
    gap: 16px;
  }
  
  .stats-cards-row {
    gap: 10px;
  }
  
  .stat-card.small {
    width: 130px;
  }
  
  .stat-card.large {
    min-width: 150px;
  }
}

@media (max-width: 992px) {
  .container {
    margin-left: 160px;
  }
  
  .chart-container {
    min-width: 280px;
  }
  
  .problem-courses-column {
    min-width: 260px;
  }
}

@media (max-width: 768px) {
  :root {
    --sidebar-width: 0;
    --content-padding: 12px;
  }

  .container {
    margin-left: 0;
    padding: 8px;
  }

  .page-title {
    font-size: 16px;
  }

  .stats-cards-row {
    flex-wrap: wrap;
    justify-content: center;
    gap: 12px;
  }

  .stat-card.small,
  .stat-card.large {
    width: calc(50% - 6px);
    min-width: auto;
  }

  .header-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .selectors {
    width: 100%;
    flex-direction: column;
    gap: 12px;
  }

  .week-selector,
  .college-selector,
  .teacher-selector {
    width: 100%;
  }

  .week-selector select,
  .college-selector select,
  .teacher-selector select {
    width: 100%;
  }

  .chart-controls {
    align-items: stretch;
  }
  
  .pagination-controls {
    justify-content: center;
  }
  
  .page-info {
    font-size: 11px;
  }
}

@media (max-width: 480px) {
  .container {
    padding: 5px;
  }
  
  .module-body {
    padding: 12px;
  }
  
  .stat-card.small,
  .stat-card.large {
    width: 100%;
  }

  .chart-container {
    min-width: 100%;
  }

  .problem-courses-column {
    min-width: 100%;
  }

  .no-data-container {
    padding: 30px 12px;
  }

  .error-url {
    font-size: 12px;
  }

  .chart-header {
    flex-direction: column;
    align-items: stretch;
  }
  
  .chart-controls {
    align-items: stretch;
  }
  
  .sort-buttons {
    justify-content: center;
  }
  
  .pagination-controls {
    justify-content: center;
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

/* 历史趋势选择器样式 */
.history-selectors {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  padding: 15px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.history-class-selector {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.history-selectors label {
  font-weight: 600;
  color: #333;
  white-space: nowrap;
  min-width: 80px;
}

.history-selectors select {
  padding: 8px 2px;
  border: 2px solid #e8e8e8;
  border-radius: 6px;
  background: white;
  flex: 1;
  font-size: 14px;
  transition: border-color 0.3s ease;
}

.history-selectors select:focus {
  outline: none;
  border-color: #1890ff;
}

/* 历史趋势图表容器 */
.history-charts-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 24px;
}

.history-chart-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  border: 1px solid #f0f0f0;
  overflow: hidden;
  transition: all 0.3s ease;
}

.history-chart-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.chart-header {
  padding: 20px 20px 0;
  border-bottom: 1px solid #f0f0f0;
}

.chart-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.chart-subtitle {
  font-size: 13px;
  color: #666;
  margin-bottom: 16px;
  font-weight: 500;
}

.history-chart {
  height: 400px;
  width: 100%;
  padding: 16px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .history-charts-container {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  
  .history-chart {
    height: 350px;
  }
}

@media (max-width: 768px) {
  .tab-navigation {
    flex-direction: column;
    padding: 0;
  }
  
  .tab-button {
    width: 100%;
    text-align: center;
  }
  
  .history-selectors {
    flex-direction: column;
    align-items: stretch;
    gap: 16px;
    padding: 16px;
  }

  
  .history-selectors .el-select {
    width: 100% !important;
  }
  
  .current-class-info {
    justify-content: center;
  }
  
  .history-chart {
    height: 300px;
    padding: 12px;
  }
  
  .chart-header {
    padding: 16px 16px 0;
  }
}

@media (max-width: 480px) {
  .history-chart {
    height: 250px;
  }
  
  .chart-title {
    font-size: 14px;
  }
  
  .chart-subtitle {
    font-size: 12px;
  }
}
</style>