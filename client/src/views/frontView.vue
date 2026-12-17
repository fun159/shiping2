<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import axios from 'axios'
import * as echarts from 'echarts';

import FilterCom from '../components/filterCom.vue';
import DataTableCom from '../components/dataTableCom.vue';
import config from '../../config.ts';

// 类型定义
interface classInfo {
  attendance: number;       // 出勤人数
  three_front_rate: string; // 前三排入座率
  class_time: string;
  classroom: string;
  course_name: string;
  date: string;
  semester: string;
  class_name: string;
  teacher: string; 
  teacher_college?: string; // 兼容可能缺失的学院字段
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
  "attendance": '出勤人数',
  "three_front_rate": '前三排入座率' 
}

const chartsValues = reactive<ChartsValues>({
  classValues: Array(8).fill(0), // 初始化8个时段数据（对应1-8节课）
  attendanceRateBins: Array(5).fill(0)
});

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

// 图表DOM引用（补充类型定义）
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

// 存储当前筛选后的数据（图表渲染依赖此数据）
const filteredData = ref<classInfo[]>([]);
// 存储当前选择的学期（用于动态计算年级）
const currentSemester = ref('');

onMounted(async () => {
  await dataFetch();
  // 初始化时用全部数据作为筛选数据，并默认取第一个学期
  if (data.data.length > 0) {
    filteredData.value = [...data.data];
    currentSemester.value = data.data[0].semester;
  }
  // 初始化图表
  barChartInit();
  linechartInit();
  histogramInit();
});

const dataFetch = async () => {
  try {
    const baseURL = config.apiBaseURL;
    const res = await axios.get(`${baseURL}/home/home_info`);
    data.data = res.data.data || [];
  } catch (error) {
    console.error("数据获取失败：", error);
    data.data = [];
  }
}

const filterComRef = ref<InstanceType<typeof FilterCom> | null>(null);

