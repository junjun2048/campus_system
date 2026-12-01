<template>
  <div class="page" v-loading="loading">
    <div class="card" v-if="post">
      <div class="between">
        <div class="row">
          <span class="section-tag">{{ post.section_name }}</span>
          <span class="muted" v-if="post.kind">{{ KIND_LABELS[post.kind] || '其他类型' }}</span>
          <el-tag size="small" :type="statusType(post.status)">{{ STATUS_LABELS[post.status] || '未知状态' }}</el-tag>
        </div>
        <div class="row">
          <el-button size="small" @click="react('like')" :type="reactions.liked ? 'primary' : ''">
            👍 {{ post.like_count }}
          </el-button>
          <el-button size="small" @click="react('favorite')" :type="reactions.favorited ? 'warning' : ''">
            ⭐ {{ post.favorite_count }}
          </el-button>
          <el-button size="small" @click="reportVisible = true" v-if="auth.isLogin">举报</el-button>
        </div>
      </div>

      <h2>
        {{ post.section === 'advisor'
          ? advisorPostTitle(post)
          : post.title }}
      </h2>
      <div class="muted">
        作者：{{ post.author?.nickname || '匿名' }} · {{ fmtTime(post.created_at) }} · 浏览 {{ post.view_count }}
      </div>
      <p style="white-space: pre-wrap; line-height: 1.8">{{ post.body }}</p>
      <el-alert v-if="post.reject_reason" type="error" :title="post.reject_reason" :closable="false" />
      <el-alert v-if="post.status === 'closed'" type="info" :closable="false"
                :title="post.section === 'lost' ? '该启事已结束（已找到 / 已归还）' : '该帖子已结束，不再接受新的报名或预定'" />
      <div class="row" v-if="post.images?.length" style="margin-top: 10px">
        <el-image v-for="img in post.images" :key="img" :src="img" fit="cover"
                  style="width: 150px; height: 120px; border-radius: 8px" :preview-src-list="post.images" />
      </div>

      <el-descriptions v-if="detailRows.length" :column="2" border style="margin-top: 16px">
        <el-descriptions-item v-for="row in detailRows" :key="row[0]" :label="row[0]">{{ row[1] }}</el-descriptions-item>
      </el-descriptions>

      <AdvisorReviewPanel v-if="post.section === 'advisor' && post.status === 'published'"
                          :post-id="post.id" :post-status="post.status" @changed="load" />

      <!-- 分区动作区（学生） -->
      <div style="margin-top: 18px" v-if="!auth.isAdmin">
        <template v-if="post.section === 'trade'">
          <el-button v-if="!isAuthor" type="primary" @click="reserve"
                     :disabled="post.details.item_status !== 'available' || post.status !== 'published'">
            预定该物品
          </el-button>
          <el-button v-if="isAuthor" @click="loadDeals">查看预定列表（{{ deals.length }}）</el-button>
          <div v-if="isAuthor && deals.length" style="margin-top: 12px">
            <el-table :data="deals" size="small">
              <el-table-column prop="id" label="ID" width="60" />
              <el-table-column prop="buyer_id" label="买家" width="80" />
              <el-table-column label="状态" width="120">
                <template #default="{ row }">{{ DEAL_LABELS[row.status] || '未知状态' }}</template>
              </el-table-column>
              <el-table-column label="操作">
                <template #default="{ row }">
                  <el-button v-if="row.status === 'reserved'" size="small" type="primary" @click="agreeDeal(row)">同意</el-button>
                  <el-button v-if="row.status === 'agreed'" size="small" type="success" @click="completeDeal(row)">核验完成</el-button>
                  <el-button v-if="['reserved','agreed'].includes(row.status)" size="small" @click="cancelDeal(row)">取消/释放</el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </template>

        <template v-else-if="['carpool', 'activity'].includes(post.section)">
          <template v-if="!isAuthor">
            <el-tag v-if="mySignup" :type="mySignup.status === 'approved' ? 'success' : (mySignup.status === 'rejected' ? 'danger' : 'warning')">
              我的报名：{{ SIGNUP_LABELS[mySignup.status] || '未知状态' }}
            </el-tag>
            <el-button v-if="mySignup?.status === 'approved' && post.section === 'carpool'"
                       size="small" type="success" @click="showContacts(mySignup.id)">查看联系方式</el-button>
            <el-button v-if="mySignup && mySignup.status !== 'canceled'" size="small"
                       @click="cancelSignup">取消报名</el-button>
            <el-button v-else type="primary" @click="signupDialog = true">报名申请</el-button>
          </template>
          <el-button v-if="isAuthor" @click="loadSignups">查看报名列表（{{ signups.length }}）</el-button>
          <div v-if="isAuthor && signups.length" style="margin-top: 12px">
            <el-table :data="signups" size="small">
              <el-table-column prop="id" label="ID" width="60" />
              <el-table-column prop="user_id" label="用户" width="80" />
              <el-table-column prop="seats" label="座位" width="70" v-if="post.section === 'carpool'" />
              <el-table-column label="状态" width="100">
                <template #default="{ row }">{{ SIGNUP_LABELS[row.status] || '未知状态' }}</template>
              </el-table-column>
              <el-table-column prop="note" label="备注" />
              <el-table-column label="操作" width="160">
                <template #default="{ row }">
                  <el-button v-if="row.status === 'pending'" size="small" type="primary" @click="reviewSignup(row, 'approve')">通过</el-button>
                  <el-button v-if="row.status === 'pending'" size="small" @click="reviewSignup(row, 'reject')">拒绝</el-button>
                  <el-button v-if="row.status === 'approved' && post.section === 'carpool'"
                             size="small" type="success" @click="showContacts(row.id)">联系方式</el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </template>

        <template v-else-if="post.section === 'match'">
          <el-button type="primary" @click="$router.push('/match')">前往恋爱匹配中心</el-button>
        </template>

        <el-button v-if="auth.isLogin && !isAuthor" @click="messageDialog = true">给作者发站内消息</el-button>
        <el-button v-if="isAuthor && post.status === 'published'" @click="closePost">{{ closeLabel }}</el-button>
      </div>

      <!-- 管理员操作 -->
      <div v-if="auth.isAdmin" style="margin-top: 14px">
        <el-divider>管理员操作</el-divider>
        <el-button type="success" size="small" @click="review('approve')">审核通过</el-button>
        <el-button type="warning" size="small" @click="review('reject')">驳回</el-button>
        <el-button type="danger" size="small" @click="review('remove')">强制下架</el-button>
        <el-button size="small" @click="removePost">删除帖子</el-button>
      </div>
    </div>

    <!-- 智能撮合推荐 -->
    <div class="card" v-if="related.length">
      <h3>{{ post?.section === 'carpool' ? '拼车匹配推荐' : '可能相关的帖子（自动撮合）' }}</h3>
      <div class="grid-2" style="margin-top: 12px">
        <div v-for="r in related" :key="r.post_id" class="rec" @click="$router.push(`/post/${r.post_id}`)">
          <div class="between">
            <b>{{ r.title }}</b>
            <el-tag type="success" size="small">匹配度 {{ Math.round(r.score * 100) }}%</el-tag>
          </div>
          <div class="muted" style="margin-top: 6px">{{ r.reason }}</div>
          <div v-if="post?.section === 'carpool' && auth.isLogin && isAuthor"
               class="row" style="margin-top: 10px">
            <el-button v-if="post.details?.direction === 'seek'" size="small" type="primary"
                       @click.stop="applyCarpoolMatch(r)">申请加入对方拼车</el-button>
            <el-button v-else size="small" type="primary" @click.stop="inviteCarpoolMatch(r)">
              邀请对方同行
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 留言 -->
    <div class="card" v-if="post && post.section !== 'advisor'">
      <h3>留言（{{ comments.length }}）</h3>
      <div v-for="c in comments" :key="c.id" class="comment" :class="{ child: c.parent_id }">
        <div class="between">
          <span class="muted">
            {{ c.author?.nickname || '匿名' }} · {{ fmtTime(c.created_at) }}
            <span v-if="c.parent_id" class="muted">（回复）</span>
          </span>
          <div class="row">
            <el-button v-if="auth.isLogin" link type="primary" @click="startReply(c)">回复</el-button>
            <el-button v-if="auth.isAdmin || c.author?.id === auth.user?.id" link type="danger"
                       @click="deleteComment(c)">删除</el-button>
          </div>
        </div>
        <div>{{ c.body }}</div>
      </div>
      <el-empty v-if="!comments.length" description="还没有留言" :image-size="60" />
      <div v-if="auth.isLogin" style="margin-top: 12px">
        <div v-if="replyTo" class="muted">
          正在回复 {{ replyTo.author?.nickname || '匿名' }}：
          <el-button link type="primary" @click="replyTo = null">取消回复</el-button>
        </div>
        <div class="row" style="margin-top: 6px">
          <el-input v-model="commentBody" :placeholder="replyTo ? '回复…' : '写一条留言…'" @keyup.enter="submitComment" />
          <el-checkbox v-if="post.section === 'gossip'" v-model="commentAnon">匿名</el-checkbox>
          <el-button type="primary" @click="submitComment">发送</el-button>
        </div>
      </div>
    </div>

    <el-dialog v-model="signupDialog" title="报名申请" width="420px">
      <el-input v-model="signupNote" placeholder="备注（可选）" />
      <el-input-number v-if="post?.section === 'carpool'" v-model="signupSeats" :min="1" :max="5" style="margin-top: 10px" />
      <el-input v-if="post?.section === 'carpool'" v-model="signupContact"
                placeholder="微信号或手机号" style="margin-top: 10px" />
      <template #footer>
        <el-button @click="signupDialog = false">取消</el-button>
        <el-button type="primary" @click="doSignup">提交</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="reportVisible" title="举报" width="420px">
      <el-input v-model="reportReason" type="textarea" :rows="3" placeholder="请填写举报理由" />
      <template #footer>
        <el-button @click="reportVisible = false">取消</el-button>
        <el-button type="danger" @click="doReport">提交举报</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="messageDialog" title="发送站内消息" width="460px">
      <el-input v-model="messageBody" type="textarea" :rows="3" placeholder="输入内容" />
      <template #footer>
        <el-button @click="messageDialog = false">取消</el-button>
        <el-button type="primary" @click="doMessage">发送</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'
