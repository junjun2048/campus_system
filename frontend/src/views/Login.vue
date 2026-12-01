<template>
  <div class="page" style="max-width: 460px">
    <div class="card">
      <h2>登录校园墙</h2>

      <el-form :model="form" label-position="top" @submit.prevent="submit">
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="name@example.com" />
        </el-form-item>

        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password
                    placeholder="请输入密码" @keyup.enter="submit" />
        </el-form-item>

        <el-button type="primary" style="width: 100%" :loading="loading" @click="submit">
          登录
        </el-button>
      </el-form>

      <div class="between" style="margin-top: 14px">
        <el-link type="primary" @click="$router.push('/forgot-password')">忘记密码</el-link>
        <span class="muted">
          还没有账号？
          <el-link type="primary" @click="$router.push('/register')">去注册</el-link>
        </span>
      </div>

    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()
const loading = ref(false)
const form = reactive({ email: '', password: '' })

async function submit() {
  const email = form.email.trim()
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return ElMessage.warning('请输入有效邮箱')
  if (!form.password) return ElMessage.warning('请填写密码')
  loading.value = true
  try {
    const user = await auth.login(email, form.password)
    ElMessage.success('登录成功')
    router.push(route.query.redirect || (user.role === 'admin' ? '/admin' : '/home'))
  } catch (e) {
    /* 拦截器提示 */
  } finally {
    loading.value = false
  }
}
</script>
