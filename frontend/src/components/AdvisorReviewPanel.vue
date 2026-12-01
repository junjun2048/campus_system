<template>
  <div class="advisor-reviews">
    <div class="between">
      <h3 style="margin: 0">匿名评价（{{ total }}）</h3>
      <template v-if="auth.isLogin">
        <div class="row">
          <el-tag v-if="myReview" :type="statusType(myReview.status)">
            {{ REVIEW_STATUS_LABELS[myReview.status] || '未知状态' }}
          </el-tag>
          <el-button type="primary" :disabled="postStatus !== 'published'" @click="openForm">
            {{ myReview ? '编辑我的评价' : '我要评价' }}
          </el-button>
          <el-button v-if="myReview" @click="removeMine">删除</el-button>
        </div>
      </template>
      <el-button v-else type="primary" plain @click="$router.push('/login')">登录后评价</el-button>
    </div>

    <div v-if="myReview" class="muted" style="margin-top: 8px">
      <template v-if="myReview.status === 'rejected'">
        未通过审核：{{ myReview.reject_reason }}，可修改后重新提交。
      </template>
      <template v-else-if="myReview.status === 'pending'">
        已提交，等待管理员审核；审核通过后对其他用户匿名展示。
      </template>
      <template v-else>已公开，对其他用户匿名展示。</template>
    </div>

    <el-empty v-if="!reviews.length" description="还没有公开评价" :image-size="70" />
    <div v-for="review in reviews" :key="review.id" class="review">
      <div class="between">
        <div class="row">
          <el-tag size="small" type="info">{{ review.stage || '未填写阶段' }}</el-tag>
          <span v-if="review.grad_year" class="muted">{{ review.grad_year }} 年</span>
          <span class="muted">综合 {{ review.score_overall.toFixed(1) }}</span>
        </div>
        <div class="row">
          <span class="muted">{{ fmtTime(review.created_at) }}</span>
          <el-button v-if="auth.isLogin" link type="danger" @click="report(review)">举报</el-button>
        </div>
      </div>
      <div class="row rating-summary">
        <span v-for="(label, field) in DIM_LABELS" :key="field" class="muted">
          {{ label }} {{ review[field] }} 星
        </span>
      </div>
      <p class="content">{{ review.content || '（未填写文字评价）' }}</p>
      <div v-if="review.tags?.length" class="row" style="gap: 6px; flex-wrap: wrap">
        <el-tag v-for="tag in review.tags" :key="tag" size="small" type="warning" effect="plain">
          {{ tag }}
        </el-tag>
      </div>
    </div>

    <el-pagination v-if="total > pageSize" background layout="prev, pager, next"
                   :total="total" :page-size="pageSize" :current-page="pageNo"
                   @current-change="onPage"
                   style="justify-content: center; margin-top: 14px" />

    <el-dialog v-model="formVisible" :title="myReview ? '编辑我的评价' : '提交匿名评价'" width="620px">
      <el-form :model="form" label-width="90px">
        <el-form-item v-for="dimension in dimensions" :key="dimension.field" :label="dimension.label">
          <el-rate v-model="form[dimension.field]" show-score />
        </el-form-item>
        <el-form-item label="就读阶段">
          <el-select v-model="form.stage" clearable placeholder="选填" style="width: 200px">
            <el-option v-for="stage in meta.stages" :key="stage" :label="stage" :value="stage" />
          </el-select>
          <el-input v-model="form.grad_year" placeholder="入学或毕业年份" style="width: 180px; margin-left: 10px" />
        </el-form-item>
        <el-form-item label="印象标签">
          <el-select v-model="form.tags" multiple filterable style="width: 100%" placeholder="可多选">
            <el-option v-for="tag in meta.tags" :key="tag" :label="tag" :value="tag" />
          </el-select>
        </el-form-item>
        <el-form-item label="文字评价">
          <el-input v-model="form.content" type="textarea" :rows="5" maxlength="2000" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">提交审核</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'
import { REVIEW_STATUS_LABELS, fmtTime, statusType } from '@/utils/format'

const props = defineProps({
  postId: { type: Number, required: true },
  postStatus: { type: String, default: '' },
})

const DIM_LABELS = {
  rating_guidance: '学术指导',
  rating_relation: '师生关系',
  rating_support: '补助待遇',
  rating_career: '推荐就业',
}

const auth = useAuthStore()
const reviews = ref([])
const total = ref(0)
const myReview = ref(null)
const meta = ref({ dimensions: [], tags: [], stages: [] })
const dimensions = ref([])
const pageNo = ref(1)
const pageSize = ref(10)
const saving = ref(false)
const formVisible = ref(false)
const form = reactive({
  rating_guidance: 5,
  rating_relation: 5,
  rating_support: 3,
  rating_career: 3,
  content: '',
  tags: [],
  stage: '',
  grad_year: '',
})

async function load() {
  const data = await api.advisorReviews(props.postId, { page: pageNo.value, page_size: pageSize.value })
  reviews.value = data.items
  total.value = data.total
  if (auth.isLogin) {
    myReview.value = await api.myAdvisorReview(props.postId).catch(() => null)
  }
}

function onPage(page) {
  pageNo.value = page
  load()
}

function openForm() {
  if (myReview.value) {
    Object.assign(form, {
      rating_guidance: myReview.value.rating_guidance,
      rating_relation: myReview.value.rating_relation,
      rating_support: myReview.value.rating_support,
      rating_career: myReview.value.rating_career,
      content: myReview.value.content,
      tags: myReview.value.tags || [],
      stage: myReview.value.stage || '',
      grad_year: myReview.value.grad_year || '',
    })
  }
  formVisible.value = true
}

async function submit() {
  saving.value = true
  try {
    await api.submitAdvisorReview(props.postId, { ...form })
    ElMessage.success('评价已提交，等待管理员审核')
    formVisible.value = false
    await load()
    emit('changed')
  } finally {
    saving.value = false
  }
}

async function removeMine() {
  await ElMessageBox.confirm('确认删除你的评价？', '提示', { type: 'warning' })
  await api.deleteAdvisorReview(myReview.value.id)
  ElMessage.success('已删除')
  await load()
  emit('changed')
}

async function report(review) {
  const { value } = await ElMessageBox.prompt('请填写举报理由', '举报评价', {
    inputValue: '疑似不实或包含个人隐私信息',
  })
  await api.report({ target_type: 'advisor_review', target_id: review.id, reason: value })
  ElMessage.success('举报已提交')
}

const emit = defineEmits(['changed'])

onMounted(async () => {
  meta.value = await api.advisorMeta().catch(() => ({ dimensions: [], tags: [], stages: [] }))
  dimensions.value = meta.value.dimensions
  await load()
})
</script>

<style scoped>
.advisor-reviews { border-top: 1px solid #e8ecf5; margin-top: 18px; padding-top: 16px; }
.review { border-top: 1px dashed #eef1f7; padding: 12px 0; }
.rating-summary { gap: 16px; margin-top: 8px; flex-wrap: wrap; }
.content { color: #3d4353; margin: 8px 0 6px; white-space: pre-wrap; }
</style>

