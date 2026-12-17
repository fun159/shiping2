<script setup lang="ts">
import { onMounted, reactive, ref, computed } from "vue";
import axios from 'axios'
import * as echarts from 'echarts';

import FilterCom from '../components/filterCom.vue';
import DataTableCom from '../components/dataTableCom.vue';
import config from '../../config.ts';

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
  class_name: string;
  teacher: string;
}

interface ChartsValues {
  classValues: number[];
  attendanceRateBins: number[];
}

const columns = { 
  "semester": '学期',
  "teacher_college": '学院',
  "course_name": '课程名',
  "date": '日期',
  "class_time": '上课时间',
  "class_name": '班级',
  "enrollment": '选课人数',
  "attendance": '出勤人数',
  "attendance_rate": '出勤率' 
}

const chartsValues = reactive<ChartsValues>({
  classValues: [0, 0, 0, 0],
  attendanceRateBins: [0, 0, 0, 0, 0]
});

// 筛选選後的數據存儲
const filteredData = ref<classInfo[]>([]);
// 當前選擇的學期
const currentSemester = ref('');

let course_total_number = 0

const data = reactive({
  data: [] as classInfo[],
})

const indicators = reactive({
  averAttendanceRate: "0",
  highAbsenteeismCourcesRate: 0,
  classCoverage: 0,
  totalAbsences: 0,
  totalAnalyticalCourse: 0
})

const barChart = ref<HTMLElement | null>(null);
let myChart1: echarts.ECharts | null = null;

const linecharta = ref<HTMLElement | null>(null);
const linechartb = ref<HTMLElement | null>(null);
const linechartc = ref<HTMLElement | null>(null);

const histogramChart = ref<HTMLElement | null>(null);
let myHistogram: echarts.ECharts | null = null;

const pagination = reactive({
  currentPage: 1,
  pageSize: 10,
})

onMounted(async () => {
  await dataFetch();
  // 初始时使用全部数据
  filteredData.value = data.data;
  
  // 获取默认学期（如果有数据）
  if (data.data.length > 0) {
    currentSemester.value = data.data[0].semester;
  }
  
  barChartInit();
  linechartInit();
  histogramInit();
});

const dataFetch = async () => {
  try {
    const baseURL = config.apiBaseURL;
    const res = await axios.get(`${baseURL}/home/home_info`);
    data.data = res.data.data;
    // 初始时使用全部数据
    filteredData.value = data.data;
    
    // 获取默认学期
    if (data.data.length > 0) {
      currentSemester.value = data.data[0].semester;
    }
  } catch (error) {
    console.log("数据错误");
  }
}

const filterComRef = ref<InstanceType<typeof FilterCom> | null>(null);

// 从学期字符串中提取起始年份
const getStartYearFromSemester = (semester: string): number => {
  // 匹配格式如 "2024-2025第一学期" 中的起始年份
  const match = semester.match(/^(\d{4})-/);
  if (match && match[1]) {
    return parseInt(match[1], 10);
  }
  // 默认返回当前年份
  return new Date().getFullYear();
};

// 根据学期获取应该显示的年级
const getGradeYearsForSemester = (semester: string): number[] => {
  const startYear = getStartYearFromSemester(semester);
  // 返回当前年份和前两年
  return [startYear - 2, startYear - 1, startYear];
};

// 计算不同时段的出勤率
const computeSectionWiseRate = (items: classInfo[]): number[] => {
  const sums = Array(8).fill(0)
  const counts = Array(8).fill(0)

  items.forEach(item => {
    const rate = parseFloat(item.attendance_rate.replace(/%+$/, '')) || 0
    const m = item.class_time.match(/第(\d+)节/)
    if (m) {
      const idx = Number(m[1]) - 1
      if (idx >= 0 && idx < 8) {
        sums[idx] += rate
        counts[idx] += 1
      }
    }
  })

  return sums.map((sum, i) => counts[i] ? parseFloat((sum / counts[i]).toFixed(2)) : 0)
}

// 获取课程总数
const get_course_number = async (week: string) => {
  try {
    const baseURL = config.apiBaseURL;
    const endpoint = week ? `/attendance/course_number?week=${week}` : '/attendance/total_course';
    const res = await axios.get(`${baseURL}${endpoint}`);
    course_total_number = res.data.data;
  } catch (error) {
    console.log("数据错误");
  }
}