import {
  DEAL_LABELS,
  KIND_LABELS,
  SIGNUP_LABELS,
  STATUS_LABELS,
  advisorPostTitle,
  fmtTime,
  statusType,
} from '@/utils/format'
import AdvisorReviewPanel from '@/components/AdvisorReviewPanel.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const id = Number(route.params.id)

const post = ref(null)
const comments = ref([])
const deals = ref([])
const signups = ref([])
const related = ref([])
const mySignup = ref(null)
const reactions = reactive({ liked: false, favorited: false })
const loading = ref(false)
const commentBody = ref('')
const commentAnon = ref(false)
const replyTo = ref(null)
const signupDialog = ref(false)
const signupNote = ref('')
const signupSeats = ref(1)
const signupContact = ref('')
const reportVisible = ref(false)
const reportReason = ref('')
const messageDialog = ref(false)
const messageBody = ref('')

const isAuthor = computed(() => auth.user && post.value && auth.user.id === post.value.author?.id)
const closeLabel = computed(() => {
  const s = post.value?.section
  if (s === 'lost') return '标记为已找到 / 已归还'
  if (s === 'trade') return '结束并下架物品'
  return '提前结束'
})

const detailRows = computed(() => {
  const d = post.value?.details || {}
  const map = {
    trade_type: '交易类型', price: '价格(元)', condition: '成色', location: '地点', deadline: '截止',
    lost_type: '类型', item_name: '物品', place: '地点', happened_at: '发生时间', expires_at: '挂牌到期',
    direction: '方向', origin: '出发地', destination: '目的地', depart_at: '出发时间',
    seats_total: '总座位', seats_taken: '已占', seats_left: '余座', price_per_person: '人均(元)', vehicle: '车辆',
    activity_type: '活动类型', organizer: '主办方', start_at: '开始时间', signup_deadline: '报名截止',
    quota: '名额', signup_count: '已报名',
    college: '学院', department: '系所', academic_title: '职称', research: '研究方向',
    review_count: '评价数量', score_overall: '综合评分',
  }
  const enumLabels = {
    trade_type: KIND_LABELS,
    lost_type: KIND_LABELS,
    direction: KIND_LABELS,
    activity_type: KIND_LABELS,
    item_status: { available: '可预定', reserved: '已预定', dealt: '已完成交接', closed: '已结束' },
  }
  return Object.entries(d)
    .filter(([k, v]) => v !== null && v !== undefined && v !== '' && map[k])
    .map(([k, v]) => {
      const labels = enumLabels[k]
      const text = labels ? (labels[v] || '其他') : String(v).replace('T', ' ').slice(0, 19)
      return [map[k], text]
    })
})

