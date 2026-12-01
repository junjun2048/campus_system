<template>
  <div class="page">
    <div class="card">
      <h2>我的交易</h2>
      <el-empty v-if="!deals.length" description="暂无交易记录" />
      <el-table :data="deals" v-else style="margin-top: 12px">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="post_title" label="物品" />
        <el-table-column label="角色" width="90">
          <template #default="{ row }">
            {{ row.seller_id === auth.user?.id ? '卖家' : '买家' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="130">
          <template #default="{ row }">{{ DEAL_LABELS[row.status] || '未知状态' }}</template>
        </el-table-column>
        <el-table-column label="凭证签名" min-width="200">
          <template #default="{ row }">
            <span class="muted">{{ row.handoff_ticket ? row.handoff_ticket.slice(0, 24) + '…' : '—' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="300">
          <template #default="{ row }">
            <el-button v-if="isSeller(row) && row.status === 'reserved'" size="small" type="primary" @click="agree(row)">同意</el-button>
            <el-button v-if="row.status === 'agreed'" size="small" type="success" @click="complete(row)">核验交接</el-button>
            <el-button v-if="['reserved','agreed'].includes(row.status)" size="small" @click="cancel(row)">取消</el-button>
            <el-button v-if="row.can_review" size="small" type="warning" @click="openReview(row)">评价对方</el-button>
            <el-tag v-else-if="row.status === 'completed' && row.my_reviewed" size="small" type="success">已评价</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </div>
    <el-dialog v-model="reviewVisible" title="交易评价" width="420px">
      <div style="margin: 12px 0">
        <el-rate v-model="reviewForm.rating" />
      </div>
      <el-input v-model="reviewForm.comment" type="textarea" :rows="3" placeholder="说点什么（可选）" />
      <template #footer>
        <el-button @click="reviewVisible = false">取消</el-button>
        <el-button type="primary" @click="submitReview">提交评价</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'
import { DEAL_LABELS } from '@/utils/format'

const auth = useAuthStore()
const deals = ref([])
const reviewVisible = ref(false)
const reviewForm = reactive({ dealId: null, rating: 5, comment: '' })
const isSeller = (row) => row.seller_id === auth.user?.id

async function load() { deals.value = await api.myDeals() }

async function agree(row) {
  const res = await api.agreeDeal(row.id)
  await ElMessageBox.alert(`核验短码：${res.code}\n\n请在交接时让买家出示；此短码仅展示一次。`,
    '交接凭证已生成', { confirmButtonText: '我已记录' })
  await load()
}
async function complete(row) {
  const { value } = await ElMessageBox.prompt('请输入 8 位核验短码', '交接核验', {
    inputPattern: /^\d{8}$/, inputErrorMessage: '8 位数字',
  })
  await api.completeDeal(row.id, value)
  ElMessage.success('核验通过，交接完成')
  await load()
}
async function cancel(row) { await api.cancelDeal(row.id); await load() }

function openReview(row) {
  reviewForm.dealId = row.id
  reviewForm.rating = 5
  reviewForm.comment = ''
  reviewVisible.value = true
}
async function submitReview() {
  await api.reviewDeal(reviewForm.dealId, { rating: reviewForm.rating, comment: reviewForm.comment })
  ElMessage.success('评价已提交')
  reviewVisible.value = false
  await load()
}

onMounted(load)
</script>
