<template>
  <div class="page" style="max-width: 460px">
    <div class="card">
      <h2>注册新账号</h2>
      <el-form :model="form" label-position="top" @submit.prevent="submit">
        <el-form-item label="用户名（3-32 位字母/数字/下划线）">
          <el-input v-model="form.username" />
        </el-form-item>
        <el-form-item label="昵称（可选）">
          <el-input v-model="form.nickname" />
        </el-form-item>
        <el-form-item label="邮箱（用于登录和找回密码）">
          <el-input v-model="form.email" placeholder="name@example.com" />
        </el-form-item>
        <el-form-item label="手机号（可选）">
          <el-input v-model="form.phone" placeholder="仅作为个人资料，不用于登录" />
        </el-form-item>
        <el-form-item label="密码（≥8 位，含大小写/数字/符号中至少三类）">
          <el-input v-model="form.password" type="password" show-password />
        </el-form-item>
        <el-button type="primary" style="width: 100%" :loading="loading" @click="submit">注册</el-button>
      </el-form>
      <div style="margin-top: 10px">
        已有账号？<el-link type="primary" @click="$router.push('/login')">去登录</el-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const loading = ref(false)
const form = reactive({ username: '', nickname: '', email: '', phone: '', password: '' })

async function submit() {
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) {
    return ElMessage.warning('请输入有效邮箱')
  }
  loading.value = true
  try {
    await auth.register({ ...form })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (e) {
    /* 拦截器已提示 */
  } finally {
    loading.value = false
  }
}
</script>
