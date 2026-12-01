<template>
  <div class="page" style="max-width: 820px">
    <div class="card">
      <div class="between">
        <div>
          <h2 style="margin: 0">通知中心</h2>
          <div class="muted" v-if="unread">{{ unread }} 条未读</div>
        </div>
        <div class="row">
          <el-switch v-model="unreadOnly" active-text="只看未读" @change="reload" />
          <el-button :disabled="!unread" @click="readAll">全部标为已读</el-button>
        </div>
      </div>
    </div>

    <div v-loading="loading">
      <el-empty v-if="!items.length" description="暂无通知" />
      <div v-for="n in items" :key="n.id" class="card item" :class="{ unread: !n.read }" @click="open(n)">
        <div class="between">
          <div class="row">
            <el-tag size="small" :type="typeColor(n.type)">{{ typeText(n.type) }}</el-tag>
            <b>{{ n.title }}</b>
            <span v-if="!n.read" class="badge">未读</span>
          </div>
          <span class="muted">{{ fmtTime(n.created_at) }}</span>
        </div>
        <div v-if="n.body" class="muted" style="margin-top: 6px">{{ n.body }}</div>
      </div>
    </div>

    <el-pagination v-if="total > pageSize" background layout="prev, pager, next"
                   :total="total" :page-size="pageSize" :current-page="pageNo"
                   @current-change="(p) => { pageNo = p; load() }"
                   style="justify-content: center; margin-top: 16px" />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/api'
import { fmtTime } from '@/utils/format'

const router = useRouter()
const items = ref([])
const total = ref(0)
const unread = ref(0)
const pageNo = ref(1)
const pageSize = ref(15)
const unreadOnly = ref(false)
const loading = ref(false)

const TYPE = { post: ['帖子', 'success'], signup: ['报名', 'warning'], trade: ['交易', 'danger'],
  match: ['匹配', 'primary'], report: ['举报', 'info'], system: ['系统', 'info'], comment: ['留言', 'success'] }
const typeText = (t) => (TYPE[t] || ['通知', 'info'])[0]
const typeColor = (t) => (TYPE[t] || ['通知', 'info'])[1]

async function load() {
  loading.value = true
  try {
    const data = await api.notifications({ page: pageNo.value, page_size: pageSize.value,
                                           unread_only: unreadOnly.value })
    items.value = data.items
    total.value = data.total
    unread.value = data.unread
  } finally {
    loading.value = false
  }
}
function reload() { pageNo.value = 1; load() }

async function readAll() {
  await api.notifyRead()
  ElMessage.success('已全部标为已读')
  await load()
}

async function open(n) {
  if (!n.read) {
    await api.notifyRead(n.id)
    n.read = true
    unread.value = Math.max(0, unread.value - 1)
  }
  if (n.link) router.push(n.link)
}

onMounted(load)
</script>

<style scoped>
.item { cursor: pointer; }
.item.unread { border-left: 3px solid #2b6cff; }
.badge { color: #f56c6c; font-size: 12px; }
</style>
