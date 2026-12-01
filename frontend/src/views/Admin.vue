<template>
  <div class="page">
    <el-tabs v-model="tab">
      <!-- 概览 -->
      <el-tab-pane label="数据概览" name="dash">
        <div class="card">
          <div class="between">
            <div class="row" style="flex-wrap: wrap">
              <el-button size="small" @click="downloadCsv('posts')">导出帖子</el-button>
              <el-button size="small" @click="downloadCsv('users')">导出用户</el-button>
              <el-button size="small" @click="downloadCsv('reports')">导出举报</el-button>
              <el-button size="small" @click="downloadCsv('logs')">导出日志</el-button>
              <el-button size="small" type="primary" @click="runMaintenance">执行维护任务</el-button>
            </div>
          </div>
        </div>
        <div class="grid-2" style="grid-template-columns: repeat(auto-fill, minmax(200px, 1fr))">
          <div class="stat-card" v-for="c in cards" :key="c.label">
            <div class="muted">{{ c.label }}</div>
            <div class="num">{{ c.value }}</div>
          </div>
        </div>
        <div class="grid-2">
          <div class="card">
            <h4>各分区帖子分布</h4>
            <div ref="pieRef" style="height: 300px"></div>
          </div>
          <div class="card">
            <h4>用户注册增长</h4>
            <div ref="barRef" style="height: 300px"></div>
          </div>
        </div>
      </el-tab-pane>

      <!-- 待审核 -->
      <el-tab-pane label="帖子审核" name="pending">
        <div class="card">
          <el-table :data="pending" size="small">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="section_name" label="分区" width="120" />
            <el-table-column prop="title" label="标题" />
            <el-table-column label="风险" width="190">
              <template #default="{ row }">
                <div v-if="row.risk_categories?.length" class="row" style="flex-wrap: wrap; gap: 4px">
                  <el-tag v-for="category in row.risk_categories" :key="category"
                          :type="row.risk_level === 'high' ? 'danger' : 'warning'" size="small">
                    {{ category }}
                  </el-tag>
                </div>
                <span v-else class="muted">未命中规则</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="250">
              <template #default="{ row }">
                <el-button size="small" @click="viewPost(row)">查看</el-button>
                <el-button size="small" type="success" @click="review(row, 'approve')">通过</el-button>
                <el-button size="small" type="warning" @click="review(row, 'reject')">驳回</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <!-- 导师评价审核 -->
      <el-tab-pane label="导师评价审核" name="advisors">
        <div class="card">
          <div class="between">
            <h4 style="margin: 0">待审核匿名评价</h4>
            <span class="muted">
              导师数 {{ advisorStats.advisors || 0 }} · 匿名评价 {{ advisorStats.reviews || 0 }} ·
              待审评价 {{ advisorStats.pending_reviews || 0 }}
            </span>
          </div>
          <el-empty v-if="!pendingAdvisorReviews.length" description="没有待审核的评价" :image-size="60" />
          <el-table v-else :data="pendingAdvisorReviews" size="small" style="margin-top: 8px">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="advisor_id" label="导师ID" width="80" />
            <el-table-column prop="author_id" label="作者(追溯)" width="110" />
            <el-table-column label="评分" width="220">
              <template #default="{ row }">
                指导 {{ row.rating_guidance }} · 关系 {{ row.rating_relation }} ·
                补助 {{ row.rating_support }} · 就业 {{ row.rating_career }}
              </template>
            </el-table-column>
            <el-table-column prop="stage" label="阶段" width="90" />
            <el-table-column prop="content" label="内容" show-overflow-tooltip />
            <el-table-column label="操作" width="210">
              <template #default="{ row }">
                <el-button size="small" type="success" @click="reviewAdvisorReviewRow(row, 'approve')">通过</el-button>
                <el-button size="small" type="warning" @click="reviewAdvisorReviewRow(row, 'reject')">驳回</el-button>
                <el-button size="small" type="danger" @click="reviewAdvisorReviewRow(row, 'remove')">下架</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <!-- 举报 -->
      <el-tab-pane label="举报核验" name="reports">
        <div class="card">
          <el-table :data="reports" size="small">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column label="类型" width="90">
              <template #default="{ row }">{{ REPORT_TARGET_LABELS[row.target_type] || '其他对象' }}</template>
            </el-table-column>
            <el-table-column prop="target_id" label="目标" width="80" />
            <el-table-column prop="reason" label="理由" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">{{ REPORT_STATUS_LABELS[row.status] || '未知状态' }}</template>
            </el-table-column>
            <el-table-column label="操作" width="220">
              <template #default="{ row }">
                <el-button v-if="row.status === 'pending'" size="small" type="success"
                           @click="handleReport(row, 'valid')">成立</el-button>
                <el-button v-if="row.status === 'pending'" size="small" @click="handleReport(row, 'invalid')">不成立</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <!-- 用户 -->
      <el-tab-pane label="用户管理" name="users">
        <div class="card">
          <el-table :data="users" size="small">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="username" label="用户名" width="120" />
            <el-table-column prop="nickname" label="昵称" width="120" />
            <el-table-column label="角色" width="90">
              <template #default="{ row }">{{ ROLE_LABELS[row.role] || '其他角色' }}</template>
            </el-table-column>
            <el-table-column prop="credit" label="信用分" width="90" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag v-if="row.is_banned" type="danger" size="small">已封禁</el-tag>
                <el-tag v-else type="success" size="small">正常</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="260">
              <template #default="{ row }">
                <el-button size="small" :type="row.is_banned ? 'success' : 'danger'" @click="toggleBan(row)">
                  {{ row.is_banned ? '解封' : '封禁' }}
                </el-button>
                <el-button size="small" @click="credit(row, -10)">信用-10</el-button>
                <el-button size="small" @click="credit(row, 10)">信用+10</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <!-- 评论管理 -->
      <el-tab-pane label="评论管理" name="comments">
        <div class="card">
          <el-table :data="comments" size="small">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="post_id" label="帖子" width="80" />
            <el-table-column label="作者" width="120">
              <template #default="{ row }">{{ row.author?.nickname }}</template>
            </el-table-column>
            <el-table-column prop="body" label="内容" />
            <el-table-column label="状态" width="90">
              <template #default="{ row }">{{ COMMENT_STATUS_LABELS[row.status] || '未知状态' }}</template>
            </el-table-column>
            <el-table-column label="操作" width="110">
              <template #default="{ row }">
                <el-button v-if="row.status !== 'removed'" size="small" type="danger"
                           plain @click="deleteComment(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <!-- 操作日志 -->
      <el-tab-pane label="操作日志" name="logs">
        <div class="card">
          <div class="between">
            <div>
              <b>操作日志</b>
            </div>
            <el-button type="primary" @click="verify">校验完整性</el-button>
          </div>
          <el-alert v-if="verifyResult" style="margin-top: 12px"
                    :type="verifyResult.ok ? 'success' : 'error'" :closable="false"
                    :title="verifyResult.ok ? `校验通过：共 ${verifyResult.total} 条日志` : `校验失败：第 ${verifyResult.broken_at} 条起异常`" />
          <el-table :data="logs" size="small" style="margin-top: 12px">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column label="操作者" width="170">
              <template #default="{ row }">
                <div>{{ logActorName(row) }}</div>
              </template>
            </el-table-column>
            <el-table-column label="动作" width="160">
              <template #default="{ row }">{{ ACTION_LABELS[row.action] || '其他操作' }}</template>
            </el-table-column>
            <el-table-column label="目标" width="140">
              <template #default="{ row }">{{ targetText(row.target) }}</template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>
    </el-tabs>

    <el-drawer v-model="postDrawerVisible" title="帖子详情" size="72%" destroy-on-close>
      <div v-loading="postDrawerLoading" style="min-height: 240px">
        <template v-if="selectedPost">
          <div class="row" style="flex-wrap: wrap; gap: 8px">
            <el-tag>{{ selectedPost.section_name }}</el-tag>
            <el-tag :type="statusType(selectedPost.status)">
              {{ STATUS_LABELS[selectedPost.status] || '未知状态' }}
            </el-tag>
            <el-tag v-for="category in selectedPost.risk_categories || []" :key="category"
                    :type="selectedPost.risk_level === 'high' ? 'danger' : 'warning'">
              {{ category }}
            </el-tag>
          </div>
          <div v-if="selectedPost.risk_terms?.length" class="muted" style="margin-top: 8px">
            命中词：{{ selectedPost.risk_terms.join('、') }}
          </div>
          <h2 style="margin: 14px 0 8px">{{ selectedPost.title }}</h2>
          <div class="muted">
            作者：{{ selectedPost.author?.nickname || selectedPost.author?.username || '匿名' }}
            · {{ fmtTime(selectedPost.created_at) }}
          </div>
          <p style="white-space: pre-wrap; line-height: 1.8; margin: 16px 0">{{ selectedPost.body }}</p>
          <div v-if="selectedPost.images?.length" class="row" style="flex-wrap: wrap; margin-bottom: 14px">
            <el-image v-for="image in selectedPost.images" :key="image" :src="image" fit="cover"
                      :preview-src-list="selectedPost.images"
                      style="width: 140px; height: 110px; border-radius: 8px" />
          </div>
          <el-descriptions v-if="postDetailRows.length" :column="2" border>
            <el-descriptions-item v-for="row in postDetailRows" :key="row[0]" :label="row[0]">
              {{ row[1] }}
            </el-descriptions-item>
          </el-descriptions>
        </template>
      </div>
      <template #footer>
        <div class="between">
          <el-button @click="postDrawerVisible = false">关闭</el-button>
          <div class="row">
            <el-button type="warning" :loading="reviewSubmitting"
                       @click="review(selectedPost, 'reject')">驳回</el-button>
            <el-button type="success" :loading="reviewSubmitting"
                       @click="review(selectedPost, 'approve')">通过</el-button>
          </div>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts/core'