function buildCommentTree(list) {
  const roots = list.filter((c) => !c.parent_id)
  const children = {}
  list.filter((c) => c.parent_id).forEach((c) => {
    (children[c.parent_id] = children[c.parent_id] || []).push(c)
  })
  const out = []
  roots.forEach((r) => { out.push(r); (children[r.id] || []).forEach((c) => out.push(c)) })
  return out
}

async function load() {
  loading.value = true
  try {
    post.value = await api.post(id)
    if (post.value.section !== 'advisor') {
      comments.value = buildCommentTree(await api.comments(id))
    }
    related.value = await api.relatedPosts(id).catch(() => [])
    if (auth.isLogin) {
      reactions.value = await api.myReactions(id)
      if (!isAuthor.value && ['carpool', 'activity'].includes(post.value.section)) {
        const mine = await api.mySignups().catch(() => ({ carpools: [], activities: [] }))
        const bucket = post.value.section === 'carpool' ? mine.carpools : mine.activities
        mySignup.value = bucket.find((s) => s.post_id === id) || null
        if (mySignup.value) mySignup.value.section = post.value.section
      }
    }
    if (isAuthor.value) {
      if (post.value.section === 'trade') await loadDeals()
      if (['carpool', 'activity'].includes(post.value.section)) await loadSignups()
    }
  } finally {
    loading.value = false
  }
}

