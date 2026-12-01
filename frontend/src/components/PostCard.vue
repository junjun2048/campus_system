<template>
  <div class="card post-card" @click="go">
    <div class="between">
      <div class="row">
        <span class="section-tag">{{ SECTION_LABELS[post.section] || '其他分区' }}</span>
        <span class="muted" v-if="post.kind">{{ KIND_LABELS[post.kind] || '其他类型' }}</span>
      </div>
      <el-tag size="small" :type="statusType(post.status)">{{ STATUS_LABELS[post.status] || '未知状态' }}</el-tag>
    </div>
    <h3 class="title">{{ displayTitle }}</h3>
    <p class="excerpt">{{ post.body }}</p>
    <div class="row" v-if="post.details && Object.keys(post.details).length">
      <el-tag size="small" type="info" v-if="post.details.price !== undefined && post.details.price !== null">
        ￥{{ post.details.price }}
      </el-tag>
      <el-tag size="small" type="info" v-if="post.details.seats_left !== undefined">
        余座 {{ post.details.seats_left }}
      </el-tag>
      <el-tag size="small" type="info" v-if="post.details.place">地点：{{ post.details.place }}</el-tag>
      <el-tag size="small" type="info" v-if="post.details.origin">
        {{ post.details.origin }} → {{ post.details.destination }}
      </el-tag>
      <el-tag size="small" type="success" v-if="post.section === 'advisor' && post.details.college">
        {{ post.details.college }}
      </el-tag>
      <el-tag size="small" type="warning" v-if="post.section === 'advisor'">
        {{ post.details.review_count || 0 }} 条匿名评价
      </el-tag>
    </div>
    <div class="between footer">
      <span class="muted">
        {{ post.author?.nickname || '匿名' }} · {{ fmtTime(post.created_at) }}
        <el-tag v-if="post.risk_level !== 'none'" size="small" type="warning" effect="plain">风险提示</el-tag>
      </span>
      <span class="muted">
        👁 {{ post.view_count }} · 👍 {{ post.like_count }} · ⭐ {{ post.favorite_count }} · 💬 {{ post.comment_count }}
      </span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { KIND_LABELS, SECTION_LABELS, STATUS_LABELS, advisorPostTitle, fmtTime, statusType } from '@/utils/format'

const props = defineProps({ post: { type: Object, required: true } })
const router = useRouter()
const displayTitle = computed(() => {
  if (props.post.section !== 'advisor') return props.post.title
  return advisorPostTitle(props.post)
})
const go = () => router.push(`/post/${props.post.id}`)
</script>

<style scoped>
.post-card { cursor: pointer; transition: transform 0.15s, box-shadow 0.15s; }
.post-card:hover { transform: translateY(-2px); box-shadow: 0 6px 18px rgba(20, 40, 80, 0.1); }
.title { margin: 10px 0 6px; font-size: 17px; }
.excerpt { color: #58617a; margin: 0 0 10px; display: -webkit-box; -webkit-line-clamp: 2;
  -webkit-box-orient: vertical; overflow: hidden; }
.footer { margin-top: 10px; }
</style>