import { BarChart, PieChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { api } from '@/api'
import {
  ACTION_LABELS,
  COMMENT_STATUS_LABELS,
  KIND_LABELS,
  REPORT_STATUS_LABELS,
  REPORT_TARGET_LABELS,
  ROLE_LABELS,
  STATUS_LABELS,
  fmtTime,
  statusType,
  targetText,
} from '@/utils/format'

echarts.use([PieChart, BarChart, TooltipComponent, LegendComponent, GridComponent, CanvasRenderer])

const tab = ref('dash')
const dash = ref({})
const sectionStats = ref([])
const growth = ref([])
const interactions = ref({})
const pending = ref([])
const reports = ref([])
const users = ref([])
const comments = ref([])
const logs = ref([])
const verifyResult = ref(null)
const pieRef = ref()
const barRef = ref()
const postDrawerVisible = ref(false)
const postDrawerLoading = ref(false)
const reviewSubmitting = ref(false)
const selectedPost = ref(null)
const usersById = computed(() => new Map(users.value.map((user) => [user.id, user])))

const cards = computed(() => [
  { label: '用户总数', value: dash.value.total_users ?? 0 },
  { label: '帖子总数', value: dash.value.total_posts ?? 0 },
  { label: '已发布', value: dash.value.posts_published ?? 0 },
  { label: '待审核', value: dash.value.posts_pending ?? 0 },
  { label: '留言总数', value: dash.value.total_comments ?? 0 },
  { label: '站内消息', value: dash.value.total_messages ?? 0 },
  { label: '交易撮合', value: dash.value.total_deals ?? 0 },
  { label: '已完成交接', value: dash.value.completed_deals ?? 0 },
  { label: '待处理举报', value: dash.value.pending_reports ?? 0 },
])

async function loadDash() {
  dash.value = await api.dashboard()
  sectionStats.value = await api.sectionStats()
  growth.value = await api.userGrowth()
  interactions.value = await api.interactionStats()
  await nextTick()
  renderCharts()
}

function renderCharts() {
  if (pieRef.value) {
    echarts.init(pieRef.value).setOption({
      tooltip: { trigger: 'item' },
      legend: { bottom: 0, type: 'scroll' },
      series: [{
        type: 'pie', radius: ['35%', '65%'], center: ['50%', '45%'],
        data: sectionStats.value.map((s) => ({ name: s.name, value: s.total })),
      }],
    })
  }
  if (barRef.value) {
    echarts.init(barRef.value).setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 40, right: 20, top: 20, bottom: 30 },
      xAxis: { type: 'category', data: growth.value.map((g) => g.date) },
      yAxis: { type: 'value', minInterval: 1 },
      series: [{ type: 'bar', data: growth.value.map((g) => g.count), itemStyle: { color: '#2b6cff' } }],
    })
  }
}