async function loadDeals() { deals.value = await api.postDeals(id) }
async function loadSignups() {
  signups.value = post.value.section === 'carpool' ? await api.carpoolSignups(id) : await api.activitySignups(id)
}

async function react(type) {
  if (!auth.isLogin) return ElMessage.warning('请先登录')
  const res = await api.react(id, type)
  reactions[type === 'like' ? 'liked' : 'favorited'] = res.active
  post.value.like_count = res.like_count
  post.value.favorite_count = res.favorite_count
}

function startReply(c) { replyTo.value = c }

async function submitComment() {
  if (!commentBody.value.trim()) return
  await api.addComment({
    post_id: id, body: commentBody.value,
    parent_id: replyTo.value ? replyTo.value.id : null,
    is_anonymous: commentAnon.value,
  })
  commentBody.value = ''
  replyTo.value = null
  comments.value = buildCommentTree(await api.comments(id))
  post.value.comment_count += 1
}

async function deleteComment(c) {
  await api.deleteComment(c.id)
  comments.value = buildCommentTree(await api.comments(id))
}

async function reserve() {
  await api.reserve(id, '希望尽快交接')
  ElMessage.success('预定成功，等待卖家同意')
  await load()
}

async function agreeDeal(row) {
  const res = await api.agreeDeal(row.id)
  await ElMessageBox.alert(
    `核验短码：${res.code}\n\n请在交接时把该短码出示给买家，由买家填写确认；你也可以代为确认。\n此短码仅展示这一次。`,
    '交接凭证已生成', { confirmButtonText: '我已记录' })
  await loadDeals()
}

