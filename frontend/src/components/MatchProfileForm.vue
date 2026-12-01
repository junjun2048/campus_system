<template>
  <el-form :model="form" label-width="100px" style="max-width: 560px">
    <el-form-item label="我的性别">
      <el-radio-group v-model="form.gender">
        <el-radio value="female">女</el-radio>
        <el-radio value="male">男</el-radio>
        <el-radio value="other">其他</el-radio>
      </el-radio-group>
    </el-form-item>
    <el-form-item label="年级">
      <el-input v-model="form.grade" placeholder="如：大三" />
    </el-form-item>
    <el-form-item label="期望性别">
      <el-radio-group v-model="form.expect_gender">
        <el-radio value="female">女</el-radio>
        <el-radio value="male">男</el-radio>
        <el-radio value="other">不限</el-radio>
      </el-radio-group>
    </el-form-item>
    <el-form-item label="兴趣标签">
      <el-select v-model="form.interests" multiple filterable allow-create default-first-option
                 placeholder="可多选，也可直接输入自定义标签" style="width: 100%">
        <el-option v-for="t in tagPool" :key="t" :label="t" :value="t" />
      </el-select>
    </el-form-item>
    <el-form-item label="自我介绍">
      <el-input v-model="form.intro" type="textarea" :rows="3" placeholder="写点什么，让别人更了解你" />
    </el-form-item>
    <el-form-item label="联系方式">
          <el-input v-model="form.contact"
                :placeholder="contactSaved ? '已保存；留空表示不修改' : '填写联系方式'" />
    </el-form-item>
    <el-form-item>
      <el-button type="primary" size="large" :loading="saving" @click="submit">{{ submitText }}</el-button>
      <slot name="extra"></slot>
    </el-form-item>
  </el-form>
</template>

<script setup>
import { reactive, watch } from 'vue'

const props = defineProps({
  initial: { type: Object, default: null },
  saving: { type: Boolean, default: false },
  contactSaved: { type: Boolean, default: false },
  submitText: { type: String, default: '提交问卷' },
})
const emit = defineEmits(['submit'])

const tagPool = ['读书', '音乐', '电影', '旅行', '摄影', '跑步', '篮球', '游戏',
                 '美食', '编程', '绘画', '健身', '动漫', '桌游']

const blank = () => ({ gender: 'female', grade: '', expect_gender: 'male',
                       interests: [], intro: '', contact: '' })
const form = reactive(blank())

watch(() => props.initial, (p) => {
  if (!p) {
    Object.assign(form, blank())
    return
  }
  Object.assign(form, {
    gender: p.gender, grade: p.grade, expect_gender: p.expect_gender,
    interests: p.interests || [], intro: p.intro, contact: '',
  })
}, { immediate: true })

function submit() {
  emit('submit', { ...form })
}
</script>