// 计算年级平均出勤率 - 现在根据学期动态计算年级
const computeGradeAnalysis = (items: classInfo[]): {years: number[], rates: number[]} => {
  // 使用当前选择的学期来确定需要显示的年级
  const years = getGradeYearsForSemester(currentSemester.value);
  
  // 初始化每个年级的出勤率总和和计数
  const sums: Record<number, number> = {};
  const counts: Record<number, number> = {};
  
  years.forEach(year => {
    sums[year] = 0;
    counts[year] = 0;
  });

  const parseRate = (rateStr: string) => {
    return parseFloat(rateStr.replace("%", ""));
  }

  items.forEach(item => {
    const match = item.class_name.match(/^(20\d{2})/);
    if (match) {
      const classYear = parseInt(match[1], 10);
      // 只处理当前学期相关的年级
      if (years.includes(classYear)) {
        sums[classYear] += parseRate(item.attendance_rate);
        counts[classYear]++;
      }
    }
  });
  
  // 计算每个年级的平均出勤率
  const rates = years.map(year => {
    return counts[year] > 0 ? parseFloat((sums[year] / counts[year]).toFixed(2)) : 0;
  });
  
  return { years, rates };
}

// 计算高缺勤课程占比
const computeHighAbsenceRate = (filtered: classInfo[]): number => {
  if (!filtered.length) return 0;

  let highAbsenceCount = 0;
  filtered.forEach(item => {
    const rateVal = parseFloat(item.attendance_rate.replace("%", ""));
    if (rateVal < 70) highAbsenceCount++;
  });

  return parseFloat(((highAbsenceCount / filtered.length) * 100).toFixed(2));
}

// 计算总缺勤人数
const computeTotalAbsencesCount = (filtered: classInfo[]): number => {
  if (!filtered.length) return 0;

  let totalEnrollment = 0;
  let totalAttendance = 0;

  filtered.forEach(item => {
    totalEnrollment += item.enrollment;
    totalAttendance += item.attendance;
  });

  return totalEnrollment - totalAttendance;
}

// 计算总分析课程数量
const computeTotalAnalyzedCourse = (filtered: classInfo[]): number => {
  return filtered.length;
}

// 计算工作日出勤率
const computeWeekdayRate = (items: classInfo[]): number[] => {
  const dayMap: Record<string, { sum: number; count: number }> = {
    "星期一": { sum: 0, count: 0 },
    "星期二": { sum: 0, count: 0 },
    "星期三": { sum: 0, count: 0 },
    "星期四": { sum: 0, count: 0 },
    "星期五": { sum: 0, count: 0 },
  };

  const parseRate = (rateStr: string): number => parseFloat(rateStr.replace("%", ""));

  items.forEach(row => {
    const dayMatch = row.date.match(/星期[一二三四五六日]/);
    if (dayMatch && dayMap[dayMatch[0]]) {
      dayMap[dayMatch[0]].sum += parseRate(row.attendance_rate);
      dayMap[dayMatch[0]].count++;
    }
  });

  return [
    dayMap["星期一"].count ? parseFloat((dayMap["星期一"].sum / dayMap["星期一"].count).toFixed(2)) : 0,
    dayMap["星期二"].count ? parseFloat((dayMap["星期二"].sum / dayMap["星期二"].count).toFixed(2)) : 0,
    dayMap["星期三"].count ? parseFloat((dayMap["星期三"].sum / dayMap["星期三"].count).toFixed(2)) : 0,
    dayMap["星期四"].count ? parseFloat((dayMap["星期四"].sum / dayMap["星期四"].count).toFixed(2)) : 0,
    dayMap["星期五"].count ? parseFloat((dayMap["星期五"].sum / dayMap["星期五"].count).toFixed(2)) : 0,
  ];
}

