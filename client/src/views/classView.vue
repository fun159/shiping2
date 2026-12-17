<script setup lang="ts">
import { onMounted, reactive, ref, computed } from "vue";
import axios from 'axios'
import * as echarts from 'echarts';

import FilterCom from '../components/filterCom.vue';
import DataTableCom from '../components/dataTableCom.vue';
import config from '../../config.ts';

// 类型定义 - 扩展原有的classInfo，修改前排率和抬头率命名
interface classInfo {
  attendance: number;
  attendance_rate: string;
  class_time: string;
  classroom: string;
  course_name: string;
  date: string;
  enrollment: number;
  semester: string;
  class_name: string;
  teacher: string;
  three_front_rate: string | undefined | null;  // 前排率新命名
  head_up: string | undefined | null;           // 抬头率新命名
}

interface ChartsData {
  weeklyAttendance: number[];    // 每周出勤率平均值
  weeklyThreeFront: number[];    // 每周前排率平均值（新命名）
  weeklyHeadUp: number[];        // 每周抬头率平均值
  attendanceHeatData: number[][]; // 出勤率热力图数据
  headUpHeatData: number[][];    // 抬头率热力图数据
}

// 表格列定义 - 更新前排率和抬头率命名
const columns = { 
  "semester": '学期',
  "course_name": '课程名',
  "date": '日期',
  "class_time": '上课时间',
  "classroom": '教室',
  "teacher": '教师',
  "enrollment": '选课人数',
  "attendance": '出勤人数',
  "attendance_rate": '出勤率',
  "three_front_rate": '前排率',  // 前排率新命名
  "head_up": '抬头率'           // 抬头率新命名
}

// 图表数据
const chartsData = reactive<ChartsData>({
  weeklyAttendance: Array(18).fill(0),
  weeklyThreeFront: Array(18).fill(0),  // 前排率新命名
  weeklyHeadUp: Array(18).fill(0),
  attendanceHeatData: [],
  headUpHeatData: []
});

// 基础信息
const basicInfo = reactive({
  classes: "" as string | string[],          // 班级列表（去重）
  courseCount: 0,       // 课程数量（去重）
  hasClassFilter: false // 是否有班级筛选条件
});

// 原始数据
const data = reactive({
  data: [] as classInfo[],
  filteredData: [] as classInfo[]
});

// 图表引用
const lineChartRef = ref<HTMLElement | null>(null);
let lineChart: echarts.ECharts | null = null;

const attendanceHeatRef = ref<HTMLElement | null>(null);
let attendanceHeatChart: echarts.ECharts | null = null;

const headUpHeatRef = ref<HTMLElement | null>(null);
let headUpHeatChart: echarts.ECharts | null = null;

// 分页设置
const pagination = reactive({
  currentPage: 1,
  pageSize: 10,
});

// 初始化
onMounted(async () => {
  await dataFetch();
  // 页面加载时就检查筛选状态，确保提示语正确显示
  checkInitialFilterStatus();
  // 监听窗口大小变化，重新调整图表
  window.addEventListener('resize', handleResize);
});

// 检查初始筛选状态
const checkInitialFilterStatus = () => {
  const filters = filterComRef.value?.getFilters() || {};
  basicInfo.hasClassFilter = checkClassFilter(filters);
  // 初始无筛选时强制更新视图
  if (!basicInfo.hasClassFilter) {
    data.filteredData = [];
  }
};

// 处理窗口大小变化
const handleResize = () => {
  if (lineChart) lineChart.resize();
  if (attendanceHeatChart) attendanceHeatChart.resize();
  if (headUpHeatChart) headUpHeatChart.resize();
};

// 数据获取
const dataFetch = async () => {
  try {
    const baseURL = config.apiBaseURL;
    const res = await axios.get(`${baseURL}/home/home_info`);
    data.data = res.data.data;
  } catch (error) {
    console.log("数据获取错误:", error);
  }
}

// 筛选组件引用
const filterComRef = ref<InstanceType<typeof FilterCom> | null>(null);

// 检查是否有班级筛选条件
const checkClassFilter = (filters: any): boolean => {
  return !!filters?.classFilter?.trim();
};

// 提取唯一的班级列表
const getUniqueClasses = (items: classInfo[]): string[] => {
  return [...new Set(items.map(item => item.class_name))];
};

// 提取唯一的课程数量
const getUniqueCourseCount = (items: classInfo[]): number => {
  const courses = [...new Set(items.map(item => item.course_name))];
  return courses.length;
};

