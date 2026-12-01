<template>
  <div class="page">
    <div class="card">
      <el-radio-group v-model="filters.section" @change="onSectionChange">
        <el-radio-button value="">全部</el-radio-button>
        <el-radio-button v-for="s in sections" :key="s.section" :value="s.section">
          {{ s.name }}
        </el-radio-button>
      </el-radio-group>

      <div class="row filter-row">
        <el-input v-model="filters.keyword" placeholder="搜索标题或正文" clearable
                  style="max-width: 260px" @keyup.enter="reload" />
        <el-select v-model="filters.sort" style="width: 140px" @change="reload">
          <el-option label="最新发布" value="latest" />
          <el-option label="综合热度" value="hot" />
          <el-option label="最多浏览" value="views" />
          <el-option label="最多评论" value="comments" />
        </el-select>

        <!-- 交易分区筛选 -->
        <template v-if="filters.section === 'trade'">
          <el-select v-model="filters.trade_type" placeholder="交易类型" clearable style="width: 130px" @change="reload">
            <el-option label="出售" value="sell" /><el-option label="求购" value="buy" />
            <el-option label="交换" value="exchange" /><el-option label="借用" value="borrow" />
          </el-select>
          <el-input-number v-model="filters.price_min" :min="0" placeholder="最低价"
                           controls-position="right" style="width: 120px" @change="reload" />
          <span class="muted">—</span>
          <el-input-number v-model="filters.price_max" :min="0" placeholder="最高价"
                           controls-position="right" style="width: 120px" @change="reload" />
        </template>

        <!-- 导师评价学院筛选 -->
        <template v-if="filters.section === 'advisor'">
          <el-select v-model="filters.college" placeholder="按学院筛选" clearable filterable
                     style="width: 210px" @change="reload">
            <el-option v-for="c in collegeOptions" :key="c.college"
                       :label="c.college" :value="c.college" />
          </el-select>
        </template>

        <!-- 失物分区筛选 -->
        <template v-if="filters.section === 'lost'">
          <el-select v-model="filters.lost_type" placeholder="类型" clearable style="width: 140px" @change="reload">
            <el-option label="寻物启事" value="lost" /><el-option label="拾物招领" value="found" />
          </el-select>
        </template>

        <!-- 拼车 / 活动 时间筛选 -->
        <template v-if="['carpool', 'activity'].includes(filters.section)">
          <el-date-picker v-model="dateRange" type="daterange" value-format="YYYY-MM-DD"
                          start-placeholder="开始日期" end-placeholder="结束日期"
                          style="width: 260px" @change="onDateChange" />
        </template>

        <template v-if="filters.section === 'activity'">
          <el-select v-model="filters.activity_type" placeholder="活动类型" clearable
                     style="width: 140px" @change="reload">
            <el-option label="社团招新" value="recruit" /><el-option label="活动宣传" value="promotion" />
            <el-option label="组队报名" value="team" />
          </el-select>
        </template>

        <el-input v-model="filters.tag" placeholder="标签" clearable style="width: 120px" @keyup.enter="reload" />

        <el-button type="primary" @click="reload">搜索</el-button>
        <el-button @click="reset">重置</el-button>
        <div style="flex: 1"></div>
        <el-button type="success" @click="$router.push('/create')" v-if="auth.isStudent">发布帖子</el-button>
      </div>
    </div>

    <div v-loading="loading">
      <el-empty v-if="!posts.length" description="暂无符合条件的帖子" />
      <PostCard v-for="p in posts" :key="p.id" :post="p" />
    </div>

    <div v-if="!loading" class="muted result-count">共 {{ total }} 条符合条件的帖子</div>

    <el-pagination
      v-if="total > pageSize"
      background layout="prev, pager, next"
      :total="total" :page-size="pageSize" :current-page="page"
      @current-change="onPage"
      style="justify-content: center; margin-top: 16px"
    />
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'
import PostCard from '@/components/PostCard.vue'

const auth = useAuthStore()
const route = useRoute()
const sections = ref([])
const collegeOptions = ref([])
const posts = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(8)
const loading = ref(false)
const dateRange = ref(null)
let loadSequence = 0

const filters = reactive({
  section: '', keyword: '', sort: 'latest',
  trade_type: null, price_min: null, price_max: null,
  college: '', lost_type: null, activity_type: null, tag: '',
})

function onSectionChange() { reset(false); reload() }

function onDateChange(value) {
  filters.date_from = value && value[0] ? `${value[0]}T00:00:00` : null
  filters.date_to = value && value[1] ? `${value[1]}T23:59:59` : null
  reload()
}

function reset(clearSection = true) {
  filters.keyword = ''
  filters.sort = 'latest'
  filters.trade_type = null
  filters.price_min = null
  filters.price_max = null
  filters.college = ''
  filters.lost_type = null
  filters.activity_type = null
  filters.tag = ''
  filters.date_from = null
  filters.date_to = null
  dateRange.value = null
  if (clearSection) filters.section = ''
}

async function reload() {
  page.value = 1
  await load()
}

async function load() {
  const sequence = ++loadSequence
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value, sort: filters.sort }
    for (const key of ['section', 'keyword', 'trade_type', 'price_min', 'price_max',
                       'college', 'lost_type', 'activity_type', 'date_from', 'date_to', 'tag']) {
      const v = filters[key]
      if (v !== null && v !== undefined && v !== '') params[key] = v
    }
    const data = await api.posts(params)
    if (sequence !== loadSequence) return
    posts.value = data.items
    total.value = data.total
  } finally {
    if (sequence === loadSequence) loading.value = false
  }
}

function onPage(p) {
  page.value = p
  load()
}

onMounted(async () => {
  ;[sections.value, collegeOptions.value] = await Promise.all([
    api.sections(),
    api.advisorColleges(),
  ])
  const section = typeof route.query.section === 'string' ? route.query.section : ''
  if (section && sections.value.some((item) => item.section === section)) {
    filters.section = section
  }
  await load()
})

watch(() => route.query.section, (section) => {
  if (typeof section === 'string' && sections.value.some((item) => item.section === section)) {
    filters.section = section
    reload()
  }
})
</script>

<style scoped>
.filter-row { margin-top: 14px; flex-wrap: wrap; gap: 10px; }
.result-count { margin: 12px 2px 0; text-align: right; }
</style>
