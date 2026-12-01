import { o as openBlock, c as createElementBlock, a as createBaseVNode, b as createVNode, w as withCtx, j as ref, r as resolveComponent, e as createTextVNode } from './index-BkA-BC23.js';

const _hoisted_1 = {
  class: "page",
  style: {"max-width":"860px"}
};
const _hoisted_2 = { class: "card" };

const _sfc_main = {
  __name: 'Legal',
  setup(__props) {

const tab = ref('terms');

return (_ctx, _cache) => {
  const _component_el_tab_pane = resolveComponent("el-tab-pane");
  const _component_el_tabs = resolveComponent("el-tabs");

  return (openBlock(), createElementBlock("div", _hoisted_1, [
    createBaseVNode("div", _hoisted_2, [
      _cache[3] || (_cache[3] = createBaseVNode("h1", { style: {"margin-top":"0"} }, "校园墙 · 用户协议与隐私政策", -1)),
      createVNode(_component_el_tabs, {
        modelValue: tab.value,
        "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((tab).value = $event)),
        style: {"margin-top":"12px"}
      }, {
        default: withCtx(() => [
          createVNode(_component_el_tab_pane, {
            label: "用户协议",
            name: "terms"
          }, {
            default: withCtx(() => [...(_cache[1] || (_cache[1] = [
              createBaseVNode("h3", null, "一、平台性质", -1),
              createBaseVNode("p", null, [
                createTextVNode("校园墙是一个"),
                createBaseVNode("strong", null, "面向在校学生的多分区信息撮合平台"),
                createTextVNode("，仅提供信息发布、检索与撮合服务。")
              ], -1),
              createBaseVNode("h3", null, "二、绝不涉及支付（重要）", -1),
              createBaseVNode("p", null, [
                createTextVNode("本平台"),
                createBaseVNode("strong", null, "不提供任何支付、转账、担保、线上付款、代收代付功能"),
                createTextVNode("，也不接入任何第三方支付渠道。 闲置物品的交接、拼车费用的分摊均由双方"),
                createBaseVNode("strong", null, "线下自行完成"),
                createTextVNode("，平台仅记录撮合结果， 不对交易资金安全承担任何责任。任何要求你「先转账/先付款」的行为都应视为风险信号，请勿轻信。")
              ], -1),
              createBaseVNode("h3", null, "三、用户行为规范", -1),
              createBaseVNode("ul", null, [
                createBaseVNode("li", null, "不得发布违法违规、虚假、侵权、色情、赌博、代考代写等不良信息；"),
                createBaseVNode("li", null, "不得在正文中大量投放站外联系方式与广告链接（系统会进行风险标记并提示）；"),
                createBaseVNode("li", null, "不得冒用他人身份，不得骚扰、辱骂其他用户。")
              ], -1),
              createBaseVNode("h3", null, "四、内容治理", -1),
              createBaseVNode("p", null, "帖子默认进入待审核状态，管理员可执行通过、驳回、强制下架；违规账号可被扣减信用分或封禁。", -1),
              createBaseVNode("h3", null, "五、责任限制", -1),
              createBaseVNode("p", null, "平台仅提供信息撮合，不介入线下交接过程。因线下交易产生的纠纷由双方自行协商解决。", -1)
            ]))]),
            _: 1
          }),
          createVNode(_component_el_tab_pane, {
            label: "隐私政策",
            name: "privacy"
          }, {
            default: withCtx(() => [...(_cache[2] || (_cache[2] = [
              createBaseVNode("h3", null, "一、我们收集哪些信息", -1),
              createBaseVNode("ul", null, [
                createBaseVNode("li", null, [
                  createBaseVNode("strong", null, "账号信息"),
                  createTextVNode("：用户名、昵称、登录邮箱；")
                ]),
                createBaseVNode("li", null, [
                  createBaseVNode("strong", null, "登录邮箱"),
                  createTextVNode("：注册时必须填写有效邮箱，用于邮箱和密码登录以及找回密码；手机号仅作为可选个人资料，不用于登录；")
                ]),
                createBaseVNode("li", null, [
                  createBaseVNode("strong", null, "恋爱匹配问卷"),
                  createTextVNode("：性别、年级、期望性别、兴趣标签、自我介绍与联系方式；")
                ]),
                createBaseVNode("li", null, [
                  createBaseVNode("strong", null, "使用数据"),
                  createTextVNode("：发布内容、互动记录与浏览记录。")
                ])
              ], -1),
              createBaseVNode("h3", null, "二、我们如何保护信息", -1),
              createBaseVNode("ul", null, [
                createBaseVNode("li", null, "平台采取访问控制和完整性校验等措施保护账号与业务信息；"),
                createBaseVNode("li", null, "联系方式仅在业务条件满足后向相关参与者展示；"),
                createBaseVNode("li", null, "账号会话在退出、修改密码或重置密码后失效。")
              ], -1),
              createBaseVNode("h3", null, "三、信息的使用与共享", -1),
              createBaseVNode("p", null, "我们不会将你的个人信息出售或提供给任何第三方。仅在平台内部用于信息撮合与内容治理。 匿名发布的帖子，平台会在接口层隐藏作者身份，仅本人与管理员可追溯。", -1),
              createBaseVNode("h3", null, "四、你的权利", -1),
              createBaseVNode("ul", null, [
                createBaseVNode("li", null, "你可以在「个人中心」修改昵称、邮箱、手机号与密码；"),
                createBaseVNode("li", null, [
                  createTextVNode("你可以随时"),
                  createBaseVNode("strong", null, "注销账号"),
                  createTextVNode("：系统会清除邮箱、手机号、头像等个人信息，随机化登录密码并禁止登录；")
                ]),
                createBaseVNode("li", null, "已发布的内容在注销后以「已注销用户」形式保留，如需删除请在注销前自行删除。")
              ], -1),
              createBaseVNode("h3", null, "五、数据存储", -1),
              createBaseVNode("p", null, "数据保存在平台服务器本地，不进行跨境传输。", -1)
            ]))]),
            _: 1
          })
        ]),
        _: 1
      }, 8, ["modelValue"])
    ])
  ]))
}
}

};

export { _sfc_main as default };
