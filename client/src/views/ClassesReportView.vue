<template>
  <div class="page-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">班级周报</h1>

        <!-- 筛选工具栏 -->
        <div class="filter-bar">
          <el-select v-model="selectedClass" placeholder="请输入或选择班级" filterable remote clearable
            :remote-method="filterClass" @change="filterByClassAndWeek">
            <el-option v-for="item in classOptions" :key="item" :label="item" :value="item" />
          </el-select>

          <el-select v-model="selectedWeek" placeholder="请选择周次" @change="filterByClassAndWeek">
            <el-option v-for="week in weekOptions" :key="week.value" :label="week.label" :value="week.label" />
          </el-select>
        </div>
      </div>
    </div>

    <!-- 标签页导航 -->
    <div class="tab-navigation" v-if="classData.courseData.length > 0">
      <button class="tab-button" :class="{ active: activeTab === 'current' }" @click="switchTab('current')">
        本周数据
      </button>
      <button class="tab-button" :class="{ active: activeTab === 'history' }" @click="switchTab('history')">
        历史趋势
      </button>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- 本周数据标签页 -->
      <div v-show="activeTab === 'current'">
        <!-- 有数据时显示内容 -->
        <div v-if="hasCurrentData">
          <!-- 模块1：顶部小卡片 -->
          <div class="module-card top-cards">
            <div class="module-body">
              <div class="stats-grid">
                <!-- 1 本周总课程数 -->
                <div class="stat-card">
                  <div class="card-header">
                    <span class="card-icon">📚</span>
                    <h3 class="card-title">本周总课程数</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ indicators.totalCourses }}</div>
                  </div>
                </div>

                <!-- 2 平均出勤率 -->
                <div class="stat-card">
                  <div class="card-header">
                    <span class="card-icon">👥</span>
                    <h3 class="card-title">平均出勤率</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ indicators.attendanceRate }}</div>
                    <!-- <div class="card-footer"><small>较上周↑7.5%</small></div> -->
                  </div>
                </div>

                <!-- 3 平均抬头率 -->
                <div class="stat-card">
                  <div class="card-header">
                    <span class="card-icon">👀</span>
                    <h3 class="card-title">平均抬头率</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ indicators.headUpRate }}</div>
                    <!-- <div class="card-footer"><small>较上周↑2.7%</small></div> -->
                  </div>
                </div>

                <!-- 4 平均前三排入座率 -->
                <div class="stat-card">
                  <div class="card-header">
                    <span class="card-icon">🪑</span>
                    <h3 class="card-title">平均前三排入座率</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ indicators.threeFrontRate }}</div>
                    <!-- <div class="card-footer"><small>较上周↓2.5%</small></div> -->
                  </div>
                </div>

                <!-- 5 总互动时长 -->
                <div class="stat-card">
                  <div class="card-header">
                    <span class="card-icon">💬</span>
                    <h3 class="card-title">总互动时长</h3>
                  </div>
                  <div class="card-body">
                    <div class="stat-value">{{ indicators.interactionTime }}</div>
                    <!-- <div class="card-footer"><small>较上周↑3.1%</small></div> -->
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 模块2：中部图表 -->
          <div class="module-card middle-charts">
            <div class="module-body">
              <div class="charts-container">
                <!-- 出勤情况（柱状图 + 折线图） -->
                <div class="chart-container">
                  <h3 class="chart-title">出勤情况</h3>
                  <div ref="attendanceChart" class="chart"></div>
                </div>

                <!-- 课堂专注度分析（仪表盘） -->
                <div class="chart-container">
                  <h3 class="chart-title">课堂专注度分析</h3>
                  <div ref="focusGaugeChart" class="chart"></div>
                </div>

                <!-- 课堂互动（气泡图） -->
                <div class="chart-container">
                  <h3 class="chart-title">课堂互动</h3>
                  <div ref="interactionBubbleChart" class="chart"></div>
                </div>
              </div>
            </div>
          </div>

          <!-- 模块3：下层横向条形图 -->
          <div class="module-card bottom-bar-charts">
            <div class="module-body">
              <div class="charts-container">
                <!-- 出勤率（横向条形图） -->
                <div class="chart-container">
                  <div class="chart-header">
                    <h3 class="chart-title">出勤率</h3>
                    <!-- 新增排名显示 -->
                    <div class="rank-display">本学院排名：{{ attendanceRank }}</div>
                    <div class="chart-controls">
                      <button @click="sortAttendance('asc')" class="sort-btn">降序</button>
                      <button @click="sortAttendance('desc')" class="sort-btn">升序</button>
                    </div>
                  </div>
                  <div class="chart-wrapper">
                    <div ref="attendanceBarChart" class="chart"></div>
                  </div>
                </div>

                <!-- 抬头率（横向条形图） -->
                <div class="chart-container">
                  <div class="chart-header">
                    <h3 class="chart-title">抬头率</h3>
                    <!-- 新增排名显示 -->
                    <div class="rank-display">本学院排名：{{ headUpRank }}</div>
                    <div class="chart-controls">
                      <button @click="sortHeadUp('asc')" class="sort-btn">降序</button>
                      <button @click="sortHeadUp('desc')" class="sort-btn">升序</button>
                    </div>
                  </div>
                  <div class="chart-wrapper">
                    <div ref="headUpBarChart" class="chart"></div>
                  </div>
                </div>

                <!-- 前三排就座率（横向条形图） -->
                <div class="chart-container">
                  <div class="chart-header">
                    <h3 class="chart-title">前三排就座率</h3>
                    <!-- 新增排名显示 -->
                    <div class="rank-display">本学院排名：{{ threeFrontRank }}</div>
                    <div class="chart-controls">
                      <button @click="sortThreeFront('asc')" class="sort-btn">降序</button>
                      <button @click="sortThreeFront('desc')" class="sort-btn">升序</button>
                    </div>
                  </div>
                  <div class="chart-wrapper">
                    <div ref="threeFrontBarChart" class="chart"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 模块4：最底层环形对比图 -->
          <div class="module-card bottom-gauge-charts">
            <div class="module-body">
              <div class="charts-container">
                <!-- 出勤率环形对比图 -->
                <div class="chart-container">
                  <h3 class="chart-title">出勤率（班级 vs 全校）</h3>
                  <div ref="attendanceGaugeChart" class="chart"></div>
                </div>

                <!-- 抬头率环形对比图 -->
                <div class="chart-container">
                  <h3 class="chart-title">抬头率（班级 vs 全校）</h3>
                  <div ref="headUpGaugeChart" class="chart"></div>
                </div>

                <!-- 前三排就座率环形对比图 -->
                <div class="chart-container">
                  <h3 class="chart-title">前三排就座率（班级 vs 全校）</h3>
                  <div ref="threeFrontGaugeChart" class="chart"></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 无数据时显示提示 -->
        <div v-else-if="classData.courseData.length > 0" class="no-data-container">
          <div class="no-data-message">
            <h3>暂无数据</h3>
            <p>请选择班级和周次查看数据</p>
          </div>
        </div>
      </div>

      <!-- 历史趋势标签页 - 修改布局 -->
      <div v-show="activeTab === 'history'" class="history-tab">

        <!-- 历史趋势图表 - 优化布局 -->
        <div class="history-charts-container">
          <!-- 出勤率历史趋势图 -->
          <div class="history-chart-card">
            <div class="chart-header">
              <h3 class="chart-title">出勤率历史趋势</h3>
            </div>
            <div ref="attendanceHistoryChart" class="history-chart"></div>
          </div>

          <!-- 抬头率历史趋势图 -->
          <div class="history-chart-card">
            <div class="chart-header">
              <h3 class="chart-title">抬头率历史趋势</h3>
            </div>
            <div ref="headUpHistoryChart" class="history-chart"></div>
          </div>
        </div>
      </div>

      <!-- 筛选结果数据表（验证用） -->
      <div class="data-table-container" v-if="hasCurrentData && activeTab === 'current'">
        <h3>📋 当前筛选数据预览</h3>
        <table class="data-table">
          <thead>
            <tr>
              <th>课程</th>
              <th>班级</th>
              <th>日期</th>
              <th>出勤人数</th>
              <th>出勤率</th>
              <th>抬头率</th>
              <th>前三排入座率</th>
              <th>互动时长</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(row, i) in filteredData" :key="i">
              <td>{{ row.course_name }}</td>
              <td>{{ row.class_name }}</td>
              <td>{{ row.date }}</td>
              <td>{{ row.attendance }}</td>
              <td>{{ row.attendance_rate }}</td>
              <td>{{ row.head_up }}</td>
              <td>{{ row.three_front_rate }}</td>
              <td>{{ row.inter_time }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, nextTick, reactive, watch, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import { ElMessage } from 'element-plus'
import axios from 'axios';
import config from '../../config.ts';

/** 后端返回的单条课程数据类型 */
interface CourseData {
  ccid?: number;
  c_c_instance_id?: number;
  semester?: string;
  course_name?: string;
  teacher_number?: string;
  teacher?: string;
  classroom?: string;
  date?: string;
  class_time?: string;
  enrollment?: number;
  attendance?: number;
  attendance_rate?: string;
  class_name?: string;
  teacher_college?: string;
  three_front?: number;
  head_up?: string;
  fixed_time?: string;
  writing_time?: string;
  inter_time?: number;
  three_front_rate?: string;
}

interface CourseResponse {
  code: string;
  message: string;
  data: CourseData[];
}

// 原始数据存放
const classData = reactive({
  courseData: [] as CourseData[]
})

// 筛选条件与选项
const selectedWeek = ref('')
const classOptionsAll = ref<string[]>([])
const classOptions = ref<string[]>([])
const selectedClass = ref('')
const weekOptions = ref(
  Array.from({ length: 18 }, (_, i) => ({
    label: `第${i + 1}周`,
    value: String(i + 1)
  }))
)

// ----------------- 新增响应式数据 -----------------
const activeTab = ref<'current' | 'history'>('current');

// 当前筛选到的行（用于表格显示）
const weeklyReport = ref<CourseData[]>([])
// 让 template 使用 filteredData（computed）以响应 weeklyReport 变化
const filteredData = computed(() => weeklyReport.value)

// --------- 缓存结构（预处理） ----------
interface Aggregate {
  items: CourseData[];
  totalCourses: number;
  avgAttendanceRate: number; // 百分比数值，如 88.24
  avgHeadUp: number;
  avgThreeFront: number;
  totalInteractionHours: number; // 小时
  dailyAttendance: number[]; // 周一~周五 累计出勤人数
  dailyAvgAttendanceRate: number[]; // 周一~周五 平均出勤率（数值）
  bubbleData: Array<{ name: string; value: any[] }>;
  teacher_college?: string;
  class_name?: string;
}

const aggregatedReports = ref<Record<string, Aggregate>>({}) // key: `${class_name}::${weekNum}`
const collegeAggregates = ref<Record<string, Aggregate[]>>({}) // key: `${college}::${weekNum}` => array of class aggregates
const schoolAggregates = ref<Record<string, { avgAttendanceRate: number; avgHeadUp: number; avgThreeFront: number; totalInteractionHours: number }>>({})
const currentAggregate = ref<Aggregate | null>(null)

// 指标（卡片）
const indicators = reactive({
  totalCourses: 0,
  attendanceRate: '0%',
  headUpRate: '0%',
  threeFrontRate: '0%',
  interactionTime: '0h'
})

// 为学院对比条形图准备的数组（可排序）
const attendanceBarList = ref<Array<{ name: string; value: number; isCurrent?: boolean }>>([])
const headUpBarList = ref<Array<{ name: string; value: number; isCurrent?: boolean }>>([])
const threeFrontBarList = ref<Array<{ name: string; value: number; isCurrent?: boolean }>>([])

// ----------------- 新增计算属性 -----------------
// 本周数据是否有数据
const hasCurrentData = computed(() => {
  return weeklyReport.value.length > 0;
});

// 历史趋势的课程选项（基于当前选择的班级）
const historyCourseOptions = computed(() => {
  if (!selectedClass.value) return [];

  const courses = new Set<string>();
  const raw = classData.courseData || [];

  raw.forEach(item => {
    if (item.class_name === selectedClass.value && item.course_name) {
      courses.add(item.course_name);
    }
  });

  return Array.from(courses).sort();
});

// helper: 解析百分比字符串为数值（eg. "88.24%" -> 88.24）
const parsePercent = (v: any) => {
  if (v === undefined || v === null) return 0;
  const n = parseFloat(String(v).replace('%', ''));
  return isNaN(n) ? 0 : n;
}

/**
 * 拆分合班课数据：将 class_name 含逗号的合班课，拆分为单个班级的独立数据
 * @param rawData 原始接口返回的 CourseData 数组
 * @returns 拆分后的 CourseData 数组
 */
const splitCombinedClasses = (rawData: CourseData[]): CourseData[] => {
  const splitData: CourseData[] = [];
  rawData.forEach(item => {
    // 1. 判断是否为合班课（class_name 包含逗号）
    if (item.class_name && item.class_name.includes(',')) {
      // 2. 按逗号分割为单个班级名（去空格，避免格式问题）
      const singleClasses = item.class_name.split(',').map(cls => cls.trim());
      // 3. 为每个单个班级生成一条新数据
      singleClasses.forEach(singleCls => {
        splitData.push({
          ...item, // 复用原合班课的所有字段（出勤、互动时长等）
          class_name: singleCls, // 仅替换为单个班级名
          // 注意：若有需要，可在此处调整字段（如出勤人数按班级人数比例拆分，用户未提则保持原数据）
        });
      });
    } else {
      // 非合班课，直接加入数组
      splitData.push(item);
    }
  });
  return splitData;
};

// 不改 fetchAllData 的路径/逻辑
const fetchAllData = async () => {
  try {
    const baseURL = config.apiBaseURL;

    // 请求 task_info
    const courseRes = await axios.get<CourseResponse>(`${baseURL}/home/home_info`);
    if (courseRes.data.code === '200') {
      const splitCourseData = splitCombinedClasses(courseRes.data.data);
      classData.courseData = splitCourseData; // 此时数据已无合班，均为单个班级
      console.log('拆分后的课程数据:', classData.courseData,);
    } else {
      ElMessage.warning(`任务统计异常: ${courseRes.data.message}`);
    }

    ElMessage.success('全部数据加载成功');
    // 数据加载完成后初始化图表（但我们后面会调用 preprocess）
    nextTick(() => {
      initCharts();
    });

  } catch (error) {
    console.error('数据请求失败:', error);
    ElMessage.error('数据加载失败，请稍后重试');
  }
}

// processData: 提取下拉选项（班级、周次）
const processData = () => {
  const raw = classData.courseData || []
  if (!raw.length) return

  // 提取班级
  const classSet = new Set<string>()
  raw.forEach((item: any) => {
    if (item.class_name) classSet.add(item.class_name)
  })
  classOptionsAll.value = Array.from(classSet)
  classOptions.value = classOptionsAll.value

  // 提取周次（第X周）
  const weekNumbers: number[] = []
  raw.forEach((item: any) => {
    const match = item.date?.match(/第(\d+)周/)
    if (match) {
      const weekNum = parseInt(match[1], 10)
      if (!isNaN(weekNum)) weekNumbers.push(weekNum)
    }
  })

  const maxWeek = weekNumbers.length ? Math.max(...weekNumbers) : 0
  const totalWeeks = Math.max(maxWeek, 18)
  weekOptions.value = Array.from({ length: totalWeeks }, (_, i) => ({
    label: `第${i + 1}周`,
    value: `${i + 1}`
  }))
}

// preprocessData: 一次性构建聚合缓存，供所有图表/卡片/条形图使用
// - 构建 aggregatedReports（班级::周）
// - 构建 collegeAggregates（学院::周）
// - 构建 schoolAggregates（周）
const preprocessData = () => {
  const raw = classData.courseData || []
  const tempMap: Record<string, CourseData[]> = {} // key class::week
  const weekRegex = /第(\d+)周/
  const weekdayRegex = /星期([一二三四五])/
  const classTimeRegex = /第(\d+)节/
  const days = ['周一', '周二', '周三', '周四', '周五']

  raw.forEach((item: any) => {
    if (!item.class_name) return
    const wkMatch = String(item.date || '').match(weekRegex)
    if (!wkMatch) return
    const weekNum = wkMatch[1]
    const key = `${item.class_name}::${weekNum}`
    if (!tempMap[key]) tempMap[key] = []
    tempMap[key].push(item)
  })

  const newAggregates: Record<string, Aggregate> = {}

  // 临时收集：按 week -> all class aggregates 用于计算全校平均
  const weekClassAggs: Record<string, Aggregate[]> = {}

  Object.keys(tempMap).forEach(key => {
    const items = tempMap[key]
    const totalCourses = items.length

    // sum inter_time （注意：后端 inter_time 单位，你之前假设分钟，这里先按分钟累加再转小时）
    const sumInterMinutes = items.reduce((s, it) => s + (Number(it.inter_time || 0)), 0)
    const totalInteractionHours = +(sumInterMinutes / 60).toFixed(2)

    const avgAttendanceRate = (() => {
      const arr = items.map(i => parsePercent(i.attendance_rate)).filter(n => !isNaN(n))
      return arr.length ? +(arr.reduce((a, b) => a + b, 0) / arr.length).toFixed(2) : 0
    })()

    const avgHeadUp = (() => {
      const arr = items.map(i => parsePercent(i.head_up)).filter(n => !isNaN(n))
      return arr.length ? +(arr.reduce((a, b) => a + b, 0) / arr.length).toFixed(2) : 0
    })()

    const avgThreeFront = (() => {
      const arr = items.map(i => parsePercent(i.three_front_rate)).filter(n => !isNaN(n))
      return arr.length ? +(arr.reduce((a, b) => a + b, 0) / arr.length).toFixed(2) : 0
    })()

    // daily aggregation
    const dailyAttendance = [0, 0, 0, 0, 0]
    const dailyRateSum = [0, 0, 0, 0, 0]
    const dailyCount = [0, 0, 0, 0, 0]
    const bubbleData: Array<{ name: string; value: any[] }> = []

    items.forEach((it: any) => {
      const m = String(it.date || '').match(weekdayRegex)
      const day = m ? ('周' + m[1]) : null
      const dayIndex = day ? days.indexOf(day) : -1
      const att = Number(it.attendance || 0)
      const rate = parsePercent(it.attendance_rate)
      if (dayIndex >= 0) {
        dailyAttendance[dayIndex] += att
        dailyRateSum[dayIndex] += rate
        dailyCount[dayIndex] += 1
      }
      const cm = String(it.class_time || '').match(classTimeRegex)
      const classNo = cm ? Number(cm[1]) : 0
      const interTime = Number(it.inter_time || 0)
      const intensity = parsePercent(it.head_up)
      if (dayIndex >= 0) {
        bubbleData.push({
          name: `${day || ''} 第${classNo}节 ${it.course_name || ''}`,
          value: [dayIndex, classNo, interTime, intensity]
        })
      }
    })

    const dailyAvgAttendanceRate = dailyRateSum.map((sum, idx) => dailyCount[idx] ? parseFloat((sum / dailyCount[idx]).toFixed(2)) : 0)

    // extract class and week from key
    const parts = key.split('::')
    const className = parts[0]
    const weekNum = parts[1]

    const agg: Aggregate = {
      items: items as CourseData[],
      totalCourses,
      avgAttendanceRate,
      avgHeadUp,
      avgThreeFront,
      totalInteractionHours,
      dailyAttendance,
      dailyAvgAttendanceRate,
      bubbleData,
      class_name: className,
      teacher_college: items[0]?.teacher_college
    }

    newAggregates[key] = agg

    // collect for week-level
    if (!weekClassAggs[weekNum]) weekClassAggs[weekNum] = []
    weekClassAggs[weekNum].push(agg)
  })

  // build collegeAggregates and schoolAggregates
  const newCollegeAggs: Record<string, Aggregate[]> = {}
  const newSchoolAggs: Record<string, { avgAttendanceRate: number; avgHeadUp: number; avgThreeFront: number; totalInteractionHours: number }> = {}

  // for each week, build school aggregate and per-college lists
  Object.keys(weekClassAggs).forEach(weekNum => {
    const aggs = weekClassAggs[weekNum]
    // school-level averages
    const avgAttendance = aggs.length ? +(aggs.reduce((s, a) => s + a.avgAttendanceRate, 0) / aggs.length).toFixed(2) : 0
    const avgHeadUp = aggs.length ? +(aggs.reduce((s, a) => s + a.avgHeadUp, 0) / aggs.length).toFixed(2) : 0
    const avgThreeFront = aggs.length ? +(aggs.reduce((s, a) => s + a.avgThreeFront, 0) / aggs.length).toFixed(2) : 0
    const totalInteractionHours = aggs.length ? +(aggs.reduce((s, a) => s + a.totalInteractionHours, 0)).toFixed(2) : 0

    newSchoolAggs[weekNum] = {
      avgAttendanceRate: avgAttendance,
      avgHeadUp,
      avgThreeFront,
      totalInteractionHours
    }

    // college mapping
    aggs.forEach(a => {
      const college = a.teacher_college || '未知学院'
      const key = `${college}::${weekNum}`
      if (!newCollegeAggs[key]) newCollegeAggs[key] = []
      newCollegeAggs[key].push(a)
    })
  })

  aggregatedReports.value = newAggregates
  collegeAggregates.value = newCollegeAggs
  schoolAggregates.value = newSchoolAggs
}

// 模糊搜索班级（remote-method）
const filterClass = (query: string) => {
  if (!query) {
    classOptions.value = classOptionsAll.value
  } else {
    const lower = query.toLowerCase()
    classOptions.value = classOptionsAll.value.filter(name =>
      name.toLowerCase().includes(lower)
    )
  }
}

// 筛选并使用缓存（优先）- 修复历史图筛选问题
const filterByClassAndWeek = () => {
  if (!selectedClass.value) {
    return;
  }

  // 从周次文本中提取数字（如"第3周" → "3"）
  const wkMatch = String(selectedWeek.value).match(/第(\d+)周/)
  const weekNum = wkMatch ? wkMatch[1] : String(selectedWeek.value)
  const key = `${selectedClass.value}::${weekNum}`
  const agg = aggregatedReports.value[key]

  // 处理缓存命中与未命中情况
  if (agg) {
    currentAggregate.value = agg
    weeklyReport.value = agg.items.slice()
    buildCollegeLists(agg.teacher_college || '', weekNum, selectedClass.value)
    updateIndicators()
  } else {
    // 缓存未命中时的回退逻辑
    const filtered = classData.courseData.filter((item: any) => {
      return item.class_name === selectedClass.value &&
        item.date?.includes(`第${weekNum}周`)
    });
    weeklyReport.value = filtered
    currentAggregate.value = null

    if (activeTab.value === 'current' && !filtered.length) {
      ElMessage.warning('未找到符合条件的数据');
    } else {
      const collegeName = filtered[0]?.teacher_college || ''
      buildCollegeLists(collegeName, weekNum, selectedClass.value)
      updateIndicators()
    }
  }

  // 关键修复：无论筛选条件是否变化，都更新所有图表
  nextTick(() => {
    if (activeTab.value === 'current') {
      // 当前在「本周数据」标签页：更新本周图表
      initAttendanceChart()
      initFocusGaugeChart()
      initInteractionBubbleChart(weeklyReport.value)
      initAttendanceBarChart()
      initHeadUpBarChart()
      initThreeFrontBarChart()
      initAttendanceGaugeChart()
      initHeadUpGaugeChart()
      initThreeFrontGaugeChart()
    } else if (activeTab.value === 'history') {
      // 当前在「历史趋势」标签页：直接更新历史图表（不再更新本周图表）
      initAttendanceHistoryChart()
      initHeadUpHistoryChart()
    }
  })
}
// 新增排名相关响应式变量
const attendanceRank = ref<string>('0/0');
const headUpRank = ref<string>('0/0');
const threeFrontRank = ref<string>('0/0');
// helper: 构建学院内用于条形图的数组（attendanceBarList 等）
// 修改buildCollegeLists函数，添加排名计算
const buildCollegeLists = (collegeName: string, weekNum: string, currentClassName: string) => {
  attendanceBarList.value = [];
  headUpBarList.value = [];
  threeFrontBarList.value = [];

  const key = `${collegeName}::${weekNum}`;
  const arr = collegeAggregates.value[key] || [];

  // 先填充所有数据
  arr.forEach(a => {
    attendanceBarList.value.push({
      name: a.class_name || '未知',
      value: a.avgAttendanceRate,
      isCurrent: a.class_name === currentClassName
    });
    headUpBarList.value.push({
      name: a.class_name || '未知',
      value: a.avgHeadUp,
      isCurrent: a.class_name === currentClassName
    });
    threeFrontBarList.value.push({
      name: a.class_name || '未知',
      value: a.avgThreeFront,
      isCurrent: a.class_name === currentClassName
    });
  });

  // 计算排名的工具函数
  const calculateRank = (list: typeof attendanceBarList.value) => {
    // 按值降序排序
    const sortedList = [...list].sort((a, b) => b.value - a.value);
    // 找到当前班级位置
    const currentIndex = sortedList.findIndex(item => item.isCurrent);
    // 返回排名格式 "排名/总数"
    return currentIndex !== -1 ? `${currentIndex + 1}/${sortedList.length}` : '0/0';
  };

  // 计算并设置初始排名
  attendanceRank.value = calculateRank(attendanceBarList.value);
  headUpRank.value = calculateRank(headUpBarList.value);
  threeFrontRank.value = calculateRank(threeFrontBarList.value);

  // 核心逻辑：将当前班级移到数组第一位
  const moveCurrentToTop = (list: typeof attendanceBarList.value) => {
    const currentIndex = list.findIndex(item => item.isCurrent);
    if (currentIndex !== -1) {
      const currentItem = list.splice(currentIndex, 1)[0];
      list.push(currentItem);
    }
    return list;
  };

  // 对三个图表数组执行置顶操作
  attendanceBarList.value = moveCurrentToTop(attendanceBarList.value);
  headUpBarList.value = moveCurrentToTop(headUpBarList.value);
  threeFrontBarList.value = moveCurrentToTop(threeFrontBarList.value);
};

// updateIndicators：优先使用 currentAggregate（O(1)）
const updateIndicators = () => {
  const agg = currentAggregate.value
  if (agg) {
    indicators.totalCourses = agg.totalCourses
    indicators.attendanceRate = agg.avgAttendanceRate.toFixed(2) + '%'
    indicators.headUpRate = agg.avgHeadUp.toFixed(2) + '%'
    indicators.threeFrontRate = agg.avgThreeFront.toFixed(2) + '%'
    indicators.interactionTime = agg.totalInteractionHours.toFixed(1) + 'h'
    return
  }

  // 回退：逐条计算（保持兼容）
  const data = weeklyReport.value
  if (!data.length) {
    indicators.totalCourses = 0
    indicators.attendanceRate = '0%'
    indicators.headUpRate = '0%'
    indicators.threeFrontRate = '0%'
    indicators.interactionTime = '0h'
    return
  }

  const avg = (key: string) => {
    const vals = data
      .map((v: any) => parseFloat(String(v[key]).replace('%', '')))
      .filter(v => !isNaN(v))
    return vals.length
      ? (vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(2) + '%'
      : '0%'
  }

  const sum = (key: string) => {
    const vals = data.map((v: any) => parseFloat(String(v[key]) || '0')).filter(v => !isNaN(v))
    return vals.length ? (vals.reduce((a, b) => a + b, 0) / 60).toFixed(1) + 'h' : '0h'
  }

  indicators.totalCourses = data.length
  indicators.attendanceRate = avg('attendance_rate')
  indicators.headUpRate = avg('head_up')
  indicators.threeFrontRate = avg('three_front_rate')
  indicators.interactionTime = sum('inter_time')
}

// 图表引用
const attendanceChart = ref<HTMLElement | null>(null);
const focusGaugeChart = ref<HTMLElement | null>(null);
const interactionBubbleChart = ref<HTMLElement | null>(null);
const attendanceBarChart = ref<HTMLElement | null>(null);
const headUpBarChart = ref<HTMLElement | null>(null);
const threeFrontBarChart = ref<HTMLElement | null>(null);
const attendanceGaugeChart = ref<HTMLElement | null>(null);
const headUpGaugeChart = ref<HTMLElement | null>(null);
const threeFrontGaugeChart = ref<HTMLElement | null>(null);

// ----------------- 新增历史图表引用 -----------------
const attendanceHistoryChart = ref<HTMLElement | null>(null);
const headUpHistoryChart = ref<HTMLElement | null>(null);

// 初始化所有图表（调用具体 init 函数）
const initCharts = (): void => {
  initAttendanceChart();
  initFocusGaugeChart();
  initInteractionBubbleChart(weeklyReport.value);
  initAttendanceBarChart();
  initHeadUpBarChart();
  initThreeFrontBarChart();
  initAttendanceGaugeChart();
  initHeadUpGaugeChart();
  initThreeFrontGaugeChart();
};

// ----------------- 新增标签页切换函数 -----------------
const switchTab = (tab: 'current' | 'history') => {
  activeTab.value = tab;
  nextTick(() => {
    if (tab === 'history') {
      // 初始化历史图表
      setTimeout(() => {
        initAttendanceHistoryChart();
        initHeadUpHistoryChart();
      }, 100);
    } else {
      // 初始化本周数据图表
      setTimeout(() => {
        if (hasCurrentData.value) {
          initCharts();
        }
      }, 100);
    }
  });
};

// ----------------- 修改历史数据处理函数 -----------------
// 获取历史趋势数据
// 首先添加必要的类型定义
interface ChartSeriesItem {
  name: string;
  type: 'line';
  data: (number | null)[];
  symbol?: 'circle';
  symbolSize?: number;
  smooth?: boolean;
  connectNulls?: boolean;
  lineStyle?: {
    width: number;
    color: string;
  };
  itemStyle?: {
    color: string;
    borderWidth: number;
  };
}

interface HistoryDataResult {
  weeks: number[];
  courseList: string[];
  attendanceSeries: ChartSeriesItem[];
  headUpSeries: ChartSeriesItem[];
  hasData: boolean;
}

const getHistoryData = (): HistoryDataResult => {
  let filtered = classData.courseData || [];

  // 仅筛选当前选中班级的数据
  if (!selectedClass.value) {
    return {
      weeks: Array.from({ length: 18 }, (_, i) => i + 1),
      courseList: [],
      attendanceSeries: [],
      headUpSeries: [],
      hasData: false
    };
  }
  filtered = filtered.filter(item => item.class_name === selectedClass.value);

  // 若该班级无数据，返回空结构
  if (filtered.length === 0) {
    return {
      weeks: Array.from({ length: 18 }, (_, i) => i + 1),
      courseList: [],
      attendanceSeries: [],
      headUpSeries: [],
      hasData: false
    };
  }

  // 按"课程名 + 周次"分组，收集原始数据
  const courseWeekMap: Record<string, { attendance: number[]; headUp: number[] }> = {};
  const courseSet = new Set<string>();
  const weekRegex = /第(\d+)周/;

  filtered.forEach(item => {
    const courseName = item.course_name || '未知课程';
    const weekMatch = String(item.date || '').match(weekRegex);
    if (!weekMatch) return;

    const weekNum = parseInt(weekMatch[1]);
    if (weekNum < 1 || weekNum > 18) return;

    courseSet.add(courseName);
    const groupKey = `${courseName}::${weekNum}`;

    if (!courseWeekMap[groupKey]) {
      courseWeekMap[groupKey] = { attendance: [], headUp: [] };
    }

    // 解析分数并添加到对应分组
    const attendanceVal = parsePercent(item.attendance_rate);
    const headUpVal = parsePercent(item.head_up);
    if (!isNaN(attendanceVal)) courseWeekMap[groupKey].attendance.push(attendanceVal);
    if (!isNaN(headUpVal)) courseWeekMap[groupKey].headUp.push(headUpVal);
  });

  // 整理成课程-周次的平均分数据
  const weeks = Array.from({ length: 18 }, (_, i) => i + 1);
  const courseList = Array.from(courseSet);
  const attendanceSeries: ChartSeriesItem[] = [];
  const headUpSeries: ChartSeriesItem[] = [];

  courseList.forEach((courseName, courseIndex) => {
    // 生成该课程1-18周的出勤率平均分
    const attendanceData = weeks.map(weekNum => {
      const groupKey = `${courseName}::${weekNum}`;
      const group = courseWeekMap[groupKey];
      if (!group || group.attendance.length === 0) return null;

      // 显式指定reduce参数类型
      const avg = group.attendance.reduce((sum: number, val: number) => sum + val, 0) / group.attendance.length;
      return +avg.toFixed(2);
    });

    // 生成该课程1-18周的抬头率平均分
    const headUpData = weeks.map(weekNum => {
      const groupKey = `${courseName}::${weekNum}`;
      const group = courseWeekMap[groupKey];
      if (!group || group.headUp.length === 0) return null;

      // 显式指定reduce参数类型
      const avg = group.headUp.reduce((sum: number, val: number) => sum + val, 0) / group.headUp.length;
      return +avg.toFixed(2);
    });

    // 构建出勤率系列
    attendanceSeries.push({
      name: courseName,
      type: 'line',
      data: attendanceData,
      symbol: 'circle',
      symbolSize: 10,
      smooth: true,
      connectNulls: true,
      lineStyle: { width: 3, color: getCourseColor(courseIndex) },
      itemStyle: { color: getCourseColor(courseIndex), borderWidth: 0 }
    });
    // console.log('attendanceSeries长度：', attendanceSeries.length);
    // console.log('attendanceSeries课程名：', attendanceSeries.map(s => s.name));
    // 构建抬头率系列
    headUpSeries.push({
      name: courseName,
      type: 'line',
      data: headUpData,
      symbol: 'circle',
      symbolSize: 10,
      smooth: true,
      connectNulls: true,
      lineStyle: { width: 3, color: getCourseColor(courseIndex) },
      itemStyle: { color: getCourseColor(courseIndex), borderWidth: 0 }
    });
  });

  // 检查是否有有效数据（显式指定参数类型）
  const hasData = attendanceSeries.some(
    (series: ChartSeriesItem) =>
      series.data.some((val: number | null) => val !== null)
  );

  return { weeks, courseList, attendanceSeries, headUpSeries, hasData };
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
// ----------------- 修改历史图表初始化函数 -----------------
// 修复历史图表初始化函数 - 清理旧实例+强制尺寸适配
// 出勤率历史趋势图表初始化（确保每次都更新）
const initAttendanceHistoryChart = () => {
  if (!attendanceHistoryChart.value) {
    console.log('attendanceHistoryChart element not found');
    return;
  }

  const el = attendanceHistoryChart.value;
  // 强制销毁旧实例，防止数据残留
  const oldChart = echarts.getInstanceByDom(el);
  if (oldChart) {
    oldChart.dispose();
  }

  // 创建新图表实例
  const chart = echarts.init(el);
  // 强制获取最新数据
  const historyData = getHistoryData();

  // 清空图表内容
  chart.clear();

  // 处理无数据情况
  if (!historyData.hasData || !selectedClass.value) {
    chart.setOption({
      title: {
        text: '暂无数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 14 }
      },
      series: [],
      legend: { show: false }
    });
    return;
  }

  // 提取图例名称
  const seriesNames = historyData.attendanceSeries.map(series => series.name);

  // 图表配置
  const option = {
    title: { show: false },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
      borderWidth: 1,
      textStyle: { color: '#333' },
      padding: 10,
      formatter: (params: any[]) => {
        let result = `${params[0].axisValue}<br/>`;
        params.forEach((param: any) => {
          const value = param.data;
          result += `${param.marker} ${param.seriesName}: ${value !== null ? value.toFixed(1) + '%' : '无数据'}<br/>`;
        });
        return result;
      }
    },
    legend: {
      type: 'scroll',
      data: seriesNames,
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
      right: '15%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: historyData.weeks.map(week => `第${week}周`),
      axisLabel: {
        rotate: 45,
        fontSize: 11,
        color: '#333'
      },
      axisLine: {
        lineStyle: { color: '#ddd' }
      },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%',
        fontSize: 12,
        color: '#333'
      },
      axisLine: {
        lineStyle: { color: '#ddd' }
      },
      splitLine: {
        show: true,
        lineStyle: {
          color: '#f0f0f0',
          type: 'dashed',
          width: 1
        }
      }
    },
    series: historyData.attendanceSeries.map((series: any, index: number) => ({
      ...series,
      type: 'line',
      smooth: true,
      connectNulls: true,
      lineStyle: {
        width: 3,
        color: series.lineStyle?.color || getCourseColor(index)
      },
      symbol: 'circle',
      symbolSize: 10,
      itemStyle: {
        color: series.itemStyle?.color || getCourseColor(index),
        borderWidth: 0
      },
      emphasis: {
        symbolSize: 12,
        itemStyle: {
          shadowBlur: 6,
          shadowColor: 'rgba(0, 0, 0, 0.3)'
        }
      },
      label: { show: false },
      animationDuration: 1000,
      animationEasing: 'cubicOut'
    }))
  };

  // 第二个参数设为true，强制更新所有配置
  chart.setOption(option, true);
  // 强制调整尺寸
  chart.resize();

  // 窗口大小变化监听
  const resizeHandler = () => chart.resize();
  window.removeEventListener('resize', resizeHandler);
  window.addEventListener('resize', resizeHandler);

  // 组件卸载时清理
  onUnmounted(() => {
    window.removeEventListener('resize', resizeHandler);
    chart.dispose();
  });
};

// 抬头率历史趋势图表初始化（确保每次都更新）
const initHeadUpHistoryChart = () => {
  if (!headUpHistoryChart.value) {
    console.log('headUpHistoryChart element not found');
    return;
  }

  const el = headUpHistoryChart.value;
  // 强制销毁旧实例
  const oldChart = echarts.getInstanceByDom(el);
  if (oldChart) {
    oldChart.dispose();
  }

  // 创建新图表实例
  const chart = echarts.init(el);
  // 强制获取最新数据
  const historyData = getHistoryData();

  // 清空图表内容
  chart.clear();

  // 处理无数据情况
  if (!historyData.hasData || !selectedClass.value) {
    chart.setOption({
      title: {
        text: '暂无数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 14 }
      },
      series: [],
      legend: { show: false }
    });
    return;
  }

  // 提取系列名称用于图例
  const seriesNames = historyData.headUpSeries.map(series => series.name);

  // 图表配置
  const option = {
    title: { show: false },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
      borderWidth: 1,
      textStyle: { color: '#333' },
      padding: 10,
      formatter: (params: any[]) => {
        let result = `${params[0].axisValue}<br/>`;
        params.forEach((param: any) => {
          const value = param.data;
          result += `${param.marker} ${param.seriesName}: ${value !== null ? value.toFixed(1) + '%' : '无数据'}<br/>`;
        });
        return result;
      }
    },
    legend: {
      type: 'scroll',
      data: seriesNames,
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
      right: '15%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: historyData.weeks.map(week => `第${week}周`),
      axisLabel: {
        rotate: 45,
        fontSize: 11,
        color: '#333'
      },
      axisLine: {
        lineStyle: { color: '#ddd' }
      },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%',
        fontSize: 12,
        color: '#333'
      },
      axisLine: {
        lineStyle: { color: '#ddd' }
      },
      splitLine: {
        show: true,
        lineStyle: {
          color: '#f0f0f0',
          type: 'dashed',
          width: 1
        }
      }
    },
    series: historyData.headUpSeries.map((series: any, index: number) => ({
      ...series,
      type: 'line',
      smooth: true,
      connectNulls: true,
      lineStyle: {
        width: 3,
        color: series.lineStyle?.color || getCourseColor(index)
      },
      symbol: 'circle',
      symbolSize: 10,
      itemStyle: {
        color: series.itemStyle?.color || getCourseColor(index),
        borderWidth: 0
      },
      emphasis: {
        symbolSize: 12,
        itemStyle: {
          shadowBlur: 6,
          shadowColor: 'rgba(0, 0, 0, 0.3)'
        }
      },
      label: { show: false },
      animationDuration: 1000,
      animationEasing: 'cubicOut'
    }))
  };

  // 强制更新所有配置
  chart.setOption(option, true);
  // 强制调整尺寸
  chart.resize();

  // 窗口大小变化监听
  const resizeHandler = () => chart.resize();
  window.removeEventListener('resize', resizeHandler);
  window.addEventListener('resize', resizeHandler);

  // 组件卸载时清理
  onUnmounted(() => {
    window.removeEventListener('resize', resizeHandler);
    chart.dispose();
  });
};


