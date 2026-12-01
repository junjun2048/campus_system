<template>
  <div class="page">
    <div class="card" style="display: grid; grid-template-columns: 280px 1fr; gap: 16px; min-height: 460px">
      <div>
        <div class="between">
          <h3 style="margin: 0">会话</h3>
          <el-tag v-if="unreadTotal" type="danger" size="small">未读 {{ unreadTotal }}</el-tag>
        </div>
        <el-empty v-if="!conversations.length" description="暂无会话" :image-size="60" />
        <div v-for="c in conversations" :key="c.conv_key"
             class="conv" :class="{ active: current?.conv_key === c.conv_key }"
             @click="open(c)">
          <div class="between">
            <b>{{ c.partner?.nickname }}</b>
            <el-badge v-if="c.unread" :value="c.unread" />
          </div>
          <div class="muted">{{ c.last_message }}</div>
        </div>
      </div>
      <div>
        <template v-if="current">
          <h3>{{ current.partner?.nickname }}</h3>
          <el-button v-if="hasMore" link type="primary" @click="loadMore">加载更早的消息</el-button>
          <div class="thread">
            <div v-for="m in messages" :key="m.id" class="bubble" :class="{ mine: m.sender_id === auth.user?.id }">
              {{ m.body }}
            </div>
          </div>
          <div class="row" style="margin-top: 12px">
            <el-input v-model="body" placeholder="输入消息…" @keyup.enter="send" />
            <el-button type="primary" @click="send">发送</el-button>
          </div>
        </template>
        <el-empty v-else description="选择左侧会话开始聊天" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { api } from '@/api'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const conversations = ref([])
const current = ref(null)
const messages = ref([])
const body = ref('')
const page = ref(1)
const hasMore = ref(false)
const unreadTotal = ref(0)

async function load() {
  conversations.value = await api.conversations()
  unreadTotal.value = conversations.value.reduce((sum, c) => sum + (c.unread || 0), 0)
}

async function open(conv) {
  current.value = conv
  page.value = 1
  messages.value = await api.thread(conv.partner.id, 1)
  hasMore.value = messages.value.length >= 50
  await api.markRead(conv.partner.id)
  await load()
}

async function loadMore() {
  page.value += 1
  const older = await api.thread(current.value.partner.id, page.value)
  hasMore.value = older.length >= 50
  const known = new Set(messages.value.map((m) => m.id))
  messages.value = [...older.filter((m) => !known.has(m.id)), ...messages.value]
}

async function send() {
  if (!body.value.trim()) return
  await api.sendMessage({ receiver_id: current.value.partner.id, body: body.value })
  body.value = ''
  messages.value = await api.thread(current.value.partner.id, page.value)
  await load()
}

onMounted(load)
</script>

<style scoped>
.conv { padding: 10px; border-radius: 8px; cursor: pointer; }
.conv.active { background: #eef3ff; }
.thread { margin-top: 12px; max-height: 340px; overflow-y: auto; }
.bubble { background: #f1f3f8; padding: 8px 12px; border-radius: 10px; margin: 6px 0; max-width: 70%; }
.bubble.mine { background: #d7e7ff; margin-left: auto; }
</style>
