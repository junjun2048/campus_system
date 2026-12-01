import { _ as _export_sfc, u as useAuthStore, p as onMounted, q as watch, o as openBlock, c as createElementBlock, a as createBaseVNode, b as createVNode, w as withCtx, h as withKeys, F as Fragment, m as createCommentVNode, l as createBlock, s as unref, v as withDirectives, x as renderList, t as toDisplayString, i as reactive, r as resolveComponent, j as ref, y as resolveDirective, g as useRoute, e as createTextVNode, n as api } from './index-BkA-BC23.js';
import { P as PostCard } from './PostCard-CTeTj8jd.js';
import './format-BT1uenj9.js';

const _hoisted_1 = { class: "page" };
const _hoisted_2 = { class: "card" };
const _hoisted_3 = { class: "row filter-row" };
const _hoisted_4 = {
  key: 0,
  class: "muted result-count"
};


const _sfc_main = {
  __name: 'Home',
  setup(__props) {

const auth = useAuthStore();
const route = useRoute();
const sections = ref([]);
const collegeOptions = ref([]);
const posts = ref([]);
const total = ref(0);
const page = ref(1);
const pageSize = ref(8);
const loading = ref(false);
const dateRange = ref(null);
let loadSequence = 0;

const filters = reactive({
  section: '', keyword: '', sort: 'latest',
  trade_type: null, price_min: null, price_max: null,
  college: '', lost_type: null, activity_type: null, tag: '',
});

function onSectionChange() { reset(false); reload(); }

function onDateChange(value) {
  filters.date_from = value && value[0] ? `${value[0]}T00:00:00` : null;
  filters.date_to = value && value[1] ? `${value[1]}T23:59:59` : null;
  reload();
}

function reset(clearSection = true) {
  filters.keyword = '';
  filters.sort = 'latest';
  filters.trade_type = null;
  filters.price_min = null;
  filters.price_max = null;
  filters.college = '';
  filters.lost_type = null;
  filters.activity_type = null;
  filters.tag = '';
  filters.date_from = null;
  filters.date_to = null;
  dateRange.value = null;
  if (clearSection) filters.section = '';
}

async function reload() {
  page.value = 1;
  await load();
}

async function load() {
  const sequence = ++loadSequence;
  loading.value = true;
  try {
    const params = { page: page.value, page_size: pageSize.value, sort: filters.sort };
    for (const key of ['section', 'keyword', 'trade_type', 'price_min', 'price_max',
                       'college', 'lost_type', 'activity_type', 'date_from', 'date_to', 'tag']) {
      const v = filters[key];
      if (v !== null && v !== undefined && v !== '') params[key] = v;
    }
    const data = await api.posts(params);
    if (sequence !== loadSequence) return
    posts.value = data.items;
    total.value = data.total;
  } finally {
    if (sequence === loadSequence) loading.value = false;
  }
}

function onPage(p) {
  page.value = p;
  load();
}

onMounted(async () => {
[sections.value, collegeOptions.value] = await Promise.all([
    api.sections(),
    api.advisorColleges(),
  ]);
  const section = typeof route.query.section === 'string' ? route.query.section : '';
  if (section && sections.value.some((item) => item.section === section)) {
    filters.section = section;
  }
  await load();
});

watch(() => route.query.section, (section) => {
  if (typeof section === 'string' && sections.value.some((item) => item.section === section)) {
    filters.section = section;
    reload();
  }
});

return (_ctx, _cache) => {
  const _component_el_radio_button = resolveComponent("el-radio-button");
  const _component_el_radio_group = resolveComponent("el-radio-group");
  const _component_el_input = resolveComponent("el-input");
  const _component_el_option = resolveComponent("el-option");
  const _component_el_select = resolveComponent("el-select");
  const _component_el_input_number = resolveComponent("el-input-number");
  const _component_el_date_picker = resolveComponent("el-date-picker");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_empty = resolveComponent("el-empty");
  const _component_el_pagination = resolveComponent("el-pagination");
  const _directive_loading = resolveDirective("loading");

  return (openBlock(), createElementBlock("div", _hoisted_1, [
    createBaseVNode("div", _hoisted_2, [
      createVNode(_component_el_radio_group, {
        modelValue: filters.section,
        "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((filters.section) = $event)),
        onChange: onSectionChange
      }, {
        default: withCtx(() => [
          createVNode(_component_el_radio_button, { value: "" }, {
            default: withCtx(() => [...(_cache[12] || (_cache[12] = [
              createTextVNode("全部", -1)
            ]))]),
            _: 1
          }),
          (openBlock(true), createElementBlock(Fragment, null, renderList(sections.value, (s) => {
            return (openBlock(), createBlock(_component_el_radio_button, {
              key: s.section,
              value: s.section
            }, {
              default: withCtx(() => [
                createTextVNode(toDisplayString(s.name), 1)
              ]),
              _: 2
            }, 1032, ["value"]))
          }), 128))
        ]),
        _: 1
      }, 8, ["modelValue"]),
      createBaseVNode("div", _hoisted_3, [
        createVNode(_component_el_input, {
          modelValue: filters.keyword,
          "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((filters.keyword) = $event)),
          placeholder: "搜索标题或正文",
          clearable: "",
          style: {"max-width":"260px"},
          onKeyup: withKeys(reload, ["enter"])
        }, null, 8, ["modelValue"]),
        createVNode(_component_el_select, {
          modelValue: filters.sort,
          "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((filters.sort) = $event)),
          style: {"width":"140px"},
          onChange: reload
        }, {
          default: withCtx(() => [
            createVNode(_component_el_option, {
              label: "最新发布",
              value: "latest"
            }),
            createVNode(_component_el_option, {
              label: "综合热度",
              value: "hot"
            }),
            createVNode(_component_el_option, {
              label: "最多浏览",
              value: "views"
            }),
            createVNode(_component_el_option, {
              label: "最多评论",
              value: "comments"
            })
          ]),
          _: 1
        }, 8, ["modelValue"]),
        (filters.section === 'trade')
          ? (openBlock(), createElementBlock(Fragment, { key: 0 }, [
              createVNode(_component_el_select, {
                modelValue: filters.trade_type,
                "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((filters.trade_type) = $event)),
                placeholder: "交易类型",
                clearable: "",
                style: {"width":"130px"},
                onChange: reload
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
              }, 8, ["modelValue"]),
              createVNode(_component_el_input_number, {
                modelValue: filters.price_min,
                "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((filters.price_min) = $event)),
                min: 0,
                placeholder: "最低价",
                "controls-position": "right",
                style: {"width":"120px"},
                onChange: reload
              }, null, 8, ["modelValue"]),
              _cache[13] || (_cache[13] = createBaseVNode("span", { class: "muted" }, "—", -1)),
              createVNode(_component_el_input_number, {
                modelValue: filters.price_max,
                "onUpdate:modelValue": _cache[5] || (_cache[5] = $event => ((filters.price_max) = $event)),
                min: 0,
                placeholder: "最高价",
                "controls-position": "right",
                style: {"width":"120px"},
                onChange: reload
              }, null, 8, ["modelValue"])
            ], 64))
          : createCommentVNode("", true),
        (filters.section === 'advisor')
          ? (openBlock(), createBlock(_component_el_select, {
              key: 1,
              modelValue: filters.college,
              "onUpdate:modelValue": _cache[6] || (_cache[6] = $event => ((filters.college) = $event)),
              placeholder: "按学院筛选",
              clearable: "",
              filterable: "",
              style: {"width":"210px"},
              onChange: reload
            }, {
              default: withCtx(() => [
                (openBlock(true), createElementBlock(Fragment, null, renderList(collegeOptions.value, (c) => {
                  return (openBlock(), createBlock(_component_el_option, {
                    key: c.college,
                    label: c.college,
                    value: c.college
                  }, null, 8, ["label", "value"]))
                }), 128))
              ]),
              _: 1
            }, 8, ["modelValue"]))
          : createCommentVNode("", true),
        (filters.section === 'lost')
          ? (openBlock(), createBlock(_component_el_select, {
              key: 2,
              modelValue: filters.lost_type,
              "onUpdate:modelValue": _cache[7] || (_cache[7] = $event => ((filters.lost_type) = $event)),
              placeholder: "类型",
              clearable: "",
              style: {"width":"140px"},
              onChange: reload
            }, {
              default: withCtx(() => [
                createVNode(_component_el_option, {
                  label: "寻物启事",
                  value: "lost"
                }),
                createVNode(_component_el_option, {
                  label: "拾物招领",
                  value: "found"
                })
              ]),
              _: 1
            }, 8, ["modelValue"]))
          : createCommentVNode("", true),
        (['carpool', 'activity'].includes(filters.section))
          ? (openBlock(), createBlock(_component_el_date_picker, {
              key: 3,
              modelValue: dateRange.value,
              "onUpdate:modelValue": _cache[8] || (_cache[8] = $event => ((dateRange).value = $event)),
              type: "daterange",
              "value-format": "YYYY-MM-DD",
              "start-placeholder": "开始日期",
              "end-placeholder": "结束日期",
              style: {"width":"260px"},
              onChange: onDateChange
            }, null, 8, ["modelValue"]))
          : createCommentVNode("", true),
        (filters.section === 'activity')
          ? (openBlock(), createBlock(_component_el_select, {
              key: 4,
              modelValue: filters.activity_type,
              "onUpdate:modelValue": _cache[9] || (_cache[9] = $event => ((filters.activity_type) = $event)),
              placeholder: "活动类型",
              clearable: "",
              style: {"width":"140px"},
              onChange: reload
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
            }, 8, ["modelValue"]))
          : createCommentVNode("", true),
        createVNode(_component_el_input, {
          modelValue: filters.tag,
          "onUpdate:modelValue": _cache[10] || (_cache[10] = $event => ((filters.tag) = $event)),
          placeholder: "标签",
          clearable: "",
          style: {"width":"120px"},
          onKeyup: withKeys(reload, ["enter"])
        }, null, 8, ["modelValue"]),
        createVNode(_component_el_button, {
          type: "primary",
          onClick: reload
        }, {
          default: withCtx(() => [...(_cache[14] || (_cache[14] = [
            createTextVNode("搜索", -1)
          ]))]),
          _: 1
        }),
        createVNode(_component_el_button, { onClick: reset }, {
          default: withCtx(() => [...(_cache[15] || (_cache[15] = [
            createTextVNode("重置", -1)
          ]))]),
          _: 1
        }),
        _cache[17] || (_cache[17] = createBaseVNode("div", { style: {"flex":"1"} }, null, -1)),
        (unref(auth).isStudent)
          ? (openBlock(), createBlock(_component_el_button, {
              key: 5,
              type: "success",
              onClick: _cache[11] || (_cache[11] = $event => (_ctx.$router.push('/create')))
            }, {
              default: withCtx(() => [...(_cache[16] || (_cache[16] = [
                createTextVNode("发布帖子", -1)
              ]))]),
              _: 1
            }))
          : createCommentVNode("", true)
      ])
    ]),
    withDirectives((openBlock(), createElementBlock("div", null, [
      (!posts.value.length)
        ? (openBlock(), createBlock(_component_el_empty, {
            key: 0,
            description: "暂无符合条件的帖子"
          }))
        : createCommentVNode("", true),
      (openBlock(true), createElementBlock(Fragment, null, renderList(posts.value, (p) => {
        return (openBlock(), createBlock(PostCard, {
          key: p.id,
          post: p
        }, null, 8, ["post"]))
      }), 128))
    ])), [
      [_directive_loading, loading.value]
    ]),
    (!loading.value)
      ? (openBlock(), createElementBlock("div", _hoisted_4, "共 " + toDisplayString(total.value) + " 条符合条件的帖子", 1))
      : createCommentVNode("", true),
    (total.value > pageSize.value)
      ? (openBlock(), createBlock(_component_el_pagination, {
          key: 1,
          background: "",
          layout: "prev, pager, next",
          total: total.value,
          "page-size": pageSize.value,
          "current-page": page.value,
          onCurrentChange: onPage,
          style: {"justify-content":"center","margin-top":"16px"}
        }, null, 8, ["total", "page-size", "current-page"]))
      : createCommentVNode("", true)
  ]))
}
}

};
const Home = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-b1a8ec10"]]);

export { Home as default };
