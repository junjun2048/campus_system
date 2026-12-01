import { _ as _export_sfc, u as useAuthStore, p as onMounted, o as openBlock, c as createElementBlock, a as createBaseVNode, t as toDisplayString, s as unref, l as createBlock, w as withCtx, e as createTextVNode, m as createCommentVNode, b as createVNode, F as Fragment, x as renderList, j as ref, r as resolveComponent, i as reactive, n as api, E as ElMessage, z as ElMessageBox, v as withDirectives, h as withKeys, g as useRoute, y as resolveDirective, A as computed, f as useRouter, d as withModifiers, B as normalizeClass } from './index-BkA-BC23.js';
import { R as REVIEW_STATUS_LABELS, s as statusType, f as fmtTime, K as KIND_LABELS, a as advisorPostTitle, S as STATUS_LABELS, D as DEAL_LABELS, b as SIGNUP_LABELS } from './format-BT1uenj9.js';

const _hoisted_1$1 = { class: "advisor-reviews" };
const _hoisted_2$1 = { class: "between" };
const _hoisted_3$1 = { style: {"margin":"0"} };
const _hoisted_4$1 = {
  key: 0,
  class: "row"
};
const _hoisted_5$1 = {
  key: 0,
  class: "muted",
  style: {"margin-top":"8px"}
};
const _hoisted_6$1 = { class: "between" };
const _hoisted_7$1 = { class: "row" };
const _hoisted_8$1 = {
  key: 0,
  class: "muted"
};
const _hoisted_9$1 = { class: "muted" };
const _hoisted_10$1 = { class: "row" };
const _hoisted_11$1 = { class: "muted" };
const _hoisted_12$1 = { class: "row rating-summary" };
const _hoisted_13$1 = { class: "content" };
const _hoisted_14$1 = {
  key: 0,
  class: "row",
  style: {"gap":"6px","flex-wrap":"wrap"}
};


const _sfc_main$1 = {
  __name: 'AdvisorReviewPanel',
  props: {
  postId: { type: Number, required: true },
  postStatus: { type: String, default: '' },
},
  emits: ['changed'],
  setup(__props, { emit: __emit }) {

const props = __props;

const DIM_LABELS = {
  rating_guidance: '学术指导',
  rating_relation: '师生关系',
  rating_support: '补助待遇',
  rating_career: '推荐就业',
};

const auth = useAuthStore();
const reviews = ref([]);
const total = ref(0);
const myReview = ref(null);
const meta = ref({ dimensions: [], tags: [], stages: [] });
const dimensions = ref([]);
const pageNo = ref(1);
const pageSize = ref(10);
const saving = ref(false);
const formVisible = ref(false);
const form = reactive({
  rating_guidance: 5,
  rating_relation: 5,
  rating_support: 3,
  rating_career: 3,
  content: '',
  tags: [],
  stage: '',
  grad_year: '',
});

async function load() {
  const data = await api.advisorReviews(props.postId, { page: pageNo.value, page_size: pageSize.value });
  reviews.value = data.items;
  total.value = data.total;
  if (auth.isLogin) {
    myReview.value = await api.myAdvisorReview(props.postId).catch(() => null);
  }
}

function onPage(page) {
  pageNo.value = page;
  load();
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
    });
  }
  formVisible.value = true;
}

async function submit() {
  saving.value = true;
  try {
    await api.submitAdvisorReview(props.postId, { ...form });
    ElMessage.success('评价已提交，等待管理员审核');
    formVisible.value = false;
    await load();
    emit('changed');
  } finally {
    saving.value = false;
  }
}

async function removeMine() {
  await ElMessageBox.confirm('确认删除你的评价？', '提示', { type: 'warning' });
  await api.deleteAdvisorReview(myReview.value.id);
  ElMessage.success('已删除');
  await load();
  emit('changed');
}

async function report(review) {
  const { value } = await ElMessageBox.prompt('请填写举报理由', '举报评价', {
    inputValue: '疑似不实或包含个人隐私信息',
  });
  await api.report({ target_type: 'advisor_review', target_id: review.id, reason: value });
  ElMessage.success('举报已提交');
}

const emit = __emit;

onMounted(async () => {
  meta.value = await api.advisorMeta().catch(() => ({ dimensions: [], tags: [], stages: [] }));
  dimensions.value = meta.value.dimensions;
  await load();
});

