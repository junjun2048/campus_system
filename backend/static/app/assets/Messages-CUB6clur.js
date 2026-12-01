import { _ as _export_sfc, u as useAuthStore, p as onMounted, o as openBlock, c as createElementBlock, a as createBaseVNode, l as createBlock, w as withCtx, m as createCommentVNode, F as Fragment, x as renderList, t as toDisplayString, b as createVNode, h as withKeys, j as ref, r as resolveComponent, e as createTextVNode, B as normalizeClass, s as unref, n as api } from './index-BkA-BC23.js';

const _hoisted_1 = { class: "page" };
const _hoisted_2 = {
  class: "card",
  style: {"display":"grid","grid-template-columns":"280px 1fr","gap":"16px","min-height":"460px"}
};
const _hoisted_3 = { class: "between" };
const _hoisted_4 = ["onClick"];
const _hoisted_5 = { class: "between" };
const _hoisted_6 = { class: "muted" };
const _hoisted_7 = { class: "thread" };
const _hoisted_8 = {
  class: "row",
  style: {"margin-top":"12px"}
};


const _sfc_main = {
  __name: 'Messages',
  setup(__props) {

const auth = useAuthStore();
const conversations = ref([]);
const current = ref(null);
const messages = ref([]);
const body = ref('');
const page = ref(1);
const hasMore = ref(false);
const unreadTotal = ref(0);

async function load() {
  conversations.value = await api.conversations();
  unreadTotal.value = conversations.value.reduce((sum, c) => sum + (c.unread || 0), 0);
}

async function open(conv) {
  current.value = conv;
  page.value = 1;
  messages.value = await api.thread(conv.partner.id, 1);
  hasMore.value = messages.value.length >= 50;
  await api.markRead(conv.partner.id);
  await load();
}

async function loadMore() {
  page.value += 1;
  const older = await api.thread(current.value.partner.id, page.value);
  hasMore.value = older.length >= 50;
  const known = new Set(messages.value.map((m) => m.id));
  messages.value = [...older.filter((m) => !known.has(m.id)), ...messages.value];
}

async function send() {
  if (!body.value.trim()) return
  await api.sendMessage({ receiver_id: current.value.partner.id, body: body.value });
  body.value = '';
  messages.value = await api.thread(current.value.partner.id, page.value);
  await load();
}

onMounted(load);

return (_ctx, _cache) => {
  const _component_el_tag = resolveComponent("el-tag");
  const _component_el_empty = resolveComponent("el-empty");
  const _component_el_badge = resolveComponent("el-badge");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_input = resolveComponent("el-input");

  return (openBlock(), createElementBlock("div", _hoisted_1, [
    createBaseVNode("div", _hoisted_2, [
      createBaseVNode("div", null, [
        createBaseVNode("div", _hoisted_3, [
          _cache[1] || (_cache[1] = createBaseVNode("h3", { style: {"margin":"0"} }, "会话", -1)),
          (unreadTotal.value)
            ? (openBlock(), createBlock(_component_el_tag, {
                key: 0,
                type: "danger",
                size: "small"
              }, {
                default: withCtx(() => [
                  createTextVNode("未读 " + toDisplayString(unreadTotal.value), 1)
                ]),
                _: 1
              }))
            : createCommentVNode("", true)
        ]),
        (!conversations.value.length)
          ? (openBlock(), createBlock(_component_el_empty, {
              key: 0,
              description: "暂无会话",
              "image-size": 60
            }))
          : createCommentVNode("", true),
        (openBlock(true), createElementBlock(Fragment, null, renderList(conversations.value, (c) => {
          return (openBlock(), createElementBlock("div", {
            key: c.conv_key,
            class: normalizeClass(["conv", { active: current.value?.conv_key === c.conv_key }]),
            onClick: $event => (open(c))
          }, [
            createBaseVNode("div", _hoisted_5, [
              createBaseVNode("b", null, toDisplayString(c.partner?.nickname), 1),
              (c.unread)
                ? (openBlock(), createBlock(_component_el_badge, {
                    key: 0,
                    value: c.unread
                  }, null, 8, ["value"]))
                : createCommentVNode("", true)
            ]),
            createBaseVNode("div", _hoisted_6, toDisplayString(c.last_message), 1)
          ], 10, _hoisted_4))
        }), 128))
      ]),
      createBaseVNode("div", null, [
        (current.value)
          ? (openBlock(), createElementBlock(Fragment, { key: 0 }, [
              createBaseVNode("h3", null, toDisplayString(current.value.partner?.nickname), 1),
              (hasMore.value)
                ? (openBlock(), createBlock(_component_el_button, {
                    key: 0,
                    link: "",
                    type: "primary",
                    onClick: loadMore
                  }, {
                    default: withCtx(() => [...(_cache[2] || (_cache[2] = [
                      createTextVNode("加载更早的消息", -1)
                    ]))]),
                    _: 1
                  }))
                : createCommentVNode("", true),
              createBaseVNode("div", _hoisted_7, [
                (openBlock(true), createElementBlock(Fragment, null, renderList(messages.value, (m) => {
                  return (openBlock(), createElementBlock("div", {
                    key: m.id,
                    class: normalizeClass(["bubble", { mine: m.sender_id === unref(auth).user?.id }])
                  }, toDisplayString(m.body), 3))
                }), 128))
              ]),
              createBaseVNode("div", _hoisted_8, [
                createVNode(_component_el_input, {
                  modelValue: body.value,
                  "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((body).value = $event)),
                  placeholder: "输入消息…",
                  onKeyup: withKeys(send, ["enter"])
                }, null, 8, ["modelValue"]),
                createVNode(_component_el_button, {
                  type: "primary",
                  onClick: send
                }, {
                  default: withCtx(() => [...(_cache[3] || (_cache[3] = [
                    createTextVNode("发送", -1)
                  ]))]),
                  _: 1
                })
              ])
            ], 64))
          : (openBlock(), createBlock(_component_el_empty, {
              key: 1,
              description: "选择左侧会话开始聊天"
            }))
      ])
    ])
  ]))
}
}

};
const Messages = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-ebfd216b"]]);

export { Messages as default };
