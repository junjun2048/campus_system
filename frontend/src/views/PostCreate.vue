<template>
  <div class="page" style="max-width: 760px">
    <div class="card">
      <h2>发布帖子</h2>
      <el-form :model="form" label-width="110px">
        <el-form-item label="所属分区">
          <el-select v-model="form.section" @change="onSection">
            <el-option v-for="s in sections" :key="s.section" :label="s.name" :value="s.section" />
          </el-select>
        </el-form-item>
        <el-form-item :label="form.section === 'advisor' ? '导师姓名' : '标题'">
          <el-input v-model="form.title" maxlength="120" show-word-limit />
        </el-form-item>
        <el-form-item :label="form.section === 'advisor' ? '导师简介' : '正文'">
          <el-input v-model="form.body" type="textarea" :rows="5" />
        </el-form-item>

        <!-- 交易 -->
        <template v-if="form.section === 'trade'">
          <el-form-item label="交易类型">
            <el-select v-model="form.details.trade_type">
              <el-option label="出售" value="sell" /><el-option label="求购" value="buy" />
              <el-option label="交换" value="exchange" /><el-option label="借用" value="borrow" />
            </el-select>
          </el-form-item>
          <el-form-item label="价格(元)"><el-input-number v-model="form.details.price" :min="0" /></el-form-item>
          <el-form-item label="成色"><el-input v-model="form.details.condition" /></el-form-item>
          <el-form-item label="地点"><el-input v-model="form.details.location" /></el-form-item>
          <el-form-item label="截止时间">
            <el-date-picker v-model="form.details.deadline" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" />
          </el-form-item>
        </template>

        <!-- 失物 -->
        <template v-if="form.section === 'lost'">
          <el-form-item label="类型">
            <el-radio-group v-model="form.details.lost_type">
              <el-radio value="lost">寻物启事</el-radio><el-radio value="found">拾物招领</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="物品"><el-input v-model="form.details.item_name" /></el-form-item>
          <el-form-item label="地点"><el-input v-model="form.details.place" /></el-form-item>
          <el-form-item label="发生时间">
            <el-date-picker v-model="form.details.happened_at" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" />
          </el-form-item>
          <el-form-item label="挂牌天数"><el-input-number v-model="form.details.keep_days" :min="1" :max="180" /></el-form-item>
        </template>

        <!-- 拼车 -->
        <template v-if="form.section === 'carpool'">
          <el-form-item label="类型">
            <el-radio-group v-model="form.details.direction">
              <el-radio value="offer">余座招拼</el-radio><el-radio value="seek">求拼同行</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="出发地"><el-input v-model="form.details.origin" /></el-form-item>
          <el-form-item label="目的地"><el-input v-model="form.details.destination" /></el-form-item>
          <el-form-item label="出发时间">
            <el-date-picker v-model="form.details.depart_at" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" />
          </el-form-item>
          <el-form-item label="余座数"><el-input-number v-model="form.details.seats_total" :min="1" :max="9" /></el-form-item>
          <el-form-item label="人均分摊(元)"><el-input-number v-model="form.details.price_per_person" :min="0" /></el-form-item>
          <el-form-item label="车辆"><el-input v-model="form.details.vehicle" /></el-form-item>
          <el-form-item label="联系方式">
            <el-input v-model="form.details.contact"
                      placeholder="微信号或手机号，确认拼车后仅发送给同行者" />
          </el-form-item>
        </template>

        <!-- 活动 -->
        <template v-if="form.section === 'activity'">
          <el-form-item label="活动类型">
            <el-select v-model="form.details.activity_type">
              <el-option label="社团招新" value="recruit" /><el-option label="活动宣传" value="promotion" />
              <el-option label="组队报名" value="team" />
            </el-select>
          </el-form-item>
          <el-form-item label="主办方"><el-input v-model="form.details.organizer" /></el-form-item>
          <el-form-item label="地点"><el-input v-model="form.details.place" /></el-form-item>
          <el-form-item label="开始时间">
            <el-date-picker v-model="form.details.start_at" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" />
          </el-form-item>
          <el-form-item label="报名截止">
            <el-date-picker v-model="form.details.signup_deadline" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" />
          </el-form-item>
          <el-form-item label="名额"><el-input-number v-model="form.details.quota" :min="0" /></el-form-item>
        </template>

        <!-- 杂谈 -->
        <template v-if="form.section === 'gossip'">
          <el-form-item label="匿名发布">
            <el-switch v-model="form.is_anonymous" />
          </el-form-item>
        </template>

        <!-- 导师评价 -->
        <template v-if="form.section === 'advisor'">
          <el-form-item label="所属学院">
            <el-input v-model="form.details.college" placeholder="必填" />
          </el-form-item>
          <el-form-item label="系所">
            <el-input v-model="form.details.department" placeholder="选填" />
          </el-form-item>
          <el-form-item label="职称">
            <el-input v-model="form.details.academic_title" placeholder="选填" />
          </el-form-item>
          <el-form-item label="研究方向">
            <el-input v-model="form.details.research" placeholder="选填" />
          </el-form-item>
          <el-form-item label="主页链接">
            <el-input v-model="form.details.homepage" placeholder="选填" />
          </el-form-item>
        </template>

        <el-form-item label="配图/海报">
          <el-upload :show-file-list="false" :http-request="uploadImage" accept="image/*">
            <el-button>上传图片</el-button>
          </el-upload>
          <div class="row" style="margin-top: 8px">
            <el-image v-for="img in form.images" :key="img" :src="img" style="width: 90px; height: 70px; border-radius: 6px" />
          </div>
        </el-form-item>

        <el-form-item label="标签">
          <el-select v-model="form.tags" multiple filterable allow-create default-first-option style="width: 100%">
            <el-option v-for="t in tagPool" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>

        <el-button type="primary" :loading="loading" @click="submit">提交</el-button>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/api'

const router = useRouter()
const sections = ref([])
const loading = ref(false)
const tagPool = ['二手', '免费', '急', '求扩散', '组队', '线下自提']

const form = reactive({
  section: 'trade', title: '', body: '', images: [], tags: [],
  is_anonymous: false,
  details: {
    trade_type: 'sell', price: 0, keep_days: 30, seats_total: 1,
    price_per_person: 0, quota: 0, contact: '',
    college: '', department: '', academic_title: '', research: '', homepage: '',
  },
})

function onSection() {
  form.details = {
    trade_type: 'sell', price: 0, keep_days: 30, seats_total: 1,
    price_per_person: 0, quota: 0, contact: '',
    college: '', department: '', academic_title: '', research: '', homepage: '',
  }
}

async function uploadImage({ file }) {
  const res = await api.upload(file)
  form.images.push(res.url)
  ElMessage.success('图片已上传')
}

async function submit() {
  if (!form.title) return ElMessage.warning('请填写标题')
  if (form.section === 'advisor' && !form.details.college) {
    return ElMessage.warning('请填写导师所属学院')
  }
  loading.value = true
  try {
    if (form.section === 'advisor' && !form.details.research) {
      form.details.research = form.body
    }
    const payload = { ...form, kind: form.kind || '' }
    const created = await api.createPost(payload)
    ElMessage.success('已提交，等待管理员审核')
    router.push(`/post/${created.id}`)
  } catch (e) {
    /* 拦截器提示 */
  } finally {
    loading.value = false
  }
}

onMounted(async () => { sections.value = await api.sections() })
</script>
