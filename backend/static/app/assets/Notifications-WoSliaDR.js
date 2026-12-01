import { _ as _export_sfc, p as onMounted, o as openBlock, c as createElementBlock, a as createBaseVNode, t as toDisplayString, m as createCommentVNode, b as createVNode, w as withCtx, v as withDirectives, l as createBlock, F as Fragment, x as renderList, j as ref, r as resolveComponent, y as resolveDirective, n as api, f as useRouter, e as createTextVNode, B as normalizeClass, s as unref, E as ElMessage } from './index-BkA-BC23.js';
import { f as fmtTime } from './format-BT1uenj9.js';

const _hoisted_1 = {
  class: "page",
  style: {"max-width":"820px"}
};
const _hoisted_2 = { class: "card" };
const _hoisted_3 = { class: "between" };
const _hoisted_4 = {
  key: 0,
  class: "muted"
};
const _hoisted_5 = { class: "row" };
const _hoisted_6 = ["onClick"];
const _hoisted_7 = { class: "between" };
const _hoisted_8 = { class: "row" };
const _hoisted_9 = {
  key: 0,
  class: "badge"
};
const _hoisted_10 = { class: "muted" };
const _hoisted_11 = {
  key: 0,
  class: "muted",
  style: {"margin-top":"6px"}
};


const _sfc_main = {
  __name: 'Notifications',
  setup(__props) {

const router = useRouter();
const items = ref([]);
const total = ref(0);
const unread = ref(0);
const pageNo = ref(1);
const pageSize = ref(15);
const unreadOnly = ref(false);
const loading = ref(false);

const TYPE = { post: ['帖子', 'success'], signup: ['报名', 'warning'], trade: ['交易', 'danger'],
  match: ['匹配', 'primary'], report: ['举报', 'info'], system: ['系统', 'info'], comment: ['留言', 'success'] };
const typeText = (t) => (TYPE[t] || ['通知', 'info'])[0];
const typeColor = (t) => (TYPE[t] || ['通知', 'info'])[1];

async function load() {
  loading.value = true;
  try {
    const data = await api.notifications({ page: pageNo.value, page_size: pageSize.value,
                                           unread_only: unreadOnly.value });
    items.value = data.items;
    total.value = data.total;
    unread.value = data.unread;
  } finally {
    loading.value = false;
  }
}
function reload() { pageNo.value = 1; load(); }

async function readAll() {
  await api.notifyRead();
  ElMessage.success('已全部标为已读');
  await load();
}

async function open(n) {
  if (!n.read) {
    await api.notifyRead(n.id);
    n.read = true;
    unread.value = Math.max(0, unread.value - 1);
  }
  if (n.link) router.push(n.link);
}

onMounted(load);

return (_ctx, _cache) => {
  const _component_el_switch = resolveComponent("el-switch");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_empty = resolveComponent("el-empty");
  const _component_el_tag = resolveComponent("el-tag");
  const _component_el_pagination = resolveComponent("el-pagination");
  const _directive_loading = resolveDirective("loading");

  return (openBlock(), createElementBlock("div", _hoisted_1, [
    createBaseVNode("div", _hoisted_2, [
      createBaseVNode("div", _hoisted_3, [
        createBaseVNode("div", null, [
          _cache[2] || (_cache[2] = createBaseVNode("h2", { style: {"margin":"0"} }, "通知中心", -1)),
          (unread.value)
            ? (openBlock(), createElementBlock("div", _hoisted_4, toDisplayString(unread.value) + " 条未读", 1))
            : createCommentVNode("", true)
        ]),
        createBaseVNode("div", _hoisted_5, [
          createVNode(_component_el_switch, {
            modelValue: unreadOnly.value,
            "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((unreadOnly).value = $event)),
            "active-text": "只看未读",
            onChange: reload
          }, null, 8, ["modelValue"]),
          createVNode(_component_el_button, {
            disabled: !unread.value,
            onClick: readAll
          }, {
            default: withCtx(() => [...(_cache[3] || (_cache[3] = [
              createTextVNode("全部标为已读", -1)
            ]))]),
            _: 1
          }, 8, ["disabled"])
        ])
      ])
    ]),
    withDirectives((openBlock(), createElementBlock("div", null, [
      (!items.value.length)
        ? (openBlock(), createBlock(_component_el_empty, {
            key: 0,
            description: "暂无通知"
          }))
        : createCommentVNode("", true),
      (openBlock(true), createElementBlock(Fragment, null, renderList(items.value, (n) => {
        return (openBlock(), createElementBlock("div", {
          key: n.id,
          class: normalizeClass(["card item", { unread: !n.read }]),
          onClick: $event => (open(n))
        }, [
          createBaseVNode("div", _hoisted_7, [
            createBaseVNode("div", _hoisted_8, [
              createVNode(_component_el_tag, {
                size: "small",
                type: typeColor(n.type)
              }, {
                default: withCtx(() => [
                  createTextVNode(toDisplayString(typeText(n.type)), 1)
                ]),
                _: 2
              }, 1032, ["type"]),
              createBaseVNode("b", null, toDisplayString(n.title), 1),
              (!n.read)
                ? (openBlock(), createElementBlock("span", _hoisted_9, "未读"))
                : createCommentVNode("", true)
            ]),
            createBaseVNode("span", _hoisted_10, toDisplayString(unref(fmtTime)(n.created_at)), 1)
          ]),
          (n.body)
            ? (openBlock(), createElementBlock("div", _hoisted_11, toDisplayString(n.body), 1))
            : createCommentVNode("", true)
        ], 10, _hoisted_6))
      }), 128))
    ])), [
      [_directive_loading, loading.value]
    ]),
    (total.value > pageSize.value)
      ? (openBlock(), createBlock(_component_el_pagination, {
          key: 0,
          background: "",
          layout: "prev, pager, next",
          total: total.value,
          "page-size": pageSize.value,
          "current-page": pageNo.value,
          onCurrentChange: _cache[1] || (_cache[1] = (p) => { pageNo.value = p; load(); }),
          style: {"justify-content":"center","margin-top":"16px"}
        }, null, 8, ["total", "page-size", "current-page"]))
      : createCommentVNode("", true)
  ]))
}
}

};
const Notifications = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-680e0f92"]]);

export { Notifications as default };