async function loadPending() { pending.value = (await api.pendingPosts({ page: 1, page_size: 50 })).items }
const postDetailRows = computed(() => {
  const details = selectedPost.value?.details || {}
  const labels = {
    trade_type: '交易类型', price: '价格', condition: '成色', location: '地点', deadline: '截止时间',
    lost_type: '类型', item_name: '物品', place: '地点', happened_at: '发生时间', expires_at: '到期时间',
    direction: '方向', origin: '出发地', destination: '目的地', depart_at: '出发时间',
    seats_total: '总座位', seats_taken: '已占', seats_left: '余座', price_per_person: '人均',
    vehicle: '车辆', activity_type: '活动类型', organizer: '主办方', start_at: '开始时间',
    signup_deadline: '报名截止', quota: '名额', signup_count: '已报名',
    college: '学院', department: '系所', academic_title: '职称', research: '研究方向',
    review_count: '评价数量', score_overall: '综合评分',
  }
  const enumLabels = {
    trade_type: KIND_LABELS, lost_type: KIND_LABELS,
    direction: KIND_LABELS, activity_type: KIND_LABELS,
    item_status: { available: '可预定', reserved: '已预定', dealt: '已完成', closed: '已结束' },
  }
  return Object.entries(details)
    .filter(([key, value]) => labels[key] && value !== null && value !== undefined && value !== '')
    .map(([key, value]) => {
      const choices = enumLabels[key]
      const text = choices ? (choices[value] || '其他') : String(value).replace('T', ' ').slice(0, 19)
      return [labels[key], text]
    })
})

