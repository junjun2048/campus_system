import { k as onUnmounted, o as openBlock, c as createElementBlock, a as createBaseVNode, b as createVNode, w as withCtx, r as resolveComponent, f as useRouter, e as createTextVNode, t as toDisplayString, l as createBlock, m as createCommentVNode, i as reactive, E as ElMessage, n as api, j as ref } from './index-BkA-BC23.js';

const _hoisted_1 = {
  class: "page",
  style: {"max-width":"480px"}
};
const _hoisted_2 = { class: "card" };
const _hoisted_3 = {
  class: "row",
  style: {"width":"100%"}
};
const _hoisted_4 = { style: {"margin-top":"12px"} };


const _sfc_main = {
  __name: 'ForgotPassword',
  setup(__props) {

const router = useRouter();
const sending = ref(false);
const loading = ref(false);
const countdown = ref(0);
const debugCode = ref('');
const form = reactive({ email: '', code: '', newPassword: '' });
let timer = null;

function startCountdown() {
  countdown.value = 60;
  if (timer) clearInterval(timer);
  timer = setInterval(() => {
    countdown.value -= 1;
    if (countdown.value <= 0 && timer) {
      clearInterval(timer);
      timer = null;
    }
  }, 1000);
}

async function sendCode() {
  const email = form.email.trim();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return ElMessage.warning('请输入有效邮箱')
  sending.value = true;
  try {
    const data = await api.requestVerificationCode(email);
    debugCode.value = data.debug_code || '';
    ElMessage.success(`验证码已发送至 ${data.target}`);
    startCountdown();
  } finally {
    sending.value = false;
  }
}

async function submit() {
  const email = form.email.trim();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return ElMessage.warning('请输入有效邮箱')
  if (!/^\d{6}$/.test(form.code)) return ElMessage.warning('请输入 6 位验证码')
  if (!form.newPassword) return ElMessage.warning('请输入新密码')
  loading.value = true;
  try {
    await api.resetPassword({
      email,
      code: form.code,
      new_password: form.newPassword,
    });
    ElMessage.success('密码已重置，请重新登录');
    router.push('/login');
  } catch (e) {
    /* 拦截器提示 */
  } finally {
    loading.value = false;
  }
}

onUnmounted(() => timer && clearInterval(timer));

return (_ctx, _cache) => {
  const _component_el_input = resolveComponent("el-input");
  const _component_el_form_item = resolveComponent("el-form-item");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_alert = resolveComponent("el-alert");
  const _component_el_form = resolveComponent("el-form");
  const _component_el_link = resolveComponent("el-link");

  return (openBlock(), createElementBlock("div", _hoisted_1, [
    createBaseVNode("div", _hoisted_2, [
      _cache[6] || (_cache[6] = createBaseVNode("h2", null, "重置密码", -1)),
      createVNode(_component_el_form, {
        model: form,
        "label-position": "top"
      }, {
        default: withCtx(() => [
          createVNode(_component_el_form_item, { label: "邮箱" }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.email,
                "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((form.email) = $event)),
                placeholder: "填写账号绑定的邮箱"
              }, null, 8, ["modelValue"])
            ]),
            _: 1
          }),
          createVNode(_component_el_form_item, { label: "验证码" }, {
            default: withCtx(() => [
              createBaseVNode("div", _hoisted_3, [
                createVNode(_component_el_input, {
                  modelValue: form.code,
                  "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((form.code) = $event)),
                  maxlength: "6",
                  placeholder: "6 位验证码"
                }, null, 8, ["modelValue"]),
                createVNode(_component_el_button, {
                  disabled: countdown.value > 0,
                  loading: sending.value,
                  onClick: sendCode
                }, {
                  default: withCtx(() => [
                    createTextVNode(toDisplayString(countdown.value > 0 ? `${countdown.value} 秒后重发` : '发送验证码'), 1)
                  ]),
                  _: 1
                }, 8, ["disabled", "loading"])
              ])
            ]),
            _: 1
          }),
          (debugCode.value)
            ? (openBlock(), createBlock(_component_el_alert, {
                key: 0,
                type: "warning",
                closable: false,
                style: {"margin-bottom":"12px"},
                title: `开发环境验证码：${debugCode.value}`
              }, null, 8, ["title"]))
            : createCommentVNode("", true),
          createVNode(_component_el_form_item, { label: "新密码" }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.newPassword,
                "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((form.newPassword) = $event)),
                type: "password",
                "show-password": "",
                placeholder: "至少 8 位，包含三类字符"
              }, null, 8, ["modelValue"])
            ]),
            _: 1
          }),
          createVNode(_component_el_button, {
            type: "primary",
            style: {"width":"100%"},
            loading: loading.value,
            onClick: submit
          }, {
            default: withCtx(() => [...(_cache[4] || (_cache[4] = [
              createTextVNode(" 验证并重置密码 ", -1)
            ]))]),
            _: 1
          }, 8, ["loading"])
        ]),
        _: 1
      }, 8, ["model"]),
      createBaseVNode("div", _hoisted_4, [
        createVNode(_component_el_link, {
          type: "primary",
          onClick: _cache[3] || (_cache[3] = $event => (_ctx.$router.push('/login')))
        }, {
          default: withCtx(() => [...(_cache[5] || (_cache[5] = [
            createTextVNode("返回登录", -1)
          ]))]),
          _: 1
        })
      ])
    ])
  ]))
}
}

};

export { _sfc_main as default };