// 原有的图表初始化函数保持不变
const initAttendanceChart = (): void => {
  if (!attendanceChart.value) return;
  const el = attendanceChart.value as HTMLElement;
  const existing = (echarts as any).getInstanceByDom(el as any);
  if (existing) existing.dispose();
  const chart = echarts.init(el);

  const days = ['周一', '周二', '周三', '周四', '周五'];
  const agg = currentAggregate.value;
  if (!agg) {
    chart.clear();
    return;
  }

  const attendanceValues = agg.dailyAttendance
  const rateValues = agg.dailyAvgAttendanceRate

  const option = {
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: days },
    yAxis: [
      { type: 'value', name: '出勤人数' },
      { type: 'value', name: '出勤率(%)', min: 0, max: 100 }
    ],
    series: [
      { name: '出勤人数', type: 'bar', data: attendanceValues },
      {
        name: '出勤率', type: 'line', yAxisIndex: 1, data: rateValues, lineStyle: {
          width: 3,
        }, smooth: true
      }
    ],
    grid: { left: '5%', right: '5%', bottom: '10%', top: '10%', containLabel: true }
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

// 仪表盘 — 使用 currentAggregate.avgHeadUp / avgThreeFront
const initFocusGaugeChart = () => {
  if (!focusGaugeChart.value) return;
  const el = focusGaugeChart.value as HTMLElement;
  const existing = (echarts as any).getInstanceByDom(el as any);
  if (existing) existing.dispose();
  const chart = echarts.init(el);

  const agg = currentAggregate.value;
  if (!agg) {
    chart.clear();
    return;
  }

  const option = {
    legend: {
      data: ['平均抬头率', '前三排入座率'],
      left: 'center',
      top: 10,
      orient: 'horizontal',
      itemWidth: 14,
      itemHeight: 14,
      itemGap: 40,
      textStyle: { fontSize: 14, color: '#333' }
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => `${params.seriesName}: ${params.value}%`
    },
    grid: { left: '5%', right: '11%', bottom: '10%', top: '10%', containLabel: true },
    series: [
      {
        name: '平均抬头率',
        type: 'gauge',
        radius: '65%',
        center: ['50%', '75%'],
        startAngle: 180,
        endAngle: 0,
        min: 0,
        max: 100,
        axisLine: { lineStyle: { width: 10, color: [[0.3, '#A8B4E0'], [0.7, '#7E8FD4'], [1, '#5A6FC0']] } },
        detail: { formatter: '{value}%', show: false },
        data: [{ value: agg.avgHeadUp, name: '平均抬头率' }],
        title: { show: false }
      },
      {
        name: '前三排入座率',
        type: 'gauge',
        radius: '100%',
        center: ['50%', '75%'],
        startAngle: 180,
        endAngle: 0,
        min: 0,
        max: 100,
        axisLine: { lineStyle: { width: 10, color: [[0.3, '#c8e6c9'], [0.7, '#9ECA7E'], [1, '#81c784']] } },
        detail: { formatter: '{value}%', show: false },
        data: [{ value: agg.avgThreeFront, name: '前三排入座率' }],
        title: { show: false }
      }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

// 气泡图（课堂互动） — 使用 currentAggregate.bubbleData
// 课堂互动（气泡图）—— 从接口数据生成
const initInteractionBubbleChart = (data: any[]): void => {
  if (!interactionBubbleChart.value) return;

  const chart = echarts.init(interactionBubbleChart.value);

  const weekdays: string[] = ['周一', '周二', '周三', '周四', '周五'];
  const classCount = 8;

  interface BubbleItem {
    name: string;
    value: [number, number, number, number]; // [weekdayIndex, classIndex, interTime(h), headUp(%)]
  }

  const bubbleData: BubbleItem[] = [];

  // 逐条处理数据
  data.forEach((it: Record<string, any>) => {
    // 同时匹配 “周一” 或 “星期一”
    const match = it.date?.match(/(?:周|星期)([一二三四五])/);
    const weekday = match ? `周${match[1]}` : null;
    if (!weekday) {
      console.warn('未匹配到星期字段:', it.date);
      return;
    }

    // 提取第几节课
    const classMatch = it.class_time?.match(/第(\d+)节/);
    const classIndex = classMatch ? parseInt(classMatch[1]) : null;
    if (!classIndex) {
      console.warn('未匹配到节次字段:', it.class_time);
      return;
    }

    // inter_time 是分钟 → 小时
    const interTime: number = it.inter_time ? parseFloat(it.inter_time) / 60 : 0;

    // head_up 是百分比字符串转数字
    const headUp: number = it.head_up ? parseFloat(it.head_up.replace('%', '')) : 0;

    // 调试输出
    console.log('正在处理:', {
      date: it.date,
      weekday,
      classIndex,
      interTime,
      headUp,
    });

    // 仅当 weekdayIndex 有效时才 push
    const weekdayIndex = weekdays.indexOf(weekday);
    if (weekdayIndex === -1) {
      console.warn('weekday 不在范围内:', weekday);
      return;
    }

    bubbleData.push({
      name: `${weekday} 第${classIndex}节`,
      value: [weekdayIndex, classIndex, interTime, headUp],
    });
  });

  // 最终结果输出
  console.log('bubbleData 结果：', bubbleData);

  if (!bubbleData.length) {
    console.warn('bubbleData 为空，无法绘制气泡图');
  }

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: (p: { name: string; value: [number, number, number, number] }) => {
        const val = p.value;
        return `
          <strong>${p.name}</strong><br/>
          互动时长：${(val[2] * 60).toFixed(0)} 分钟<br/>
          抬头率：${val[3].toFixed(1)}%
        `;
      },
    },
    xAxis: {
      type: 'category',
      data: weekdays,
      axisLabel: { interval: 0 },
      axisTick: { alignWithLabel: true },
    },
    yAxis: {
      type: 'value',
      min: 0.5,
      max: classCount + 0.5,
      interval: 1,
      axisLabel: {
        formatter: (v: number) =>
          v >= 1 && v <= classCount && Number.isInteger(v) ? `第${v}节` : '',
        margin: 10,
      },
    },
    series: [
      {
        type: 'scatter',
        symbolSize: (val: [number, number, number, number]) => {
          const interTime = val[2]; // 小时
          return Math.min(60, Math.max(16, interTime * 30));
        }, // 互动时长影响气泡大小
        itemStyle: {
          color: (param: { data: { value: [number, number, number, number] } }) => {
            const headUp = param.data.value[3];
            if (headUp < 60) return '#83bff6';
            if (headUp < 80) return '#188df0';
            return '#0050b3';
          },
        },
        data: bubbleData,
        label: { show: false },
      },
    ],
    grid: {
      left: '5%',
      right: '5%',
      bottom: '10%',
      top: '7%',
      containLabel: true,
    },
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

// 横向条形图（学院内部对比）
// 使用 attendanceBarList / headUpBarList / threeFrontBarList
const initAttendanceBarChart = (): void => {

  if (!attendanceBarChart.value) return;

  const el = attendanceBarChart.value as HTMLElement;
  const existing = (echarts as any).getInstanceByDom(el as any);
  if (existing) existing.dispose();

  const list = attendanceBarList.value;
  if (!list || !list.length) return;

  // 每个类别高度
  const itemHeight = 22;
  const chartHeight = Math.max(400, list.length * itemHeight);
  el.style.height = chartHeight + 'px';

  const chart = echarts.init(el);

  const option = {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: {
      left: '1%',
      right: '12%',
      bottom: '1%',
      top: '1%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      position: 'top',
      axisLabel: { formatter: '{value}%' },
      splitLine: { show: true, lineStyle: { color: '#f0f0f0' } }
    },
    yAxis: {
      type: 'category',
      data: list.map(i => i.name),
      axisLabel: {
        fontSize: 11,
        interval: 0,
        // 限制最多10个字符，多余用...省略
        formatter: (value: string) => {
          const maxLength = 8;
          if (value.length > maxLength) {
            return value.slice(0, maxLength) + '...';
          }
          return value;
        }
      },
      axisLine: { show: false },
      axisTick: { show: false }
    },
    series: [
      {
        type: 'bar',
        barWidth: 16,
        barCategoryGap: '30%',
        data: list.map(i => i.value),
        itemStyle: {
          color: (params: any) =>
            list[params.dataIndex].isCurrent ? '#188df0' : '#9ECA7E',
          borderRadius: [0, 4, 4, 0]
        },
        label: {
          show: true,
          position: 'right',
          formatter: '{c}%',
          textStyle: {
            fontSize: 11,
            fontWeight: 'normal'
          }
        }
      }
    ]

  };
  console.log('图表最终渲染的y轴顺序:', [...list.map(i => i.name)])
  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

const initHeadUpBarChart = (): void => {
  if (!headUpBarChart.value) return;

  const el = headUpBarChart.value as HTMLElement;
  const existing = (echarts as any).getInstanceByDom(el);
  if (existing) existing.dispose();

  const list = headUpBarList.value;
  if (!list || !list.length) return;

  const itemHeight = 22;
  const chartHeight = Math.max(400, list.length * itemHeight);
  el.style.height = chartHeight + 'px';

  const chart = echarts.init(el);

  const option = {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '1%', right: '12%', bottom: '1%', top: '1%', containLabel: true },
    xAxis: {
      type: 'value',
      position: 'top',
      axisLabel: { formatter: '{value}%' },
      splitLine: { show: true, lineStyle: { color: '#f0f0f0' } }
    },
    yAxis: {
      type: 'category',
      data: list.map(i => i.name),
      axisLabel: {
        fontSize: 11,
        interval: 0,
        formatter: (value: string) => {
          const maxLength = 8;
          return value.length > maxLength ? value.slice(0, maxLength) + '...' : value;
        }
      },
      axisLine: { show: false },
      axisTick: { show: false }
    },
    series: [
      {
        type: 'bar',
        barWidth: 16,
        barCategoryGap: '60%',
        data: list.map(i => i.value),
        itemStyle: {
          color: (params: any) =>
            list[params.dataIndex].isCurrent ? '#188df0' : '#9ECA7E',
          borderRadius: [0, 4, 4, 0]
        },
        label: {
          show: true, position: 'right', formatter: '{c}%',
          textStyle: {
            fontSize: 11,
            fontWeight: 'normal'
          }
        }
      }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

const initThreeFrontBarChart = (): void => {
  if (!threeFrontBarChart.value) return;

  const el = threeFrontBarChart.value as HTMLElement;
  const existing = (echarts as any).getInstanceByDom(el);
  if (existing) existing.dispose();

  const list = threeFrontBarList.value;
  if (!list || !list.length) return;

  const itemHeight = 22;
  const chartHeight = Math.max(400, list.length * itemHeight);
  el.style.height = chartHeight + 'px';

  const chart = echarts.init(el);

  const option = {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '1%', right: '12%', bottom: '1%', top: '1%', containLabel: true },
    xAxis: {
      type: 'value',
      position: 'top',
      axisLabel: { formatter: '{value}%' },
      splitLine: { show: true, lineStyle: { color: '#f0f0f0' } }
    },
    yAxis: {
      type: 'category',
      data: list.map(i => i.name),
      axisLabel: {
        fontSize: 11,
        interval: 0,
        formatter: (value: string) => {
          const maxLength = 8;
          return value.length > maxLength ? value.slice(0, maxLength) + '...' : value;
        }
      },
      axisLine: { show: false },
      axisTick: { show: false }
    },
    series: [
      {
        type: 'bar',
        barWidth: 16,
        barCategoryGap: '60%',
        data: list.map(i => i.value),
        itemStyle: {
          color: (params: any) =>
            list[params.dataIndex].isCurrent ? '#188df0' : '#9ECA7E',
          borderRadius: [0, 4, 4, 0]
        },
        label: {
          show: true, position: 'right', formatter: '{c}%',
          textStyle: {
            fontSize: 11,
            fontWeight: 'normal'
          }
        }
      }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

// 环形对比图（班级 vs 全校）
// 使用 currentAggregate 与 schoolAggregates[selectedWeekNumber]
const initAttendanceGaugeChart = (): void => {
  if (!attendanceGaugeChart.value) return;
  const el = attendanceGaugeChart.value as HTMLElement;
  const existing = (echarts as any).getInstanceByDom(el as any);
  if (existing) existing.dispose();
  const chart = echarts.init(el);

  const agg = currentAggregate.value;
  if (!agg || !selectedWeek.value) {
    chart.clear();
    return;
  }

  const wkMatch = String(selectedWeek.value).match(/第(\d+)周/);
  const weekNum = wkMatch ? wkMatch[1] : String(selectedWeek.value);
  const school = schoolAggregates.value[weekNum] || { avgAttendanceRate: 0 };

  const classValue = agg.avgAttendanceRate;
  const schoolValue = school.avgAttendanceRate || 0;
  const difference = +(classValue - schoolValue).toFixed(2);

  const option = {
    tooltip: { trigger: 'item' },
    legend: {
      data: ['学校平均', '本班'],
      left: 'center',
      top: 3,
      itemGap: 20,
      textStyle: {
        fontSize: 12,
        color: '#666',
        fontWeight: 500
      },
      icon: 'circle',
      itemWidth: 8,
      itemHeight: 8
    },
    series: [
      {
        type: 'pie',
        radius: ['50%', '80%'],
        center: ['50%', '50%'],
        label: { show: false },
        data: [
          { value: schoolValue, name: '学校平均', itemStyle: { color: '#81c784' } },
          { value: Math.max(0, 100 - schoolValue), name: '剩余', itemStyle: { color: '#f0f0f0' } }
        ]
      },
      {
        type: 'pie',
        radius: ['50%', '70%'],
        center: ['50%', '50%'],
        label: { show: false },
        data: [
          { value: classValue, name: '本班', itemStyle: { color: '#5A6FC0' } },
          { value: Math.max(0, 100 - classValue), name: '剩余', itemStyle: { color: '#e8e8e8' } }
        ]
      }
    ],
    graphic: [
      { type: 'text', left: 'center', top: '40%', style: { text: `${classValue}%`, fontSize: 24, fontWeight: 'bold', fill: '#333' } },
      { type: 'text', left: 'center', top: '50%', style: { text: '本班', fontSize: 13, fill: '#666' } },
      { type: 'text', left: 'center', top: '60%', style: { text: `${difference > 0 ? '+' : ''}${difference}%`, fontSize: 12, fill: difference > 0 ? '#52c41a' : '#ff4d4f' } }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

const initHeadUpGaugeChart = (): void => {
  if (!headUpGaugeChart.value) return;
  const el = headUpGaugeChart.value as HTMLElement;
  const existing = (echarts as any).getInstanceByDom(el as any);
  if (existing) existing.dispose();
  const chart = echarts.init(el);

  const agg = currentAggregate.value;
  if (!agg || !selectedWeek.value) {
    chart.clear();
    return;
  }

  const wkMatch = String(selectedWeek.value).match(/第(\d+)周/);
  const weekNum = wkMatch ? wkMatch[1] : String(selectedWeek.value);
  const school = schoolAggregates.value[weekNum] || { avgHeadUp: 0 };

  const classValue = agg.avgHeadUp;
  const schoolValue = school.avgHeadUp || 0;
  const difference = +(classValue - schoolValue).toFixed(2);

  const option = {
    tooltip: { trigger: 'item' },
    legend: {
      data: ['学校平均', '本班'],
      left: 'center',
      top: 3,
      itemGap: 20,
      textStyle: {
        fontSize: 12,
        color: '#666',
        fontWeight: 500
      },
      icon: 'circle',
      itemWidth: 8,
      itemHeight: 8
    },
    series: [
      {
        type: 'pie',
        radius: ['50%', '80%'],
        center: ['50%', '50%'],
        label: { show: false },
        data: [
          { value: schoolValue, name: '学校平均', itemStyle: { color: '#81c784' } },
          { value: Math.max(0, 100 - schoolValue), name: '剩余', itemStyle: { color: '#f0f0f0' } }
        ]
      },
      {
        type: 'pie',
        radius: ['50%', '70%'],
        center: ['50%', '50%'],
        label: { show: false },
        data: [
          { value: classValue, name: '本班', itemStyle: { color: '#5A6FC0' } },
          { value: Math.max(0, 100 - classValue), name: '剩余', itemStyle: { color: '#e8e8e8' } }
        ]
      }
    ],
    graphic: [
      { type: 'text', left: 'center', top: '40%', style: { text: `${classValue}%`, fontSize: 24, fontWeight: 'bold', fill: '#333' } },
      { type: 'text', left: 'center', top: '50%', style: { text: '本班', fontSize: 13, fill: '#666' } },
      { type: 'text', left: 'center', top: '60%', style: { text: `${difference > 0 ? '+' : ''}${difference}%`, fontSize: 12, fill: difference > 0 ? '#52c41a' : '#ff4d4f' } }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

const initThreeFrontGaugeChart = (): void => {
  if (!threeFrontGaugeChart.value) return;
  const el = threeFrontGaugeChart.value as HTMLElement;
  const existing = (echarts as any).getInstanceByDom(el as any);
  if (existing) existing.dispose();
  const chart = echarts.init(el);

  const agg = currentAggregate.value;
  if (!agg || !selectedWeek.value) {
    chart.clear();
    return;
  }

  const wkMatch = String(selectedWeek.value).match(/第(\d+)周/);
  const weekNum = wkMatch ? wkMatch[1] : String(selectedWeek.value);
  const school = schoolAggregates.value[weekNum] || { avgThreeFront: 0 };

  const classValue = agg.avgThreeFront;
  const schoolValue = school.avgThreeFront || 0;
  const difference = +(classValue - schoolValue).toFixed(2);

  const option = {
    tooltip: { trigger: 'item' },
    legend: {
      data: ['学校平均', '本班'],
      left: 'center',
      top: 3,
      itemGap: 20,
      textStyle: {
        fontSize: 12,
        color: '#666',
        fontWeight: 500
      },
      icon: 'circle',
      itemWidth: 8,
      itemHeight: 8
    },

    series: [
      {
        type: 'pie',
        radius: ['50%', '80%'],
        center: ['50%', '50%'],
        label: { show: false },
        data: [
          { value: schoolValue, name: '学校平均', itemStyle: { color: '#81c784' } },
          { value: Math.max(0, 100 - schoolValue), name: '剩余', itemStyle: { color: '#f0f0f0' } }
        ]
      },
      {
        type: 'pie',
        radius: ['50%', '70%'],
        center: ['50%', '50%'],
        label: { show: false },
        data: [
          { value: classValue, name: '本班', itemStyle: { color: '#5A6FC0' } },
          { value: Math.max(0, 100 - classValue), name: '剩余', itemStyle: { color: '#e8e8e8' } }
        ]
      }
    ],
    graphic: [
      { type: 'text', left: 'center', top: '40%', style: { text: `${classValue}%`, fontSize: 24, fontWeight: 'bold', fill: '#333' } },
      { type: 'text', left: 'center', top: '50%', style: { text: '本班', fontSize: 13, fill: '#666' } },
      { type: 'text', left: 'center', top: '60%', style: { text: `${difference > 0 ? '+' : ''}${difference}%`, fontSize: 12, fill: difference > 0 ? '#52c41a' : '#ff4d4f' } }
    ]
  };

  chart.setOption(option);
  window.addEventListener('resize', () => chart.resize());
};

// 修改排序函数，添加排名更新逻辑
const sortAttendance = (order: 'asc' | 'desc') => {
  attendanceBarList.value.sort((a, b) => {
    return order === 'asc' ? a.value - b.value : b.value - a.value;
  });

  // 重新计算排名
  const sortedList = [...attendanceBarList.value].sort((a, b) => b.value - a.value);
  const currentIndex = sortedList.findIndex(item => item.isCurrent);
  attendanceRank.value = currentIndex !== -1 ? `${currentIndex + 1}/${sortedList.length}` : '0/0';

  initAttendanceBarChart();
};

const sortHeadUp = (order: 'asc' | 'desc') => {
  headUpBarList.value.sort((a, b) => {
    return order === 'asc' ? a.value - b.value : b.value - a.value;
  });

  // 重新计算排名
  const sortedList = [...headUpBarList.value].sort((a, b) => b.value - a.value);
  const currentIndex = sortedList.findIndex(item => item.isCurrent);
  headUpRank.value = currentIndex !== -1 ? `${currentIndex + 1}/${sortedList.length}` : '0/0';

  initHeadUpBarChart();
};

const sortThreeFront = (order: 'asc' | 'desc') => {
  threeFrontBarList.value.sort((a, b) => {
    return order === 'asc' ? a.value - b.value : b.value - a.value;
  });

  // 重新计算排名
  const sortedList = [...threeFrontBarList.value].sort((a, b) => b.value - a.value);
  const currentIndex = sortedList.findIndex(item => item.isCurrent);
  threeFrontRank.value = currentIndex !== -1 ? `${currentIndex + 1}/${sortedList.length}` : '0/0';

  initThreeFrontBarChart();
};
watch(selectedClass, (newClass) => {
  // 当班级变化，且当前在「历史趋势」标签页时，重新初始化历史图表
  if (newClass && activeTab.value === 'history') {
    nextTick(() => {
      initAttendanceHistoryChart()
      initHeadUpHistoryChart()
    })
  }
})
// 生命周期
onMounted(async () => {
  await fetchAllData()
  // 先提取下拉项，再做预处理缓存
  processData()
  preprocessData()
  // 初始化默认标签页的图表
  nextTick(() => {
    if (hasCurrentData.value) {
      initAttendanceHistoryChart();
      initHeadUpHistoryChart();
      initCharts();
    }
  });
})
</script>

<style scoped>
/* （保留你之前的样式；如需局部调整可在此处修改） */

:root {
  --sidebar-width: 200px;
  --content-padding: 24px;
}

.page-container {
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: medium;
  margin-right: 11.5px;
  margin-left: 200px;
  background-color: white;
  padding: 20px;
  min-height: 100vh;
}

.page-header {
  padding: 20px var(--content-padding);
  background-color: #fff;
  border-bottom: 1px solid #e8e8e8;
}

.filter-bar {
  display: flex;
  gap: 16px;
  /* 两个选择框之间的间距 */
  align-items: center;
  /* 垂直居中对齐 */
  padding: 10px 0;
  /* 可选：添加上下内边距 */
}

/* 让两个选择框平分宽度（可选） */
.filter-bar .el-select {
  flex: 1;
  min-width: 200px;
  /* 避免过窄 */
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

.main-content {
  padding: var(--content-padding);
  box-sizing: border-box;
  width: 100%;
}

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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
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
  justify-content: center;
  margin-bottom: 16px;

}

.card-icon {
  font-size: 20px;
  margin-right: 8px;
  color: #4096ff;
}

.card-title {
  font-size: 18px;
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
  text-align: center;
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

.charts-container {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 24px;
}

.chart-container {
  background-color: #fafafa;
  border-radius: 6px;
  border: 1px solid #f0f0f0;
  padding: 16px;
  height: 320px;
}

.chart-title {
  font-size: 16px;
  color: #1f2329;
  margin: 0 0 16px 0;
  font-weight: 600;
  text-align: center;
}

.chart-wrapper {
  width: 100%;
  height: 270px;
  /* 可调整为页面合适高度 */
  overflow-y: auto;
  /* 启用垂直滚动 */
  overflow-x: hidden;
  /* 禁止横向滚动 */
}

.chart {
  width: 100%;
  height: calc(100% - 10px);

}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.rank-display {
  margin-left: 3px;
  color: #333;
  font-size: 15px;
  font-weight: 500;
  min-width: 80px;

}

.chart-header button {
  padding: 4px 8px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  background-color: #fff;
  cursor: pointer;
}

.bottom-gauge-charts .charts-container {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 24px;
}

/* 表格样式（验证用） */
.data-table-container {
  margin-top: 30px;
  background: #fff;
  border-radius: 6px;
  padding: 12px;
  border: 1px solid #f0f0f0;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
  text-align: center;
}

.data-table thead {
  background: #f5f7fa;
  font-weight: bold;
}

.data-table th,
.data-table td {
  border: 1px solid #e6e6e6;
  padding: 8px;
}

.data-table tr:hover {
  background: #f9f9f9;
}

@media (max-width: 992px) {
  :root {
    --sidebar-width: 80px;
  }

  .charts-container,
  .bottom-gauge-charts .charts-container {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  }
}

@media (max-width: 768px) {
  :root {
    --sidebar-width: 0;
    --content-padding: 16px;
  }

  .header-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .charts-container,
  .bottom-gauge-charts .charts-container {
    grid-template-columns: 1fr;
  }

  .chart-container {
    height: 280px;
  }
}

body.sidebar-collapsed {
  --sidebar-width: 80px;
}

body.sidebar-hidden {
  --sidebar-width: 0;
}

/* 标签页导航样式 */
.tab-navigation {
  display: flex;
  margin: 20px 0;
  border-bottom: 2px solid #e8e8e8;
  background: #fafafa;
  border-radius: 8px 8px 0 0;
  padding: 0 16px;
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


.history-class-selector,
.history-course-selector {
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

.current-class-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: #f8f9fa;
  border-radius: 6px;
  border: 1px solid #e9ecef;
}

.info-label {
  font-size: 13px;
  color: #666;
  font-weight: 500;
}

.info-value {
  font-size: 13px;
  color: #1890ff;
  font-weight: 600;
}

/* 历史趋势图表容器 */
.history-charts-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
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
