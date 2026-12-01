<template>
  <div class="page" style="max-width: 480px">
    <div class="card">
      <h2>重置密码</h2>
      <el-form :model="form" label-position="top">
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="填写账号绑定的邮箱" />
        </el-form-item>
        <el-form-item label="验证码">
          <div class="row" style="width: 100%">
            <el-input v-model="form.code" maxlength="6" placeholder="6 位验证码" />
            <el-button :disabled="countdown > 0" :loading="sending" @click="sendCode">
              {{ countdown > 0 ? `${countdown} 秒后重发` : '发送验证码' }}
            </el-button>
          </div>
        </el-form-item>
        <el-alert v-if="debugCode" type="warning" :closable="false" style="margin-bottom: 12px"
                  :title="`开发环境验证码：${debugCode}`" />
        <el-form-item label="新密码">
          <el-input v-model="form.newPassword" type="password" show-password
                    placeholder="至少 8 位，包含三类字符" />
        </el-form-item>
        <el-button type="primary" style="width: 100%" :loading="loading" @click="submit">
          验证并重置密码
        </el-button>
      </el-form>
      <div style="margin-top: 12px">
        <el-link type="primary" @click="$router.push('/login')">返回登录</el-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onUnmounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/api'

const router = useRouter()
const sending = ref(false)
const loading = ref(false)
const countdown = ref(0)
const debugCode = ref('')
const form = reactive({ email: '', code: '', newPassword: '' })
let timer = null

function startCountdown() {
  countdown.value = 60
  if (timer) clearInterval(timer)
  timer = setInterval(() => {
    countdown.value -= 1
    if (countdown.value <= 0 && timer) {
      clearInterval(timer)
      timer = null
    }
  }, 1000)
}

async function sendCode() {
  const email = form.email.trim()
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return ElMessage.warning('请输入有效邮箱')
  sending.value = true
  try {
    const data = await api.requestVerificationCode(email)
    debugCode.value = data.debug_code || ''
    ElMessage.success(`验证码已发送至 ${data.target}`)
    startCountdown()
  } finally {
    sending.value = false
  }
}

async function submit() {
  const email = form.email.trim()
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return ElMessage.warning('请输入有效邮箱')
  if (!/^\d{6}$/.test(form.code)) return ElMessage.warning('请输入 6 位验证码')
  if (!form.newPassword) return ElMessage.warning('请输入新密码')
  loading.value = true
  try {
    await api.resetPassword({
      email,
      code: form.code,
      new_password: form.newPassword,
    })
    ElMessage.success('密码已重置，请重新登录')
    router.push('/login')
  } catch (e) {
    /* 拦截器提示 */
  } finally {
    loading.value = false
  }
}

onUnmounted(() => timer && clearInterval(timer))
</script>

