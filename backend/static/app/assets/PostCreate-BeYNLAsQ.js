import { p as onMounted, o as openBlock, c as createElementBlock, a as createBaseVNode, b as createVNode, w as withCtx, r as resolveComponent, f as useRouter, F as Fragment, x as renderList, l as createBlock, m as createCommentVNode, e as createTextVNode, i as reactive, j as ref, n as api, E as ElMessage } from './index-BkA-BC23.js';

const _hoisted_1 = {
  class: "page",
  style: {"max-width":"760px"}
};
const _hoisted_2 = { class: "card" };
const _hoisted_3 = {
  class: "row",
  style: {"margin-top":"8px"}
};


const _sfc_main = {
  __name: 'PostCreate',
  setup(__props) {

const router = useRouter();
const sections = ref([]);
const loading = ref(false);
const tagPool = ['二手', '免费', '急', '求扩散', '组队', '线下自提'];

const form = reactive({
  section: 'trade', title: '', body: '', images: [], tags: [],
  is_anonymous: false,
  details: {
    trade_type: 'sell', price: 0, keep_days: 30, seats_total: 1,
    price_per_person: 0, quota: 0, contact: '',
    college: '', department: '', academic_title: '', research: '', homepage: '',
  },
});

function onSection() {
  form.details = {
    trade_type: 'sell', price: 0, keep_days: 30, seats_total: 1,
    price_per_person: 0, quota: 0, contact: '',
    college: '', department: '', academic_title: '', research: '', homepage: '',
  };
}

async function uploadImage({ file }) {
  const res = await api.upload(file);
  form.images.push(res.url);
  ElMessage.success('图片已上传');
}

async function submit() {
  if (!form.title) return ElMessage.warning('请填写标题')
  if (form.section === 'advisor' && !form.details.college) {
    return ElMessage.warning('请填写导师所属学院')
  }
  loading.value = true;
  try {
    if (form.section === 'advisor' && !form.details.research) {
      form.details.research = form.body;
    }
    const payload = { ...form, kind: form.kind || '' };
    const created = await api.createPost(payload);
    ElMessage.success('已提交，等待管理员审核');
    router.push(`/post/${created.id}`);
  } catch (e) {
    /* 拦截器提示 */
  } finally {
    loading.value = false;
  }
}

onMounted(async () => { sections.value = await api.sections(); });

return (_ctx, _cache) => {
  const _component_el_option = resolveComponent("el-option");
  const _component_el_select = resolveComponent("el-select");
  const _component_el_form_item = resolveComponent("el-form-item");
  const _component_el_input = resolveComponent("el-input");
  const _component_el_input_number = resolveComponent("el-input-number");
  const _component_el_date_picker = resolveComponent("el-date-picker");
  const _component_el_radio = resolveComponent("el-radio");
  const _component_el_radio_group = resolveComponent("el-radio-group");
  const _component_el_switch = resolveComponent("el-switch");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_upload = resolveComponent("el-upload");
  const _component_el_image = resolveComponent("el-image");
  const _component_el_form = resolveComponent("el-form");

  return (openBlock(), createElementBlock("div", _hoisted_1, [
    createBaseVNode("div", _hoisted_2, [
      _cache[40] || (_cache[40] = createBaseVNode("h2", null, "发布帖子", -1)),
      createVNode(_component_el_form, {
        model: form,
        "label-width": "110px"
      }, {
        default: withCtx(() => [
          createVNode(_component_el_form_item, { label: "所属分区" }, {
            default: withCtx(() => [
              createVNode(_component_el_select, {
                modelValue: form.section,
                "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((form.section) = $event)),
                onChange: onSection
              }, {
                default: withCtx(() => [
                  (openBlock(true), createElementBlock(Fragment, null, renderList(sections.value, (s) => {
                    return (openBlock(), createBlock(_component_el_option, {
                      key: s.section,
                      label: s.name,
                      value: s.section
                    }, null, 8, ["label", "value"]))
                  }), 128))
                ]),
                _: 1
              }, 8, ["modelValue"])
            ]),
            _: 1
          }),
          createVNode(_component_el_form_item, {
            label: form.section === 'advisor' ? '导师姓名' : '标题'
          }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.title,
                "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((form.title) = $event)),
                maxlength: "120",
                "show-word-limit": ""
              }, null, 8, ["modelValue"])
            ]),
            _: 1
          }, 8, ["label"]),
          createVNode(_component_el_form_item, {
            label: form.section === 'advisor' ? '导师简介' : '正文'
          }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.body,
                "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((form.body) = $event)),
                type: "textarea",
                rows: 5
              }, null, 8, ["modelValue"])
            ]),
            _: 1
          }, 8, ["label"]),
          (form.section === 'trade')
            ? (openBlock(), createElementBlock(Fragment, { key: 0 }, [
                createVNode(_component_el_form_item, { label: "交易类型" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_select, {
                      modelValue: form.details.trade_type,
                      "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((form.details.trade_type) = $event))
                    }, {
                      default: withCtx(() => [
                        createVNode(_component_el_option, {
                          label: "出售",
                          value: "sell"
                        }),
                        createVNode(_component_el_option, {
                          label: "求购",
                          value: "buy"
                        }),
                        createVNode(_component_el_option, {
                          label: "交换",
                          value: "exchange"
                        }),
                        createVNode(_component_el_option, {
                          label: "借用",
                          value: "borrow"
                        })
                      ]),
                      _: 1
                    }, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "价格(元)" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input_number, {
                      modelValue: form.details.price,
                      "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((form.details.price) = $event)),
                      min: 0
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "成色" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.condition,
                      "onUpdate:modelValue": _cache[5] || (_cache[5] = $event => ((form.details.condition) = $event))
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "地点" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.location,
                      "onUpdate:modelValue": _cache[6] || (_cache[6] = $event => ((form.details.location) = $event))
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "截止时间" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_date_picker, {
                      modelValue: form.details.deadline,
                      "onUpdate:modelValue": _cache[7] || (_cache[7] = $event => ((form.details.deadline) = $event)),
                      type: "datetime",
                      "value-format": "YYYY-MM-DDTHH:mm:ss"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                })
              ], 64))
            : createCommentVNode("", true),
          (form.section === 'lost')
            ? (openBlock(), createElementBlock(Fragment, { key: 1 }, [
                createVNode(_component_el_form_item, { label: "类型" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_radio_group, {
                      modelValue: form.details.lost_type,
                      "onUpdate:modelValue": _cache[8] || (_cache[8] = $event => ((form.details.lost_type) = $event))
                    }, {
                      default: withCtx(() => [
                        createVNode(_component_el_radio, { value: "lost" }, {
                          default: withCtx(() => [...(_cache[34] || (_cache[34] = [
                            createTextVNode("寻物启事", -1)
                          ]))]),
                          _: 1
                        }),
                        createVNode(_component_el_radio, { value: "found" }, {
                          default: withCtx(() => [...(_cache[35] || (_cache[35] = [
                            createTextVNode("拾物招领", -1)
                          ]))]),
                          _: 1
                        })
                      ]),
                      _: 1
                    }, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "物品" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.item_name,
                      "onUpdate:modelValue": _cache[9] || (_cache[9] = $event => ((form.details.item_name) = $event))
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "地点" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.place,
                      "onUpdate:modelValue": _cache[10] || (_cache[10] = $event => ((form.details.place) = $event))
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "发生时间" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_date_picker, {
                      modelValue: form.details.happened_at,
                      "onUpdate:modelValue": _cache[11] || (_cache[11] = $event => ((form.details.happened_at) = $event)),
                      type: "datetime",
                      "value-format": "YYYY-MM-DDTHH:mm:ss"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "挂牌天数" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input_number, {
                      modelValue: form.details.keep_days,
                      "onUpdate:modelValue": _cache[12] || (_cache[12] = $event => ((form.details.keep_days) = $event)),
                      min: 1,
                      max: 180
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                })
              ], 64))
            : createCommentVNode("", true),
          (form.section === 'carpool')
            ? (openBlock(), createElementBlock(Fragment, { key: 2 }, [
                createVNode(_component_el_form_item, { label: "类型" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_radio_group, {
                      modelValue: form.details.direction,
                      "onUpdate:modelValue": _cache[13] || (_cache[13] = $event => ((form.details.direction) = $event))
                    }, {
                      default: withCtx(() => [
                        createVNode(_component_el_radio, { value: "offer" }, {
                          default: withCtx(() => [...(_cache[36] || (_cache[36] = [
                            createTextVNode("余座招拼", -1)
                          ]))]),
                          _: 1
                        }),
                        createVNode(_component_el_radio, { value: "seek" }, {
                          default: withCtx(() => [...(_cache[37] || (_cache[37] = [
                            createTextVNode("求拼同行", -1)
                          ]))]),
                          _: 1
                        })
                      ]),
                      _: 1
                    }, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "出发地" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.origin,
                      "onUpdate:modelValue": _cache[14] || (_cache[14] = $event => ((form.details.origin) = $event))
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "目的地" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.destination,
                      "onUpdate:modelValue": _cache[15] || (_cache[15] = $event => ((form.details.destination) = $event))
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "出发时间" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_date_picker, {
                      modelValue: form.details.depart_at,
                      "onUpdate:modelValue": _cache[16] || (_cache[16] = $event => ((form.details.depart_at) = $event)),
                      type: "datetime",
                      "value-format": "YYYY-MM-DDTHH:mm:ss"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "余座数" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input_number, {
                      modelValue: form.details.seats_total,
                      "onUpdate:modelValue": _cache[17] || (_cache[17] = $event => ((form.details.seats_total) = $event)),
                      min: 1,
                      max: 9
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "人均分摊(元)" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input_number, {
                      modelValue: form.details.price_per_person,
                      "onUpdate:modelValue": _cache[18] || (_cache[18] = $event => ((form.details.price_per_person) = $event)),
                      min: 0
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "车辆" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.vehicle,
                      "onUpdate:modelValue": _cache[19] || (_cache[19] = $event => ((form.details.vehicle) = $event))
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "联系方式" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.contact,
                      "onUpdate:modelValue": _cache[20] || (_cache[20] = $event => ((form.details.contact) = $event)),
                      placeholder: "微信号或手机号，确认拼车后仅发送给同行者"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                })
              ], 64))
            : createCommentVNode("", true),
          (form.section === 'activity')
            ? (openBlock(), createElementBlock(Fragment, { key: 3 }, [
                createVNode(_component_el_form_item, { label: "活动类型" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_select, {
                      modelValue: form.details.activity_type,
                      "onUpdate:modelValue": _cache[21] || (_cache[21] = $event => ((form.details.activity_type) = $event))
                    }, {
                      default: withCtx(() => [
                        createVNode(_component_el_option, {
                          label: "社团招新",
                          value: "recruit"
                        }),
                        createVNode(_component_el_option, {
                          label: "活动宣传",
                          value: "promotion"
                        }),
                        createVNode(_component_el_option, {
                          label: "组队报名",
                          value: "team"
                        })
                      ]),
                      _: 1
                    }, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "主办方" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.organizer,
                      "onUpdate:modelValue": _cache[22] || (_cache[22] = $event => ((form.details.organizer) = $event))
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "地点" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.place,
                      "onUpdate:modelValue": _cache[23] || (_cache[23] = $event => ((form.details.place) = $event))
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "开始时间" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_date_picker, {
                      modelValue: form.details.start_at,
                      "onUpdate:modelValue": _cache[24] || (_cache[24] = $event => ((form.details.start_at) = $event)),
                      type: "datetime",
                      "value-format": "YYYY-MM-DDTHH:mm:ss"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "报名截止" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_date_picker, {
                      modelValue: form.details.signup_deadline,
                      "onUpdate:modelValue": _cache[25] || (_cache[25] = $event => ((form.details.signup_deadline) = $event)),
                      type: "datetime",
                      "value-format": "YYYY-MM-DDTHH:mm:ss"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "名额" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input_number, {
                      modelValue: form.details.quota,
                      "onUpdate:modelValue": _cache[26] || (_cache[26] = $event => ((form.details.quota) = $event)),
                      min: 0
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                })
              ], 64))
            : createCommentVNode("", true),
          (form.section === 'gossip')
            ? (openBlock(), createBlock(_component_el_form_item, {
                key: 4,
                label: "匿名发布"
              }, {
                default: withCtx(() => [
                  createVNode(_component_el_switch, {
                    modelValue: form.is_anonymous,
                    "onUpdate:modelValue": _cache[27] || (_cache[27] = $event => ((form.is_anonymous) = $event))
                  }, null, 8, ["modelValue"])
                ]),
                _: 1
              }))
            : createCommentVNode("", true),
          (form.section === 'advisor')
            ? (openBlock(), createElementBlock(Fragment, { key: 5 }, [
                createVNode(_component_el_form_item, { label: "所属学院" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.college,
                      "onUpdate:modelValue": _cache[28] || (_cache[28] = $event => ((form.details.college) = $event)),
                      placeholder: "必填"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "系所" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.department,
                      "onUpdate:modelValue": _cache[29] || (_cache[29] = $event => ((form.details.department) = $event)),
                      placeholder: "选填"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "职称" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.academic_title,
                      "onUpdate:modelValue": _cache[30] || (_cache[30] = $event => ((form.details.academic_title) = $event)),
                      placeholder: "选填"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "研究方向" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.research,
                      "onUpdate:modelValue": _cache[31] || (_cache[31] = $event => ((form.details.research) = $event)),
                      placeholder: "选填"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                createVNode(_component_el_form_item, { label: "主页链接" }, {
                  default: withCtx(() => [
                    createVNode(_component_el_input, {
                      modelValue: form.details.homepage,
                      "onUpdate:modelValue": _cache[32] || (_cache[32] = $event => ((form.details.homepage) = $event)),
                      placeholder: "选填"
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                })
              ], 64))
            : createCommentVNode("", true),
          createVNode(_component_el_form_item, { label: "配图/海报" }, {
            default: withCtx(() => [
              createVNode(_component_el_upload, {
                "show-file-list": false,
                "http-request": uploadImage,
                accept: "image/*"
              }, {
                default: withCtx(() => [
                  createVNode(_component_el_button, null, {
                    default: withCtx(() => [...(_cache[38] || (_cache[38] = [
                      createTextVNode("上传图片", -1)
                    ]))]),
                    _: 1
                  })
                ]),
                _: 1
              }),
              createBaseVNode("div", _hoisted_3, [
                (openBlock(true), createElementBlock(Fragment, null, renderList(form.images, (img) => {
                  return (openBlock(), createBlock(_component_el_image, {
                    key: img,
                    src: img,
                    style: {"width":"90px","height":"70px","border-radius":"6px"}
                  }, null, 8, ["src"]))
                }), 128))
              ])
            ]),
            _: 1
          }),
          createVNode(_component_el_form_item, { label: "标签" }, {
            default: withCtx(() => [
              createVNode(_component_el_select, {
                modelValue: form.tags,
                "onUpdate:modelValue": _cache[33] || (_cache[33] = $event => ((form.tags) = $event)),
                multiple: "",
                filterable: "",
                "allow-create": "",
                "default-first-option": "",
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
          createVNode(_component_el_button, {
            type: "primary",
            loading: loading.value,
            onClick: submit
          }, {
            default: withCtx(() => [...(_cache[39] || (_cache[39] = [
              createTextVNode("提交", -1)
            ]))]),
            _: 1
          }, 8, ["loading"])
        ]),
        _: 1
      }, 8, ["model"])
    ])
  ]))
}
}

};

export { _sfc_main as default };