async function completeDeal(row) {
  const { value } = await ElMessageBox.prompt('请输入 8 位核验短码', '核验交接', {
    inputPattern: /^\d{8}$/, inputErrorMessage: '请输入 8 位数字短码',
  })
  await api.completeDeal(row.id, value)
  ElMessage.success('核验通过，交接完成')
  await loadDeals()
}

async function cancelDeal(row) {
  await api.cancelDeal(row.id)
  ElMessage.success('已取消，物品重新开放预定')
  await loadDeals()
}

async function doSignup() {
  if (post.value.section === 'carpool' && !signupContact.value.trim()) {
    return ElMessage.warning('请填写微信号或手机号')
  }
  const payload = {
    note: signupNote.value,
    seats: signupSeats.value,
    contact: signupContact.value.trim(),
  }
  if (post.value.section === 'carpool') await api.carpoolSignup(id, payload)
  else await api.activitySignup(id, payload)
  ElMessage.success('报名申请已提交')
  signupDialog.value = false
  await load()
}

async function cancelSignup() {
  const section = mySignup.value.section
  const signupId = mySignup.value.id
  if (!signupId) return ElMessage.warning('未找到你的报名记录')
  if (section === 'carpool') await api.carpoolCancel(signupId)
  else await api.activityCancel(signupId)
  ElMessage.success('已取消报名')
  await load()
}

async function reviewSignup(row, action) {
  if (post.value.section === 'carpool') await api.carpoolReview(row.id, action)
  else await api.activityReview(row.id, action)
  await loadSignups()
  if (post.value.section === 'carpool' && action === 'approve') {
    await showContacts(row.id)
  }
}

async function showContacts(signupId) {
  const contacts = await api.carpoolContacts(signupId)
  await ElMessageBox.alert(
    `发布者联系方式：${contacts.publisher_contact || '未填写'}\n同行者联系方式：${contacts.applicant_contact || '未填写'}`,
    '拼车匹配已确认',
    { confirmButtonText: '知道了' },
  )
}

async function applyCarpoolMatch(candidate) {
  const { value } = await ElMessageBox.prompt(
    '请填写微信号或手机号',
    '申请拼车匹配',
    { inputValue: '' },
  )
  if (!value?.trim()) return ElMessage.warning('请填写联系方式')
  await api.carpoolSignup(candidate.post_id, {
    seats: 1,
    note: `通过拼车匹配关联我的帖子 ${post.value.id}`,
    contact: value.trim(),
  })
  ElMessage.success('匹配申请已发送，等待对方审核')
}

async function inviteCarpoolMatch(candidate) {
  await api.carpoolInvite(post.value.id, candidate.post_id)
  ElMessage.success('同行邀请已发送')
}

async function closePost() {
  await api.closePost(id)
  ElMessage.success('已标记为结束')
  await load()
}

async function review(action) {
  let reason = ''
  if (action !== 'approve') {
    const { value } = await ElMessageBox.prompt('请输入原因', '审核', { inputValue: '内容不符合分区规范' })
    reason = value
  }
  post.value = await api.reviewPost(id, { action, reason })
  ElMessage.success('审核完成')
}

async function removePost() {
  await api.removePost(id)
  ElMessage.success('已删除')
  router.push('/home')
}

async function doReport() {
  await api.report({ target_type: 'post', target_id: id, reason: reportReason.value })
  reportVisible.value = false
  ElMessage.success('举报已提交，处理结果会通过站内通知告知你')
}

async function doMessage() {
  await api.sendMessage({ receiver_id: post.value.author.id, body: messageBody.value })
  messageDialog.value = false
  ElMessage.success('消息已发送')
}

onMounted(load)
</script>

<style scoped>
.comment { padding: 8px 0; border-bottom: 1px dashed #eef1f7; }
.comment.child { margin-left: 28px; background: #fafbfe; border-radius: 8px; padding-left: 10px; }
.rec { border: 1px solid #e8ecf5; border-radius: 10px; padding: 12px 14px; cursor: pointer; }
.rec:hover { border-color: #2b6cff; }
</style>
