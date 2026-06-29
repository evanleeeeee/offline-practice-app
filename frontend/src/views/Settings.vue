<template>
  <div class="page-panel settings-page">
    <el-card shadow="never" class="settings-card">
      <template #header>
        <div class="card-head">
          <span>AI 阅卷</span>
          <el-switch v-model="form.ai_grading_enabled" active-text="已开启" inactive-text="已关闭" />
        </div>
      </template>

      <el-alert
        type="info"
        :closable="false"
        show-icon
        class="settings-tip"
        title="开启后，模拟考试中的填空题与简答题将调用云端大模型阅卷（需联网）。自由刷题仅含客观题，始终自动判分。"
      />

      <el-alert
        type="warning"
        :closable="false"
        show-icon
        class="settings-tip"
        title="DeepSeek 配置示例"
      >
        <template #default>
          <p><strong>OpenAI 协议</strong>：API 地址填 <code>https://api.deepseek.com</code>，模型填 <code>deepseek-v4-pro</code></p>
          <p><strong>Anthropic 协议</strong>：API 地址填 <code>https://api.deepseek.com/anthropic</code>，模型填 <code>deepseek-v4-pro</code></p>
          <p class="hint-link">详见 <a href="https://api-docs.deepseek.com/zh-cn/guides/anthropic_api" target="_blank" rel="noopener">DeepSeek Anthropic API 文档</a></p>
        </template>
      </el-alert>

      <el-form :model="form" label-width="120px" class="settings-form">
        <el-form-item label="API 地址">
          <el-input
            v-model="form.ai_api_base_url"
            placeholder="https://api.deepseek.com"
          />
          <div class="field-hint">
            OpenAI 协议用 <code>https://api.deepseek.com</code>；Anthropic 协议用 <code>https://api.deepseek.com/anthropic</code>
          </div>
        </el-form-item>

        <el-form-item label="API Key">
          <el-input
            v-model="form.ai_api_key"
            type="password"
            show-password
            placeholder="sk-..."
            autocomplete="new-password"
          />
          <div v-if="loaded.ai_api_key_masked" class="field-hint">
            当前已配置：{{ loaded.ai_api_key_masked }}
          </div>
        </el-form-item>

        <el-form-item label="模型名称">
          <el-input v-model="form.ai_model" placeholder="deepseek-v4-pro" />
          <div class="field-hint">DeepSeek 推荐 <code>deepseek-v4-pro</code> 或 <code>deepseek-v4-flash</code>（小写）</div>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="saving" @click="save">保存设置</el-button>
          <el-button :loading="testing" @click="testConnection">测试连接</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getAiSettings, testAiSettings, updateAiSettings } from '@/api'

const saving = ref(false)
const testing = ref(false)
const loaded = reactive({
  ai_api_key_masked: '',
})

const form = reactive({
  ai_grading_enabled: false,
  ai_api_base_url: 'https://api.openai.com/v1',
  ai_api_key: '',
  ai_model: 'gpt-4o-mini',
})

async function load() {
  const { data } = await getAiSettings()
  form.ai_grading_enabled = data.ai_grading_enabled
  form.ai_api_base_url = data.ai_api_base_url
  form.ai_model = data.ai_model
  form.ai_api_key = data.ai_api_key_masked || ''
  loaded.ai_api_key_masked = data.ai_api_key_masked || ''
}

async function save() {
  saving.value = true
  try {
    const payload = {
      ai_grading_enabled: form.ai_grading_enabled,
      ai_api_base_url: form.ai_api_base_url,
      ai_model: form.ai_model,
    }
    if (form.ai_api_key && !form.ai_api_key.startsWith('****')) {
      payload.ai_api_key = form.ai_api_key
    }
    const { data } = await updateAiSettings(payload)
    loaded.ai_api_key_masked = data.ai_api_key_masked
    if (data.ai_api_key_masked) {
      form.ai_api_key = data.ai_api_key_masked
    }
    ElMessage.success('设置已保存')
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function testConnection() {
  testing.value = true
  try {
    if (form.ai_api_key && !form.ai_api_key.startsWith('****')) {
      await updateAiSettings({
        ai_api_base_url: form.ai_api_base_url,
        ai_api_key: form.ai_api_key,
        ai_model: form.ai_model,
      })
    }
    const { data } = await testAiSettings()
    if (data.ok) {
      ElMessage.success(data.message || '连接成功')
    } else {
      ElMessage.error(data.message || '连接失败')
    }
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '测试失败')
  } finally {
    testing.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.settings-page {
  max-width: 720px;
}

.settings-card {
  border: 1px solid var(--app-border);
  border-radius: var(--app-radius);
}

.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 600;
}

.settings-tip {
  margin-bottom: 20px;
}

.settings-form {
  margin-top: 8px;
}

.field-hint {
  margin-top: 6px;
  font-size: 12px;
  color: var(--app-text-muted);
  line-height: 1.5;
}

.field-hint code,
.settings-tip code {
  padding: 1px 5px;
  border-radius: 4px;
  background: rgba(13, 148, 136, 0.08);
  font-size: 12px;
}

.settings-tip p {
  margin: 0 0 6px;
  line-height: 1.55;
}

.hint-link a {
  color: var(--app-accent, #0d9488);
}
</style>
