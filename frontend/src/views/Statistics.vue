<template>
  <div v-loading="loading">
    <el-row :gutter="16">
      <el-col :span="6" v-for="item in cards" :key="item.label">
        <el-card><div class="val">{{ item.value }}</div><div class="lbl">{{ item.label }}</div></el-card>
      </el-col>
    </el-row>
    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="12">
        <el-card><div ref="subjectChart" style="height: 300px" /></el-card>
      </el-col>
      <el-col :span="12">
        <el-card><div ref="trendChart" style="height: 300px" /></el-card>
      </el-col>
    </el-row>
    <el-card style="margin-top: 16px">
      <h4>薄弱章节 Top 10</h4>
      <el-table :data="stats.weak_categories || []" size="small">
        <el-table-column prop="name" label="章节" />
        <el-table-column prop="wrong_count" label="错题数" width="100" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { nextTick, onMounted, ref } from 'vue'
import * as echarts from 'echarts'
import { getStatistics } from '@/api'

const loading = ref(true)
const stats = ref({ overview: {}, by_subject: [], daily_trend: [], weak_categories: [] })
const cards = ref([])
const subjectChart = ref(null)
const trendChart = ref(null)

onMounted(async () => {
  const { data } = await getStatistics()
  stats.value = data
  const o = data.overview
  cards.value = [
    { label: '题库总量', value: o.total_questions },
    { label: '今日练习', value: o.today_practice_count },
    { label: '总正确率', value: o.overall_accuracy + '%' },
    { label: '考试次数', value: o.total_exam_count },
  ]
  loading.value = false
  await nextTick()
  echarts.init(subjectChart.value).setOption({
    title: { text: '各科题量', left: 'center' },
    tooltip: {},
    xAxis: { type: 'category', data: data.by_subject.map((s) => s.subject_name) },
    yAxis: { type: 'value' },
    series: [{ type: 'bar', data: data.by_subject.map((s) => s.question_count) }],
  })
  echarts.init(trendChart.value).setOption({
    title: { text: '近30天练习量', left: 'center' },
    tooltip: {},
    xAxis: { type: 'category', data: data.daily_trend.map((d) => d.date.slice(5)) },
    yAxis: { type: 'value' },
    series: [{ type: 'line', data: data.daily_trend.map((d) => d.practice_count) }],
  })
})
</script>

<style scoped>
.val { font-size: 24px; font-weight: bold; color: #409eff; }
.lbl { color: #909399; }
</style>
