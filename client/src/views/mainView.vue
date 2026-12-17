<template>
  <div class="dashboard-container">
    <!-- 顶部导航栏 -->
    <div class="header">
      <div class="school-name">GCU-课堂视频行为分析系统</div>
      <div class="header-right">
        <div class="week-selector">
          <!-- <span class="week-label">选择周次：</span>
          <select class="week-select" v-model="selectedWeek">
            <option v-for="week in weekOptions" :key="week.value" :value="week.value">{{ week.label }}</option>
          </select> -->
        </div>
        <button class="exit-button" @click="exitFullscreen">详细数据页</button>
        <!-- 数据刷新状态指示器 -->
        <div class="refresh-status" :class="{ refreshing: isRefreshing }">
          <i class="fas" :class="isRefreshing ? 'fa-sync fa-spin' : 'fa-check'"></i>
          <!-- <span>{{ isRefreshing ? '数据更新中...' : `上次更新: ${lastRefreshTime}` }}</span> -->
        </div>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 左侧面板 -->
      <div class="left-panel">
        <!-- 学校情况 -->
        <div class="panel-section">
          <div class="panel-title1">📊 学校情况</div>
          <div class="stats-grid">
            <div v-for="stat in schoolStats" :key="stat.id" class="stat-card">
              <div class="stat-value">{{ stat.value }}</div>
              <div class="stat-name">{{ stat.name }}</div>
            </div>
          </div>
        </div>

        <!-- 出勤表现 -->
        <div class="panel-section2">
          <div class="panel-title2">👥 出勤表现</div>
          <div class="attendance-stats">
            <div class="attendance-row">
              <div class="metric">
                <div class="metric-value">{{ attendanceRate }}%</div>
                <div class="metric-name">整体出勤率</div>
              </div>
              <div class="metric">
                <div class="metric-value">{{ highAttendanceRate }}%</div>
                <div class="metric-name">高出勤率占比</div>
              </div>
            </div>

            <div class="top-list">
              <div class="result-title">学院出勤 TOP3</div>
              <div class="ranking">
                <div v-for="(item, index) in attendanceTop3" :key="index" class="ranking-item">
                  <div class="rank-index">
                    <div class="rank-number">{{ index + 1 }}</div>
                  </div>
                  <div class="rank-name">{{ item.name }}</div>
                  <div class="rank-bar">
                    <div class="bar-fill" :style="{ width: `${item.rate * 100}%`, backgroundColor: barColors[index] }">
                    </div>
                  </div>
                  <div class="rank-value">{{ (item.rate * 100).toFixed(1) }}%</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 中间面板 -->
      <div class="middle-panel">
        <div class="panel-title3">📈 课堂活跃度</div>

        <!-- 活跃度指标 -->
        <div class="engagement-stats">
          <div v-for="metric in engagementMetrics" :key="metric.id" class="engagement-metric">
            <div class="metric-circle" :style="{ backgroundColor: metric.color }">
              <span>{{ metric.value }}%</span>
            </div>
            <div class="metric-label">{{ metric.name }}</div>
          </div>
        </div>

        <!-- 图表区域 -->
        <div class="charts-container">
          <!-- 热力图 -->
          <div class="chart-box">
            <div class="chart-title">各学院课堂活跃热力图</div>
            <div ref="heatmapChart" class="chart"></div>
          </div>

          <!-- 柱状图 -->
          <div class="chart-box">
            <div class="chart-title">按节次分布活跃度</div>
            <div ref="barChart" class="chart"></div>
          </div>

          <!-- 折线图 -->
          <div class="chart-box">
            <div class="chart-title">按周分布活跃度趋势</div>
            <div ref="lineChart" class="chart"></div>
          </div>

          <!-- 饼图 -->
          <div class="chart-box">
            <div class="chart-title">专注度分布比例</div>
            <div ref="pieChart" class="chart"></div>
          </div>
        </div>
      </div>

      <!-- 右侧面板 -->
      <div class="right-panel">
        <div class="panel-title4">📹 示范课堂</div>

 <!-- 视频预览 -->
  <div class="video-preview">
    <div class="video-container">
      <video 
        ref="videoRef" 
        id="main-video" 
        controls 
        style="width: 100%;" 
        autoplay
        @ended="playNextVideo"
        :src="video_src + currentVideo"
        type="video/mp4">
      </video>
    </div>
  </div>
  
  <!-- 视频课程信息 -->
  <div class="analysis-results">
    <div class="result-title">示范课程信息</div>
    <div class="metrics-grid">
      <div v-for="metric in currentVideoInfo" :key="metric.id" class="metric-item">
        <div class="metric-label">{{ metric.name }}</div>
        <div class="metric-value">{{ metric.value }}</div>
      </div>
    </div>
  </div>
  
 
        <!-- 分析结果 -->
        <div class="analysis-results">
          <div class="result-title">分析指标</div>
          <div class="metrics-grid">
            <div v-for="metric in realTimeMetrics" :key="metric.id" class="metric-item">
              <div class="metric-label">{{ metric.name }}</div>
              <div class="metric-value">{{ metric.value }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted, onBeforeUnmount } from 'vue';
