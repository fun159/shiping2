<template>
  <div class="tables-container">
    <div class="tables-wrapper">
      <div class="tables">
        <el-table 
          :data="paginatedSortedData" 
          class="date-box custom-table compact-table"
          @sort-change="handleSortChange"
          :row-class-name="'compact-row'"
        >
          <el-table-column 
            v-for="[key, label] in Object.entries(columns)" 
            :prop="key" 
            :key="key" 
            :label="label"
            :sortable="'custom'" 
            align="center"
            :min-width="100"
          >
            <template #default="{ row, $index }">
              <!-- 添加$index作为唯一标识 -->
              <el-tooltip
                :content="row[key]"
                placement="top"
                :disabled="!tooltipStates[`${$index}-${key}`]"
              >
                <div 
                  class="compact-cell" 
                  :ref="el => setCellRef(el as HTMLDivElement | null, $index, key)" 
                  @mouseover="checkOverflow($index, key)"
                >
                  {{ row[key] }}
                </div>
              </el-tooltip>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
    <div class="pagination-wrapper">
      <div class="pagination-container">
        <el-button-group class="page-buttons">
          <el-button @click="goToPage('first')" :disabled="currentPage === 1">首页</el-button>
          <el-button @click="goToPage('prev')" :disabled="currentPage === 1">上一页</el-button>
          <span class="page-info">
            第 {{ currentPage }} 页 / 共 {{ pageCount }} 页
          </span>
          <el-button @click="goToPage('next')"
            :disabled="currentPage === pageCount">下一页</el-button>
        </el-button-group>
        <div class="page-jumper">
          <el-input v-model="inputPage" type="number" :min="1" :max="pageCount"
            style="width: 80px; margin: 0 8px" @change="goToPage(inputPage)" />
          <el-button @click="goToPage(inputPage)">跳转</el-button>
          <el-button type="primary" @click="exportToExcel">导出Excel</el-button>
        </div>
        <div class="page-size-selector">
          <span>每页显示：</span>
          <el-select v-model="pageSize" @change="changePageSize" style="width: 100px">
            <el-option label="10 条" :value="10" />
            <el-option label="20 条" :value="20" />
            <el-option label="50 条" :value="50" />
            <el-option label="100 条" :value="100" />
          </el-select>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, reactive, watch, defineProps, defineEmits } from 'vue';
import * as XLSX from 'xlsx';
import { ElMessage } from 'element-plus';

interface DataTableProps {
  columns: Record<string, string>;
  tableData: any[];
  exportFileName?: string;
}

const props = withDefaults(defineProps<DataTableProps>(), {
  exportFileName: '表格数据'
});

const emit = defineEmits(['sort-change']);

// 分页状态
const currentPage = ref(1);
const pageSize = ref(10);
const inputPage = ref(1);

// 排序状态
const sortState = reactive({
  key: '',
  order: '' as 'ascending' | 'descending' | ''
});

// 计算总页数
const pageCount = computed(() => Math.ceil(props.tableData.length / pageSize.value));

// 排序后的数据
const sortedData = computed(() => {
  if (!sortState.key || !sortState.order) return [...props.tableData];

  return [...props.tableData].sort((a, b) => {
    let valA = a[sortState.key];
    let valB = b[sortState.key];

    // 特殊处理百分比
    if (typeof valA === 'string' && valA.includes('%')) {
      valA = parseFloat(valA.replace('%', ''));
      valB = parseFloat(valB.replace('%', ''));
    }

    // 数字比较
    const comparison = valA > valB ? 1 : -1;
    return sortState.order === 'ascending' ? comparison : -comparison;
  });
});

// 分页+排序后的数据
const paginatedSortedData = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value;
  return sortedData.value.slice(start, start + pageSize.value);
});

