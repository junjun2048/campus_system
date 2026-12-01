import { u as useAuthStore, p as onMounted, o as openBlock, c as createElementBlock, a as createBaseVNode, l as createBlock, w as withCtx, b as createVNode, j as ref, r as resolveComponent, e as createTextVNode, t as toDisplayString, s as unref, m as createCommentVNode, n as api, z as ElMessageBox, E as ElMessage, i as reactive } from './index-BkA-BC23.js';
import { D as DEAL_LABELS } from './format-BT1uenj9.js';

const _hoisted_1 = { class: "page" };
const _hoisted_2 = { class: "card" };
const _hoisted_3 = { class: "muted" };
const _hoisted_4 = { style: {"margin":"12px 0"} };


const _sfc_main = {
  __name: 'Deals',
  setup(__props) {

const auth = useAuthStore();
const deals = ref([]);
const reviewVisible = ref(false);
const reviewForm = reactive({ dealId: null, rating: 5, comment: '' });
const isSeller = (row) => row.seller_id === auth.user?.id;

async function load() { deals.value = await api.myDeals(); }

async function agree(row) {
  const res = await api.agreeDeal(row.id);
  await ElMessageBox.alert(`核验短码：${res.code}\n\n请在交接时让买家出示；此短码仅展示一次。`,
    '交接凭证已生成', { confirmButtonText: '我已记录' });
  await load();
}
async function complete(row) {
  const { value } = await ElMessageBox.prompt('请输入 8 位核验短码', '交接核验', {
    inputPattern: /^\d{8}$/, inputErrorMessage: '8 位数字',
  });
  await api.completeDeal(row.id, value);
  ElMessage.success('核验通过，交接完成');
  await load();
}
async function cancel(row) { await api.cancelDeal(row.id); await load(); }

function openReview(row) {
  reviewForm.dealId = row.id;
  reviewForm.rating = 5;
  reviewForm.comment = '';
  reviewVisible.value = true;
}
async function submitReview() {
  await api.reviewDeal(reviewForm.dealId, { rating: reviewForm.rating, comment: reviewForm.comment });
  ElMessage.success('评价已提交');
  reviewVisible.value = false;
  await load();
}

onMounted(load);

return (_ctx, _cache) => {
  const _component_el_empty = resolveComponent("el-empty");
  const _component_el_table_column = resolveComponent("el-table-column");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_tag = resolveComponent("el-tag");
  const _component_el_table = resolveComponent("el-table");
  const _component_el_rate = resolveComponent("el-rate");
  const _component_el_input = resolveComponent("el-input");
  const _component_el_dialog = resolveComponent("el-dialog");

  return (openBlock(), createElementBlock("div", _hoisted_1, [
    createBaseVNode("div", _hoisted_2, [
      _cache[9] || (_cache[9] = createBaseVNode("h2", null, "我的交易", -1)),
      (!deals.value.length)
        ? (openBlock(), createBlock(_component_el_empty, {
            key: 0,
            description: "暂无交易记录"
          }))
        : (openBlock(), createBlock(_component_el_table, {
            key: 1,
            data: deals.value,
            style: {"margin-top":"12px"}
          }, {
            default: withCtx(() => [
              createVNode(_component_el_table_column, {
                prop: "id",
                label: "ID",
                width: "60"
              }),
              createVNode(_component_el_table_column, {
                prop: "post_title",
                label: "物品"
              }),
              createVNode(_component_el_table_column, {
                label: "角色",
                width: "90"
              }, {
                default: withCtx(({ row }) => [
                  createTextVNode(toDisplayString(row.seller_id === unref(auth).user?.id ? '卖家' : '买家'), 1)
                ]),
                _: 1
              }),
              createVNode(_component_el_table_column, {
                label: "状态",
                width: "130"
              }, {
                default: withCtx(({ row }) => [
                  createTextVNode(toDisplayString(unref(DEAL_LABELS)[row.status] || '未知状态'), 1)
                ]),
                _: 1
              }),
              createVNode(_component_el_table_column, {
                label: "凭证签名",
                "min-width": "200"
              }, {
                default: withCtx(({ row }) => [
                  createBaseVNode("span", _hoisted_3, toDisplayString(row.handoff_ticket ? row.handoff_ticket.slice(0, 24) + '…' : '—'), 1)
                ]),
                _: 1
              }),
              createVNode(_component_el_table_column, {
                label: "操作",
                width: "300"
              }, {
                default: withCtx(({ row }) => [
                  (isSeller(row) && row.status === 'reserved')
                    ? (openBlock(), createBlock(_component_el_button, {
                        key: 0,
                        size: "small",
                        type: "primary",
                        onClick: $event => (agree(row))
                      }, {
                        default: withCtx(() => [...(_cache[4] || (_cache[4] = [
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
                        onClick: $event => (complete(row))
                      }, {
                        default: withCtx(() => [...(_cache[5] || (_cache[5] = [
                          createTextVNode("核验交接", -1)
                        ]))]),
                        _: 1
                      }, 8, ["onClick"]))
                    : createCommentVNode("", true),
                  (['reserved','agreed'].includes(row.status))
                    ? (openBlock(), createBlock(_component_el_button, {
                        key: 2,
                        size: "small",
                        onClick: $event => (cancel(row))
                      }, {
                        default: withCtx(() => [...(_cache[6] || (_cache[6] = [
                          createTextVNode("取消", -1)
                        ]))]),
                        _: 1
                      }, 8, ["onClick"]))
                    : createCommentVNode("", true),
                  (row.can_review)
                    ? (openBlock(), createBlock(_component_el_button, {
                        key: 3,
                        size: "small",
                        type: "warning",
                        onClick: $event => (openReview(row))
                      }, {
                        default: withCtx(() => [...(_cache[7] || (_cache[7] = [
                          createTextVNode("评价对方", -1)
                        ]))]),
                        _: 1
                      }, 8, ["onClick"]))
                    : (row.status === 'completed' && row.my_reviewed)
                      ? (openBlock(), createBlock(_component_el_tag, {
                          key: 4,
                          size: "small",
                          type: "success"
                        }, {
                          default: withCtx(() => [...(_cache[8] || (_cache[8] = [
                            createTextVNode("已评价", -1)
                          ]))]),
                          _: 1
                        }))
                      : createCommentVNode("", true)
                ]),
                _: 1
              })
            ]),
            _: 1
          }, 8, ["data"]))
    ]),
    createVNode(_component_el_dialog, {
      modelValue: reviewVisible.value,
      "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((reviewVisible).value = $event)),
      title: "交易评价",
      width: "420px"
    }, {
      footer: withCtx(() => [
        createVNode(_component_el_button, {
          onClick: _cache[2] || (_cache[2] = $event => (reviewVisible.value = false))
        }, {
          default: withCtx(() => [...(_cache[10] || (_cache[10] = [
            createTextVNode("取消", -1)
          ]))]),
          _: 1
        }),
        createVNode(_component_el_button, {
          type: "primary",
          onClick: submitReview
        }, {
          default: withCtx(() => [...(_cache[11] || (_cache[11] = [
            createTextVNode("提交评价", -1)
          ]))]),
          _: 1
        })
      ]),
      default: withCtx(() => [
        createBaseVNode("div", _hoisted_4, [
          createVNode(_component_el_rate, {
            modelValue: reviewForm.rating,
            "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((reviewForm.rating) = $event))
          }, null, 8, ["modelValue"])
        ]),
        createVNode(_component_el_input, {
          modelValue: reviewForm.comment,
          "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((reviewForm.comment) = $event)),
          type: "textarea",
          rows: 3,
          placeholder: "说点什么（可选）"
        }, null, 8, ["modelValue"])
      ]),
      _: 1
    }, 8, ["modelValue"])
  ]))
}
}

};

export { _sfc_main as default };
