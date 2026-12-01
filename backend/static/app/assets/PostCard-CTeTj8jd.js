import { _ as _export_sfc, f as useRouter, r as resolveComponent, o as openBlock, c as createElementBlock, a as createBaseVNode, t as toDisplayString, s as unref, m as createCommentVNode, b as createVNode, w as withCtx, e as createTextVNode, l as createBlock, A as computed } from './index-BkA-BC23.js';
import { c as SECTION_LABELS, K as KIND_LABELS, S as STATUS_LABELS, s as statusType, f as fmtTime, a as advisorPostTitle } from './format-BT1uenj9.js';

const _hoisted_1 = { class: "between" };
const _hoisted_2 = { class: "row" };
const _hoisted_3 = { class: "section-tag" };
const _hoisted_4 = {
  key: 0,
  class: "muted"
};
const _hoisted_5 = { class: "title" };
const _hoisted_6 = { class: "excerpt" };
const _hoisted_7 = {
  key: 0,
  class: "row"
};
const _hoisted_8 = { class: "between footer" };
const _hoisted_9 = { class: "muted" };
const _hoisted_10 = { class: "muted" };


const _sfc_main = {
  __name: 'PostCard',
  props: { post: { type: Object, required: true } },
  setup(__props) {

const props = __props;
const router = useRouter();
const displayTitle = computed(() => {
  if (props.post.section !== 'advisor') return props.post.title
  return advisorPostTitle(props.post)
});
const go = () => router.push(`/post/${props.post.id}`);

return (_ctx, _cache) => {
  const _component_el_tag = resolveComponent("el-tag");

  return (openBlock(), createElementBlock("div", {
    class: "card post-card",
    onClick: go
  }, [
    createBaseVNode("div", _hoisted_1, [
      createBaseVNode("div", _hoisted_2, [
        createBaseVNode("span", _hoisted_3, toDisplayString(unref(SECTION_LABELS)[__props.post.section] || '其他分区'), 1),
        (__props.post.kind)
          ? (openBlock(), createElementBlock("span", _hoisted_4, toDisplayString(unref(KIND_LABELS)[__props.post.kind] || '其他类型'), 1))
          : createCommentVNode("", true)
      ]),
      createVNode(_component_el_tag, {
        size: "small",
        type: unref(statusType)(__props.post.status)
      }, {
        default: withCtx(() => [
          createTextVNode(toDisplayString(unref(STATUS_LABELS)[__props.post.status] || '未知状态'), 1)
        ]),
        _: 1
      }, 8, ["type"])
    ]),
    createBaseVNode("h3", _hoisted_5, toDisplayString(displayTitle.value), 1),
    createBaseVNode("p", _hoisted_6, toDisplayString(__props.post.body), 1),
    (__props.post.details && Object.keys(__props.post.details).length)
      ? (openBlock(), createElementBlock("div", _hoisted_7, [
          (__props.post.details.price !== undefined && __props.post.details.price !== null)
            ? (openBlock(), createBlock(_component_el_tag, {
                key: 0,
                size: "small",
                type: "info"
              }, {
                default: withCtx(() => [
                  createTextVNode(" ￥" + toDisplayString(__props.post.details.price), 1)
                ]),
                _: 1
              }))
            : createCommentVNode("", true),
          (__props.post.details.seats_left !== undefined)
            ? (openBlock(), createBlock(_component_el_tag, {
                key: 1,
                size: "small",
                type: "info"
              }, {
                default: withCtx(() => [
                  createTextVNode(" 余座 " + toDisplayString(__props.post.details.seats_left), 1)
                ]),
                _: 1
              }))
            : createCommentVNode("", true),
          (__props.post.details.place)
            ? (openBlock(), createBlock(_component_el_tag, {
                key: 2,
                size: "small",
                type: "info"
              }, {
                default: withCtx(() => [
                  createTextVNode("地点：" + toDisplayString(__props.post.details.place), 1)
                ]),
                _: 1
              }))
            : createCommentVNode("", true),
          (__props.post.details.origin)
            ? (openBlock(), createBlock(_component_el_tag, {
                key: 3,
                size: "small",
                type: "info"
              }, {
                default: withCtx(() => [
                  createTextVNode(toDisplayString(__props.post.details.origin) + " → " + toDisplayString(__props.post.details.destination), 1)
                ]),
                _: 1
              }))
            : createCommentVNode("", true),
          (__props.post.section === 'advisor' && __props.post.details.college)
            ? (openBlock(), createBlock(_component_el_tag, {
                key: 4,
                size: "small",
                type: "success"
              }, {
                default: withCtx(() => [
                  createTextVNode(toDisplayString(__props.post.details.college), 1)
                ]),
                _: 1
              }))
            : createCommentVNode("", true),
          (__props.post.section === 'advisor')
            ? (openBlock(), createBlock(_component_el_tag, {
                key: 5,
                size: "small",
                type: "warning"
              }, {
                default: withCtx(() => [
                  createTextVNode(toDisplayString(__props.post.details.review_count || 0) + " 条匿名评价 ", 1)
                ]),
                _: 1
              }))
            : createCommentVNode("", true)
        ]))
      : createCommentVNode("", true),
    createBaseVNode("div", _hoisted_8, [
      createBaseVNode("span", _hoisted_9, [
        createTextVNode(toDisplayString(__props.post.author?.nickname || '匿名') + " · " + toDisplayString(unref(fmtTime)(__props.post.created_at)) + " ", 1),
        (__props.post.risk_level !== 'none')
          ? (openBlock(), createBlock(_component_el_tag, {
              key: 0,
              size: "small",
              type: "warning",
              effect: "plain"
            }, {
              default: withCtx(() => [...(_cache[0] || (_cache[0] = [
                createTextVNode("风险提示", -1)
              ]))]),
              _: 1
            }))
          : createCommentVNode("", true)
      ]),
      createBaseVNode("span", _hoisted_10, " 👁 " + toDisplayString(__props.post.view_count) + " · 👍 " + toDisplayString(__props.post.like_count) + " · ⭐ " + toDisplayString(__props.post.favorite_count) + " · 💬 " + toDisplayString(__props.post.comment_count), 1)
    ])
  ]))
}
}

};
const PostCard = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-ade5cb2c"]]);

export { PostCard as P };
