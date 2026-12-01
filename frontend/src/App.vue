<template>
  <el-container>
    <el-header class="header">
      <div class="brand" @click="$router.push('/home')">🏫 校园墙</div>

      <el-menu mode="horizontal" :default-active="active" router class="menu" :ellipsis="false">
        <el-menu-item index="/home">首页</el-menu-item>
        <el-menu-item index="/create" v-if="auth.isStudent">发布帖子</el-menu-item>
        <el-menu-item index="/deals" v-if="auth.isStudent">我的交易</el-menu-item>
        <el-menu-item index="/match" v-if="auth.isStudent">恋爱匹配</el-menu-item>
        <el-menu-item index="/messages" v-if="auth.isLogin">
          站内消息<i v-if="msgUnread" class="dot">{{ msgUnread > 99 ? '99+' : msgUnread }}</i>
        </el-menu-item>
        <el-menu-item index="/notifications" v-if="auth.isLogin">
          通知<i v-if="notifyUnread" class="dot">{{ notifyUnread > 99 ? '99+' : notifyUnread }}</i>
        </el-menu-item>
        <el-menu-item index="/admin" v-if="auth.isAdmin">管理后台</el-menu-item>
      </el-menu>

      <div class="row">
        <template v-if="auth.isLogin">
          <el-dropdown @command="onCommand">
            <span class="user">
              <el-avatar :size="32" :src="auth.user.avatar || ''">
                {{ (auth.user.nickname || auth.user.username)[0] }}
              </el-avatar>
              <span style="margin-left: 6px">{{ auth.user.nickname || auth.user.username }}</span>
              <el-tag size="small" style="margin-left: 6px">信用 {{ auth.user.credit }}</el-tag>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="notify">通知</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <el-button type="primary" plain @click="$router.push('/login')">登录</el-button>
          <el-button @click="$router.push('/register')">注册</el-button>
        </template>
      </div>
    </el-header>

    <el-main>
      <router-view />
    </el-main>

    <footer class="foot">
      <router-link to="/legal">用户协议与隐私政策</router-link>
    </footer>

    <!-- 移动端底部导航 -->
    <nav class="tabbar">
      <div class="tab" :class="{ on: active === '/home' }" @click="$router.push('/home')">信息流</div>
      <div class="tab" v-if="auth.isStudent" :class="{ on: active === '/create' }" @click="$router.push('/create')">发布</div>
      <div class="tab" v-if="auth.isLogin" :class="{ on: active === '/messages' }" @click="$router.push('/messages')">
        消息<i v-if="msgUnread" class="dot">{{ msgUnread > 99 ? '99+' : msgUnread }}</i>
      </div>
      <div class="tab" v-if="auth.isLogin" :class="{ on: active === '/notifications' }" @click="$router.push('/notifications')">
        通知<i v-if="notifyUnread" class="dot">{{ notifyUnread > 99 ? '99+' : notifyUnread }}</i>
      </div>
      <div class="tab" v-if="auth.isAdmin" :class="{ on: active === '/admin' }" @click="$router.push('/admin')">管理</div>
      <div class="tab" v-else-if="auth.isLogin" :class="{ on: active === '/profile' }" @click="$router.push('/profile')">我的</div>
      <div class="tab" v-else :class="{ on: active === '/login' }" @click="$router.push('/login')">登录</div>
    </nav>
  </el-container>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const active = computed(() => route.path)
const notifyUnread = ref(0)
const msgUnread = ref(0)
let timer = null

async function refreshBadges() {
  if (!auth.isLogin) {
    notifyUnread.value = 0
    msgUnread.value = 0
    return
  }
  try {
    const [n, m] = await Promise.all([api.notifyUnread(), api.messageUnread()])
    notifyUnread.value = n.unread
    msgUnread.value = m.unread
  } catch (e) {
    /* 忽略 */
  }
}

watch(() => route.fullPath, refreshBadges)
watch(() => auth.user, refreshBadges)

onMounted(() => {
  refreshBadges()
  timer = setInterval(refreshBadges, 60000)
})
onUnmounted(() => timer && clearInterval(timer))

async function onCommand(cmd) {
  if (cmd === 'profile') router.push('/profile')
  if (cmd === 'notify') router.push('/notifications')
  if (cmd === 'logout') {
    await auth.logout()
    router.push('/home')
  }
}
</script>

<style scoped>
.header { display: flex; align-items: center; gap: 20px; background: #fff;
  border-bottom: 1px solid #e8ecf5; padding: 0 24px; height: 68px; }
.brand { font-weight: 800; font-size: 20px; cursor: pointer; color: #2b6cff; white-space: nowrap; }
.menu { flex: 1; height: 68px; border-bottom: none; }
.menu :deep(.el-menu-item) { height: 68px; line-height: 68px; padding: 0 18px; font-size: 15px; }
.user { display: flex; align-items: center; cursor: pointer; font-size: 14px; }
.dot { margin-left: 6px; background: #f56c6c; color: #fff; font-size: 11px; font-style: normal;
  border-radius: 9px; padding: 1px 6px; line-height: 15px; }
.foot { text-align: center; color: #98a1b3; font-size: 12px; padding: 18px 12px 70px; }
.tabbar { display: none; }

@media (max-width: 768px) {
  .menu { display: none; }
  .header { padding: 0 12px; gap: 8px; }
  .tabbar { display: flex; position: fixed; left: 0; right: 0; bottom: 0; z-index: 100;
    background: #fff; border-top: 1px solid #e8ecf5; }
  .tab { flex: 1; text-align: center; padding: 9px 0 11px; font-size: 12px; color: #6b7488; cursor: pointer; }
  .tab.on { color: #2b6cff; font-weight: 700; }
  .foot { padding-bottom: 76px; }
}
</style>
