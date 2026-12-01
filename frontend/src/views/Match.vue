<template>
  <div class="page" v-loading="loading">
    <!-- 第一次进入：必须先填写问卷 -->
    <div class="card" v-if="loaded && !hasProfile">
      <h2>先花 1 分钟填一份匹配问卷</h2>
      <MatchProfileForm :initial="null" :saving="saving" submit-text="提交问卷并开始匹配"
                        @submit="save" />
    </div>

    <!-- 已填问卷：看推荐 -->
    <template v-if="loaded && hasProfile">
      <div class="card">
        <div class="between">
          <div>
            <h2 style="margin: 0">为你推荐的同学</h2>
            <div class="muted" v-if="exhausted">已到列表末尾</div>
          </div>
          <div class="row">
            <el-button :loading="loadingRecs" @click="nextBatch">
              {{ exhausted ? '重新从头看' : '换一批新人' }}
            </el-button>
            <el-button @click="editVisible = true">修改问卷</el-button>
          </div>
        </div>

        <div class="grid-2" style="margin-top: 16px">
          <div v-for="r in recs" :key="r.user_id" class="rec-card">
            <div class="between">
              <b>{{ r.nickname }}</b>
              <el-tag type="success" effect="dark">{{ r.score }} 分</el-tag>
            </div>
            <div class="muted" style="margin: 6px 0">{{ genderText(r.gender) }} · {{ r.grade || '年级未填' }}</div>
            <div class="row" style="flex-wrap: wrap; gap: 6px">
              <el-tag v-for="t in r.interests" :key="t" size="small" type="info">{{ t }}</el-tag>
            </div>
            <p class="intro">{{ r.intro || '（对方还没有填写自我介绍）' }}</p>
            <div class="muted">匹配理由：{{ r.reason }}</div>
            <div class="row" style="margin-top: 10px">
              <el-button type="primary" @click="createPair(r)">发起匹配</el-button>
              <el-button @click="skip(r)">不感兴趣</el-button>
            </div>
          </div>
        </div>

        <el-empty v-if="!recs.length && !loadingRecs" :image-size="80"
                  description="暂时没有新的推荐了，等更多人填写问卷，或过段时间再来看看" />
      </div>

      <div class="card">
        <h3>我的匹配</h3>
        <el-empty v-if="!pairs.length" description="还没有匹配记录" :image-size="70" />
        <el-table v-else :data="pairs" style="margin-top: 10px">
          <el-table-column label="对方" width="120">
            <template #default="{ row }">{{ row.partner?.nickname }}</template>
          </el-table-column>
          <el-table-column prop="score" label="匹配分" width="90" />
          <el-table-column label="状态" width="200">
            <template #default="{ row }">
              <el-tag v-if="isBothAgreed(row)" type="success">双向同意</el-tag>
              <el-tag v-else-if="row.status === 'rejected'" type="danger">已拒绝</el-tag>
              <el-tag v-else-if="row.my_agreed && !row.partner_agreed" type="info">我已同意，等待对方</el-tag>
              <el-tag v-else-if="!row.my_agreed && row.partner_agreed" type="warning">对方已同意，等你回应</el-tag>
              <el-tag v-else type="warning">待双方确认</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="对方联系方式" min-width="200">
            <template #default="{ row }">
              <span v-if="row.partner_contact">{{ row.partner_contact }}</span>
              <span v-else-if="isBothAgreed(row)" class="muted">对方未填写联系方式</span>
              <span v-else class="muted">🔒 双向同意后才可见</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="240">
            <template #default="{ row }">
              <el-button v-if="row.status === 'pending' && !row.my_agreed" size="small" type="primary"
                         @click="act(row, 'agree')">同意</el-button>
              <el-button v-if="row.status === 'pending' && !row.my_agreed" size="small"
                         @click="act(row, 'reject')">拒绝</el-button>
              <el-button v-if="row.status === 'pending' && row.my_agreed" size="small"
                         @click="act(row, 'reject')">取消匹配</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </template>

    <!-- 修改问卷 -->
    <el-dialog v-model="editVisible" title="修改匹配问卷" width="640px">
      <MatchProfileForm :initial="profile" :saving="saving" :contact-saved="contactSaved"
                        submit-text="保存修改" @submit="save" />
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { api } from '@/api'
import MatchProfileForm from '@/components/MatchProfileForm.vue'

const PAGE_SIZE = 4

const loading = ref(true)
const loadingRecs = ref(false)
const saving = ref(false)
const loaded = ref(false)
const hasProfile = ref(false)
const contactSaved = ref(false)
const profile = ref(null)
const recs = ref([])
const pairs = ref([])
const offset = ref(0)
const exhausted = ref(false)
const editVisible = ref(false)

const genderText = (g) => ({ female: '女', male: '男', other: '其他' }[g] || '未知')

async function loadProfile() {
  try {
    const p = await api.matchProfile()
    profile.value = p
    hasProfile.value = !!p
    contactSaved.value = !!(p && p.contact_set)
  } catch (e) {
    hasProfile.value = false
  }
}

async function loadRecs() {
  if (!hasProfile.value) {
    recs.value = []
    return
  }
  loadingRecs.value = true
  try {
    const data = await api.recommendations(PAGE_SIZE, offset.value)
    recs.value = data
    exhausted.value = data.length < PAGE_SIZE
  } finally {
    loadingRecs.value = false
  }
}

async function loadPairs() {
  pairs.value = await api.matchPairs()
  return pairs.value
}

async function nextBatch() {
  if (exhausted.value) {
    offset.value = 0
    await loadRecs()
    ElMessage.info('已重新从头推荐')
    return
  }
  offset.value += PAGE_SIZE
  await loadRecs()
}

async function save(payload) {
  saving.value = true
  try {
    await api.saveMatchProfile(payload)
    ElMessage.success(hasProfile.value ? '问卷已更新' : '问卷已提交，开始为你匹配')
    editVisible.value = false
    await loadProfile()
    offset.value = 0
    await loadRecs()
  } catch (e) {
    /* 错误提示由请求拦截器给出 */
  } finally {
    saving.value = false
  }
}

async function createPair(row) {
  try {
    await api.createPair(row.user_id)
  } catch (e) {
    return
  }
  ElMessage.success(`已向 ${row.nickname} 发起匹配（你已同意），等待对方回应`)
  recs.value = recs.value.filter((r) => r.user_id !== row.user_id)   // 立即从推荐中移除
  await loadPairs()
}

async function skip(row) {
  await api.skipCandidate(row.user_id)
  recs.value = recs.value.filter((r) => r.user_id !== row.user_id)
  ElMessage.info(`已忽略 ${row.nickname}，不会再推荐`)
}

async function act(row, action) {
  const result = await api.pairAction(row.id, action)
  const updatedPairs = await loadPairs()
  const updated = updatedPairs.find((item) => item.id === row.id)
  if (action === 'agree' && isBothAgreed(result) && updated && !updated.partner_contact) {
    try {
      const contact = await api.revealPair(row.id)
      updated.partner_contact = contact.partner_contact
    } catch (e) {
      /* 对方未填写联系方式时保持空值 */
    }
  }
}

const isBothAgreed = (row) => row.status === 'both_agreed' || (row.my_agreed && row.partner_agreed)

onMounted(async () => {
  await loadProfile()
  await loadRecs()
  await loadPairs()
  loaded.value = true
  loading.value = false
})
</script>

<style scoped>
.rec-card { border: 1px solid #e8ecf5; border-radius: 12px; padding: 14px 16px; background: #fff; }
.intro { color: #58617a; margin: 8px 0 6px; min-height: 40px; }
</style>