// 计算不同时段的前排率
const computeSectionWiseRate = (items: classInfo[]): number[] => {
  const sums = Array(8).fill(0)
  const counts = Array(8).fill(0)

  items.forEach(item => {
    const rate = parseFloat(item.three_front_rate.replace(/%+$/, '')) || 0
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
    course_total_number = res.data.data || 0;
  } catch (error) {
    console.error("课程总数获取失败：", error);
    course_total_number = 0;
  }
}

// 从学期字符串提取起始年份（如"2024-2025第一学期" → 2024）
const extractStartYearFromSemester = (semester: string): number => {
  const yearMatch = semester.match(/^(\d{4})-/);
  if (yearMatch && yearMatch[1]) {
    return parseInt(yearMatch[1], 10);
  }
  // 异常情况 fallback：返回当前年份
  return new Date().getFullYear();
}

// 动态计算年级平均前排率（基于当前学期生成年级：起始年+前两年）
const computeGradeAnalysis = (items: classInfo[]): { grades: string[], rates: number[] } => {
  // 1. 根据当前学期确定目标年级（如2024-2025学期 → 2022、2023、2024级）
  const startYear = extractStartYearFromSemester(currentSemester.value);
  const targetYears = [startYear - 2, startYear - 1, startYear];
  const gradeLabels = targetYears.map(year => `${year}级`);
  const yearStrings = targetYears.map(year => year.toString());

  // 2. 初始化统计容器
  const rateSums: Record<string, number> = yearStrings.reduce((acc, year) => {
    acc[year] = 0;
    return acc;
  }, {} as Record<string, number>);
  const courseCounts: Record<string, number> = yearStrings.reduce((acc, year) => {
    acc[year] = 0;
    return acc;
  }, {} as Record<string, number>);

  // 3. 解析前排率（处理异常值）
  const parseFrontRate = (rateStr: string): number => {
    const rate = parseFloat(rateStr.replace("%", ""));
    return isNaN(rate) ? 0 : rate;
  }

  // 4. 遍历数据统计各年级前排率
  items.forEach(item => {
    const classYearMatch = item.class_name.match(/^(20\d{2})/);
    if (classYearMatch && yearStrings.includes(classYearMatch[1])) {
      const year = classYearMatch[1];
      rateSums[year] += parseFrontRate(item.three_front_rate);
      courseCounts[year]++;
    }
  });

  // 5. 计算各年级平均前排率
  const averageRates = targetYears.map(year => {
    const yearStr = year.toString();
    return courseCounts[yearStr] > 0 
      ? parseFloat((rateSums[yearStr] / courseCounts[yearStr]).toFixed(2)) 
      : 0;
  });

  return { grades: gradeLabels, rates: averageRates };
}

// 计算低前排率课程占比（<30%为低前排率）
const computeHighAbsenceRate = (filtered: classInfo[]): number => {
  if (!filtered.length) return 0;

  let lowRateCount = 0;
  filtered.forEach(item => {
    const rate = parseFloat(item.three_front_rate.replace("%", "")) || 0;
    if (rate < 30) lowRateCount++;
  });

  return parseFloat(((lowRateCount / filtered.length) * 100).toFixed(2));
}

// 计算班级数量（去重处理逗号分隔的班级）
const computeClassCount = (filtered: classInfo[]): number => {
  if (!filtered.length) return 0;
  const uniqueClasses = new Set<string>();
  
  filtered.forEach(record => {
    const classes = record.class_name.split(',').map(cls => cls.trim());
    classes.forEach(cls => cls && uniqueClasses.add(cls));
  });
  
  return uniqueClasses.size;
}

// 计算总分析课程数量
const computeTotalAnalyzedCourse = (filtered: classInfo[]): number => {
  return filtered.length;
}

// 计算工作日前排率
const computeWeekdayRate = (filtered: classInfo[]): number[] => {
  const dayMap: Record<string, { sum: number; count: number }> = {
    "星期一": { sum: 0, count: 0 },
    "星期二": { sum: 0, count: 0 },
    "星期三": { sum: 0, count: 0 },
    "星期四": { sum: 0, count: 0 },
    "星期五": { sum: 0, count: 0 },
  };

  const parseRate = (rateStr: string): number => {
    const rate = parseFloat(rateStr.replace("%", ""));
    return isNaN(rate) ? 0 : rate;
  }

  filtered.forEach(row => {
    const dayMatch = row.date.match(/星期[一二三四五六日]/);
    if (dayMatch && dayMap[dayMatch[0]]) {
      dayMap[dayMatch[0]].sum += parseRate(row.three_front_rate);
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

// 计算每周平均前排率（修复版：正则提取周次+负数处理+日志）
const computeWeeklyRate = (filtered: classInfo[]): number[] => {
  console.log(`开始计算每周平均前排率，共${filtered.length}条记录`);
  
  const weeklyMap: Record<string, { sum: number; count: number }> = {};
  // 初始化第1-18周的统计容器
  for (let i = 1; i <= 18; i++) {
    weeklyMap[`第${i}周`] = { sum: 0, count: 0 };
  }

  const parseRate = (rateStr: string): number => {
    const rate = parseFloat(rateStr.replace("%", ""));
    return isNaN(rate) ? 0 : rate;
  };

  filtered.forEach((row, index) => {
    // 打印前5条记录方便调试
    if (index < 5) {
      console.log(`处理记录 ${index + 1}: 日期=${row.date}, 前排率=${row.three_front_rate}`);
    }
    
    // 正则匹配「第-数字周」或「第数字周」
    const weekMatch = row.date.match(/第(-?\d+)周/);
    
    if (weekMatch && weekMatch[1]) {
      let weekNum = parseInt(weekMatch[1], 10);
      
      // 处理非数字周次
      if (isNaN(weekNum)) {
        console.log(`从日期"${row.date}"提取到非数字周次: ${weekMatch[1]}`);
        return;
      }
      
      // 负数周转为正数
      if (weekNum < 0) {
        console.log(`将负数周次${weekNum}转为正数${Math.abs(weekNum)}`);
        weekNum = Math.abs(weekNum);
      }
      
      // 仅统计1-18周
      if (weekNum >= 1 && weekNum <= 18) {
        const weekKey = `第${weekNum}周`;
        const rate = parseRate(row.three_front_rate); // 解析前排率
        weeklyMap[weekKey].sum += rate;
        weeklyMap[weekKey].count++;
        console.log(`周次${weekNum} - 累计前排率: ${weeklyMap[weekKey].sum}, 课程数: ${weeklyMap[weekKey].count}`);
      } else {
        console.log(`周次${weekNum}超出1-18范围，已忽略`);
      }
    } else {
      console.log(`无法从日期"${row.date}"中提取周次 (格式不匹配)`);
    }
  });

  // 打印每周统计结果
  console.log("每周前排率统计结果:");
  for (let i = 1; i <= 18; i++) {
    const weekKey = `第${i}周`;
    console.log(`${weekKey}: 总前排率=${weeklyMap[weekKey].sum}, 课程数=${weeklyMap[weekKey].count}, 平均=${weeklyMap[weekKey].count ? (weeklyMap[weekKey].sum / weeklyMap[weekKey].count).toFixed(2) : 0}%`);
  }

  // 生成18周的平均前排率数组
  return Array.from({ length: 18 }, (_, index) => {
    const weekKey = `第${index + 1}周`;
    return weeklyMap[weekKey].count 
      ? parseFloat((weeklyMap[weekKey].sum / weeklyMap[weekKey].count).toFixed(2)) 
      : 0;
  });
}

// 前排率分布区间（调整为更合理的区间）
const computeAttendanceRateDistribution = (filtered: classInfo[]): number[] => {
  const bins = [0, 0, 0, 0, 0];

  filtered.forEach(item => {
    const rate = parseFloat(item.three_front_rate.replace("%", "")) || 0;
    if (rate < 30) bins[0]++;       // 低前排率（<30%）
    else if (rate < 50) bins[1]++;  // 较低前排率（30-50%）
    else if (rate < 70) bins[2]++;  // 中等前排率（50-70%）
    else if (rate < 90) bins[3]++;  // 较高前排率（70-90%）
    else bins[4]++;                 // 高前排率（≥90%）
  });

  return bins;
}

// 计算课程覆盖率
const computeCourseCoverageRate = async (filtered: classInfo[], week: string): Promise<number> => {
  await get_course_number(week);
  return course_total_number > 0 
    ? parseFloat(((filtered.length / course_total_number) * 100).toFixed(2)) 
    : 0;
}

// 更新视图数据（确保图表使用筛选后的数据）
const updateViewData = async (newFilteredData: classInfo[]) => {
  // 1. 保存当前筛选数据和当前学期
  filteredData.value = [...newFilteredData];
  if (newFilteredData.length > 0) {
    currentSemester.value = newFilteredData[0].semester;
  }

  // 2. 重置指标（无数据时）
  if (newFilteredData.length === 0) {
    indicators.averAttendanceRate = "0";
    indicators.highAbsenteeismCourcesRate = 0;
    indicators.classCoverage = 0;
    indicators.totalAbsences = 0;
    indicators.totalAnalyticalCourse = 0;
    chartsValues.classValues = Array(8).fill(0);
    chartsValues.attendanceRateBins = Array(5).fill(0);
  } else {
    // 3. 计算并更新指标
    const totalRate = newFilteredData.reduce((sum, item) => {
      return sum + (parseFloat(item.three_front_rate.replace("%", "")) || 0);
    }, 0);
    indicators.averAttendanceRate = (totalRate / newFilteredData.length).toFixed(2);
    
    indicators.highAbsenteeismCourcesRate = computeHighAbsenceRate(newFilteredData);
    
    const weekFilter = filterComRef.value?.getFilters().weekFilter || '';
    const week = weekFilter.match(/\d+/)?.[0] || '';
    indicators.classCoverage = await computeCourseCoverageRate(newFilteredData, week);
    
    indicators.totalAbsences = computeClassCount(newFilteredData);
    indicators.totalAnalyticalCourse = computeTotalAnalyzedCourse(newFilteredData);

    // 4. 更新图表数据源（使用筛选后的数据）
    chartsValues.classValues = computeSectionWiseRate(newFilteredData);
    chartsValues.attendanceRateBins = computeAttendanceRateDistribution(newFilteredData);
  }

  // 5. 重置分页和重绘图表
  pagination.currentPage = 1;
  barChartInit();
  linechartInit();
  histogramInit();
};

// 接收筛选后的数据
const handleFilterData = (newFilteredData: classInfo[]) => {
  updateViewData(newFilteredData);
};

// 柱状图初始化（使用筛选数据+动态年级）
const barChartInit = () => {
  if (!barChart.value) return;

  // 销毁旧图表避免内存泄漏
  if (myChart1 && !myChart1.isDisposed()) {
    myChart1.dispose();
  }
  myChart1 = echarts.init(barChart.value);

  // 使用筛选后的数据和动态年级
  const { grades: gradeLabels, rates: gradeData } = computeGradeAnalysis(filteredData.value);
  const mainColor = '#00BFA5';

  const option = {
    title: {
      text: '年级平均前排率',
      left: 'center',
      top: 10,
      textStyle: { color: '#333', fontSize: 18, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        return `<strong>${gradeLabels[params.dataIndex]}</strong><br/>平均前排率：${params.value}%`;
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
      axisLabel: { color: '#666', fontSize: 12 }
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
        data: gradeData,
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

// 折线图初始化（使用筛选后的数据）
const linechartInit = () => {
  if (!linecharta.value || !linechartb.value || !linechartc.value) return;

  // 不同时段前排率折线图
  const myCharta = echarts.init(linecharta.value);
  const optiona = {
    title: {
      text: "不同时段前排率",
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
      data: ["不同时段前排率"],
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
        name: "不同时段前排率",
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

  // 工作日前排率折线图
  const myChartb = echarts.init(linechartb.value);
  const weekdayData = computeWeekdayRate(filteredData.value); // 使用筛选后的数据
  const optionb = {
    title: {
      text: "工作日前排率",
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
      data: ["工作日前排率"],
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
        name: "工作日前排率",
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

  // 每周平均前排率折线图
  const myChartc = echarts.init(linechartc.value);
  const weeklyData = computeWeeklyRate(filteredData.value); // 使用筛选后的数据
  const optionc = {
    title: {
      text: "每周平均前排率",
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
      data: ["每周平均前排率"],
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
      min:10,
      max:100,
    },
    series: [
      {
        name: "每周平均前排率",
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

// 直方图初始化（使用筛选后的数据）
const histogramInit = () => {
  if (!histogramChart.value) return;

  if (myHistogram && !myHistogram.isDisposed()) {
    myHistogram.dispose();
  }
  myHistogram = echarts.init(histogramChart.value);

  const attendanceData = chartsValues.attendanceRateBins || [0, 0, 0, 0, 0];
  const attendanceLabels = ['<30%', '30-50%', '50-70%', '70-90%', '90-100%'];

  const mainColor = '#4A90E2';

  const option = {
    title: {
      text: '课程前排率分布',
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
    }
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
                    <h4>平均比例</h4>
                    <h3>{{ indicators.averAttendanceRate }}%</h3>
                  </div>
                  <div class="indtwo">
                    <div class="indtwoo">
                      <h4>低前排率课程占比</h4>
                      <p style="font-size: small;">前排率低于30%的课程</p>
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
                      <h4>班级数量</h4>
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
                :export-file-name="'前排数据'"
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
