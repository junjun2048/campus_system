<template>
  <div class="page">
    <el-tabs v-model="tab">
      <el-tab-pane label="我的资料" name="info">
        <div class="card">
          <el-form :model="form" label-width="90px" style="max-width: 520px">
            <el-form-item label="用户名"><el-input :model-value="auth.user?.username" disabled /></el-form-item>
            <el-form-item label="头像">
              <el-upload :show-file-list="false" :http-request="uploadAvatar" accept="image/*">
                <el-avatar :size="56" :src="form.avatar || ''">
                  {{ (auth.user?.nickname || auth.user?.username || '?')[0] }}
                </el-avatar>
                <el-button link type="primary" style="margin-left: 10px">上传头像</el-button>
              </el-upload>
            </el-form-item>
            <el-form-item label="昵称"><el-input v-model="form.nickname" /></el-form-item>
            <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
            <el-form-item label="手机"><el-input v-model="form.phone" /></el-form-item>
            <el-button type="primary" @click="save">保存资料</el-button>
          </el-form>

          <el-divider>修改密码</el-divider>
          <el-form :model="pwd" label-width="90px" style="max-width: 520px">
            <el-form-item label="原密码"><el-input v-model="pwd.old_password" type="password" show-password /></el-form-item>
            <el-form-item label="新密码"><el-input v-model="pwd.new_password" type="password" show-password /></el-form-item>
            <el-button @click="changePwd">修改密码</el-button>
          </el-form>
        </div>
        <div class="grid-2">
          <div class="stat-card" v-for="(v, k) in stats" :key="k">
            <div class="muted">{{ statLabel[k] || k }}</div>
            <div class="num">{{ v }}</div>
          </div>
        </div>

        <div class="card">
          <div class="between">
            <h3 style="margin: 0">我收到的交易评价</h3>
            <el-tag v-if="reviews.average" type="success">平均 {{ reviews.average }} 星</el-tag>
          </div>
          <el-empty v-if="!reviews.items?.length" description="还没有收到评价" :image-size="60" />
          <div v-for="r in reviews.items" :key="r.deal_id + '-' + r.from_user_id" class="muted" style="padding: 6px 0">
            <el-rate :model-value="r.rating" disabled size="small" />
            {{ r.comment || '（未填写评价内容）' }} · {{ fmtTime(r.created_at) }}
          </div>
        </div>

        <div class="card">
          <h3 style="margin-top: 0">账号注销</h3>
          <div class="muted">
            注销后：邮箱、手机号、头像等个人信息会被清除，登录密码会被随机化，账号将无法再登录；
            已发布内容会以「已注销用户」形式保留。此操作不可撤销。
          </div>
          <el-button type="danger" plain style="margin-top: 10px" @click="deactivateVisible = true">注销我的账号</el-button>
        </div>
      </el-tab-pane>

      <el-tab-pane label="我的帖子" name="posts">
        <PostCard v-for="p in myPosts" :key="p.id" :post="p" />
        <el-empty v-if="!myPosts.length" description="还没有发布过帖子" />
      </el-tab-pane>

      <el-tab-pane label="我的收藏" name="favorites">
        <PostCard v-for="p in favorites" :key="p.id" :post="p" />
        <el-empty v-if="!favorites.length" description="还没有收藏" />
      </el-tab-pane>

      <el-tab-pane label="我的报名" name="signups">
        <div class="card">
          <h4>拼车报名</h4>
          <el-table :data="signups.carpools" size="small">
            <el-table-column prop="title" label="拼车帖" />
            <el-table-column prop="seats" label="座位" width="80" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">{{ SIGNUP_LABELS[row.status] || '未知状态' }}</template>
            </el-table-column>
            <el-table-column prop="note" label="备注" />
          </el-table>
          <h4 style="margin-top: 16px">活动报名</h4>
          <el-table :data="signups.activities" size="small">
            <el-table-column prop="title" label="活动帖" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">{{ SIGNUP_LABELS[row.status] || '未知状态' }}</template>
            </el-table-column>
            <el-table-column prop="note" label="备注" />
          </el-table>
        </div>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="deactivateVisible" title="确认注销账号" width="420px">
      <div class="muted">请输入你的登录密码以确认注销：</div>
      <el-input v-model="deactivatePassword" type="password" show-password style="margin-top: 10px" />
      <template #footer>
        <el-button @click="deactivateVisible = false">取消</el-button>
        <el-button type="danger" @click="doDeactivate">确认注销</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'
import { SIGNUP_LABELS, fmtTime } from '@/utils/format'
import PostCard from '@/components/PostCard.vue'

const auth = useAuthStore()
const router = useRouter()
const tab = ref('info')
const form = reactive({ nickname: '', email: '', phone: '', avatar: '' })
const pwd = reactive({ old_password: '', new_password: '' })
const reviews = ref({ items: [], average: null })
const deactivateVisible = ref(false)
const deactivatePassword = ref('')
const stats = ref({})
const statLabel = {
  credit: '信用分', posts: '发布总数', published: '已发布',
  likes_received: '获赞总数', views_received: '被浏览', favorites: '我的收藏',
}
const myPosts = ref([])
const favorites = ref([])
const signups = ref({ carpools: [], activities: [] })

async function loadInfo() {
  form.nickname = auth.user?.nickname || ''
  form.email = auth.user?.email || ''
  form.phone = auth.user?.phone || ''
  form.avatar = auth.user?.avatar || ''
  stats.value = await api.myStats()
  reviews.value = await api.myReviews()
}

async function uploadAvatar({ file }) {
  const res = await api.upload(file)
  form.avatar = res.url
  const user = await api.updateProfile({ ...form })
  auth.user = user
  ElMessage.success('头像已更新')
}

async function doDeactivate() {
  if (!deactivatePassword.value) {
    return ElMessage.warning('请输入密码')
  }
  await api.deactivate(deactivatePassword.value)
  ElMessage.success('账号已注销')
  await auth.logout()
  router.push('/home')
}
async function loadPosts() { myPosts.value = (await api.myPosts({ page: 1, page_size: 50 })).items }
async function loadFav() { favorites.value = (await api.myFavorites({ page: 1, page_size: 50 })).items }
async function loadSignups() { signups.value = await api.mySignups() }

async function save() {
  const user = await api.updateProfile({ ...form })
  auth.user = user
  ElMessage.success('资料已更新')
}
async function changePwd() {
  await api.changePassword({ ...pwd })
  ElMessage.success('密码已修改，请重新登录')
  pwd.old_password = ''; pwd.new_password = ''
}

watch(tab, async (t) => {
  if (t === 'posts') await loadPosts()
  if (t === 'favorites') await loadFav()
  if (t === 'signups') await loadSignups()
})

onMounted(loadInfo)
</script>
