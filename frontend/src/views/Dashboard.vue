<template>
  <div class="dashboard">
    <el-row :gutter="16" class="stat-row">
      <el-col :xs="12" :sm="12" :md="6" v-for="item in cards" :key="item.label">
        <div class="stat-card" :class="item.tone">
          <div class="stat-icon"><el-icon :size="20"><component :is="item.icon" /></el-icon></div>
          <div class="stat-body">
            <div class="stat-value">{{ item.value }}</div>
            <div class="stat-label">{{ item.label }}</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <div class="section-head">
      <h2>快捷入口</h2>
      <p>从导入到刷题、考试与复盘，一条链路完成学习闭环</p>
    </div>

    <el-row :gutter="16">
      <el-col :xs="24" :sm="12" :md="8" v-for="link in links" :key="link.path">
        <button type="button" class="action-card" @click="$router.push(link.path)">
          <div class="action-icon"><el-icon :size="22"><component :is="link.icon" /></el-icon></div>
          <div class="action-text">
            <h3>{{ link.title }}</h3>
            <p>{{ link.desc }}</p>
          </div>
          <el-icon class="action-arrow"><ArrowRight /></el-icon>
        </button>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { getStatistics } from '@/api'

const cards = ref([
  { label: '题库总量', value: '-', icon: 'Document', tone: 'tone-teal' },
  { label: '已练习', value: '-', icon: 'EditPen', tone: 'tone-blue' },
  { label: '总正确率', value: '-', icon: 'TrendCharts', tone: 'tone-green' },
  { label: '错题数', value: '-', icon: 'Warning', tone: 'tone-amber' },
])

const links = [
  { path: '/import', title: '导入题库', desc: 'Excel 批量导入', icon: 'Upload' },
  { path: '/practice', title: '自由刷题', desc: '即时解析练习', icon: 'EditPen' },
  { path: '/exams', title: '模拟考试', desc: '限时检验', icon: 'Timer' },
  { path: '/wrong-book', title: '错题本', desc: '巩固薄弱', icon: 'Warning' },
  { path: '/questions', title: '题库管理', desc: '增删改查', icon: 'Document' },
  { path: '/statistics', title: '数据统计', desc: '学习分析', icon: 'DataAnalysis' },
]

onMounted(async () => {
  try {
    const { data } = await getStatistics()
    const o = data.overview
    cards.value = [
      { label: '题库总量', value: o.total_questions, icon: 'Document', tone: 'tone-teal' },
      { label: '已练习', value: o.practiced_questions, icon: 'EditPen', tone: 'tone-blue' },
      { label: '总正确率', value: o.overall_accuracy + '%', icon: 'TrendCharts', tone: 'tone-green' },
      { label: '错题数', value: o.wrong_book_count, icon: 'Warning', tone: 'tone-amber' },
    ]
  } catch {
    /* 首次启动无数据 */
  }
})
</script>

<style scoped>
.dashboard {
  animation: fadeIn 0.35s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

.stat-row {
  margin-bottom: 28px;
}

.stat-card {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 18px 18px 16px;
  background: var(--app-surface);
  border: 1px solid var(--app-border);
  border-radius: var(--app-radius);
  box-shadow: var(--app-shadow-sm);
  margin-bottom: 16px;
  transition: transform var(--app-transition), box-shadow var(--app-transition);
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--app-shadow-md);
}

.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.tone-teal .stat-icon { background: #ecfdf5; color: #0d9488; }
.tone-blue .stat-icon { background: #eff6ff; color: #2563eb; }
.tone-green .stat-icon { background: #f0fdf4; color: #16a34a; }
.tone-amber .stat-icon { background: #fffbeb; color: #d97706; }

.stat-value {
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--app-text);
  line-height: 1.1;
}

.stat-label {
  margin-top: 4px;
  font-size: 13px;
  color: var(--app-text-muted);
}

.section-head {
  margin-bottom: 16px;
}

.section-head h2 {
  margin: 0 0 4px;
  font-size: 16px;
  font-weight: 650;
  letter-spacing: -0.02em;
  color: var(--app-text);
}

.section-head p {
  margin: 0;
  font-size: 13px;
  color: var(--app-text-muted);
}

.action-card {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  margin-bottom: 16px;
  text-align: left;
  background: var(--app-surface);
  border: 1px solid var(--app-border);
  border-radius: var(--app-radius);
  box-shadow: var(--app-shadow-sm);
  cursor: pointer;
  transition: border-color var(--app-transition), box-shadow var(--app-transition), transform var(--app-transition);
}

.action-card:hover {
  border-color: #b8ebe4;
  box-shadow: var(--app-shadow-md);
  transform: translateY(-1px);
}

.action-card:hover .action-arrow {
  transform: translateX(3px);
  color: var(--app-accent);
}

.action-icon {
  width: 44px;
  height: 44px;
  border-radius: 11px;
  background: var(--app-accent-muted);
  color: var(--app-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.action-text h3 {
  margin: 0 0 4px;
  font-size: 15px;
  font-weight: 600;
  color: var(--app-text);
}

.action-text p {
  margin: 0;
  font-size: 12px;
  color: var(--app-text-muted);
}

.action-arrow {
  margin-left: auto;
  color: var(--app-text-muted);
  transition: transform var(--app-transition), color var(--app-transition);
}
</style>