const computeWeeklyRate = (items: classInfo[]): number[] => {
  const weeklyMap: Record<string, { sum: number; count: number }> = {};
  for (let i = 1; i <= 18; i++) {
    weeklyMap[`第${i}周`] = { sum: 0, count: 0 };
  }

  const parseRate = (rateStr: string): number => 
    parseFloat(rateStr.replace("%", "")) || 0;

  items.forEach((row) => {
    // 正则匹配「第-数字周」或「第数字周」
    const weekMatch = row.date.match(/第(-?\d+)周/);
    if (weekMatch && weekMatch[1]) {
      let weekNum = parseInt(weekMatch[1], 10);
      // 处理负数周（转为正数）
      if (weekNum < 0) weekNum = Math.abs(weekNum);
      if (weekNum >= 1 && weekNum <= 18) {
        const weekKey = `第${weekNum}周`;
        weeklyMap[weekKey].sum += parseRate(row.attendance_rate);
        weeklyMap[weekKey].count++;
        // 【新增日志】打印提取到的周数和对应的出勤率
        console.log(`提取到周次${weekNum}，课程${row.course_name}，出勤率${row.attendance_rate}`);
      } else {
        console.log(`周次${weekNum}超出1-18范围，已忽略`);
      }
    } else {
      // 【新增日志】打印无法提取周次的日期
      console.log(`无法从日期"${row.date}"中提取周次`);
    }
  });

  // 【新增日志】打印每周的统计结果
  Array.from({ length: 18 }, (_, index) => {
    const weekKey = `第${index + 1}周`;
    console.log(`${weekKey}: 总出勤率${weeklyMap[weekKey].sum}，课程数${weeklyMap[weekKey].count}`);
  });

  return Array.from({ length: 18 }, (_, index) => {
    const weekKey = `第${index + 1}周`;
    return weeklyMap[weekKey].count 
      ? parseFloat((weeklyMap[weekKey].sum / weeklyMap[weekKey].count).toFixed(2)) 
      : 0;
  });
}

// 计算出勤率分布
const computeAttendanceRateDistribution = (filtered: classInfo[]): number[] => {
  const bins = [0, 0, 0, 0, 0];

  filtered.forEach(item => {
    const rate = parseFloat(item.attendance_rate.replace("%", ""));
    if (rate < 60) bins[0]++;
    else if (rate < 70) bins[1]++;
    else if (rate < 80) bins[2]++;
    else if (rate < 90) bins[3]++;
    else bins[4]++;
  });

  return bins;
}

// 计算课程覆盖率
const computeCourseCoverageRate = async (filteredData: classInfo[], week: string): Promise<number> => {
  await get_course_number(week);
  return course_total_number ? parseFloat(((filteredData.length / course_total_number) * 100).toFixed(2)) : 0;
}

// 更新视图数据
const updateViewData = async (newFilteredData: classInfo[]) => {
  // 保存筛选后的数据
  filteredData.value = newFilteredData;
  
  // 更新当前选择的学期
  if (newFilteredData.length > 0) {
    currentSemester.value = newFilteredData[0].semester;
  }
  
  // 更新指标
  if (newFilteredData.length === 0) {
    indicators.averAttendanceRate = "0";
  } else {
    let sum = 0;
    newFilteredData.forEach(row => sum += parseFloat(row.attendance_rate.replace("%", "")));
    indicators.averAttendanceRate = (sum / newFilteredData.length).toFixed(2);
  }

  indicators.highAbsenteeismCourcesRate = computeHighAbsenceRate(newFilteredData);
  
  // 从日期中提取周次
  const weekFilter = filterComRef.value?.getFilters().weekFilter || '';
  const week = weekFilter.match(/\d+/)?.[0] || '';
  indicators.classCoverage = await computeCourseCoverageRate(newFilteredData, week);
  
  indicators.totalAbsences = computeTotalAbsencesCount(newFilteredData);
  indicators.totalAnalyticalCourse = computeTotalAnalyzedCourse(newFilteredData);

  // 更新图表数据
  chartsValues.classValues = computeSectionWiseRate(newFilteredData);
  chartsValues.attendanceRateBins = computeAttendanceRateDistribution(newFilteredData);

  // 重置分页
  pagination.currentPage = 1;

  // 重绘图表
  barChartInit();
  linechartInit();
  histogramInit();
};

// 接收筛选后的数据
const handleFilterData = (filteredData: classInfo[]) => {
  updateViewData(filteredData);
};