// 解析百分比字符串为数字 - 修复版
const parseRate = (rateStr: string | undefined | null): number => {
  // 检查rateStr是否存在，不存在则返回0
  if (!rateStr) return 0;
  // 移除百分号并转换为数字
  return parseFloat(rateStr.replace("%", "")) || 0;
};

// 计算每周各项指标平均值
const computeWeeklyMetrics = (filtered: classInfo[]): void => {
  // 初始化每周数据存储
  const weekData = Array.from({ length: 18 }, () => ({
    attendance: { sum: 0, count: 0 },
    threeFront: { sum: 0, count: 0 },  // 前排率新命名
    headUp: { sum: 0, count: 0 }
  }));

  filtered.forEach(item => {
    // 从日期中提取周次
    const weekMatch = item.date.match(/第(\d+)周/);
    if (weekMatch) {
      const weekIndex = parseInt(weekMatch[1], 10) - 1;
      if (weekIndex >= 0 && weekIndex < 18) {
        // 累加各项指标
        weekData[weekIndex].attendance.sum += parseRate(item.attendance_rate);
        weekData[weekIndex].attendance.count++;
        
        weekData[weekIndex].threeFront.sum += parseRate(item.three_front_rate);  // 前排率新命名
        weekData[weekIndex].threeFront.count++;  // 前排率新命名
        
        weekData[weekIndex].headUp.sum += parseRate(item.head_up);  // 抬头率新命名
        weekData[weekIndex].headUp.count++;
      }
    } else {
      console.warn('无法解析周次:', item.date);
    }
  });

  // 计算平均值
  weekData.forEach((week, index) => {
    chartsData.weeklyAttendance[index] = week.attendance.count 
      ? parseFloat((week.attendance.sum / week.attendance.count).toFixed(2)) 
      : 0;
      
    chartsData.weeklyThreeFront[index] = week.threeFront.count  // 前排率新命名
      ? parseFloat((week.threeFront.sum / week.threeFront.count).toFixed(2)) 
      : 0;
      
    chartsData.weeklyHeadUp[index] = week.headUp.count 
      ? parseFloat((week.headUp.sum / week.headUp.count).toFixed(2)) 
      : 0;
  });
};

// 计算热力图数据 - 增加错误处理和调试信息
const computeHeatMapData = (filtered: classInfo[]): {
  courses: string[],
  attendanceData: number[][],
  headUpData: number[][]
} => {
  // 调试信息
  console.log('计算热力图数据，筛选后的数据量:', filtered.length);
  
  // 获取唯一课程列表
  const courses = [...new Set(filtered.map(item => item.course_name))];
  console.log('课程列表:', courses);
  
  const courseIndexMap = new Map(courses.map((course, index) => [course, index]));
  
  // 初始化热力图数据
  const attendanceData: number[][] = Array.from({ length: courses.length }, () => Array(18).fill(0));
  const headUpData: number[][] = Array.from({ length: courses.length }, () => Array(18).fill(0));
  
  // 用于计算平均值的计数器
  const countData: number[][] = Array.from({ length: courses.length }, () => Array(18).fill(0));
  
  // 填充数据
  filtered.forEach(item => {
    const weekMatch = item.date.match(/第(\d+)周/);
    if (weekMatch && courseIndexMap.has(item.course_name)) {
      const weekIndex = parseInt(weekMatch[1], 10) - 1;
      const courseIndex = courseIndexMap.get(item.course_name)!;
      
      if (weekIndex >= 0 && weekIndex < 18) {
        attendanceData[courseIndex][weekIndex] += parseRate(item.attendance_rate);
        headUpData[courseIndex][weekIndex] += parseRate(item.head_up);  // 抬头率新命名
        
        // 调试单条数据
        console.log(`课程: ${item.course_name}, 周次: ${weekIndex+1}, 出勤率: ${parseRate(item.attendance_rate)}, 抬头率: ${parseRate(item.head_up)}`);
        
        countData[courseIndex][weekIndex]++;
      } else {
        console.warn(`周次${weekIndex+1}超出范围`, item);
      }
    } else if (!weekMatch) {
      console.warn('无法解析周次:', item.date);
    } else if (!courseIndexMap.has(item.course_name)) {
      console.warn('课程不在课程列表中:', item.course_name);
    }
  });
  
  // 计算平均值
  for (let i = 0; i < courses.length; i++) {
    for (let j = 0; j < 18; j++) {
      if (countData[i][j] > 0) {
        attendanceData[i][j] = parseFloat((attendanceData[i][j] / countData[i][j]).toFixed(2));
        headUpData[i][j] = parseFloat((headUpData[i][j] / countData[i][j]).toFixed(2));
      }
    }
  }
  
  // 调试最终数据
  console.log('出勤率热力图数据:', attendanceData);
  console.log('抬头率热力图数据:', headUpData);
  
  return { courses, attendanceData, headUpData };
};