async function viewPost(row) {
  postDrawerVisible.value = true
  postDrawerLoading.value = true
  selectedPost.value = row
  try {
    selectedPost.value = await api.post(row.id)
  } finally {
    postDrawerLoading.value = false
  }
}
const pendingAdvisorReviews = ref([])
const advisorStats = ref({})

async function loadAdvisorQueue() {
  pendingAdvisorReviews.value = (await api.adminAdvisorReviews({ status: 'pending', page: 1, page_size: 50 })).items
  advisorStats.value = await api.adminAdvisorStats()
}

async function reviewAdvisorReviewRow(row, action) {
  let reason = ''
  if (action !== 'approve') {
    const { value } = await ElMessageBox.prompt('请输入原因', '评价审核', {
      inputValue: action === 'remove' ? '举报成立，予以下架' : '内容不符合规范',
    })
    reason = value
  }
  await api.adminReviewAdvisorReview(row.id, { action, reason })
  ElMessage.success('已处理')
  await loadAdvisorQueue()
}
async function loadReports() { reports.value = (await api.adminReports({ page: 1, page_size: 50 })).items }
async function loadUsers() { users.value = (await api.adminUsers({ page: 1, page_size: 100 })).items }
async function loadComments() { comments.value = (await api.adminComments({ page: 1, page_size: 50 })).items }
async function loadLogs() {
  const requests = [api.adminLogs({ page: 1, page_size: 50 })]
  if (!users.value.length) {
    requests.push(api.adminUsers({ page: 1, page_size: 100 }))
  }
  const [logData, userData] = await Promise.all(requests)
  logs.value = logData.items
  if (userData) users.value = userData.items
}

function logActorName(row) {
  const actor = row.actor || usersById.value.get(row.actor_id)
  return actor?.username || actor?.nickname || '未知用户'
}

async function review(row, action) {
  if (!row) return
  let reason = ''
  if (action !== 'approve') {
    try {
      const { value } = await ElMessageBox.prompt(
        '请输入驳回原因', '驳回', { inputValue: '内容不符合分区规范' },
      )
      reason = value
    } catch (e) {
      return
    }
  }
  reviewSubmitting.value = true
  try {
    await api.reviewPost(row.id, { action, reason })
    ElMessage.success('已处理')
    postDrawerVisible.value = false
    selectedPost.value = null
    await loadPending()
  } finally {
    reviewSubmitting.value = false
  }
}
async function handleReport(row, action) {
  await api.handleReport(row.id, { action, note: '后台核验', ban_author: false, credit_delta: 5 })
  ElMessage.success('已处理')
  await loadReports()
}
async function toggleBan(row) {
  await api.banUser(row.id, { banned: !row.is_banned, reason: row.is_banned ? '' : '管理员操作' })
  await loadUsers()
}
async function credit(row, delta) { await api.creditUser(row.id, { delta, reason: '管理员调整' }); await loadUsers() }
async function verify() { verifyResult.value = await api.verifyLogs() }

async function deleteComment(row) {
  await api.adminDeleteComment(row.id)
  ElMessage.success('评论已删除')
  await loadComments()
}

async function downloadCsv(kind) {
  const token = localStorage.getItem('cw_access') || ''
  const res = await fetch(api.exportUrl(kind), { headers: { Authorization: `Bearer ${token}` } })
  if (!res.ok) return ElMessage.error('导出失败')
  const blob = await res.blob()
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `campus-wall-${kind}.csv`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

async function runMaintenance() {
  const r = await api.adminMaintenance()
  ElMessage.success(
    `维护完成：关闭到期帖子 ${r.expired_posts} 条，释放超时交易 ${r.expired_deals} 笔，恢复信用分 ${r.credit_recovered} 人`)
  await loadDash()
}

watch(tab, async (t) => {
  if (t === 'dash') await loadDash()
  if (t === 'pending') await loadPending()
  if (t === 'advisors') await loadAdvisorQueue()
  if (t === 'reports') await loadReports()
  if (t === 'users') await loadUsers()
  if (t === 'comments') await loadComments()
  if (t === 'logs') await loadLogs()
})

onMounted(loadDash)
</script>