// 柱状图初始化
const barChartInit = () => {
  if (!barChart.value) return;

  if (myChart1 && !myChart1.isDisposed()) myChart1.dispose();
  myChart1 = echarts.init(barChart.value);

  // 使用筛选后的数据和当前学期计算年级数据
  const gradeData = computeGradeAnalysis(filteredData.value);
  // 格式化年级标签，如 "2022级"
  const gradeLabels = gradeData.years.map(year => `${year}级`);
  const mainColor = '#00BFA5';

  const option = {
    title: {
      text: '年级平均出勤率',
      left: 'center',
      top: 10,
      textStyle: {
        color: '#333',
        fontSize: 18,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        const label = gradeLabels[params.dataIndex];
        const value = params.value;
        return `<strong>${label}</strong><br/>平均出勤率：${value}%`;
      },
      backgroundColor: 'rgba(255,255,255,0.95)',
      textStyle: { color: '#333' }
    },
    grid: {
      left: '3%',
      right: '3%',
      top: '20%',
      bottom: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: gradeLabels,
      axisLabel: {
        color: '#666',
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%',
        color: '#666',
        fontSize: 12
      },
      splitLine: {
        lineStyle: {
          color: '#F0F2F5',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        type: 'bar',
        data: gradeData.rates,
        barWidth: '60%',
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: mainColor + 'AA' },
            { offset: 1, color: mainColor }
          ]),
          borderRadius: [6, 6, 0, 0]
        },
        label: {
          show: true,
          position: 'top',
          color: '#333',
          fontSize: 12,
          formatter: '{c}%'
        },
        emphasis: {
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#FF8C37' },
              { offset: 1, color: '#FF5F57' }
            ]),
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.3)'
          }
        },
        animationEasing: 'elasticOut',
        animationDelay: function (idx: number) {
          return idx * 100;
        }
      }
    ],
    toolbox: {
      feature: {
        saveAsImage: {}
      }
    }
  };

  myChart1.setOption(option);
}