// 分页导航方法
function goToPage(typeOrPage: string | number) {
  let targetPage: number;
  
  // 处理字符串类型参数
  if (typeof typeOrPage === 'string') {
    // 如果是指令字符串（first, prev, next）
    switch (typeOrPage) {
      case 'first': 
        targetPage = 1;
        break;
      case 'prev':
        targetPage = Math.max(1, currentPage.value - 1);
        break;
      case 'next':
        targetPage = Math.min(pageCount.value, currentPage.value + 1);
        break;
      default:
        // 尝试将字符串转换为数字
        const parsed = parseFloat(typeOrPage);
        targetPage = isNaN(parsed) ? currentPage.value : parsed;
    }
  } 
  // 处理数字类型参数
  else {
    targetPage = typeOrPage;
  }
  
  // 确保页码在有效范围内
  if (targetPage < 1) targetPage = 1;
  if (targetPage > pageCount.value) targetPage = pageCount.value;
  
  // 更新状态
  currentPage.value = targetPage;
  inputPage.value = targetPage;
}

// 修改每页条数
function changePageSize(size: number) {
  pageSize.value = size;
  currentPage.value = 1;
  inputPage.value = 1;
  scrollToTop();
}

// 处理排序变化
function handleSortChange({ prop, order }: { prop: string; order: 'ascending' | 'descending' | '' }) {
  sortState.key = prop;
  sortState.order = order;
  currentPage.value = 1;
  inputPage.value = 1;
  emit('sort-change', { prop, order });
  scrollToTop();
}