return (_ctx, _cache) => {
  const _component_el_tag = resolveComponent("el-tag");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_empty = resolveComponent("el-empty");
  const _component_el_pagination = resolveComponent("el-pagination");
  const _component_el_rate = resolveComponent("el-rate");
  const _component_el_form_item = resolveComponent("el-form-item");
  const _component_el_option = resolveComponent("el-option");
  const _component_el_select = resolveComponent("el-select");
  const _component_el_input = resolveComponent("el-input");
  const _component_el_form = resolveComponent("el-form");
  const _component_el_dialog = resolveComponent("el-dialog");

  return (openBlock(), createElementBlock("div", _hoisted_1$1, [
    createBaseVNode("div", _hoisted_2$1, [
      createBaseVNode("h3", _hoisted_3$1, "匿名评价（" + toDisplayString(total.value) + "）", 1),
      (unref(auth).isLogin)
        ? (openBlock(), createElementBlock("div", _hoisted_4$1, [
            (myReview.value)
              ? (openBlock(), createBlock(_component_el_tag, {
                  key: 0,
                  type: unref(statusType)(myReview.value.status)
                }, {
                  default: withCtx(() => [
                    createTextVNode(toDisplayString(unref(REVIEW_STATUS_LABELS)[myReview.value.status] || '未知状态'), 1)
                  ]),
                  _: 1
                }, 8, ["type"]))
              : createCommentVNode("", true),
            createVNode(_component_el_button, {
              type: "primary",
              disabled: __props.postStatus !== 'published',
              onClick: openForm
            }, {
              default: withCtx(() => [
                createTextVNode(toDisplayString(myReview.value ? '编辑我的评价' : '我要评价'), 1)
              ]),
              _: 1
            }, 8, ["disabled"]),
            (myReview.value)
              ? (openBlock(), createBlock(_component_el_button, {
                  key: 1,
                  onClick: removeMine
                }, {
                  default: withCtx(() => [...(_cache[7] || (_cache[7] = [
                    createTextVNode("删除", -1)
                  ]))]),
                  _: 1
                }))
              : createCommentVNode("", true)
          ]))
        : (openBlock(), createBlock(_component_el_button, {
            key: 1,
            type: "primary",
            plain: "",
            onClick: _cache[0] || (_cache[0] = $event => (_ctx.$router.push('/login')))
          }, {
            default: withCtx(() => [...(_cache[8] || (_cache[8] = [
              createTextVNode("登录后评价", -1)
            ]))]),
            _: 1
          }))
    ]),
    (myReview.value)
      ? (openBlock(), createElementBlock("div", _hoisted_5$1, [
          (myReview.value.status === 'rejected')
            ? (openBlock(), createElementBlock(Fragment, { key: 0 }, [
                createTextVNode(" 未通过审核：" + toDisplayString(myReview.value.reject_reason) + "，可修改后重新提交。 ", 1)
              ], 64))
            : (myReview.value.status === 'pending')
              ? (openBlock(), createElementBlock(Fragment, { key: 1 }, [
                  createTextVNode(" 已提交，等待管理员审核；审核通过后对其他用户匿名展示。 ")
                ], 64))
              : (openBlock(), createElementBlock(Fragment, { key: 2 }, [
                  createTextVNode("已公开，对其他用户匿名展示。")
                ], 64))
        ]))
      : createCommentVNode("", true),
    (!reviews.value.length)
      ? (openBlock(), createBlock(_component_el_empty, {
          key: 1,
          description: "还没有公开评价",
          "image-size": 70
        }))
      : createCommentVNode("", true),
    (openBlock(true), createElementBlock(Fragment, null, renderList(reviews.value, (review) => {
      return (openBlock(), createElementBlock("div", {
        key: review.id,
        class: "review"
      }, [
        createBaseVNode("div", _hoisted_6$1, [
          createBaseVNode("div", _hoisted_7$1, [
            createVNode(_component_el_tag, {
              size: "small",
              type: "info"
            }, {
              default: withCtx(() => [
                createTextVNode(toDisplayString(review.stage || '未填写阶段'), 1)
              ]),
              _: 2
            }, 1024),
            (review.grad_year)
              ? (openBlock(), createElementBlock("span", _hoisted_8$1, toDisplayString(review.grad_year) + " 年", 1))
              : createCommentVNode("", true),
            createBaseVNode("span", _hoisted_9$1, "综合 " + toDisplayString(review.score_overall.toFixed(1)), 1)
          ]),
          createBaseVNode("div", _hoisted_10$1, [
            createBaseVNode("span", _hoisted_11$1, toDisplayString(unref(fmtTime)(review.created_at)), 1),
            (unref(auth).isLogin)
              ? (openBlock(), createBlock(_component_el_button, {
                  key: 0,
                  link: "",
                  type: "danger",
                  onClick: $event => (report(review))
                }, {
                  default: withCtx(() => [...(_cache[9] || (_cache[9] = [
                    createTextVNode("举报", -1)
                  ]))]),
                  _: 1
                }, 8, ["onClick"]))
              : createCommentVNode("", true)
          ])
        ]),
        createBaseVNode("div", _hoisted_12$1, [
          (openBlock(), createElementBlock(Fragment, null, renderList(DIM_LABELS, (label, field) => {
            return createBaseVNode("span", {
              key: field,
              class: "muted"
            }, toDisplayString(label) + " " + toDisplayString(review[field]) + " 星 ", 1)
          }), 64))
        ]),
        createBaseVNode("p", _hoisted_13$1, toDisplayString(review.content || '（未填写文字评价）'), 1),
        (review.tags?.length)
          ? (openBlock(), createElementBlock("div", _hoisted_14$1, [
              (openBlock(true), createElementBlock(Fragment, null, renderList(review.tags, (tag) => {
                return (openBlock(), createBlock(_component_el_tag, {
                  key: tag,
                  size: "small",
                  type: "warning",
                  effect: "plain"
                }, {
                  default: withCtx(() => [
                    createTextVNode(toDisplayString(tag), 1)
                  ]),
                  _: 2
                }, 1024))
              }), 128))
            ]))
          : createCommentVNode("", true)
      ]))
    }), 128)),
    (total.value > pageSize.value)
      ? (openBlock(), createBlock(_component_el_pagination, {
          key: 2,
          background: "",
          layout: "prev, pager, next",
          total: total.value,
          "page-size": pageSize.value,
          "current-page": pageNo.value,
          onCurrentChange: onPage,
          style: {"justify-content":"center","margin-top":"14px"}
        }, null, 8, ["total", "page-size", "current-page"]))
      : createCommentVNode("", true),
    createVNode(_component_el_dialog, {
      modelValue: formVisible.value,
      "onUpdate:modelValue": _cache[6] || (_cache[6] = $event => ((formVisible).value = $event)),
      title: myReview.value ? '编辑我的评价' : '提交匿名评价',
      width: "620px"
    }, {
      footer: withCtx(() => [
        createVNode(_component_el_button, {
          onClick: _cache[5] || (_cache[5] = $event => (formVisible.value = false))
        }, {
          default: withCtx(() => [...(_cache[10] || (_cache[10] = [
            createTextVNode("取消", -1)
          ]))]),
          _: 1
        }),
        createVNode(_component_el_button, {
          type: "primary",
          loading: saving.value,
          onClick: submit
        }, {
          default: withCtx(() => [...(_cache[11] || (_cache[11] = [
            createTextVNode("提交审核", -1)
          ]))]),
          _: 1
        }, 8, ["loading"])
      ]),
      default: withCtx(() => [
        createVNode(_component_el_form, {
          model: form,
          "label-width": "90px"
        }, {
          default: withCtx(() => [
            (openBlock(true), createElementBlock(Fragment, null, renderList(dimensions.value, (dimension) => {
              return (openBlock(), createBlock(_component_el_form_item, {
                key: dimension.field,
                label: dimension.label
              }, {
                default: withCtx(() => [
                  createVNode(_component_el_rate, {
                    modelValue: form[dimension.field],
                    "onUpdate:modelValue": $event => ((form[dimension.field]) = $event),
                    "show-score": ""
                  }, null, 8, ["modelValue", "onUpdate:modelValue"])
                ]),
                _: 2
              }, 1032, ["label"]))
            }), 128)),
            createVNode(_component_el_form_item, { label: "就读阶段" }, {
              default: withCtx(() => [
                createVNode(_component_el_select, {
                  modelValue: form.stage,
                  "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((form.stage) = $event)),
                  clearable: "",
                  placeholder: "选填",
                  style: {"width":"200px"}
                }, {
                  default: withCtx(() => [
                    (openBlock(true), createElementBlock(Fragment, null, renderList(meta.value.stages, (stage) => {
                      return (openBlock(), createBlock(_component_el_option, {
                        key: stage,
                        label: stage,
                        value: stage
                      }, null, 8, ["label", "value"]))
                    }), 128))
                  ]),
                  _: 1
                }, 8, ["modelValue"]),
                createVNode(_component_el_input, {
                  modelValue: form.grad_year,
                  "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((form.grad_year) = $event)),
                  placeholder: "入学或毕业年份",
                  style: {"width":"180px","margin-left":"10px"}
                }, null, 8, ["modelValue"])
              ]),
              _: 1
            }),
            createVNode(_component_el_form_item, { label: "印象标签" }, {
              default: withCtx(() => [
                createVNode(_component_el_select, {
                  modelValue: form.tags,
                  "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((form.tags) = $event)),
                  multiple: "",
                  filterable: "",
                  style: {"width":"100%"},
                  placeholder: "可多选"
                }, {
                  default: withCtx(() => [
                    (openBlock(true), createElementBlock(Fragment, null, renderList(meta.value.tags, (tag) => {
                      return (openBlock(), createBlock(_component_el_option, {
                        key: tag,
                        label: tag,
                        value: tag
                      }, null, 8, ["label", "value"]))
                    }), 128))
                  ]),
                  _: 1
                }, 8, ["modelValue"])
              ]),
              _: 1
            }),
            createVNode(_component_el_form_item, { label: "文字评价" }, {
              default: withCtx(() => [
                createVNode(_component_el_input, {
                  modelValue: form.content,
                  "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((form.content) = $event)),
                  type: "textarea",
                  rows: 5,
                  maxlength: "2000",
                  "show-word-limit": ""
                }, null, 8, ["modelValue"])
              ]),
              _: 1
            })
          ]),
          _: 1
        }, 8, ["model"])
      ]),
      _: 1
    }, 8, ["modelValue", "title"])
  ]))
}
}

};
const AdvisorReviewPanel = /*#__PURE__*/_export_sfc(_sfc_main$1, [['__scopeId',"data-v-c2e6c71d"]]);

