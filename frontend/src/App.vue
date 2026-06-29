<template>
  <el-container class="layout">
    <el-aside width="240px" class="sidebar">
      <div class="brand">
        <div class="brand-mark" aria-hidden="true">刷</div>
        <div class="brand-text">
          <div class="brand-title">本地刷题</div>
          <div class="brand-sub">专注学习与复盘</div>
        </div>
      </div>

      <el-menu
        class="nav-menu"
        :default-active="activeMenu"
        router
        background-color="transparent"
        text-color="#5a6270"
        active-text-color="#0d9488"
      >
        <el-menu-item v-for="item in navItems" :key="item.index" :index="item.index">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </el-menu-item>
      </el-menu>

      <div class="sidebar-foot">
        <span class="foot-dot" />
        数据保存在本机
      </div>
    </el-aside>

    <el-container class="main-wrap">
      <el-header class="header">
        <div class="header-left">
          <h1 class="page-title">{{ pageTitle }}</h1>
          <p class="page-desc">{{ pageDesc }}</p>
        </div>
      </el-header>
      <el-main class="main">
        <router-view v-slot="{ Component }">
          <transition name="fade-slide" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const navItems = [
  { index: '/', label: '首页', icon: 'HomeFilled' },
  { index: '/questions', label: '题库', icon: 'Document' },
  { index: '/taxonomy', label: '科目章节', icon: 'FolderOpened' },
  { index: '/practice', label: '自由刷题', icon: 'EditPen' },
  { index: '/exams', label: '模拟考试', icon: 'Timer' },
  { index: '/wrong-book', label: '错题本', icon: 'Warning' },
  { index: '/statistics', label: '统计', icon: 'DataAnalysis' },
  { index: '/settings', label: '设置', icon: 'Setting' },
]

const meta = {
  '/': { title: '学习总览', desc: '查看进度，快速进入练习与考试' },
  '/questions': { title: '题库管理', desc: '浏览、筛选、导入与维护题目' },
  '/taxonomy': { title: '科目章节', desc: '配置科目与多级章节树' },
  '/practice': { title: '自由刷题', desc: '随机练习单选、多选、判断题，即时自动判分' },
  '/exams': { title: '模拟考试', desc: '限时组卷，检验阶段性成果' },
  '/wrong-book': { title: '错题本', desc: '集中复习薄弱题目' },
  '/statistics': { title: '数据统计', desc: '正确率、趋势与薄弱章节' },
  '/settings': { title: '系统设置', desc: '配置 AI 阅卷与模型 API' },
}

const activeMenu = computed(() => {
  const p = route.path
  if (p.startsWith('/questions')) return '/questions'
  if (p.startsWith('/taxonomy')) return '/taxonomy'
  if (p.startsWith('/practice')) return '/practice'
  if (p.startsWith('/exams')) return '/exams'
  return p
})

const pageTitle = computed(() => {
  if (route.path.startsWith('/questions/new')) return '新增题目'
  if (route.path.includes('/edit')) return '编辑题目'
  if (route.path.startsWith('/practice/') && route.params.sessionId) return '刷题进行中'
  if (route.path.includes('/take')) return '考试进行中'
  if (route.path.includes('/result')) return '考试结果'
  return meta[activeMenu.value]?.title || '本地刷题软件'
})

const pageDesc = computed(() => {
  if (route.path.startsWith('/questions/new')) return '手动录入单道题目'
  if (route.path.includes('/edit')) return '修改题干、选项与解析'
  if (route.path.startsWith('/practice/') && route.params.sessionId) return '单选/多选/判断练习，提交后即时判分'
  if (route.path.includes('/take')) return '注意倒计时，交卷后自动判分'
  if (route.path.includes('/result')) return '回顾得分与错题'
  return meta[activeMenu.value]?.desc || ''
})
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: var(--app-bg);
}

.sidebar {
  display: flex;
  flex-direction: column;
  background: var(--app-sidebar);
  border-right: 1px solid var(--app-sidebar-border);
  padding: 16px 12px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 10px 20px;
  margin-bottom: 4px;
}

.brand-mark {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: linear-gradient(145deg, #14b8a6 0%, #0d9488 100%);
  color: #fff;
  font-size: 18px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(13, 148, 136, 0.28);
  flex-shrink: 0;
}

.brand-title {
  font-size: 16px;
  font-weight: 650;
  letter-spacing: -0.02em;
  color: var(--app-text);
  line-height: 1.2;
}

.brand-sub {
  font-size: 12px;
  color: var(--app-text-muted);
  margin-top: 2px;
}

.nav-menu {
  border-right: none !important;
  flex: 1;
  background: transparent !important;
}

.nav-menu :deep(.el-menu-item) {
  height: 44px;
  line-height: 44px;
  margin-bottom: 4px;
  border-radius: var(--app-radius-sm);
  font-weight: 500;
  transition: background var(--app-transition), color var(--app-transition);
}

.nav-menu :deep(.el-menu-item:hover) {
  background: var(--app-accent-muted) !important;
  color: var(--app-accent-hover) !important;
}

.nav-menu :deep(.el-menu-item.is-active) {
  background: var(--app-accent-soft) !important;
  color: var(--app-accent) !important;
  font-weight: 600;
}

.nav-menu :deep(.el-menu-item.is-active::before) {
  content: '';
  position: absolute;
  left: 0;
  top: 10px;
  bottom: 10px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--app-accent);
}

.nav-menu :deep(.el-icon) {
  font-size: 18px;
  margin-right: 4px;
}

.sidebar-foot {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 10px 4px;
  font-size: 12px;
  color: var(--app-text-muted);
}

.foot-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.2);
}

.main-wrap {
  min-width: 0;
}

.header {
  height: auto !important;
  min-height: 72px;
  padding: 20px 28px 12px !important;
  background: transparent;
  border-bottom: none;
  display: flex;
  align-items: flex-end;
}

.page-title {
  margin: 0;
  font-size: 22px;
  font-weight: 650;
  letter-spacing: -0.03em;
  color: var(--app-text);
  line-height: 1.2;
}

.page-desc {
  margin: 6px 0 0;
  font-size: 13px;
  color: var(--app-text-muted);
}

.main {
  padding: 8px 28px 32px !important;
  max-width: 1280px;
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(6px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