// 滚动到表格顶部
function scrollToTop() {
  const tableElement = document.querySelector('.tables-container');
  if (tableElement) {
    tableElement.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

// 导出Excel
function exportToExcel() {
  if (paginatedSortedData.value.length === 0) {
    ElMessage({
      message: "没有可导出的数据",
      type: 'warning',
      duration: 3000
    });
    return;
  }

  try {
    // 1. 准备表头（中文）
    const headers = Object.values(props.columns);

    // 2. 将数据转换为二维数组（匹配表头顺序）
    const rows = props.tableData.map(item => {
      return Object.keys(props.columns).map(key => item[key]);
    });

    // 3. 合并表头和数据
    const worksheetData = [headers, ...rows];

    // 4. 创建工作表
    const workbook = XLSX.utils.book_new();
    const worksheet = XLSX.utils.aoa_to_sheet(worksheetData);

    // 5. 设置列宽（可选）
    const colWidths = Object.keys(props.columns).map(() => ({ wch: 20 }));
    worksheet['!cols'] = colWidths;

    // 6. 生成文件
    XLSX.utils.book_append_sheet(workbook, worksheet, "Sheet1");
    XLSX.writeFile(workbook, `${props.exportFileName}.xlsx`);
    
    ElMessage({
      message: "导出成功",
      type: 'success',
      duration: 2000
    });
  } catch (error) {
    console.error("导出失败:", error);
    ElMessage({
      message: "导出失败",
      type: 'error',
      duration: 3000
    });
  }
}


// 数据变化时重置分页状态
watch(() => props.tableData, () => {
  currentPage.value = 1;
  inputPage.value = 1;
  sortState.key = '';
  sortState.order = '';
});

// 声明ref类型
type CellElement = HTMLDivElement | null;
type CellRefs = Record<string, CellElement>;

const tooltipStates = ref<Record<string, boolean>>({});
const cellRefs = ref<CellRefs>({});

// 设置单元格引用
function setCellRef(el: CellElement, index: number, key: string) {
  if (!el) return;
  const refKey = `${index}-${key}`;
  cellRefs.value[refKey] = el;
  checkOverflow(index, key);
}

function checkOverflow(index: number, key: string) {
  const refKey = `${index}-${key}`;
  const element = cellRefs.value[refKey];
  
  if (!element) {
    tooltipStates.value[refKey] = false;
    return;
  }
  
  // 检查内容是否溢出
  tooltipStates.value[refKey] = (
    element.scrollWidth > element.clientWidth ||
    element.scrollHeight > element.clientHeight
  );
}

// 创建防抖函数用于优化性能
let resizeTimer: ReturnType<typeof setTimeout>;
function debounceResizeCheck() {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(() => {
    Object.keys(cellRefs.value).forEach(refKey => {
      const [index, key] = refKey.split('-');
      checkOverflow(parseInt(index), key);
    });
  }, 200);
}

// 每当数据变化时重新检查溢出
watch(paginatedSortedData, () => {
  Object.keys(cellRefs.value).forEach(refKey => {
    const [index, key] = refKey.split('-');
    checkOverflow(parseInt(index), key);
  });
});

// // 响应窗口大小变化
// onMounted(() => {
//   window.addEventListener('resize', () => {
//     Object.keys(cellRefs.value).forEach(refKey => {
//       const [index, key] = refKey.split('-');
//       checkOverflow(parseInt(index), key);
//     });
//   });
// });


</script>

<style scoped>
.tables-container {
  width: 100%;
}

.tables-wrapper {
  overflow-x: auto; /* 关键：添加横向滚动 */
}

.tables {
  min-width: 10%;
  width: auto;
  display: inline-block; /* 确保表格能撑开 */
}

.date-box.custom-table {
  overflow: hidden;
  width: auto;
}

/* 表格紧凑样式 */
.compact-table ::v-deep .el-table__row.compact-row > td {
  padding: 4px 0;
  height: 42px;
}

/* 单元格文本样式 */
.compact-cell {
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  box-sizing: border-box;
  line-height: 1.4;
  width: 100%;
}

/* 表头样式 */
.compact-table ::v-deep .el-table__header th {
  padding: 8px 0;
  font-size: 12px;
  height: 36px;
}

/* 覆盖Element Plus默认表格样式 */
.date-box.custom-table ::v-deep .el-table__header th {
  background-color: rgb(239, 246, 255);
  color: #333;
  font-weight: 600;
  border-bottom: 1px solid #dfe6ec;
  min-width: 80px;
  max-width: 150px;
}

.date-box.custom-table ::v-deep .el-table__body .el-table__cell {
  min-width: 80px; /* 最小宽度 */
  max-width: 150px; /* 最大宽度 */
}

/* 保留行间横线 */
.date-box.custom-table ::v-deep .el-table__row > td {
  border-bottom: 1px solid #EBEEF5;
}

/* 最后一行底部边框 */
.date-box.custom-table ::v-deep .el-table__body tr:last-child td {
  border-bottom: none;
}

.pagination-wrapper {
  margin: 20px 0;
  padding: 16px;
  background: #f8fafc;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.pagination-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.page-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.page-buttons .el-button {
  padding: 8px 16px;
  border-radius: 6px;
  transition: all 0.3s;
  font-size: 12px;
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
}

.page-info {
  padding: 0 12px;
  color: #606266;
  font-size: 12px;
}

.page-jumper {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.page-jumper .el-button {
  margin-left: 0;
  font-size: 12px;
  padding: 8px 12px;
}

.page-size-selector {
  display: flex;
  align-items: center;
  gap: 8px;
}

.page-size-selector span {
  white-space: nowrap;
  color: #606266;
  font-size: 12px;
}

/* Tooltip 样式 */
.el-tooltip__popper {
  max-width: 150px;
  word-break: break-all;
  font-size: 12px;
}

/* 增加滚动条样式 */
.tables-wrapper::-webkit-scrollbar {
  height: 8px;
}

.tables-wrapper::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

.tables-wrapper::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

.tables-wrapper::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 响应式调整 */
@media (max-width: 992px) {
  .pagination-container {
    flex-direction: column;
    align-items: stretch;
  }
  
  .page-jumper {
    justify-content: center;
  }
  
  .page-size-selector {
    justify-content: center;
  }
  
  .page-buttons {
    justify-content: center;
    width: 100%;
  }
}
</style>