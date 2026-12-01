import assert from 'node:assert/strict'

import {
  ACTION_LABELS,
  DEAL_LABELS,
  REPORT_STATUS_LABELS,
  REVIEW_STATUS_LABELS,
  ROLE_LABELS,
  SECTION_LABELS,
  SIGNUP_LABELS,
  STATUS_LABELS,
  advisorPostTitle,
  targetText,
} from '../src/utils/format.js'

const hasChinese = (value) => /[\u3400-\u9fff]/.test(value)
const hasLatin = (value) => /[A-Za-z]/.test(value)

function checkChineseLabels() {
  const labels = [
    ...Object.values(SECTION_LABELS),
    ...Object.values(STATUS_LABELS),
    ...Object.values(DEAL_LABELS),
    ...Object.values(SIGNUP_LABELS),
    ...Object.values(REVIEW_STATUS_LABELS),
    ...Object.values(REPORT_STATUS_LABELS),
    ...Object.values(ROLE_LABELS),
    ...Object.values(ACTION_LABELS),
  ]
  assert.equal(Object.keys(SECTION_LABELS).length, 7)
  for (const label of labels) {
    assert.equal(hasChinese(label), true, label)
    assert.equal(hasLatin(label), false, label)
  }
}

function checkAdvisorTitle() {
  assert.equal(
    advisorPostTitle({ title: '张三', details: { college: '计算机学院' } }),
    '计算机学院张三老师怎么样',
  )
  assert.equal(
    advisorPostTitle({ title: '李老师', details: { college: '文学院' } }),
    '文学院李老师怎么样',
  )
}

function checkTargetText() {
  assert.equal(targetText('post:12'), '帖子 #12')
  assert.equal(targetText('post:1->post:2'), '帖子 #1 → 帖子 #2')
  assert.equal(targetText('unknown:9'), '相关对象')
  assert.equal(targetText(''), '无')
}

checkChineseLabels()
checkAdvisorTitle()
checkTargetText()
console.log('前端中文展示与标题规则检查通过')