// 折线图初始化
const linechartInit = () => {
  if (!linecharta.value || !linechartb.value || !linechartc.value) return;

  // 不同时段出勤率折线图
  const myCharta = echarts.init(linecharta.value);
  const optiona = {
    title: {
      text: "不同时段出勤率",
      left: "center",
      textStyle: {
        fontSize: 18,
        fontWeight: "bold",
        color: "#333",
      },
    },
    tooltip: {
      trigger: "axis",
      axisPointer: {
        type: "cross",
        label: {
          backgroundColor: "#6a7985",
        },
      },
    },
    legend: {
      data: ["不同时段出勤率"],
      top: 30,
    },
    toolbox: {
      feature: {
        saveAsImage: {},
      },
    },
    grid: {
      left: "3%",
      right: "4%",
      bottom: "3%",
      containLabel: true,
    },
    xAxis: {
      type: "category",
      boundaryGap: false,
      data: ['第一节','第二节','第三节','第四节','第五节','第六节','第七节','第八节'],
    },
    yAxis: {
      type: "value",
      axisLabel: {
        formatter: "{value} %",
      },
    },
    series: [
      {
        name: "不同时段出勤率",
        type: "line",
        smooth: true,
        data: chartsValues.classValues,
        lineStyle: {
          color: "#5470C6",
          width: 3,
          shadowColor: "rgba(0, 0, 0, 0.3)",
          shadowBlur: 10,
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: "rgba(84,112,198,0.4)" },
            { offset: 1, color: "rgba(84,112,198,0.1)" },
          ]),
        },
        symbol: "circle",
        symbolSize: 8,
        itemStyle: {
          color: "#5470C6",
          borderColor: "#fff",
          borderWidth: 2,
        },
      },
    ],
  };
  myCharta.setOption(optiona);

  // 工作日出勤率折线图
  const myChartb = echarts.init(linechartb.value);
  // 使用筛选后的数据
  const weekdayData = computeWeekdayRate(filteredData.value);
  const optionb = {
    title: {
      text: "工作日出勤率",
      left: "center",
      textStyle: {
        fontSize: 18,
        fontWeight: "bold",
        color: "#333",
      },
    },
    tooltip: {
      trigger: "axis",
      axisPointer: {
        type: "cross",
        label: {
          backgroundColor: "#6a7985",
        },
      },
    },
    legend: {
      data: ["工作日出勤率"],
      top: 30,
    },
    toolbox: {
      feature: {
        saveAsImage: {},
      },
    },
    grid: {
      left: "3%",
      right: "4%",
      bottom: "3%",
      containLabel: true,
    },
    xAxis: {
      type: "category",
      boundaryGap: false,
      data: ["星期一", "星期二", "星期三", "星期四", "星期五"],
    },
    yAxis: {
      type: "value",
      axisLabel: {
        formatter: "{value} %",
      },
    },
    series: [
      {
        name: "工作日出勤率",
        type: "line",
        smooth: true,
        data: weekdayData,
        lineStyle: {
          color: "#91CC75",
          width: 3,
          shadowColor: "rgba(0, 0, 0, 0.3)",
          shadowBlur: 10,
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: "rgba(145,204,117,0.4)" },
            { offset: 1, color: "rgba(145,204,117,0.1)" },
          ]),
        },
        symbol: "circle",
        symbolSize: 8,
        itemStyle: {
          color: "#91CC75",
          borderColor: "#fff",
          borderWidth: 2,
        },
      },
    ],
  };
  myChartb.setOption(optionb);

  // 每周平均出勤率折线图
  const myChartc = echarts.init(linechartc.value);
  // 使用筛选后的数据
  const weeklyData = computeWeeklyRate(filteredData.value);
  const optionc = {
    title: {
      text: "每周平均出勤率",
      left: "center",
      textStyle: {
        fontSize: 18,
        fontWeight: "bold",
        color: "#333",
      },
    },
    tooltip: {
      trigger: "axis",
      axisPointer: {
        type: "cross",
        label: {
          backgroundColor: "#6a7985",
        },
      },
    },
    legend: {
      data: ["每周平均出勤率"],
      top: 30,
    },
    toolbox: {
      feature: {
        saveAsImage: {},
      },
    },
    grid: {
      left: "3%",
      right: "4%",
      bottom: "3%",
      containLabel: true,
    },
    xAxis: {
      type: "category",
      boundaryGap: false,
      data: [
        "第1周", "第2周", "第3周", "第4周", "第5周", "第6周",
        "第7周", "第8周", "第9周", "第10周", "第11周", "第12周",
        "第13周", "第14周", "第15周", "第16周", "第17周", "第18周",
      ],
    },
    yAxis: {
      type: "value",
      axisLabel: {
        formatter: "{value} %",
      },
      min:0,
      max:100,
    },
    series: [
      {
        name: "每周平均出勤率",
        type: "line",
        smooth: true,
        data: weeklyData,
        lineStyle: {
          color: "#EE6666",
          width: 3,
          shadowColor: "rgba(0, 0, 0, 0.3)",
          shadowBlur: 10,
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: "rgba(238,102,102,0.4)" },
            { offset: 1, color: "rgba(238,102,102,0.1)" },
          ]),
        },
        symbol: "circle",
        symbolSize: 8,
        itemStyle: {
          color: "#EE6666",
          borderColor: "#fff",
          borderWidth: 2,
        },
      },
    ],
  };
  myChartc.setOption(optionc);
}

