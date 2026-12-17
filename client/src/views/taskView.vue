<template>
  <div class="dashboard-container">
    <!-- 数据卡片区域 -->
    <div class="stats-grid">
      <div class="stat-card card-blue">
        <div class="card-icon">📅</div>
        <div class="card-info">
          <div class="card-value">{{ yesterdayData?.last_analyse_date || '暂无数据' }}</div>
          <div class="card-label">当前分析的进度</div>
        </div>
      </div>
      <div class="stat-card card-green">
        <div class="card-icon">📹</div>
        <div class="card-info">
          <div class="card-value">{{ yesterdayData?.pull_video_num || 0 }}</div>
          <div class="card-label">拉取视频量（份）</div>
        </div>
      </div>
      <div class="stat-card card-purple">
        <div class="card-icon">🧪</div>
        <div class="card-info">
          <div class="card-value">{{ yesterdayData?.analyse_video_num || 0 }}</div>
          <div class="card-label">分析视频量（份）</div>
        </div>
      </div>
      <div class="stat-card card-orange">
        <div class="card-icon">📘</div>
        <div class="card-info">
          <div class="card-value">{{ yesterdayData?.analyse_course_num || 0 }}</div>
          <div class="card-label">分析课程数量（节）</div>
        </div>
      </div>
      <div class="stat-card card-grey">
        <div class="card-icon">📅</div>
        <div class="card-info">
          <div class="card-value">{{ formatDateForDisplay(new Date(Date.now() - 86400000)) }}</div>
          <div class="card-label">统计日期</div>
        </div>
      </div>
    </div>

    <!-- 视频分析进度图（每日） -->
    <section class="chart-card">
      <h2 class="chart-title">📈 视频分析进度（每日）</h2>
      <div id="videoChart" class="chart"></div>
    </section>

    <!-- 视频分析累计数量图（每周） -->
    <section class="chart-card">
      <h2 class="chart-title">📊 视频分析累计数量（每周）</h2>
      <div id="cumulativeChart" class="chart"></div>
    </section>

    <!-- 邮件发送统计图（使用模拟数据，后端暂未提供） -->
    <section class="chart-card">
      <h2 class="chart-title">📬 邮件发送统计</h2>
      <div id="emailChart" class="chart"></div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, computed } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import config from '../../config.ts';

// 类型定义 - 匹配服务端返回的数据结构
interface DailyData {
  date: string;
  pull_video_num: number;
  analyse_video_num: number;
  analyse_course_num: number;
  last_analyse_date?: string;
}

interface TaskResponse {
  code: string;
  message: string;
  data: DailyData[];
}

// 新增邮件统计类型
interface EmailData {
  stat_date: string;
  counselor_success: number;
  counselor_fail: number;
  teacher_success: number;
  teacher_fail: number;
  created_at: string;
}

interface EmailResponse {
  code: string;
  message: string;
  data: EmailData[];
}

// 响应式数据 - 从后端获取
const taskData = reactive({
  dailyData: [] as DailyData[]
})

const emailData = reactive({
  dailyData: [] as EmailData[]
})


// 前一天数据
const yesterdayData = computed(() => {
  // 获取当前日期
  const today = new Date();
  // 减去一天的毫秒数（24小时 * 60分钟 * 60秒 * 1000毫秒）
  const yesterday = new Date(today.getTime() - 24 * 60 * 60 * 1000);
  // 格式化为API需要的格式
  const yesterdayFormatted = formatDateForApi(yesterday);
  // 从每日数据中查找前一天的数据
  return taskData.dailyData.find(item => item.date === yesterdayFormatted) || null;
});

// 从后端获取数据的方法
const fetchAllData = async () => {
  try {
    const baseURL = config.apiBaseURL;

    // 请求 task_info
    const taskRes = await axios.get<TaskResponse>(`${baseURL}/task/task_info`);
    if (taskRes.data.code === '200') {
      taskData.dailyData = taskRes.data.data;
    } else {
      ElMessage.warning(`任务统计异常: ${taskRes.data.message}`);
    }

    // 请求 email_info
    const emailRes = await axios.get<EmailResponse>(`${baseURL}/task/email_info`);
    if (emailRes.data.code === '200') {
      emailData.dailyData = emailRes.data.data;
    } else {
      ElMessage.warning(`邮件统计异常: ${emailRes.data.message}`);
    }

    ElMessage.success('全部数据加载成功');
    // 数据加载完成后初始化图表
    initCharts();

  } catch (error) {
    console.error('数据请求失败:', error);
    ElMessage.error('数据加载失败，请稍后重试');
  }
}

// 生成最近14天的日期数组（到前一天为止，不包含今天）
const generateLast14Days = () => {
  const days: Date[] = [];
  const today = new Date();

  // 从14递减到1（共14天），对应前1天到前14天
  for (let i = 14; i >= 1; i--) {
    const date = new Date(today);
    date.setDate(today.getDate() - i);
    days.push(date);
  }

  return days;
};