const _hoisted_1 = { class: "page" };
const _hoisted_2 = {
  key: 0,
  class: "card"
};
const _hoisted_3 = { class: "between" };
const _hoisted_4 = { class: "row" };
const _hoisted_5 = { class: "section-tag" };
const _hoisted_6 = {
  key: 0,
  class: "muted"
};
const _hoisted_7 = { class: "row" };
const _hoisted_8 = { class: "muted" };
const _hoisted_9 = { style: {"white-space":"pre-wrap","line-height":"1.8"} };
const _hoisted_10 = {
  key: 2,
  class: "row",
  style: {"margin-top":"10px"}
};
const _hoisted_11 = {
  key: 5,
  style: {"margin-top":"18px"}
};
const _hoisted_12 = {
  key: 2,
  style: {"margin-top":"12px"}
};
const _hoisted_13 = {
  key: 2,
  style: {"margin-top":"12px"}
};
const _hoisted_14 = {
  key: 6,
  style: {"margin-top":"14px"}
};
const _hoisted_15 = {
  key: 1,
  class: "card"
};
const _hoisted_16 = {
  class: "grid-2",
  style: {"margin-top":"12px"}
};
const _hoisted_17 = ["onClick"];
const _hoisted_18 = { class: "between" };
const _hoisted_19 = {
  class: "muted",
  style: {"margin-top":"6px"}
};
const _hoisted_20 = {
  key: 0,
  class: "row",
  style: {"margin-top":"10px"}
};
const _hoisted_21 = {
  key: 2,
  class: "card"
};
const _hoisted_22 = { class: "between" };
const _hoisted_23 = { class: "muted" };
const _hoisted_24 = {
  key: 0,
  class: "muted"
};
const _hoisted_25 = { class: "row" };
const _hoisted_26 = {
  key: 1,
  style: {"margin-top":"12px"}
};
const _hoisted_27 = {
  key: 0,
  class: "muted"
};
const _hoisted_28 = {
  class: "row",
  style: {"margin-top":"6px"}
};


