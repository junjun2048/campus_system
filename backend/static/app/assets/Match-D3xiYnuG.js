import { q as watch, r as resolveComponent, o as openBlock, l as createBlock, w as withCtx, b as createVNode, e as createTextVNode, c as createElementBlock, F as Fragment, x as renderList, t as toDisplayString, C as renderSlot, i as reactive, _ as _export_sfc, p as onMounted, v as withDirectives, a as createBaseVNode, m as createCommentVNode, y as resolveDirective, j as ref, n as api, E as ElMessage } from './index-BkA-BC23.js';

const _sfc_main$1 = {
  __name: 'MatchProfileForm',
  props: {
  initial: { type: Object, default: null },
  saving: { type: Boolean, default: false },
  contactSaved: { type: Boolean, default: false },
  submitText: { type: String, default: '提交问卷' },
},
  emits: ['submit'],
  setup(__props, { emit: __emit }) {

const props = __props;
const emit = __emit;

const tagPool = ['读书', '音乐', '电影', '旅行', '摄影', '跑步', '篮球', '游戏',
                 '美食', '编程', '绘画', '健身', '动漫', '桌游'];

const blank = () => ({ gender: 'female', grade: '', expect_gender: 'male',
                       interests: [], intro: '', contact: '' });
const form = reactive(blank());

watch(() => props.initial, (p) => {
  if (!p) {
    Object.assign(form, blank());
    return
  }
  Object.assign(form, {
    gender: p.gender, grade: p.grade, expect_gender: p.expect_gender,
    interests: p.interests || [], intro: p.intro, contact: '',
  });
}, { immediate: true });

function submit() {
  emit('submit', { ...form });
}

return (_ctx, _cache) => {
  const _component_el_radio = resolveComponent("el-radio");
  const _component_el_radio_group = resolveComponent("el-radio-group");
  const _component_el_form_item = resolveComponent("el-form-item");
  const _component_el_input = resolveComponent("el-input");
  const _component_el_option = resolveComponent("el-option");
  const _component_el_select = resolveComponent("el-select");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_form = resolveComponent("el-form");

  return (openBlock(), createBlock(_component_el_form, {
    model: form,
    "label-width": "100px",
    style: {"max-width":"560px"}
  }, {
    default: withCtx(() => [
      createVNode(_component_el_form_item, { label: "我的性别" }, {
        default: withCtx(() => [
          createVNode(_component_el_radio_group, {
            modelValue: form.gender,
            "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((form.gender) = $event))
          }, {
            default: withCtx(() => [
              createVNode(_component_el_radio, { value: "female" }, {
                default: withCtx(() => [...(_cache[6] || (_cache[6] = [
                  createTextVNode("女", -1)
                ]))]),
                _: 1
              }),
              createVNode(_component_el_radio, { value: "male" }, {
                default: withCtx(() => [...(_cache[7] || (_cache[7] = [
                  createTextVNode("男", -1)
                ]))]),
                _: 1
              }),
              createVNode(_component_el_radio, { value: "other" }, {
                default: withCtx(() => [...(_cache[8] || (_cache[8] = [
                  createTextVNode("其他", -1)
                ]))]),
                _: 1
              })
            ]),
            _: 1
          }, 8, ["modelValue"])
        ]),
        _: 1
      }),
      createVNode(_component_el_form_item, { label: "年级" }, {
        default: withCtx(() => [
          createVNode(_component_el_input, {
            modelValue: form.grade,
            "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((form.grade) = $event)),
            placeholder: "如：大三"
          }, null, 8, ["modelValue"])
        ]),
        _: 1
      }),
      createVNode(_component_el_form_item, { label: "期望性别" }, {
        default: withCtx(() => [
          createVNode(_component_el_radio_group, {
            modelValue: form.expect_gender,
            "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((form.expect_gender) = $event))
          }, {
            default: withCtx(() => [
              createVNode(_component_el_radio, { value: "female" }, {
                default: withCtx(() => [...(_cache[9] || (_cache[9] = [
                  createTextVNode("女", -1)
                ]))]),
                _: 1
              }),
              createVNode(_component_el_radio, { value: "male" }, {
                default: withCtx(() => [...(_cache[10] || (_cache[10] = [
                  createTextVNode("男", -1)
                ]))]),
                _: 1
              }),
              createVNode(_component_el_radio, { value: "other" }, {
                default: withCtx(() => [...(_cache[11] || (_cache[11] = [
                  createTextVNode("不限", -1)
                ]))]),
                _: 1
              })
            ]),
            _: 1
          }, 8, ["modelValue"])
        ]),
        _: 1
      }),
      createVNode(_component_el_form_item, { label: "兴趣标签" }, {
        default: withCtx(() => [
          createVNode(_component_el_select, {
            modelValue: form.interests,
            "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((form.interests) = $event)),
            multiple: "",
            filterable: "",
            "allow-create": "",
            "default-first-option": "",
            placeholder: "可多选，也可直接输入自定义标签",
            style: {"width":"100%"}
          }, {
            default: withCtx(() => [
              (openBlock(), createElementBlock(Fragment, null, renderList(tagPool, (t) => {
                return createVNode(_component_el_option, {
                  key: t,
                  label: t,
                  value: t
                }, null, 8, ["label", "value"])
              }), 64))
            ]),
            _: 1
          }, 8, ["modelValue"])
        ]),
        _: 1
      }),
      createVNode(_component_el_form_item, { label: "自我介绍" }, {
        default: withCtx(() => [
          createVNode(_component_el_input, {
            modelValue: form.intro,
            "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((form.intro) = $event)),
            type: "textarea",
            rows: 3,
            placeholder: "写点什么，让别人更了解你"
          }, null, 8, ["modelValue"])
        ]),
        _: 1
      }),
      createVNode(_component_el_form_item, { label: "联系方式" }, {
        default: withCtx(() => [
          createVNode(_component_el_input, {
            modelValue: form.contact,
            "onUpdate:modelValue": _cache[5] || (_cache[5] = $event => ((form.contact) = $event)),
            placeholder: __props.contactSaved ? '已保存；留空表示不修改' : '填写联系方式'
          }, null, 8, ["modelValue", "placeholder"])
        ]),
        _: 1
      }),
      createVNode(_component_el_form_item, null, {
        default: withCtx(() => [
          createVNode(_component_el_button, {
            type: "primary",
            size: "large",
            loading: __props.saving,
            onClick: submit
          }, {
            default: withCtx(() => [
              createTextVNode(toDisplayString(__props.submitText), 1)
            ]),
            _: 1
          }, 8, ["loading"]),
          renderSlot(_ctx.$slots, "extra")
        ]),
        _: 3
      })
    ]),
    _: 3
  }, 8, ["model"]))
}
}

};