// 格式化日期为 YYYY-MM-DD 格式（用于API数据匹配）
const formatDateForApi = (date: Date) => {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
};

// 格式化日期为 MM-dd 格式（用于图表显示）
const formatDateForDisplay = (date: Date) => {
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${month}-${day}`;
};

// 获取每周一的日期
const getMondaysOfWeeks = (count: number) => {
  const mondays: Date[] = [];
  const today = new Date();

  // 找到今天所在周的周一
  let currentMonday = new Date(today);
  const day = currentMonday.getDay() || 7; // 转换为周一为1，周日为7
  currentMonday.setDate(currentMonday.getDate() - (day - 1));

  // 获取过去几周的周一
  for (let i = count - 1; i >= 0; i--) {
    const monday = new Date(currentMonday);
    monday.setDate(currentMonday.getDate() - (i * 7));
    mondays.push(monday);
  }

  return mondays;
};

// 定义统一的颜色方案
const colors = {
  fetched: {
    line: '#91CC75',
    area: {
      start: 'rgba(145,204,117,0.4)',
      end: 'rgba(145,204,117,0.05)'
    }
  },
  analyzed: {
    line: '#EE6666',
    area: {
      start: 'rgba(238,102,102,0.4)',
      end: 'rgba(238,102,102,0.05)'
    }
  },
  courses: {
    line: '#5D78FF',
    area: {
      start: 'rgba(93,120,255,0.4)',
      end: 'rgba(93,120,255,0.05)'
    }
  }
};

// 初始化所有图表
const initCharts = () => {
  // 生成最近14天的日期范围
  const last14Days = generateLast14Days();

  // 准备每日图表数据，确保每个日期都有数据，没有则为0
  const dailyChartData = last14Days.map(date => {
    const dateStr = formatDateForApi(date);
    const dataItem = taskData.dailyData.find(item => item.date === dateStr);

    return {
      date,
      pull_video_num: dataItem?.pull_video_num || 0,
      analyse_video_num: dataItem?.analyse_video_num || 0,
      analyse_course_num: dataItem?.analyse_course_num || 0
    };
  });

  // 视频分析进度图（每日）
  const videoChart = echarts.init(document.getElementById('videoChart')!);

  // 准备每日图表的日期标签
  const dates = dailyChartData.map(item => formatDateForDisplay(item.date));

  videoChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#6a7985'
        }
      }
    },
    legend: {
      data: ['拉取视频', '分析视频', '分析课程数量'],
      top: '10px',
      left: 'center',
      textStyle: {
        fontSize: 14,
        fontWeight: 'bold',
        color: '#333'
      }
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
      data: dates,
      axisLine: {
        lineStyle: {
          color: '#999'
        }
      },
      axisLabel: {
        fontSize: 12,
        rotate: 30
      }
    },
    yAxis: {
      type: 'value',
      axisLine: {
        lineStyle: {
          color: '#999'
        }
      },
      splitLine: {
        lineStyle: {
          type: 'dashed',
          color: '#ddd'
        }
      },
      axisLabel: {
        fontSize: 13
      },
      min: 0  // 确保Y轴从0开始
    },
    series: [
      {
        name: '拉取视频',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          width: 3,
          color: colors.fetched.line
        },
        itemStyle: {
          color: colors.fetched.line,
          borderColor: '#fff',
          borderWidth: 4,
          shadowBlur: 10,
          shadowColor: `${colors.fetched.area.start}`
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors.fetched.area.start },
            { offset: 1, color: colors.fetched.area.end }
          ])
        },
        data: dailyChartData.map(item => item.pull_video_num)
      },
      {
        name: '分析视频',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          width: 3,
          color: colors.analyzed.line
        },
        itemStyle: {
          color: colors.analyzed.line,
          borderColor: '#fff',
          borderWidth: 4,
          shadowBlur: 10,
          shadowColor: `${colors.analyzed.area.start}`
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors.analyzed.area.start },
            { offset: 1, color: colors.analyzed.area.end }
          ])
        },
        data: dailyChartData.map(item => item.analyse_video_num)
      },
      {
        name: '分析课程数量',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          width: 3,
          color: colors.courses.line
        },
        itemStyle: {
          color: colors.courses.line,
          borderColor: '#fff',
          borderWidth: 4,
          shadowBlur: 10,
          shadowColor: `${colors.courses.area.start}`
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors.courses.area.start },
            { offset: 1, color: colors.courses.area.end }
          ])
        },
        data: dailyChartData.map(item => item.analyse_course_num)
      }
    ]
  });

  // 准备每周累计数据
  const weeksData = groupDataByWeek(taskData.dailyData);

  // 视频分析累计数量图（每周）
  const cumulativeChart = echarts.init(document.getElementById('cumulativeChart')!);

  // 计算累计数据
  let cumulativePulled = 0;
  let cumulativeAnalyzed = 0;
  let cumulativeCourses = 0;

  const weekLabels = weeksData.map(item => item.weekLabel);
  const cumulativePulledData = weeksData.map(item => {
    cumulativePulled += item.totalPulled;
    return cumulativePulled;
  });

  const cumulativeAnalyzedData = weeksData.map(item => {
    cumulativeAnalyzed += item.totalAnalyzed;
    return cumulativeAnalyzed;
  });

  const cumulativeCoursesData = weeksData.map(item => {
    cumulativeCourses += item.totalCourses;
    return cumulativeCourses;
  });

  cumulativeChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#6a7985'
        }
      },
      formatter: function (params: any) {
        let result = `${params[0].name}<br/>`;
        params.forEach((item: any) => {
          result += `${item.seriesName}: ${item.value} ${item.seriesName.includes('课程') ? '节' : '份'}<br/>`;
        });
        return result;
      }
    },
    legend: {
      data: ['拉取视频', '分析视频', '分析课程数量'],
      top: '10px',
      left: 'center',
      textStyle: {
        fontSize: 14,
        fontWeight: 'bold',
        color: '#333'
      }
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
      axisLine: {
        lineStyle: {
          color: '#999'
        }
      },
      axisLabel: {
        fontSize: 13,
        rotate: 30
      }
    },
    yAxis: {
      type: 'value',
      axisLine: {
        lineStyle: {
          color: '#999'
        }
      },
      splitLine: {
        lineStyle: {
          type: 'dashed',
          color: '#ddd'
        }
      },
      axisLabel: {
        fontSize: 13
      },
      min: 0  // 确保Y轴从0开始
    },
    series: [
      {
        name: '拉取视频',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          width: 3,
          color: colors.fetched.line
        },
        itemStyle: {
          color: colors.fetched.line,
          borderColor: '#fff',
          borderWidth: 4,
          shadowBlur: 10,
          shadowColor: `${colors.fetched.area.start}`
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors.fetched.area.start },
            { offset: 1, color: colors.fetched.area.end }
          ])
        },
        data: cumulativePulledData,
        label: {
          show: true,
          position: 'top',
          formatter: '{c} 份'
        }
      },
      {
        name: '分析视频',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          width: 3,
          color: colors.analyzed.line
        },
        itemStyle: {
          color: colors.analyzed.line,
          borderColor: '#fff',
          borderWidth: 4,
          shadowBlur: 10,
          shadowColor: `${colors.analyzed.area.start}`
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors.analyzed.area.start },
            { offset: 1, color: colors.analyzed.area.end }
          ])
        },
        data: cumulativeAnalyzedData,
        label: {
          show: true,
          position: 'top',
          formatter: '{c} 份'
        }
      },
      {
        name: '分析课程数量',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          width: 3,
          color: colors.courses.line
        },
        itemStyle: {
          color: colors.courses.line,
          borderColor: '#fff',
          borderWidth: 4,
          shadowBlur: 10,
          shadowColor: `${colors.courses.area.start}`
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors.courses.area.start },
            { offset: 1, color: colors.courses.area.end }
          ])
        },
        data: cumulativeCoursesData,
        label: {
          show: true,
          position: 'top',
          formatter: '{c} 节'
        }
      }
    ]
  });

  // 邮件发送统计图（使用模拟数据）
  const emailChart = echarts.init(document.getElementById('emailChart')!);
  emailChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(255,255,255,0.95)',
      borderColor: '#ccc',
      borderWidth: 1,
      textStyle: { color: '#333' }
    },
    legend: {
      data: ['辅导员成功', '辅导员失败', '老师成功', '老师失败'],
      top: '10px',
      itemWidth: 16,
      itemHeight: 10,
      textStyle: {
        color: '#333',
        fontSize: 13
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '5%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: emailData.dailyData.map(item => item.stat_date),
      axisLine: { lineStyle: { color: '#ccc' } },
      axisLabel: {
        color: '#333',
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#ccc' } },
      splitLine: {
        lineStyle: {
          type: 'dashed',
          color: '#eee'
        }
      },
      axisLabel: {
        color: '#333',
        fontSize: 12
      }
    },
    series: [
      {
        name: '辅导员成功',
        type: 'bar',
        stack: '邮件',
        data: emailData.dailyData.map(item => item.counselor_success),
        itemStyle: {
          borderRadius: [6, 6, 0, 0],
          shadowBlur: 6,
          shadowColor: 'rgba(0,0,0,0.1)',
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#4a90e2' },
            { offset: 1, color: '#74b9ff' }
          ])
        }
      },
      {
        name: '辅导员失败',
        type: 'bar',
        stack: '邮件',
        data: emailData.dailyData.map(item => item.counselor_fail),
        itemStyle: {
          borderRadius: [6, 6, 0, 0],
          shadowBlur: 4,
          shadowColor: 'rgba(0,0,0,0.05)',
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(74,144,226,0.4)' },
            { offset: 1, color: 'rgba(116,185,255,0.4)' }
          ])
        }
      },
      {
        name: '老师成功',
        type: 'bar',
        stack: '邮件2',
        data: emailData.dailyData.map(item => item.teacher_success),
        itemStyle: {
          borderRadius: [6, 6, 0, 0],
          shadowBlur: 6,
          shadowColor: 'rgba(0,0,0,0.1)',
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#a29bfe' },
            { offset: 1, color: '#dfe6ff' }
          ])
        }
      },
      {
        name: '老师失败',
        type: 'bar',
        stack: '邮件2',
        data: emailData.dailyData.map(item => item.teacher_fail),
        itemStyle: {
          borderRadius: [6, 6, 0, 0],
          shadowBlur: 4,
          shadowColor: 'rgba(0,0,0,0.05)',
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(162,155,254,0.4)' },
            { offset: 1, color: 'rgba(223,230,255,0.4)' }
          ])
        }
      }
    ],
    animationEasing: 'cubicOut',
    animationDuration: 800
  })

  // 响应式更新
  const handleResize = () => {
    videoChart.resize();
    cumulativeChart.resize();
    emailChart.resize();
  };

  // 监听窗口大小变化
  window.addEventListener('resize', handleResize);

  // 组件卸载时移除事件监听
  onUnmounted(() => {
    window.removeEventListener('resize', handleResize);
  });
}

// 将数据按周分组
const groupDataByWeek = (data: DailyData[]) => {
  // 获取最近4周的周一作为分组依据
  const mondays = getMondaysOfWeeks(4);

  // 创建每周的数据对象
  const weeksData = mondays.map((monday, index) => {
    const weekEnd = new Date(monday);
    weekEnd.setDate(monday.getDate() + 6); // 周日

    // 筛选出本周内的数据
    const weekData = data.filter(item => {
      const itemDate = new Date(item.date);
      return itemDate >= monday && itemDate <= weekEnd;
    });

    // 计算本周总数
    const totalPulled = weekData.reduce((sum, item) => sum + (item.pull_video_num || 0), 0);
    const totalAnalyzed = weekData.reduce((sum, item) => sum + (item.analyse_video_num || 0), 0);
    const totalCourses = weekData.reduce((sum, item) => sum + (item.analyse_course_num || 0), 0);

    return {
      weekLabel: `第${index + 1}周`,
      startDate: monday,
      endDate: weekEnd,
      totalPulled,
      totalAnalyzed,
      totalCourses,
      details: weekData
    };
  });

  return weeksData;
};

// 页面加载时获取数据
onMounted(async () => {
  await fetchAllData();
});
</script>

<style scoped>
.dashboard-container {
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: medium;
  margin-right: 11.5px;
  margin-left: 200px;
  background-color: white;
  padding: 20px;
  min-height: 100vh;
}


.stats-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin-top: 28px;
  margin-bottom: 30px;
}

.stat-card {
  flex: 1 1 220px;
  display: flex;
  padding: 20px;
  border-radius: 12px;
  color: white;
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
  align-items: center;
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.card-icon {
  font-size: 30px;
  margin-right: 14px;
}

.card-info .card-value {
  font-size: 24px;
  font-weight: 700;
}

.card-info .card-label {
  font-size: 14px;
  opacity: 0.9;
}

.chart-card {
  background: #fff;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
}

.chart {
  height: 300px;
  width: 100%;
}

.card-blue {
  background: linear-gradient(135deg, #559bff, #7db8ff);
}

.card-green {
  background: linear-gradient(135deg, #5a9eff, #82baff);
}

.card-purple {
  background: linear-gradient(135deg, #5292f2, #7baef8);
}

.card-orange {
  background: linear-gradient(135deg, #4c86de, #78a7f0);
}

.card-grey {
  background: linear-gradient(135deg, #4675c7, #7097db);
}


.chart-card,
.table-card {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.06);
  margin-bottom: 30px;
}

.chart-title {
  font-size: 20px;
  font-weight: 600;
  color: #000;
  margin-bottom: 15px;
}

.chart {
  width: 100%;
  height: 300px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .dashboard-container {
    margin-left: 0;
    margin-right: 0;
    padding: 10px;
  }

  .stats-grid {
    flex-direction: column;
  }

  .stat-card {
    width: 100%;
  }

  .chart-title {
    font-size: 18px;
  }
}
</style>