// 更新视图数据
const updateViewData = async (filteredData: classInfo[]) => {
  // 保存筛选后的数据
  data.filteredData = filteredData;
  
  // 检查是否有班级筛选条件
  const filters = filterComRef.value?.getFilters() || {};
  basicInfo.hasClassFilter = checkClassFilter(filters);
  
  if (basicInfo.hasClassFilter && filteredData.length > 0) {
    // 更新基础信息
    basicInfo.classes = getUniqueClasses(filteredData);
    basicInfo.courseCount = getUniqueCourseCount(filteredData);
    
    // 计算图表数据
    computeWeeklyMetrics(filteredData);
    const heatMapData = computeHeatMapData(filteredData);
    chartsData.attendanceHeatData = heatMapData.attendanceData;
    chartsData.headUpHeatData = heatMapData.headUpData;
    
    // 确保DOM更新后再初始化图表
    setTimeout(() => {
      initLineChart(heatMapData.courses);
      initAttendanceHeatChart(heatMapData.courses);
      initHeadUpHeatChart(heatMapData.courses);
    }, 0);
  } else {
    // 重置数据
    basicInfo.classes = "";
    basicInfo.courseCount = 0;
    
    // 清空图表
    clearCharts();
  }
  
  // 重置分页
  pagination.currentPage = 1;
};

// 清空图表
const clearCharts = () => {
  if (lineChart) {
    lineChart.clear();
  }
  if (attendanceHeatChart) {
    attendanceHeatChart.clear();
  }
  if (headUpHeatChart) {
    headUpHeatChart.clear();
  }
};

// 初始化时序分析折线图
const initLineChart = (courses: string[]) => {
  if (!lineChartRef.value) return;
  
  if (lineChart && !lineChart.isDisposed()) lineChart.dispose();
  lineChart = echarts.init(lineChartRef.value);
  
  const weekLabels = Array.from({ length: 18 }, (_, i) => `第${i + 1}周`);
  
  const option = {
    title: {
      text: '班级时序指标分析',
      left: 'center',
      textStyle: {
        color: '#333',
        fontSize: 18,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      },
      formatter: (params: any) => {
        let result = `${params[0].name}<br/>`;
        params.forEach((param: any) => {
          result += `${param.seriesName}: ${param.value}%<br/>`;
        });
        return result;
      }
    },
    legend: {
      data: ['出勤率平均值', '前排率平均值', '抬头率平均值'],
      top: 30,
      left: 'center'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: weekLabels,
      axisLabel: {
        interval: 0,
        rotate: 30
      }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%'
      }
    },
    series: [
      {
        name: '出勤率平均值',
        type: 'line',
        data: chartsData.weeklyAttendance,
        smooth: true,
        lineStyle: {
          color: '#5470C6',
          width: 2
        },
        symbol: 'circle',
        symbolSize: 6,
        itemStyle: {
          color: '#5470C6'
        }
      },
      {
        name: '前排率平均值',
        type: 'line',
        data: chartsData.weeklyThreeFront,  // 前排率新命名
        smooth: true,
        lineStyle: {
          color: '#91CC75',
          width: 2
        },
        symbol: 'circle',
        symbolSize: 6,
        itemStyle: {
          color: '#91CC75'
        }
      },
      {
        name: '抬头率平均值',
        type: 'line',
        data: chartsData.weeklyHeadUp,
        smooth: true,
        lineStyle: {
          color: '#EE6666',
          width: 2
        },
        symbol: 'circle',
        symbolSize: 6,
        itemStyle: {
          color: '#EE6666'
        }
      }
    ],
    toolbox: {
      feature: {
        saveAsImage: {}
      }
    }
  };
  
  lineChart.setOption(option);
};