const _hoisted_1 = { class: "page" };
const _hoisted_2 = {
  key: 0,
  class: "card"
};
const _hoisted_3 = { class: "card" };
const _hoisted_4 = { class: "between" };
const _hoisted_5 = {
  key: 0,
  class: "muted"
};
const _hoisted_6 = { class: "row" };
const _hoisted_7 = {
  class: "grid-2",
  style: {"margin-top":"16px"}
};
const _hoisted_8 = { class: "between" };
const _hoisted_9 = {
  class: "muted",
  style: {"margin":"6px 0"}
};
const _hoisted_10 = {
  class: "row",
  style: {"flex-wrap":"wrap","gap":"6px"}
};
const _hoisted_11 = { class: "intro" };
const _hoisted_12 = { class: "muted" };
const _hoisted_13 = {
  class: "row",
  style: {"margin-top":"10px"}
};
const _hoisted_14 = { class: "card" };
const _hoisted_15 = { key: 0 };
const _hoisted_16 = {
  key: 1,
  class: "muted"
};
const _hoisted_17 = {
  key: 2,
  class: "muted"
};

const PAGE_SIZE = 4;


const _sfc_main = {
  __name: 'Match',
  setup(__props) {

const loading = ref(true);
const loadingRecs = ref(false);
const saving = ref(false);
const loaded = ref(false);
const hasProfile = ref(false);
const contactSaved = ref(false);
const profile = ref(null);
const recs = ref([]);
const pairs = ref([]);
const offset = ref(0);
const exhausted = ref(false);
const editVisible = ref(false);

const genderText = (g) => ({ female: '女', male: '男', other: '其他' }[g] || '未知');

async function loadProfile() {
  try {
    const p = await api.matchProfile();
    profile.value = p;
    hasProfile.value = !!p;
    contactSaved.value = !!(p && p.contact_set);
  } catch (e) {
    hasProfile.value = false;
  }
}

async function loadRecs() {
  if (!hasProfile.value) {
    recs.value = [];
    return
  }
  loadingRecs.value = true;
  try {
    const data = await api.recommendations(PAGE_SIZE, offset.value);
    recs.value = data;
    exhausted.value = data.length < PAGE_SIZE;
  } finally {
    loadingRecs.value = false;
  }
}

async function loadPairs() {
  pairs.value = await api.matchPairs();
  return pairs.value
}

async function nextBatch() {
  if (exhausted.value) {
    offset.value = 0;
    await loadRecs();
    ElMessage.info('已重新从头推荐');
    return
  }
  offset.value += PAGE_SIZE;
  await loadRecs();
}

async function save(payload) {
  saving.value = true;
  try {
    await api.saveMatchProfile(payload);
    ElMessage.success(hasProfile.value ? '问卷已更新' : '问卷已提交，开始为你匹配');
    editVisible.value = false;
    await loadProfile();
    offset.value = 0;
    await loadRecs();
  } catch (e) {
    /* 错误提示由请求拦截器给出 */
  } finally {
    saving.value = false;
  }
}

async function createPair(row) {
  try {
    await api.createPair(row.user_id);
  } catch (e) {
    return
  }
  ElMessage.success(`已向 ${row.nickname} 发起匹配（你已同意），等待对方回应`);
  recs.value = recs.value.filter((r) => r.user_id !== row.user_id);   // 立即从推荐中移除
  await loadPairs();
}

async function skip(row) {
  await api.skipCandidate(row.user_id);
  recs.value = recs.value.filter((r) => r.user_id !== row.user_id);
  ElMessage.info(`已忽略 ${row.nickname}，不会再推荐`);
}

async function act(row, action) {
  const result = await api.pairAction(row.id, action);
  const updatedPairs = await loadPairs();
  const updated = updatedPairs.find((item) => item.id === row.id);
  if (action === 'agree' && isBothAgreed(result) && updated && !updated.partner_contact) {
    try {
      const contact = await api.revealPair(row.id);
      updated.partner_contact = contact.partner_contact;
    } catch (e) {
      /* 对方未填写联系方式时保持空值 */
    }
  }
}

const isBothAgreed = (row) => row.status === 'both_agreed' || (row.my_agreed && row.partner_agreed);

onMounted(async () => {
  await loadProfile();
  await loadRecs();
  await loadPairs();
  loaded.value = true;
  loading.value = false;
});

return (_ctx, _cache) => {
  const _component_el_button = resolveComponent("el-button");
  const _component_el_tag = resolveComponent("el-tag");
  const _component_el_empty = resolveComponent("el-empty");
  const _component_el_table_column = resolveComponent("el-table-column");
  const _component_el_table = resolveComponent("el-table");
  const _component_el_dialog = resolveComponent("el-dialog");
  const _directive_loading = resolveDirective("loading");

  return withDirectives((openBlock(), createElementBlock("div", _hoisted_1, [
    (loaded.value && !hasProfile.value)
      ? (openBlock(), createElementBlock("div", _hoisted_2, [
          _cache[2] || (_cache[2] = createBaseVNode("h2", null, "先花 1 分钟填一份匹配问卷", -1)),
          createVNode(_sfc_main$1, {
            initial: null,
            saving: saving.value,
            "submit-text": "提交问卷并开始匹配",
            onSubmit: save
          }, null, 8, ["saving"])
        ]))
      : createCommentVNode("", true),
    (loaded.value && hasProfile.value)
      ? (openBlock(), createElementBlock(Fragment, { key: 1 }, [
          createBaseVNode("div", _hoisted_3, [
            createBaseVNode("div", _hoisted_4, [
              createBaseVNode("div", null, [
                _cache[3] || (_cache[3] = createBaseVNode("h2", { style: {"margin":"0"} }, "为你推荐的同学", -1)),
                (exhausted.value)
                  ? (openBlock(), createElementBlock("div", _hoisted_5, "已到列表末尾"))
                  : createCommentVNode("", true)
              ]),
              createBaseVNode("div", _hoisted_6, [
                createVNode(_component_el_button, {
                  loading: loadingRecs.value,
                  onClick: nextBatch
                }, {
                  default: withCtx(() => [
                    createTextVNode(toDisplayString(exhausted.value ? '重新从头看' : '换一批新人'), 1)
                  ]),
                  _: 1
                }, 8, ["loading"]),
                createVNode(_component_el_button, {
                  onClick: _cache[0] || (_cache[0] = $event => (editVisible.value = true))
                }, {
                  default: withCtx(() => [...(_cache[4] || (_cache[4] = [
                    createTextVNode("修改问卷", -1)
                  ]))]),
                  _: 1
                })
              ])
            ]),
            createBaseVNode("div", _hoisted_7, [
              (openBlock(true), createElementBlock(Fragment, null, renderList(recs.value, (r) => {
                return (openBlock(), createElementBlock("div", {
                  key: r.user_id,
                  class: "rec-card"
                }, [
                  createBaseVNode("div", _hoisted_8, [
                    createBaseVNode("b", null, toDisplayString(r.nickname), 1),
                    createVNode(_component_el_tag, {
                      type: "success",
                      effect: "dark"
                    }, {
                      default: withCtx(() => [
                        createTextVNode(toDisplayString(r.score) + " 分", 1)
                      ]),
                      _: 2
                    }, 1024)
                  ]),
                  createBaseVNode("div", _hoisted_9, toDisplayString(genderText(r.gender)) + " · " + toDisplayString(r.grade || '年级未填'), 1),
                  createBaseVNode("div", _hoisted_10, [
                    (openBlock(true), createElementBlock(Fragment, null, renderList(r.interests, (t) => {
                      return (openBlock(), createBlock(_component_el_tag, {
                        key: t,
                        size: "small",
                        type: "info"
                      }, {
                        default: withCtx(() => [
                          createTextVNode(toDisplayString(t), 1)
                        ]),
                        _: 2
                      }, 1024))
                    }), 128))
                  ]),
                  createBaseVNode("p", _hoisted_11, toDisplayString(r.intro || '（对方还没有填写自我介绍）'), 1),
                  createBaseVNode("div", _hoisted_12, "匹配理由：" + toDisplayString(r.reason), 1),
                  createBaseVNode("div", _hoisted_13, [
                    createVNode(_component_el_button, {
                      type: "primary",
                      onClick: $event => (createPair(r))
                    }, {
                      default: withCtx(() => [...(_cache[5] || (_cache[5] = [
                        createTextVNode("发起匹配", -1)
                      ]))]),
                      _: 1
                    }, 8, ["onClick"]),
                    createVNode(_component_el_button, {
                      onClick: $event => (skip(r))
                    }, {
                      default: withCtx(() => [...(_cache[6] || (_cache[6] = [
                        createTextVNode("不感兴趣", -1)
                      ]))]),
                      _: 1
                    }, 8, ["onClick"])
                  ])
                ]))
              }), 128))
            ]),
            (!recs.value.length && !loadingRecs.value)
              ? (openBlock(), createBlock(_component_el_empty, {
                  key: 0,
                  "image-size": 80,
                  description: "暂时没有新的推荐了，等更多人填写问卷，或过段时间再来看看"
                }))
              : createCommentVNode("", true)
          ]),
          createBaseVNode("div", _hoisted_14, [
            _cache[15] || (_cache[15] = createBaseVNode("h3", null, "我的匹配", -1)),
            (!pairs.value.length)
              ? (openBlock(), createBlock(_component_el_empty, {
                  key: 0,
                  description: "还没有匹配记录",
                  "image-size": 70
                }))
              : (openBlock(), createBlock(_component_el_table, {
                  key: 1,
                  data: pairs.value,
                  style: {"margin-top":"10px"}
                }, {
                  default: withCtx(() => [
                    createVNode(_component_el_table_column, {
                      label: "对方",
                      width: "120"
                    }, {
                      default: withCtx(({ row }) => [
                        createTextVNode(toDisplayString(row.partner?.nickname), 1)
                      ]),
                      _: 1
                    }),
                    createVNode(_component_el_table_column, {
                      prop: "score",
                      label: "匹配分",
                      width: "90"
                    }),
                    createVNode(_component_el_table_column, {
                      label: "状态",
                      width: "200"
                    }, {
                      default: withCtx(({ row }) => [
                        (isBothAgreed(row))
                          ? (openBlock(), createBlock(_component_el_tag, {
                              key: 0,
                              type: "success"
                            }, {
                              default: withCtx(() => [...(_cache[7] || (_cache[7] = [
                                createTextVNode("双向同意", -1)
                              ]))]),
                              _: 1
                            }))
                          : (row.status === 'rejected')
                            ? (openBlock(), createBlock(_component_el_tag, {
                                key: 1,
                                type: "danger"
                              }, {
                                default: withCtx(() => [...(_cache[8] || (_cache[8] = [
                                  createTextVNode("已拒绝", -1)
                                ]))]),
                                _: 1
                              }))
                            : (row.my_agreed && !row.partner_agreed)
                              ? (openBlock(), createBlock(_component_el_tag, {
                                  key: 2,
                                  type: "info"
                                }, {
                                  default: withCtx(() => [...(_cache[9] || (_cache[9] = [
                                    createTextVNode("我已同意，等待对方", -1)
                                  ]))]),
                                  _: 1
                                }))
                              : (!row.my_agreed && row.partner_agreed)
                                ? (openBlock(), createBlock(_component_el_tag, {
                                    key: 3,
                                    type: "warning"
                                  }, {
                                    default: withCtx(() => [...(_cache[10] || (_cache[10] = [
                                      createTextVNode("对方已同意，等你回应", -1)
                                    ]))]),
                                    _: 1
                                  }))
                                : (openBlock(), createBlock(_component_el_tag, {
                                    key: 4,
                                    type: "warning"
                                  }, {
                                    default: withCtx(() => [...(_cache[11] || (_cache[11] = [
                                      createTextVNode("待双方确认", -1)
                                    ]))]),
                                    _: 1
                                  }))
                      ]),
                      _: 1
                    }),
                    createVNode(_component_el_table_column, {
                      label: "对方联系方式",
                      "min-width": "200"
                    }, {
                      default: withCtx(({ row }) => [
                        (row.partner_contact)
                          ? (openBlock(), createElementBlock("span", _hoisted_15, toDisplayString(row.partner_contact), 1))
                          : (isBothAgreed(row))
                            ? (openBlock(), createElementBlock("span", _hoisted_16, "对方未填写联系方式"))
                            : (openBlock(), createElementBlock("span", _hoisted_17, "🔒 双向同意后才可见"))
                      ]),
                      _: 1
                    }),
                    createVNode(_component_el_table_column, {
                      label: "操作",
                      width: "240"
                    }, {
                      default: withCtx(({ row }) => [
                        (row.status === 'pending' && !row.my_agreed)
                          ? (openBlock(), createBlock(_component_el_button, {
                              key: 0,
                              size: "small",
                              type: "primary",
                              onClick: $event => (act(row, 'agree'))
                            }, {
                              default: withCtx(() => [...(_cache[12] || (_cache[12] = [
                                createTextVNode("同意", -1)
                              ]))]),
                              _: 1
                            }, 8, ["onClick"]))
                          : createCommentVNode("", true),
                        (row.status === 'pending' && !row.my_agreed)
                          ? (openBlock(), createBlock(_component_el_button, {
                              key: 1,
                              size: "small",
                              onClick: $event => (act(row, 'reject'))
                            }, {
                              default: withCtx(() => [...(_cache[13] || (_cache[13] = [
                                createTextVNode("拒绝", -1)
                              ]))]),
                              _: 1
                            }, 8, ["onClick"]))
                          : createCommentVNode("", true),
                        (row.status === 'pending' && row.my_agreed)
                          ? (openBlock(), createBlock(_component_el_button, {
                              key: 2,
                              size: "small",
                              onClick: $event => (act(row, 'reject'))
                            }, {
                              default: withCtx(() => [...(_cache[14] || (_cache[14] = [
                                createTextVNode("取消匹配", -1)
                              ]))]),
                              _: 1
                            }, 8, ["onClick"]))
                          : createCommentVNode("", true)
                      ]),
                      _: 1
                    })
                  ]),
                  _: 1
                }, 8, ["data"]))
          ])
        ], 64))
      : createCommentVNode("", true),
    createVNode(_component_el_dialog, {
      modelValue: editVisible.value,
      "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((editVisible).value = $event)),
      title: "修改匹配问卷",
      width: "640px"
    }, {
      default: withCtx(() => [
        createVNode(_sfc_main$1, {
          initial: profile.value,
          saving: saving.value,
          "contact-saved": contactSaved.value,
          "submit-text": "保存修改",
          onSubmit: save
        }, null, 8, ["initial", "saving", "contact-saved"])
      ]),
      _: 1
    }, 8, ["modelValue"])
  ])), [
    [_directive_loading, loading.value]
  ])
}
}

};
const Match = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-960c7936"]]);

export { Match as default };