const _sfc_main = {
  __name: 'PostDetail',
  setup(__props) {

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();
const id = Number(route.params.id);

const post = ref(null);
const comments = ref([]);
const deals = ref([]);
const signups = ref([]);
const related = ref([]);
const mySignup = ref(null);
const reactions = reactive({ liked: false, favorited: false });
const loading = ref(false);
const commentBody = ref('');
const commentAnon = ref(false);
const replyTo = ref(null);
const signupDialog = ref(false);
const signupNote = ref('');
const signupSeats = ref(1);
const signupContact = ref('');
const reportVisible = ref(false);
const reportReason = ref('');
const messageDialog = ref(false);
const messageBody = ref('');

const isAuthor = computed(() => auth.user && post.value && auth.user.id === post.value.author?.id);
const closeLabel = computed(() => {
  const s = post.value?.section;
  if (s === 'lost') return '标记为已找到 / 已归还'
  if (s === 'trade') return '结束并下架物品'
  return '提前结束'
});

const detailRows = computed(() => {
  const d = post.value?.details || {};
  const map = {
    trade_type: '交易类型', price: '价格(元)', condition: '成色', location: '地点', deadline: '截止',
    lost_type: '类型', item_name: '物品', place: '地点', happened_at: '发生时间', expires_at: '挂牌到期',
    direction: '方向', origin: '出发地', destination: '目的地', depart_at: '出发时间',
    seats_total: '总座位', seats_taken: '已占', seats_left: '余座', price_per_person: '人均(元)', vehicle: '车辆',
    activity_type: '活动类型', organizer: '主办方', start_at: '开始时间', signup_deadline: '报名截止',
    quota: '名额', signup_count: '已报名',
    college: '学院', department: '系所', academic_title: '职称', research: '研究方向',
    review_count: '评价数量', score_overall: '综合评分',
  };
  const enumLabels = {
    trade_type: KIND_LABELS,
    lost_type: KIND_LABELS,
    direction: KIND_LABELS,
    activity_type: KIND_LABELS,
    item_status: { available: '可预定', reserved: '已预定', dealt: '已完成交接', closed: '已结束' },
  };
  return Object.entries(d)
    .filter(([k, v]) => v !== null && v !== undefined && v !== '' && map[k])
    .map(([k, v]) => {
      const labels = enumLabels[k];
      const text = labels ? (labels[v] || '其他') : String(v).replace('T', ' ').slice(0, 19);
      return [map[k], text]
    })
});

function buildCommentTree(list) {
  const roots = list.filter((c) => !c.parent_id);
  const children = {};
  list.filter((c) => c.parent_id).forEach((c) => {
    (children[c.parent_id] = children[c.parent_id] || []).push(c);
  });
  const out = [];
  roots.forEach((r) => { out.push(r); (children[r.id] || []).forEach((c) => out.push(c)); });
  return out
}

async function load() {
  loading.value = true;
  try {
    post.value = await api.post(id);
    if (post.value.section !== 'advisor') {
      comments.value = buildCommentTree(await api.comments(id));
    }
    related.value = await api.relatedPosts(id).catch(() => []);
    if (auth.isLogin) {
      reactions.value = await api.myReactions(id);
      if (!isAuthor.value && ['carpool', 'activity'].includes(post.value.section)) {
        const mine = await api.mySignups().catch(() => ({ carpools: [], activities: [] }));
        const bucket = post.value.section === 'carpool' ? mine.carpools : mine.activities;
        mySignup.value = bucket.find((s) => s.post_id === id) || null;
        if (mySignup.value) mySignup.value.section = post.value.section;
      }
    }
    if (isAuthor.value) {
      if (post.value.section === 'trade') await loadDeals();
      if (['carpool', 'activity'].includes(post.value.section)) await loadSignups();
    }
  } finally {
    loading.value = false;
  }
}

async function loadDeals() { deals.value = await api.postDeals(id); }
async function loadSignups() {
  signups.value = post.value.section === 'carpool' ? await api.carpoolSignups(id) : await api.activitySignups(id);
}

async function react(type) {
  if (!auth.isLogin) return ElMessage.warning('请先登录')
  const res = await api.react(id, type);
  reactions[type === 'like' ? 'liked' : 'favorited'] = res.active;
  post.value.like_count = res.like_count;
  post.value.favorite_count = res.favorite_count;
}

function startReply(c) { replyTo.value = c; }

async function submitComment() {
  if (!commentBody.value.trim()) return
  await api.addComment({
    post_id: id, body: commentBody.value,
    parent_id: replyTo.value ? replyTo.value.id : null,
    is_anonymous: commentAnon.value,
  });
  commentBody.value = '';
  replyTo.value = null;
  comments.value = buildCommentTree(await api.comments(id));
  post.value.comment_count += 1;
}

async function deleteComment(c) {
  await api.deleteComment(c.id);
  comments.value = buildCommentTree(await api.comments(id));
}

async function reserve() {
  await api.reserve(id, '希望尽快交接');
  ElMessage.success('预定成功，等待卖家同意');
  await load();
}

async function agreeDeal(row) {
  const res = await api.agreeDeal(row.id);
  await ElMessageBox.alert(
    `核验短码：${res.code}\n\n请在交接时把该短码出示给买家，由买家填写确认；你也可以代为确认。\n此短码仅展示这一次。`,
    '交接凭证已生成', { confirmButtonText: '我已记录' });
  await loadDeals();
}

async function completeDeal(row) {
  const { value } = await ElMessageBox.prompt('请输入 8 位核验短码', '核验交接', {
    inputPattern: /^\d{8}$/, inputErrorMessage: '请输入 8 位数字短码',
  });
  await api.completeDeal(row.id, value);
  ElMessage.success('核验通过，交接完成');
  await loadDeals();
}

async function cancelDeal(row) {
  await api.cancelDeal(row.id);
  ElMessage.success('已取消，物品重新开放预定');
  await loadDeals();
}

async function doSignup() {
  if (post.value.section === 'carpool' && !signupContact.value.trim()) {
    return ElMessage.warning('请填写微信号或手机号')
  }
  const payload = {
    note: signupNote.value,
    seats: signupSeats.value,
    contact: signupContact.value.trim(),
  };
  if (post.value.section === 'carpool') await api.carpoolSignup(id, payload);
  else await api.activitySignup(id, payload);
  ElMessage.success('报名申请已提交');
  signupDialog.value = false;
  await load();
}

async function cancelSignup() {
  const section = mySignup.value.section;
  const signupId = mySignup.value.id;
  if (!signupId) return ElMessage.warning('未找到你的报名记录')
  if (section === 'carpool') await api.carpoolCancel(signupId);
  else await api.activityCancel(signupId);
  ElMessage.success('已取消报名');
  await load();
}

async function reviewSignup(row, action) {
  if (post.value.section === 'carpool') await api.carpoolReview(row.id, action);
  else await api.activityReview(row.id, action);
  await loadSignups();
  if (post.value.section === 'carpool' && action === 'approve') {
    await showContacts(row.id);
  }
}

async function showContacts(signupId) {
  const contacts = await api.carpoolContacts(signupId);
  await ElMessageBox.alert(
    `发布者联系方式：${contacts.publisher_contact || '未填写'}\n同行者联系方式：${contacts.applicant_contact || '未填写'}`,
    '拼车匹配已确认',
    { confirmButtonText: '知道了' },
  );
}

async function applyCarpoolMatch(candidate) {
  const { value } = await ElMessageBox.prompt(
    '请填写微信号或手机号',
    '申请拼车匹配',
    { inputValue: '' },
  );
  if (!value?.trim()) return ElMessage.warning('请填写联系方式')
  await api.carpoolSignup(candidate.post_id, {
    seats: 1,
    note: `通过拼车匹配关联我的帖子 ${post.value.id}`,
    contact: value.trim(),
  });
  ElMessage.success('匹配申请已发送，等待对方审核');
}

async function inviteCarpoolMatch(candidate) {
  await api.carpoolInvite(post.value.id, candidate.post_id);
  ElMessage.success('同行邀请已发送');
}

async function closePost() {
  await api.closePost(id);
  ElMessage.success('已标记为结束');
  await load();
}

async function review(action) {
  let reason = '';
  if (action !== 'approve') {
    const { value } = await ElMessageBox.prompt('请输入原因', '审核', { inputValue: '内容不符合分区规范' });
    reason = value;
  }
  post.value = await api.reviewPost(id, { action, reason });
  ElMessage.success('审核完成');
}

async function removePost() {
  await api.removePost(id);
  ElMessage.success('已删除');
  router.push('/home');
}

async function doReport() {
  await api.report({ target_type: 'post', target_id: id, reason: reportReason.value });
  reportVisible.value = false;
  ElMessage.success('举报已提交，处理结果会通过站内通知告知你');
}

async function doMessage() {
  await api.sendMessage({ receiver_id: post.value.author.id, body: messageBody.value });
  messageDialog.value = false;
  ElMessage.success('消息已发送');
}

onMounted(load);

return (_ctx, _cache) => {
  const _component_el_tag = resolveComponent("el-tag");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_alert = resolveComponent("el-alert");
  const _component_el_image = resolveComponent("el-image");
  const _component_el_descriptions_item = resolveComponent("el-descriptions-item");
  const _component_el_descriptions = resolveComponent("el-descriptions");
  const _component_el_table_column = resolveComponent("el-table-column");
  const _component_el_table = resolveComponent("el-table");
  const _component_el_divider = resolveComponent("el-divider");
  const _component_el_empty = resolveComponent("el-empty");
  const _component_el_input = resolveComponent("el-input");
  const _component_el_checkbox = resolveComponent("el-checkbox");
  const _component_el_input_number = resolveComponent("el-input-number");
  const _component_el_dialog = resolveComponent("el-dialog");
  const _directive_loading = resolveDirective("loading");

  return withDirectives((openBlock(), createElementBlock("div", _hoisted_1, [
    (post.value)
      ? (openBlock(), createElementBlock("div", _hoisted_2, [
          createBaseVNode("div", _hoisted_3, [
            createBaseVNode("div", _hoisted_4, [
              createBaseVNode("span", _hoisted_5, toDisplayString(post.value.section_name), 1),
              (post.value.kind)
                ? (openBlock(), createElementBlock("span", _hoisted_6, toDisplayString(unref(KIND_LABELS)[post.value.kind] || '其他类型'), 1))
                : createCommentVNode("", true),
              createVNode(_component_el_tag, {
                size: "small",
                type: unref(statusType)(post.value.status)
              }, {
                default: withCtx(() => [
                  createTextVNode(toDisplayString(unref(STATUS_LABELS)[post.value.status] || '未知状态'), 1)
                ]),
                _: 1
              }, 8, ["type"])
            ]),
            createBaseVNode("div", _hoisted_7, [
              createVNode(_component_el_button, {
                size: "small",
                onClick: _cache[0] || (_cache[0] = $event => (react('like'))),
                type: reactions.liked ? 'primary' : ''
              }, {
                default: withCtx(() => [
                  createTextVNode(" 👍 " + toDisplayString(post.value.like_count), 1)
                ]),
                _: 1
              }, 8, ["type"]),
              createVNode(_component_el_button, {
                size: "small",
                onClick: _cache[1] || (_cache[1] = $event => (react('favorite'))),
                type: reactions.favorited ? 'warning' : ''
              }, {
                default: withCtx(() => [
                  createTextVNode(" ⭐ " + toDisplayString(post.value.favorite_count), 1)
                ]),
                _: 1
              }, 8, ["type"]),
              (unref(auth).isLogin)
                ? (openBlock(), createBlock(_component_el_button, {
                    key: 0,
                    size: "small",
                    onClick: _cache[2] || (_cache[2] = $event => (reportVisible.value = true))
                  }, {
                    default: withCtx(() => [...(_cache[24] || (_cache[24] = [
                      createTextVNode("举报", -1)
                    ]))]),
                    _: 1
                  }))
                : createCommentVNode("", true)
            ])
          ]),
          createBaseVNode("h2", null, toDisplayString(post.value.section === 'advisor'
          ? unref(advisorPostTitle)(post.value)
          : post.value.title), 1),
          createBaseVNode("div", _hoisted_8, " 作者：" + toDisplayString(post.value.author?.nickname || '匿名') + " · " + toDisplayString(unref(fmtTime)(post.value.created_at)) + " · 浏览 " + toDisplayString(post.value.view_count), 1),
          createBaseVNode("p", _hoisted_9, toDisplayString(post.value.body), 1),
          (post.value.reject_reason)
            ? (openBlock(), createBlock(_component_el_alert, {
                key: 0,
                type: "error",
                title: post.value.reject_reason,
                closable: false
              }, null, 8, ["title"]))
            : createCommentVNode("", true),
          (post.value.status === 'closed')
            ? (openBlock(), createBlock(_component_el_alert, {
                key: 1,
                type: "info",
                closable: false,
                title: post.value.section === 'lost' ? '该启事已结束（已找到 / 已归还）' : '该帖子已结束，不再接受新的报名或预定'
              }, null, 8, ["title"]))
            : createCommentVNode("", true),
          (post.value.images?.length)
            ? (openBlock(), createElementBlock("div", _hoisted_10, [
                (openBlock(true), createElementBlock(Fragment, null, renderList(post.value.images, (img) => {
                  return (openBlock(), createBlock(_component_el_image, {
                    key: img,
                    src: img,
                    fit: "cover",
                    style: {"width":"150px","height":"120px","border-radius":"8px"},
                    "preview-src-list": post.value.images
                  }, null, 8, ["src", "preview-src-list"]))
                }), 128))
              ]))
            : createCommentVNode("", true),
          (detailRows.value.length)
            ? (openBlock(), createBlock(_component_el_descriptions, {
                key: 3,
                column: 2,
                border: "",
                style: {"margin-top":"16px"}
              }, {
                default: withCtx(() => [
                  (openBlock(true), createElementBlock(Fragment, null, renderList(detailRows.value, (row) => {
                    return (openBlock(), createBlock(_component_el_descriptions_item, {
                      key: row[0],
                      label: row[0]
                    }, {
                      default: withCtx(() => [
                        createTextVNode(toDisplayString(row[1]), 1)
                      ]),
                      _: 2
                    }, 1032, ["label"]))
                  }), 128))
                ]),
                _: 1
              }))
            : createCommentVNode("", true),
          (post.value.section === 'advisor' && post.value.status === 'published')
            ? (openBlock(), createBlock(AdvisorReviewPanel, {
                key: 4,
                "post-id": post.value.id,
                "post-status": post.value.status,
                onChanged: load
              }, null, 8, ["post-id", "post-status"]))
            : createCommentVNode("", true),
          (!unref(auth).isAdmin)
            ? (openBlock(), createElementBlock("div", _hoisted_11, [
                (post.value.section === 'trade')
                  ? (openBlock(), createElementBlock(Fragment, { key: 0 }, [
                      (!isAuthor.value)
                        ? (openBlock(), createBlock(_component_el_button, {
                            key: 0,
                            type: "primary",
                            onClick: reserve,
                            disabled: post.value.details.item_status !== 'available' || post.value.status !== 'published'
                          }, {
                            default: withCtx(() => [...(_cache[25] || (_cache[25] = [
                              createTextVNode(" 预定该物品 ", -1)
                            ]))]),
                            _: 1
                          }, 8, ["disabled"]))
                        : createCommentVNode("", true),
                      (isAuthor.value)
                        ? (openBlock(), createBlock(_component_el_button, {
                            key: 1,
                            onClick: loadDeals
                          }, {
                            default: withCtx(() => [
                              createTextVNode("查看预定列表（" + toDisplayString(deals.value.length) + "）", 1)
                            ]),
                            _: 1
                          }))
                        : createCommentVNode("", true),
                      (isAuthor.value && deals.value.length)
                        ? (openBlock(), createElementBlock("div", _hoisted_12, [
                            createVNode(_component_el_table, {
                              data: deals.value,
                              size: "small"
                            }, {
                              default: withCtx(() => [
                                createVNode(_component_el_table_column, {
                                  prop: "id",
                                  label: "ID",
                                  width: "60"
                                }),
                                createVNode(_component_el_table_column, {
                                  prop: "buyer_id",
                                  label: "买家",
                                  width: "80"
                                }),
                                createVNode(_component_el_table_column, {
                                  label: "状态",
                                  width: "120"
                                }, {
                                  default: withCtx(({ row }) => [
                                    createTextVNode(toDisplayString(unref(DEAL_LABELS)[row.status] || '未知状态'), 1)
                                  ]),
                                  _: 1
                                }),
                                createVNode(_component_el_table_column, { label: "操作" }, {
                                  default: withCtx(({ row }) => [
                                    (row.status === 'reserved')
                                      ? (openBlock(), createBlock(_component_el_button, {
                                          key: 0,
                                          size: "small",
                                          type: "primary",
                                          onClick: $event => (agreeDeal(row))
                                        }, {
                                          default: withCtx(() => [...(_cache[26] || (_cache[26] = [
                                            createTextVNode("同意", -1)
                                          ]))]),
                                          _: 1
                                        }, 8, ["onClick"]))
                                      : createCommentVNode("", true),
                                    (row.status === 'agreed')
                                      ? (openBlock(), createBlock(_component_el_button, {
                                          key: 1,
                                          size: "small",
                                          type: "success",
                                          onClick: $event => (completeDeal(row))
                                        }, {
                                          default: withCtx(() => [...(_cache[27] || (_cache[27] = [
                                            createTextVNode("核验完成", -1)
                                          ]))]),
                                          _: 1
                                        }, 8, ["onClick"]))
                                      : createCommentVNode("", true),
                                    (['reserved','agreed'].includes(row.status))
                                      ? (openBlock(), createBlock(_component_el_button, {
                                          key: 2,
                                          size: "small",
                                          onClick: $event => (cancelDeal(row))
                                        }, {
                                          default: withCtx(() => [...(_cache[28] || (_cache[28] = [
                                            createTextVNode("取消/释放", -1)
                                          ]))]),
                                          _: 1
                                        }, 8, ["onClick"]))
                                      : createCommentVNode("", true)
                                  ]),
                                  _: 1
                                })
                              ]),
                              _: 1
                            }, 8, ["data"])
                          ]))
                        : createCommentVNode("", true)
                    ], 64))
                  : (['carpool', 'activity'].includes(post.value.section))
                    ? (openBlock(), createElementBlock(Fragment, { key: 1 }, [
                        (!isAuthor.value)
                          ? (openBlock(), createElementBlock(Fragment, { key: 0 }, [
                              (mySignup.value)
                                ? (openBlock(), createBlock(_component_el_tag, {
                                    key: 0,
                                    type: mySignup.value.status === 'approved' ? 'success' : (mySignup.value.status === 'rejected' ? 'danger' : 'warning')
                                  }, {
                                    default: withCtx(() => [
                                      createTextVNode(" 我的报名：" + toDisplayString(unref(SIGNUP_LABELS)[mySignup.value.status] || '未知状态'), 1)
                                    ]),
                                    _: 1
                                  }, 8, ["type"]))
                                : createCommentVNode("", true),
                              (mySignup.value?.status === 'approved' && post.value.section === 'carpool')
                                ? (openBlock(), createBlock(_component_el_button, {
                                    key: 1,
                                    size: "small",
                                    type: "success",
                                    onClick: _cache[3] || (_cache[3] = $event => (showContacts(mySignup.value.id)))
                                  }, {
                                    default: withCtx(() => [...(_cache[29] || (_cache[29] = [
                                      createTextVNode("查看联系方式", -1)
                                    ]))]),
                                    _: 1
                                  }))
                                : createCommentVNode("", true),
                              (mySignup.value && mySignup.value.status !== 'canceled')
                                ? (openBlock(), createBlock(_component_el_button, {
                                    key: 2,
                                    size: "small",
                                    onClick: cancelSignup
                                  }, {
                                    default: withCtx(() => [...(_cache[30] || (_cache[30] = [
                                      createTextVNode("取消报名", -1)
                                    ]))]),
                                    _: 1
                                  }))
                                : (openBlock(), createBlock(_component_el_button, {
                                    key: 3,
                                    type: "primary",
                                    onClick: _cache[4] || (_cache[4] = $event => (signupDialog.value = true))
                                  }, {
                                    default: withCtx(() => [...(_cache[31] || (_cache[31] = [
                                      createTextVNode("报名申请", -1)
                                    ]))]),
                                    _: 1
                                  }))
                            ], 64))
                          : createCommentVNode("", true),
                        (isAuthor.value)
                          ? (openBlock(), createBlock(_component_el_button, {
                              key: 1,
                              onClick: loadSignups
                            }, {
                              default: withCtx(() => [
                                createTextVNode("查看报名列表（" + toDisplayString(signups.value.length) + "）", 1)
                              ]),
                              _: 1
                            }))
                          : createCommentVNode("", true),
                        (isAuthor.value && signups.value.length)
                          ? (openBlock(), createElementBlock("div", _hoisted_13, [
                              createVNode(_component_el_table, {
                                data: signups.value,
                                size: "small"
                              }, {
                                default: withCtx(() => [
                                  createVNode(_component_el_table_column, {
                                    prop: "id",
                                    label: "ID",
                                    width: "60"
                                  }),
                                  createVNode(_component_el_table_column, {
                                    prop: "user_id",
                                    label: "用户",
                                    width: "80"
                                  }),
                                  (post.value.section === 'carpool')
                                    ? (openBlock(), createBlock(_component_el_table_column, {
                                        key: 0,
                                        prop: "seats",
                                        label: "座位",
                                        width: "70"
                                      }))
                                    : createCommentVNode("", true),
                                  createVNode(_component_el_table_column, {
                                    label: "状态",
                                    width: "100"
                                  }, {
                                    default: withCtx(({ row }) => [
                                      createTextVNode(toDisplayString(unref(SIGNUP_LABELS)[row.status] || '未知状态'), 1)
                                    ]),
                                    _: 1
                                  }),
                                  createVNode(_component_el_table_column, {
                                    prop: "note",
                                    label: "备注"
                                  }),
                                  createVNode(_component_el_table_column, {
                                    label: "操作",
                                    width: "160"
                                  }, {
                                    default: withCtx(({ row }) => [
                                      (row.status === 'pending')
                                        ? (openBlock(), createBlock(_component_el_button, {
                                            key: 0,
                                            size: "small",
                                            type: "primary",
                                            onClick: $event => (reviewSignup(row, 'approve'))
                                          }, {
                                            default: withCtx(() => [...(_cache[32] || (_cache[32] = [
                                              createTextVNode("通过", -1)
                                            ]))]),
                                            _: 1
                                          }, 8, ["onClick"]))
                                        : createCommentVNode("", true),
                                      (row.status === 'pending')
                                        ? (openBlock(), createBlock(_component_el_button, {
                                            key: 1,
                                            size: "small",
                                            onClick: $event => (reviewSignup(row, 'reject'))
                                          }, {
                                            default: withCtx(() => [...(_cache[33] || (_cache[33] = [
                                              createTextVNode("拒绝", -1)
                                            ]))]),
                                            _: 1
                                          }, 8, ["onClick"]))
                                        : createCommentVNode("", true),
                                      (row.status === 'approved' && post.value.section === 'carpool')
                                        ? (openBlock(), createBlock(_component_el_button, {
                                            key: 2,
                                            size: "small",
                                            type: "success",
                                            onClick: $event => (showContacts(row.id))
                                          }, {
                                            default: withCtx(() => [...(_cache[34] || (_cache[34] = [
                                              createTextVNode("联系方式", -1)
                                            ]))]),
                                            _: 1
                                          }, 8, ["onClick"]))
                                        : createCommentVNode("", true)
                                    ]),
                                    _: 1
                                  })
                                ]),
                                _: 1
                              }, 8, ["data"])
                            ]))
                          : createCommentVNode("", true)
                      ], 64))
                    : (post.value.section === 'match')
                      ? (openBlock(), createBlock(_component_el_button, {
                          key: 2,
                          type: "primary",
                          onClick: _cache[5] || (_cache[5] = $event => (_ctx.$router.push('/match')))
                        }, {
                          default: withCtx(() => [...(_cache[35] || (_cache[35] = [
                            createTextVNode("前往恋爱匹配中心", -1)
                          ]))]),
                          _: 1
                        }))
                      : createCommentVNode("", true),
                (unref(auth).isLogin && !isAuthor.value)
                  ? (openBlock(), createBlock(_component_el_button, {
                      key: 3,
                      onClick: _cache[6] || (_cache[6] = $event => (messageDialog.value = true))
                    }, {
                      default: withCtx(() => [...(_cache[36] || (_cache[36] = [
                        createTextVNode("给作者发站内消息", -1)
                      ]))]),
                      _: 1
                    }))
                  : createCommentVNode("", true),
                (isAuthor.value && post.value.status === 'published')
                  ? (openBlock(), createBlock(_component_el_button, {
                      key: 4,
                      onClick: closePost
                    }, {
                      default: withCtx(() => [
                        createTextVNode(toDisplayString(closeLabel.value), 1)
                      ]),
                      _: 1
                    }))
                  : createCommentVNode("", true)
              ]))
            : createCommentVNode("", true),
          (unref(auth).isAdmin)
            ? (openBlock(), createElementBlock("div", _hoisted_14, [
                createVNode(_component_el_divider, null, {
                  default: withCtx(() => [...(_cache[37] || (_cache[37] = [
                    createTextVNode("管理员操作", -1)
                  ]))]),
                  _: 1
                }),
                createVNode(_component_el_button, {
                  type: "success",
                  size: "small",
                  onClick: _cache[7] || (_cache[7] = $event => (review('approve')))
                }, {
                  default: withCtx(() => [...(_cache[38] || (_cache[38] = [
                    createTextVNode("审核通过", -1)
                  ]))]),
                  _: 1
                }),
                createVNode(_component_el_button, {
                  type: "warning",
                  size: "small",
                  onClick: _cache[8] || (_cache[8] = $event => (review('reject')))
                }, {
                  default: withCtx(() => [...(_cache[39] || (_cache[39] = [
                    createTextVNode("驳回", -1)
                  ]))]),
                  _: 1
                }),
                createVNode(_component_el_button, {
                  type: "danger",
                  size: "small",
                  onClick: _cache[9] || (_cache[9] = $event => (review('remove')))
                }, {
                  default: withCtx(() => [...(_cache[40] || (_cache[40] = [
                    createTextVNode("强制下架", -1)
                  ]))]),
                  _: 1
                }),
                createVNode(_component_el_button, {
                  size: "small",
                  onClick: removePost
                }, {
                  default: withCtx(() => [...(_cache[41] || (_cache[41] = [
                    createTextVNode("删除帖子", -1)
                  ]))]),
                  _: 1
                })
              ]))
            : createCommentVNode("", true)
        ]))
      : createCommentVNode("", true),
    (related.value.length)
      ? (openBlock(), createElementBlock("div", _hoisted_15, [
          createBaseVNode("h3", null, toDisplayString(post.value?.section === 'carpool' ? '拼车匹配推荐' : '可能相关的帖子（自动撮合）'), 1),
          createBaseVNode("div", _hoisted_16, [
            (openBlock(true), createElementBlock(Fragment, null, renderList(related.value, (r) => {
              return (openBlock(), createElementBlock("div", {
                key: r.post_id,
                class: "rec",
                onClick: $event => (_ctx.$router.push(`/post/${r.post_id}`))
              }, [
                createBaseVNode("div", _hoisted_18, [
                  createBaseVNode("b", null, toDisplayString(r.title), 1),
                  createVNode(_component_el_tag, {
                    type: "success",
                    size: "small"
                  }, {
                    default: withCtx(() => [
                      createTextVNode("匹配度 " + toDisplayString(Math.round(r.score * 100)) + "%", 1)
                    ]),
                    _: 2
                  }, 1024)
                ]),
                createBaseVNode("div", _hoisted_19, toDisplayString(r.reason), 1),
                (post.value?.section === 'carpool' && unref(auth).isLogin && isAuthor.value)
                  ? (openBlock(), createElementBlock("div", _hoisted_20, [
                      (post.value.details?.direction === 'seek')
                        ? (openBlock(), createBlock(_component_el_button, {
                            key: 0,
                            size: "small",
                            type: "primary",
                            onClick: withModifiers($event => (applyCarpoolMatch(r)), ["stop"])
                          }, {
                            default: withCtx(() => [...(_cache[42] || (_cache[42] = [
                              createTextVNode("申请加入对方拼车", -1)
                            ]))]),
                            _: 1
                          }, 8, ["onClick"]))
                        : (openBlock(), createBlock(_component_el_button, {
                            key: 1,
                            size: "small",
                            type: "primary",
                            onClick: withModifiers($event => (inviteCarpoolMatch(r)), ["stop"])
                          }, {
                            default: withCtx(() => [...(_cache[43] || (_cache[43] = [
                              createTextVNode(" 邀请对方同行 ", -1)
                            ]))]),
                            _: 1
                          }, 8, ["onClick"]))
                    ]))
                  : createCommentVNode("", true)
              ], 8, _hoisted_17))
            }), 128))
          ])
        ]))
      : createCommentVNode("", true),
    (post.value && post.value.section !== 'advisor')
      ? (openBlock(), createElementBlock("div", _hoisted_21, [
          createBaseVNode("h3", null, "留言（" + toDisplayString(comments.value.length) + "）", 1),
          (openBlock(true), createElementBlock(Fragment, null, renderList(comments.value, (c) => {
            return (openBlock(), createElementBlock("div", {
              key: c.id,
              class: normalizeClass(["comment", { child: c.parent_id }])
            }, [
              createBaseVNode("div", _hoisted_22, [
                createBaseVNode("span", _hoisted_23, [
                  createTextVNode(toDisplayString(c.author?.nickname || '匿名') + " · " + toDisplayString(unref(fmtTime)(c.created_at)) + " ", 1),
                  (c.parent_id)
                    ? (openBlock(), createElementBlock("span", _hoisted_24, "（回复）"))
                    : createCommentVNode("", true)
                ]),
                createBaseVNode("div", _hoisted_25, [
                  (unref(auth).isLogin)
                    ? (openBlock(), createBlock(_component_el_button, {
                        key: 0,
                        link: "",
                        type: "primary",
                        onClick: $event => (startReply(c))
                      }, {
                        default: withCtx(() => [...(_cache[44] || (_cache[44] = [
                          createTextVNode("回复", -1)
                        ]))]),
                        _: 1
                      }, 8, ["onClick"]))
                    : createCommentVNode("", true),
                  (unref(auth).isAdmin || c.author?.id === unref(auth).user?.id)
                    ? (openBlock(), createBlock(_component_el_button, {
                        key: 1,
                        link: "",
                        type: "danger",
                        onClick: $event => (deleteComment(c))
                      }, {
                        default: withCtx(() => [...(_cache[45] || (_cache[45] = [
                          createTextVNode("删除", -1)
                        ]))]),
                        _: 1
                      }, 8, ["onClick"]))
                    : createCommentVNode("", true)
                ])
              ]),
              createBaseVNode("div", null, toDisplayString(c.body), 1)
            ], 2))
          }), 128)),
          (!comments.value.length)
            ? (openBlock(), createBlock(_component_el_empty, {
                key: 0,
                description: "还没有留言",
                "image-size": 60
              }))
            : createCommentVNode("", true),
          (unref(auth).isLogin)
            ? (openBlock(), createElementBlock("div", _hoisted_26, [
                (replyTo.value)
                  ? (openBlock(), createElementBlock("div", _hoisted_27, [
                      createTextVNode(" 正在回复 " + toDisplayString(replyTo.value.author?.nickname || '匿名') + "： ", 1),
                      createVNode(_component_el_button, {
                        link: "",
                        type: "primary",
                        onClick: _cache[10] || (_cache[10] = $event => (replyTo.value = null))
                      }, {
                        default: withCtx(() => [...(_cache[46] || (_cache[46] = [
                          createTextVNode("取消回复", -1)
                        ]))]),
                        _: 1
                      })
                    ]))
                  : createCommentVNode("", true),
                createBaseVNode("div", _hoisted_28, [
                  createVNode(_component_el_input, {
                    modelValue: commentBody.value,
                    "onUpdate:modelValue": _cache[11] || (_cache[11] = $event => ((commentBody).value = $event)),
                    placeholder: replyTo.value ? '回复…' : '写一条留言…',
                    onKeyup: withKeys(submitComment, ["enter"])
                  }, null, 8, ["modelValue", "placeholder"]),
                  (post.value.section === 'gossip')
                    ? (openBlock(), createBlock(_component_el_checkbox, {
                        key: 0,
                        modelValue: commentAnon.value,
                        "onUpdate:modelValue": _cache[12] || (_cache[12] = $event => ((commentAnon).value = $event))
                      }, {
                        default: withCtx(() => [...(_cache[47] || (_cache[47] = [
                          createTextVNode("匿名", -1)
                        ]))]),
                        _: 1
                      }, 8, ["modelValue"]))
                    : createCommentVNode("", true),
                  createVNode(_component_el_button, {
                    type: "primary",
                    onClick: submitComment
                  }, {
                    default: withCtx(() => [...(_cache[48] || (_cache[48] = [
                      createTextVNode("发送", -1)
                    ]))]),
                    _: 1
                  })
                ])
              ]))
            : createCommentVNode("", true)
        ]))
      : createCommentVNode("", true),
    createVNode(_component_el_dialog, {
      modelValue: signupDialog.value,
      "onUpdate:modelValue": _cache[17] || (_cache[17] = $event => ((signupDialog).value = $event)),
      title: "报名申请",
      width: "420px"
    }, {
      footer: withCtx(() => [
        createVNode(_component_el_button, {
          onClick: _cache[16] || (_cache[16] = $event => (signupDialog.value = false))
        }, {
          default: withCtx(() => [...(_cache[49] || (_cache[49] = [
            createTextVNode("取消", -1)
          ]))]),
          _: 1
        }),
        createVNode(_component_el_button, {
          type: "primary",
          onClick: doSignup
        }, {
          default: withCtx(() => [...(_cache[50] || (_cache[50] = [
            createTextVNode("提交", -1)
          ]))]),
          _: 1
        })
      ]),
      default: withCtx(() => [
        createVNode(_component_el_input, {
          modelValue: signupNote.value,
          "onUpdate:modelValue": _cache[13] || (_cache[13] = $event => ((signupNote).value = $event)),
          placeholder: "备注（可选）"
        }, null, 8, ["modelValue"]),
        (post.value?.section === 'carpool')
          ? (openBlock(), createBlock(_component_el_input_number, {
              key: 0,
              modelValue: signupSeats.value,
              "onUpdate:modelValue": _cache[14] || (_cache[14] = $event => ((signupSeats).value = $event)),
              min: 1,
              max: 5,
              style: {"margin-top":"10px"}
            }, null, 8, ["modelValue"]))
          : createCommentVNode("", true),
        (post.value?.section === 'carpool')
          ? (openBlock(), createBlock(_component_el_input, {
              key: 1,
              modelValue: signupContact.value,
              "onUpdate:modelValue": _cache[15] || (_cache[15] = $event => ((signupContact).value = $event)),
              placeholder: "微信号或手机号",
              style: {"margin-top":"10px"}
            }, null, 8, ["modelValue"]))
          : createCommentVNode("", true)
      ]),
      _: 1
    }, 8, ["modelValue"]),
    createVNode(_component_el_dialog, {
      modelValue: reportVisible.value,
      "onUpdate:modelValue": _cache[20] || (_cache[20] = $event => ((reportVisible).value = $event)),
      title: "举报",
      width: "420px"
    }, {
      footer: withCtx(() => [
        createVNode(_component_el_button, {
          onClick: _cache[19] || (_cache[19] = $event => (reportVisible.value = false))
        }, {
          default: withCtx(() => [...(_cache[51] || (_cache[51] = [
            createTextVNode("取消", -1)
          ]))]),
          _: 1
        }),
        createVNode(_component_el_button, {
          type: "danger",
          onClick: doReport
        }, {
          default: withCtx(() => [...(_cache[52] || (_cache[52] = [
            createTextVNode("提交举报", -1)
          ]))]),
          _: 1
        })
      ]),
      default: withCtx(() => [
        createVNode(_component_el_input, {
          modelValue: reportReason.value,
          "onUpdate:modelValue": _cache[18] || (_cache[18] = $event => ((reportReason).value = $event)),
          type: "textarea",
          rows: 3,
          placeholder: "请填写举报理由"
        }, null, 8, ["modelValue"])
      ]),
      _: 1
    }, 8, ["modelValue"]),
    createVNode(_component_el_dialog, {
      modelValue: messageDialog.value,
      "onUpdate:modelValue": _cache[23] || (_cache[23] = $event => ((messageDialog).value = $event)),
      title: "发送站内消息",
      width: "460px"
    }, {
      footer: withCtx(() => [
        createVNode(_component_el_button, {
          onClick: _cache[22] || (_cache[22] = $event => (messageDialog.value = false))
        }, {
          default: withCtx(() => [...(_cache[53] || (_cache[53] = [
            createTextVNode("取消", -1)
          ]))]),
          _: 1
        }),
        createVNode(_component_el_button, {
          type: "primary",
          onClick: doMessage
        }, {
          default: withCtx(() => [...(_cache[54] || (_cache[54] = [
            createTextVNode("发送", -1)
          ]))]),
          _: 1
        })
      ]),
      default: withCtx(() => [
        createVNode(_component_el_input, {
          modelValue: messageBody.value,
          "onUpdate:modelValue": _cache[21] || (_cache[21] = $event => ((messageBody).value = $event)),
          type: "textarea",
          rows: 3,
          placeholder: "输入内容"
        }, null, 8, ["modelValue"])
      ]),
      _: 1
    }, 8, ["modelValue"])
  ])), [
    [_directive_loading, loading.value]
  ])
}
}

};
const PostDetail = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-06e1f350"]]);

export { PostDetail as default };