import * as echarts from 'echarts';
import { useRouter } from 'vue-router'
import axios from 'axios';
import config from '../../config';

const router = useRouter()

const exitFullscreen = () => {
  router.push({ name: 'data' })
}

// 解决日期类型问题
const courseDate = ref(formatDate(new Date()));
const courseTime = ref(formatTime(new Date()));

// 格式化日期为YYYY-MM-DD
function formatDate(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

// 格式化时间为HH:MM
function formatTime(date: Date): string {
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  return `${hours}:${minutes}`;
}

// 自动刷新相关变量
const refreshInterval = 30 * 60 * 1000; // 30分钟(毫秒)
const refreshTimer = ref<NodeJS.Timeout | null>(null);
const isRefreshing = ref(false);
const lastRefreshTime = ref(formatDateTime(new Date()));

// 格式化日期时间显示
function formatDateTime(date: Date): string {
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  const seconds = String(date.getSeconds()).padStart(2, '0');
  return `${hours}:${minutes}:${seconds}`;
}

// 其他响应式变量
const selectedWeek = ref(100);
const weekOptions = ref([
  { label: '第1周', value: 1 },
  { label: '第2周', value: 2 },
  { label: '第3周', value: 3 },
  { label: '第4周', value: 4 },
  { label: '第5周', value: 5 },
  { label: '第6周', value: 6 },
  { label: '第7周', value: 7 },
  { label: '第8周', value: 8 },
  { label: '第9周', value: 9 },
  { label: '第10周', value: 10 },
  { label: '第11周', value: 11 },
  { label: '第12周', value: 12 },
  { label: '第13周', value: 13 },
  { label: '第14周', value: 14 },
  { label: '第15周', value: 15 },
  { label: '第16周', value: 16 },
  { label: '第17周', value: 17 },
  { label: '第18周', value: 18 },
  { label: '全部', value: 100 }
]);

let offer_courses = 0;
let total_analyzed_course = 0;
let total_course = 0;
let total_class = 0;
let total_teacher = 0;
// 学校情况指标数据
const schoolStats = ref([
  { id: 1, name: '开设课程数', value: 0 },
  { id: 2, name: '班级数量', value: 0 },
  { id: 3, name: '分析课程数', value: 0 },
  { id: 4, name: '总课程节数', value: 0 },
  { id: 5, name: '教师数量', value: 0 },
]);
// 更新学校情况指标数据的函数
function updateSchoolStats() {
  schoolStats.value[0].value = offer_courses;
  schoolStats.value[1].value = total_class;
  schoolStats.value[2].value = total_analyzed_course;
  schoolStats.value[3].value = total_course;
  schoolStats.value[4].value = total_teacher;
}

// 出勤数据
const attendanceRate = ref(0.0);       // 整体的
const highAttendanceRate = ref(0.0);   // 高出勤占比
const barColors = ['#1890ff', '#52c41a', '#faad14'];
const attendanceTop3 = ref([
  { name: '土木工程学院', rate: 1 },
  { name: '汽车与交通工程学院', rate: 1 },
  { name: '经济学院', rate: 1 },
]);
// 处理API数据并更新 attendanceTop3
function updateAttendanceTop3(apiData: { [x: string]: { attendance_rate: number; }; }) {
  // 转换为数组并处理
  const attendanceList = Object.keys(apiData).map(college => ({
    name: college,
    rate: parseFloat((apiData[college].attendance_rate / 100).toFixed(3))
  }));
  // 按出勤率降序排序
  attendanceList.sort((a, b) => b.rate - a.rate);
  attendanceTop3.value = attendanceList.slice(0, 3);
}

// 课堂活跃度数据
const engagementMetrics = ref([
  { id: 1, name: '平均抬头率', value: 76, color: '#1890ff' },
  { id: 2, name: '平均前三排入座率', value: 64, color: '#52c41a' },
  { id: 3, name: '高专注课程占比', value: 32, color: '#faad14' }
]);

// 图表引用
const heatmapChart = ref<HTMLElement | null>(null);
const barChart = ref<HTMLElement | null>(null);
const lineChart = ref<HTMLElement | null>(null);
const pieChart = ref<HTMLElement | null>(null);

// 实时课程分析数据
const courseSearch = ref('');
const currentCourse = ref({ name: '高等数学（上）', teacher: '张教授', class: '信息工程2101班' });
const realTimeMetrics = ref([
  { id: 1, name: '抬头率', value: '85%' },
  { id: 2, name: '出勤数', value: '43' },
  { id: 3, name: '前排率', value: '62.5%' },
  { id: 4, name: '互动数', value: '5' },
  { id: 5, name: '板书占比', value: '30%' },
  { id: 6, name: '固定讲台占比', value: '30%' }
]);
// 课堂活跃度数据
const videoInfo = ref([
  { id: 1, name: '日期', value: "5月11日", color: '#1890ff' },
  { id: 2, name: '教室', value: "A5-105", color: '#52c41a' },
  { id: 3, name: '时间', value: "第3节", color: '#faad14' },
  { id: 3, name: '教师', value: "陈昌华", color: '#faad14' }
]);

// 各图数据
let colleges = ref(['机电学院', '信息学院', '管理学院', '建筑学院', '外语学院', '经济学院']);
let weeks = ref([]);
let heatmapData = ref([]);
let heatmapDataMin = ref(60);
let heatmapDataMax = ref(100);
let chart = ref(null);
let barkeys = ref(['1节', '2节', '3节', '4节', '5节', '6节', '7节', '8节']);
let barvalues = ref<number[]>([]);
let pieData = [{ value: 32.7, name: '高专注度(>80%)' },
{ value: 45.2, name: '中等专注度(40-80%)' },
{ value: 22.1, name: '低专注度(<40%)' }
]
let lineWeeks = ref([]);
let lineThreeRowValues = ref([]);
let lineHeadUpValues = ref([]);

const dataFetch = async (week: number) => {
  try {
    isRefreshing.value = true; // 标记数据刷新中
    const baseURL = config.apiBaseURL;

    const [res] = await Promise.all([
      axios.get(`${baseURL}/home/big_Screen_data?week=${week}`),
    ]);

    // 学校情况
    offer_courses = res.data.data.offer_courses;
    total_class = res.data.data.total_class;
    total_teacher = res.data.data.total_teacher;
    total_analyzed_course = res.data.data.number_of_courses_analyzed;
    total_course = res.data.data.total_course;

    attendanceRate.value = res.data.data.overall_attendance.overall_attendance;
    highAttendanceRate.value = res.data.data.overall_attendance.proportion;

    engagementMetrics.value[0].value = Math.round(res.data.data.head_up_rate);
    engagementMetrics.value[1].value = Math.round(res.data.data.avg_three_front_rate);
    engagementMetrics.value[2].value = Math.round(res.data.data.high_head_up_rate);

    colleges = res.data.data.classroom_Heatmap_of_colleges.colleges;
    heatmapData = res.data.data.classroom_Heatmap_of_colleges.heatmapData;
    weeks = res.data.data.classroom_Heatmap_of_colleges.weeks;
    heatmapDataMin = res.data.data.classroom_Heatmap_of_colleges.colorScale.min;
    heatmapDataMax = res.data.data.classroom_Heatmap_of_colleges.colorScale.max;
    barkeys = res.data.data.avg_head_up_rate.keys;
    barvalues = res.data.data.avg_head_up_rate.values;
    pieData = res.data.data.focus_proportion;

    lineWeeks = res.data.data.week_three_front_rate.weeks;
    lineThreeRowValues = res.data.data.week_three_front_rate.values;
    lineHeadUpValues = res.data.data.week_head_up_rate.values;

    // 初始化图表和更新统计
    initCharts();
    updateSchoolStats();
    updateAttendanceTop3(res.data.data.college_avg_attendance_rate);

    // 更新最后刷新时间
    lastRefreshTime.value = formatDateTime(new Date());

  } catch (error) {
    console.log("数据错误");
  } finally {
    isRefreshing.value = false; // 结束数据刷新状态
  }
};

// 视频数据接口 - 根据后端API响应调整
interface VideoInfo {
  video_name: string;
  class_time: string;
  class_location: string;
  class_period: string;
  teacher_name: string;
}

// 视频源URL
const video_src = ref('');
const video_list = ref<VideoInfo[]>([]);
const videoRef = ref<HTMLVideoElement | null>(null);
const hasVideoData = ref(false);

// 视频相关响应式变量
const currentVideo = ref(''); // 当前播放的视频文件名
const currentVideoIndex = ref(0); // 当前视频在列表中的索引
const autoPlayNext = ref(true); // 是否自动播放下一个

// 计算属性
const hasNextVideo = computed(() => {
  return currentVideoIndex.value < video_list.value.length - 1;
});

const hasPreviousVideo = computed(() => {
  return currentVideoIndex.value > 0;
});

// 当前视频的详细信息
const currentVideoInfo = computed(() => {
  if (!currentVideo.value || video_list.value.length === 0) return [];
  
  const video = video_list.value.find(v => v.video_name === currentVideo.value);
  
  if (!video) return [];
  
  return [
    { id: 1, name: '日期', value: video.class_time },
    { id: 2, name: '教室', value: video.class_location },
    { id: 3, name: '时间', value: video.class_period },
    { id: 4, name: '教师', value: video.teacher_name }
  ];
});

// 播放下一个视频
const playNextVideo = async () => {
  if (!hasNextVideo.value) {
    console.log('已是最后一个视频');
    return;
  }
  
  try {
    const nextIndex = currentVideoIndex.value + 1;
    const nextVideo = video_list.value[nextIndex];
    
    currentVideo.value = nextVideo.video_name;
    currentVideoIndex.value = nextIndex;
    
    // 确保视频重新加载
    nextTick(() => {
      if (videoRef.value) {
        videoRef.value.load();
        videoRef.value.play().catch(e => {
          console.log('自动播放被阻止:', e);
        });
      }
    });
    
  } catch (error) {
    console.error('播放下一个视频失败:', error);
  }
};

// 播放上一个视频
const playPreviousVideo = () => {
  if (!hasPreviousVideo.value) {
    console.log('已是第一个视频');
    return;
  }
  
  const prevIndex = currentVideoIndex.value - 1;
  const prevVideo = video_list.value[prevIndex];
  currentVideo.value = prevVideo.video_name;
  currentVideoIndex.value = prevIndex;
  
  // 确保视频重新加载
  nextTick(() => {
    if (videoRef.value) {
      videoRef.value.load();
      videoRef.value.play().catch(e => {
        console.log('自动播放被阻止:', e);
      });
    }
  });
};

// 获取视频数据的函数
const fetchVideoData = async () => {
  const baseURL = config.apiBaseURL;
  try {
    const response = await axios.get(`${baseURL}/video/video_list`);
    
    // 检查响应格式
    if (response.data && response.data.code === "200" && Array.isArray(response.data.data)) {
      video_list.value = response.data.data;

      if (video_list.value.length > 0) {
        video_src.value = config.apiBaseURL + '/video/';
        
        // 设置第一个视频为当前视频
        const firstVideo = video_list.value[0];
        currentVideo.value = firstVideo.video_name;
        currentVideoIndex.value = 0;
        hasVideoData.value = true;

        console.log('视频数据加载成功:', video_list.value);
        
        // 如果有视频元素引用，初始加载视频
        if (videoRef.value) {
          videoRef.value.load();
        }
      } else {
        console.log('视频列表为空');
      }
    } else {
      console.error('API响应格式不正确:', response.data);
    }
  } catch (error) {
    console.error('获取视频列表失败:', error);
  }
};

// 监听当前视频变化，确保视频重新加载
watch(currentVideo, (newVal) => {
  if (newVal) {
    nextTick(() => {
      if (videoRef.value) {
        videoRef.value.load();
      }
    });
  }
});

// 监听视频结束事件，自动播放下一个
const onVideoEnded = () => {
  if (autoPlayNext.value) {
    playNextVideo();
  }
};

// 搜索课程
const searchCourse = () => {
  if (courseSearch.value) {
    currentCourse.value = {
      name: courseSearch.value,
      teacher: '李教授',
      class: '计算机科学与技术2103班'
    }
  }
};

// 初始化所有图表
const initCharts = async () => {
  // 确保所有图表容器都存在
  if (!heatmapChart.value || !barChart.value || !lineChart.value || !pieChart.value) {
    console.warn('Chart containers not ready, retrying...');
    setTimeout(initCharts, 100); // 100ms后重试
    return;
  }

  // 清除现有图表实例
  echarts.getInstanceByDom(heatmapChart.value)?.dispose();
  echarts.getInstanceByDom(barChart.value)?.dispose();
  echarts.getInstanceByDom(lineChart.value)?.dispose();
  echarts.getInstanceByDom(pieChart.value)?.dispose();

  // 热力图
  const heatmap = echarts.init(heatmapChart.value as HTMLElement);
  heatmap.setOption({
    tooltip: {
      position: 'top'
    },
    grid: {
      left: '1%',
      right: '1%',
      top: '5%',
      height: '95%',
      containLabel: true // 保证标签不会被裁剪
    },
    xAxis: {
      type: 'category',
      data: ['周一', '周二', '周三', '周四', '周五'],
      splitArea: {
        show: true
      },
      axisLine: {
        lineStyle: {
          color: '#0050b3'
        }
      },
      axisLabel: {
        color: '#0050b3',
        rotate: 0,
        fontSize: 12
      }
    },
    yAxis: {
      type: 'category',
      data: colleges,
      splitArea: {
        show: true
      },
      axisLine: {
        lineStyle: {
          color: '#0050b3'
        }
      },
      axisLabel: {
        color: '#0050b3',
        margin: 20,
        interval: 0,
      }
    },
    visualMap: {
      show: false,
      min: heatmapDataMin,
      max: heatmapDataMax,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: '1%',
      textStyle: {
        color: '#888888'
      },
      inRange: {
        color: [
          '#FFE5E5', // 极浅红（几乎白色）
          '#FFB3B3', // 浅粉红
          '#FF8080', // 浅红
          '#FF4D4D', // 明亮红
          '#FF0000', // 正红
          '#CC0000', // 深红
          '#800000' // 极深红（接近暗红）
        ]
      }
    },
    series: [{
      name: '活跃度',
      type: 'heatmap',
      data: heatmapData,
      emphasis: {
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#FFB3B3' },
            { offset: 1, color: '#CC0000' }
          ])
        }
      }
    }]
  });


  // 柱状图 - 按节次分布
  const barChartInstance = echarts.init(barChart.value as HTMLElement);
  barChartInstance.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    grid: {
      left: '8%',
      right: '8%',
      bottom: '8%',
      top: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['1节', '2节', '3节', '4节', '5节', '6节', '7节', '8节'],
      axisLine: {
        lineStyle: {
          color: '#0050b3'
        }
      },
      axisLabel: {
        color: '#0050b3',
        interval: 0,
        rotate: 0
      }
    },
    yAxis: {
      type: 'value',
      name: '活跃度 (%)',
      nameTextStyle: {
        color: '#0050b3'
      },
      axisLine: {
        lineStyle: {
          color: '#0050b3'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#0050b3'
        }
      },
      axisLabel: {
        color: '#0050b3'
      },
    },
    series: [{
      name: '活跃度',
      type: 'bar',
      barWidth: '50%',
      data: barvalues,
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#165DFF' },
          { offset: 0.4, color: '#0F4CBE' },
          { offset: 0.7, color: '#0A3A8C' },
          { offset: 1, color: '#0A2463' }
        ])
      }
    }]
  });


  // 折线图 - 按周分布
  const lineChartInstance = echarts.init(lineChart.value as HTMLElement);
  lineChartInstance.setOption({
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['平均抬头率', '前排入座率'],
      textStyle: {
        color: ['#4D8FFF', '#228B22']
      },
      right: '5%',
      top: '3%'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: lineWeeks,
      axisLine: {
        lineStyle: {
          color: '#0050b3'
        }
      },
      axisLabel: {
        color: '#0050b3'
      }
    },
    yAxis: {
      type: 'value',
      name: '百分比 (%)',
      nameTextStyle: {
        color: '#0050b3'
      },
      axisLine: {
        lineStyle: {
          color: '#0050b3'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#1a2a4d'
        }
      },
      axisLabel: {
        color: '#0050b3'
      }
    },
    series: [
      {
        name: '平均抬头率',
        type: 'line',
        data: lineHeadUpValues,
        smooth: true,
        lineStyle: {
          width: 4,
          color: '#0050b3 '
        },
        symbol: 'circle',
        symbolSize: 10,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#165DFF' },
            { offset: 1, color: '#4D8FFF' }
          ])
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(77, 160, 255, 0.8)' },
            { offset: 1, color: 'rgba(77, 160, 255, 0.3)' }
          ])
        }
      },
      {
        name: '前排入座率',
        type: 'line',
        data: lineThreeRowValues,
        smooth: true,
        lineStyle: {
          width: 4,
          color: '#189000'
        },
        symbol: 'circle',
        symbolSize: 10,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#134E35' },
            { offset: 1, color: '#228B22' }
          ])
        }
      }
    ]
  });

  // 饼图 - 专注度分布
  const pieChartInstance = echarts.init(pieChart.value as HTMLElement);
  pieChartInstance.setOption({
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)',
      backgroundColor: 'rgba(255, 255, 255, 0.9)',
      textStyle: {
        color: '#333'
      }
    },
    legend: {
      orient: 'horizontal',
      bottom: 10,
      left: 'center',
      textStyle: {
        color: '#0050b3',
        fontSize: 12
      },
      itemWidth: 12,
      itemHeight: 12
    },
    series: [
      {
        name: '专注度分布',
        type: 'pie',
        radius: ['30%', '70%'],
        center: ['50%', '40%'],
        avoidLabelOverlap: false,
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold',
            color: '#333'
          }
        },
        labelLine: {
          show: false
        },
        data: pieData,
        color: [
          new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#165DFF' },
            { offset: 1, color: '#0A2463' }
          ]),
          new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#14B8A6' },
            { offset: 1, color: '#0F766E' }
          ]),
          new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#FFB3B3' },
            { offset: 1, color: '#CC0000' }
          ]),
        ]
      }
    ]
  });

  // 监听窗口变化，调整图表大小
  window.addEventListener('resize', () => {
    heatmap.resize();
    barChartInstance.resize();
    lineChartInstance.resize();
    pieChartInstance.resize();
  });
};

// 设置定时刷新
const setupAutoRefresh = () => {
  // 清除现有定时器
  if (refreshTimer.value) {
    clearInterval(refreshTimer.value);
  }

  // 设置新定时器，每30分钟刷新一次数据
  refreshTimer.value = setInterval(async () => {
    console.log('自动刷新数据...');
    await dataFetch(selectedWeek.value);
  }, refreshInterval);
};

// 监听 selectedWeek 的变化
watch(selectedWeek, (newVal) => {
  dataFetch(newVal);
})

onMounted(async () => {
  // 先获取视频数据，再获取其他数据
  await fetchVideoData();
  await dataFetch(100);
  initCharts();
  // 设置自动刷新
  setupAutoRefresh();
});

// 组件卸载时清理
onBeforeUnmount(() => {
  // 清理定时器
  if (refreshTimer.value) {
    clearInterval(refreshTimer.value);
  }

  // 清理所有图表实例
  const containers = [
    heatmapChart.value,
    barChart.value,
    lineChart.value,
    pieChart.value
  ];

  containers.forEach(dom => {
    if (dom) {
      const chart = echarts.getInstanceByDom(dom);
      chart?.dispose();
    }
  });
});
</script>

<style scoped src="@/assets/mainView.css"></style>