// 初始化出勤率热力图
const initAttendanceHeatChart = (courses: string[]) => {
  if (!attendanceHeatRef.value) return;
  
  if (attendanceHeatChart && !attendanceHeatChart.isDisposed()) {
    attendanceHeatChart.dispose();
  }
  attendanceHeatChart = echarts.init(attendanceHeatRef.value);
  
  const weekLabels = Array.from({ length: 18 }, (_, i) => `第${i + 1}周`);
  
  const option = {
    title: {
      text: '课程出勤率热力图',
      left: 'center',
      textStyle: {
        color: '#333',
        fontSize: 18,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      formatter: (params: any) => {
        return `${courses[params.dataIndex]}<br/>${weekLabels[params.columnIndex]}: ${params.data}%`;
      }
    },
    grid: {
      left: '5%',      // 减少左侧边距，让热力图左移
      right: '5%',
      top: '15%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: weekLabels,
      axisLabel: {
        interval: 0,
        rotate: 30
      }
    },
    yAxis: {
      type: 'category',
      data: courses,
      axisLabel: {
        // 限制课程名最大宽度，超出部分省略
        width: 100,
        overflow: 'truncate'
      }
    },
    visualMap: {
      min: 0,
      max: 100,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 0,
      text: ['高', '低'],
      inRange: {
        color: ['#ffffcc', '#ff4444']
      }
    },
    series: [
      {
        name: '出勤率',
        type: 'heatmap',
        data: chartsData.attendanceHeatData.flatMap((row, rowIndex) => 
          row.map((value, colIndex) => [colIndex, rowIndex, value])
        ),
        label: {
          show: true,
          formatter: (params: any) => params.data[2] ? `${params.data[2]}%` : ''
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }
    ],
    toolbox: {
      feature: {
        saveAsImage: {}
      }
    }
  };
  
  attendanceHeatChart.setOption(option);
};

// 初始化抬头率热力图
const initHeadUpHeatChart = (courses: string[]) => {
  if (!headUpHeatRef.value) return;
  
  if (headUpHeatChart && !headUpHeatChart.isDisposed()) {
    headUpHeatChart.dispose();
  }
  headUpHeatChart = echarts.init(headUpHeatRef.value);
  
  const weekLabels = Array.from({ length: 18 }, (_, i) => `第${i + 1}周`);
  
  const option = {
    title: {
      text: '课程抬头率热力图',
      left: 'center',
      textStyle: {
        color: '#333',
        fontSize: 18,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      formatter: (params: any) => {
        return `${courses[params.dataIndex]}<br/>${weekLabels[params.columnIndex]}: ${params.data}%`;
      }
    },
    grid: {
      left: '5%',      // 减少左侧边距，让热力图左移
      right: '5%',
      top: '15%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: weekLabels,
      axisLabel: {
        interval: 0,
        rotate: 30
      }
    },
    yAxis: {
      type: 'category',
      data: courses,
      axisLabel: {
        // 限制课程名最大宽度，超出部分省略
        width: 100,
        overflow: 'truncate'
      }
    },
    visualMap: {
      min: 0,
      max: 100,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 0,
      text: ['高', '低'],
      inRange: {
        color: ['#ffffcc', '#44aa99']
      }
    },
    series: [
      {
        name: '抬头率',
        type: 'heatmap',
        data: chartsData.headUpHeatData.flatMap((row, rowIndex) => 
          row.map((value, colIndex) => [colIndex, rowIndex, value])
        ),
        label: {
          show: true,
          formatter: (params: any) => params.data[2] ? `${params.data[2]}%` : ''
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }
    ],
    toolbox: {
      feature: {
        saveAsImage: {}
      }
    }
  };
  
  headUpHeatChart.setOption(option);
};

// 接收筛选后的数据
const handleFilterData = (filteredData: classInfo[]) => {
  updateViewData(filteredData);
};
</script>

<template>
  <div class="container">
    <el-container class="content">
      <!-- 头部筛选区域 -->
      <el-header height="auto" class="filter-header">
        <FilterCom 
          ref="filterComRef" 
          :source-data="data.data"
          :visible-fields="['selectedSemester','courseFilter','classFilter','weekFilter']"
          @filter-data="handleFilterData"
        >
          <template v-slot:filteredData="{ filteredData }">
            <el-main class="main-content">
              <!-- 提示信息：未输入班级时显示 - 添加唯一key确保正确渲染 -->
              <div v-if="!basicInfo.hasClassFilter" class="no-filter-hint" key="class-hint">
                <el-alert
                  title="请在筛选条件中输入班级名称以查看分析数据"
                  type="info"
                  show-icon
                ></el-alert>
              </div>
              
              <!-- 有班级筛选条件时显示分析内容 -->
              <div v-if="basicInfo.hasClassFilter">
                <!-- 第一部分：基础信息 -->
                <div class="basic-info-card">
                    <h2 class="section-title">基础信息</h2>
                    
                    <!-- 班级信息单独一行 -->
                    <div class="info-row class-row">
                        <div class="info-item class-item">
                            <span class="info-label">涉及班级：</span>
                            <div class="class-list">
                                <div v-for="cls in basicInfo.classes" :key="cls" class="single-class">
                                {{ cls }}
                                </div>
                                <div v-if="!basicInfo.classes.length" class="no-class">无数据</div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- 课程数量和数据记录数在下一行 -->
                    <div class="info-row stats-row">
                        <div class="info-item">
                            <span class="info-label">课程数量：</span>
                            <span class="info-value">{{ basicInfo.courseCount }} 门</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">数据记录数：</span>
                            <span class="info-value">{{ filteredData.length }} 条</span>
                        </div>
                    </div>
                </div>
                
                <!-- 第二部分：时序分析 -->
                <div class="chart-section">
                  <h2 class="section-title">时序分析</h2>
                  <div class="chart-container line-chart" ref="lineChartRef"></div>
                  <p class="chart-desc">注：图表展示每周的出勤率、前排率和抬头率平均值变化趋势</p>
                </div>
                
                <!-- 第三部分：课程情况热力图 -->
                <div class="chart-section">
                  <h2 class="section-title">课程情况分析</h2>
                  <div class="heatmaps-container">
                    <!-- 第一个热力图 - 单独一行 -->
                    <div class="chart-container heatmap" ref="attendanceHeatRef"></div>
                    <!-- 第二个热力图 - 单独一行 -->
                    <div class="chart-container heatmap" ref="headUpHeatRef"></div>
                  </div>
                  <p class="chart-desc">注：热力图展示不同课程在各周的出勤率和抬头率情况，颜色越深表示指标值越高</p>
                </div>
                
                <!-- 数据表格 -->
                <div class="data-table-section">
                  <h2 class="section-title">详细数据</h2>
                  <DataTableCom 
                    :columns="columns"
                    :table-data="filteredData"
                    :export-file-name="'班级分析数据'"
                  />
                </div>
              </div>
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
  background-color: #f5f7fa;
  min-height: 100vh;
  padding: 20px;
  box-sizing: border-box; /* 确保padding不会增加总宽度 */
  overflow-x: hidden; /* 防止水平滚动 */
}

.content {
  width: 100%;
}

.main-content {
  background-color: #fff;
  border-radius: 8px;
  padding: 20px;
}

/* 添加提示信息样式 */
.no-filter-hint {
  margin-bottom: 20px;
}

/* 标题样式 - 设置为黑色 */
.section-title {
  color: #000; /* 黑色标题 */
  margin: 0 0 16px 0;
  font-size: 18px;
  font-weight: 600;
}

/* 基础信息卡片样式 */
.basic-info-card {
  background-color: #f9f9f9;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 24px;
}

/* 信息行布局 */
.info-row {
  width: 100%;
  margin-bottom: 12px;
}

/* 班级信息行 */
.class-row {
  margin-bottom: 16px;
}

/* 统计信息行 */
.stats-row {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

/* 信息项样式 */
.info-item {
  display: flex;
  align-items: center;
  min-width: 200px;
}

/* 班级信息项样式 */
.class-item {
  width: 100%;
}

.info-label {
  font-weight: 500;
  margin-right: 8px;
  color: #666;
  min-width: 80px;
}

.info-value {
  color: #333;
  flex: 1;
}

/* 班级列表样式 */
.class-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  flex: 1;
}

.single-class {
  background-color: #e9f5ff;
  border-radius: 4px;
  padding: 4px 10px;
  font-size: 14px;
  color: #1890ff;
}

.no-class {
  color: #999;
  font-size: 14px;
}

/* 图表区域样式 */
.chart-section {
  margin-bottom: 32px;
}

.chart-container {
  width: 100%;
  height: 400px;
  margin-top: 16px;
}

.heatmaps-container {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.data-table-section {
  margin-top: 32px;
}

.chart-desc {
  color: #666;
  font-size: 14px;
  margin-top: 8px;
  text-align: center;
}
</style>