// 直方图初始化
const histogramInit = () => {
  if (!histogramChart.value) return;

  if (myHistogram && !myHistogram.isDisposed()) myHistogram.dispose();
  myHistogram = echarts.init(histogramChart.value);

  const attendanceData = chartsValues.attendanceRateBins || [0, 0, 0, 0, 0];
  const attendanceLabels = ['<60%', '60-70%', '70-80%', '80-90%', '90-100%'];

  const mainColor = '#4A90E2';

  const option = {
    title: {
      text: '课程出勤率分布',
      left: 'center',
      top: 10,
      textStyle: {
        color: '#333',
        fontSize: 18,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        const label = attendanceLabels[params.dataIndex];
        const value = params.value;
        return `<strong>${label}</strong><br/>课程数：${value} 门`;
      },
      backgroundColor: 'rgba(255,255,255,0.95)',
      textStyle: { color: '#333' }
    },
    grid: {
      left: '3%',
      right: '3%',
      top: '20%',
      bottom: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: attendanceLabels,
      axisLabel: {
        color: '#666',
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        color: '#666',
        formatter: '{value}'
      },
      splitLine: {
        lineStyle: {
          color: '#F0F2F5',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        type: 'bar',
        data: attendanceData,
        barWidth: '60%',
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: mainColor + 'AA' },
            { offset: 1, color: mainColor }
          ]),
          borderRadius: [6, 6, 0, 0]
        },
        label: {
          show: true,
          position: 'top',
          color: '#333',
          fontSize: 12
        },
        emphasis: {
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#FF8C37' },
              { offset: 1, color: '#FF5F57' }
            ]),
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.3)'
          }
        },
        animationEasing: 'elasticOut',
        animationDelay: function (idx: number) {
          return idx * 100;
        }
      }
    ],
    toolbox: {
      feature: {
        saveAsImage: {},
      },
    },

  };

  myHistogram.setOption(option);
}
</script>
<template>
  <div class="container">
    <el-container class="content">
      <!-- 头部筛选区域 -->
      <el-header height="auto">
        <FilterCom 
          ref="filterComRef" 
          :source-data="data.data"
          :visible-fields="['courseFilter','classFilter','weekFilter']"
          @filter-data="handleFilterData"
        >
          <template v-slot:filteredData="{ filteredData }">
            <el-main class="levels">
              <div class="levelone">
                <div class="indicator">
                  <div class="indone">
                    <h4>平均出勤比例</h4>
                    <h3>{{ indicators.averAttendanceRate }}%</h3>
                  </div>
                  <div class="indtwo">
                    <div class="indtwoo">
                      <h4>低出勤率课程占比</h4>
                      <p style="font-size: small;">出勤率低于70的课程</p>
                      <h3>{{ indicators.highAbsenteeismCourcesRate }}%</h3>
                    </div>
                    <div class="indtwot">
                      <h4>课程覆盖率</h4>
                      <p style="font-size: small;">分析的课程数量/总课程数量</p>
                      <h3>{{ indicators.classCoverage }}%</h3>
                    </div>
                  </div>
                  <div class="indthree">
                    <div class="indthreeo">
                      <h4>总缺勤人数</h4>
                      <h3>{{ indicators.totalAbsences }}</h3>
                    </div>
                    <div class="indthreet">
                      <h4>总分析课程数量</h4>
                      <h3>{{ indicators.totalAnalyticalCourse }}</h3>
                    </div>
                  </div>
                </div>
                <div class="gradechart" ref="barChart"></div>
              </div>
              <div class="charts1">
                <div class="chartone" ref="linecharta"></div>
                <div class="charttwo" ref="linechartb"></div>
              </div>
              <div class="charts2">
                <div class="chartthree" ref="linechartc"></div>
                <div class="histogram" ref="histogramChart"></div>
              </div>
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
  font-family: 'Segoe UI' Arial, sans-serif;
  font-size: medium;
  margin-left: 200px;
  background-color: white;
}

.content {
  width: 100%;
}

.levels {
  background-color: white !important;
}

.levelone {
  display: flex;
  flex-direction: row;
  justify-content: center;
  height: 320px;
  text-align: center;
  vertical-align: middle;
  line-height: 6px;
}

.indicator {
  width: 55%;
}

.indone {
  height: 80px;
  color: rgb(219 39 119);
  background-color: rgb(253 242 248);
  border-radius: 6px;
  padding: 5px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  margin: 15px 5px;
}

.indtwo {
  height: 100px;
  display: flex;
  flex-direction: row;
  margin: 10px 0;
  padding: 0 5px 5px 5px;
}

.indtwoo {
  width: 50%;
  color: rgba(22 101 52);
  background-color: rgb(240 253 244);
  border-radius: 6px;
  margin-right: 10px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.indtwot {
  width: 50%;
  color: rgb(30, 64, 175);
  background-color: rgb(239, 246, 255);
  border-radius: 6px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.indthree {
  height: 75px;
  display: flex;
  flex-direction: row;
  padding: 0 5px 5px 5px;
}

.indthreeo {
  margin-right: 10px;
  width: 50%;
  border-radius: 6px;
  color: rgba(128, 5, 184, 0.784);
  background-color: rgb(224, 204, 241);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.indthreet {
  width: 50%;
  color: rgb(154, 52, 18);
  border-radius: 6px;
  background-color: rgb(255, 247, 237);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.gradechart {
  height: 250px;
  width: 45%;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  margin: 10px;
  margin-top: 30px;
  border-radius: 6px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.charts1, .charts2 {
  margin-top: 50px;
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  justify-content: center;
}

.chartone, .charttwo, .chartthree, .histogram {
  flex: 1 1 45%;
  min-height: 290px;
  padding: 5px;
  border-radius: 8px;
  background-color: #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}
</style>
