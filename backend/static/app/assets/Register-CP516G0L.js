import { u as useAuthStore, o as openBlock, c as createElementBlock, a as createBaseVNode, b as createVNode, w as withCtx, d as withModifiers, e as createTextVNode, r as resolveComponent, f as useRouter, i as reactive, E as ElMessage, j as ref } from './index-BkA-BC23.js';

const _hoisted_1 = {
  class: "page",
  style: {"max-width":"460px"}
};
const _hoisted_2 = { class: "card" };
const _hoisted_3 = { style: {"margin-top":"10px"} };


const _sfc_main = {
  __name: 'Register',
  setup(__props) {

const auth = useAuthStore();
const router = useRouter();
const loading = ref(false);
const form = reactive({ username: '', nickname: '', email: '', phone: '', password: '' });

async function submit() {
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) {
    return ElMessage.warning('请输入有效邮箱')
  }
  loading.value = true;
  try {
    await auth.register({ ...form });
    ElMessage.success('注册成功，请登录');
    router.push('/login');
  } catch (e) {
    /* 拦截器已提示 */
  } finally {
    loading.value = false;
  }
}

return (_ctx, _cache) => {
  const _component_el_input = resolveComponent("el-input");
  const _component_el_form_item = resolveComponent("el-form-item");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_form = resolveComponent("el-form");
  const _component_el_link = resolveComponent("el-link");

  return (openBlock(), createElementBlock("div", _hoisted_1, [
    createBaseVNode("div", _hoisted_2, [
      _cache[9] || (_cache[9] = createBaseVNode("h2", null, "注册新账号", -1)),
      createVNode(_component_el_form, {
        model: form,
        "label-position": "top",
        onSubmit: withModifiers(submit, ["prevent"])
      }, {
        default: withCtx(() => [
          createVNode(_component_el_form_item, { label: "用户名（3-32 位字母/数字/下划线）" }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.username,
                "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((form.username) = $event))
              }, null, 8, ["modelValue"])
            ]),
            _: 1
          }),
          createVNode(_component_el_form_item, { label: "昵称（可选）" }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.nickname,
                "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((form.nickname) = $event))
              }, null, 8, ["modelValue"])
            ]),
            _: 1
          }),
          createVNode(_component_el_form_item, { label: "邮箱（用于登录和找回密码）" }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.email,
                "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((form.email) = $event)),
                placeholder: "name@example.com"
              }, null, 8, ["modelValue"])
            ]),
            _: 1
          }),
          createVNode(_component_el_form_item, { label: "手机号（可选）" }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.phone,
                "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((form.phone) = $event)),
                placeholder: "仅作为个人资料，不用于登录"
              }, null, 8, ["modelValue"])
            ]),
            _: 1
          }),
          createVNode(_component_el_form_item, { label: "密码（≥8 位，含大小写/数字/符号中至少三类）" }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.password,
                "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((form.password) = $event)),
                type: "password",
                "show-password": ""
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
            default: withCtx(() => [...(_cache[6] || (_cache[6] = [
              createTextVNode("注册", -1)
            ]))]),
            _: 1
          }, 8, ["loading"])
        ]),
        _: 1
      }, 8, ["model"]),
      createBaseVNode("div", _hoisted_3, [
        _cache[8] || (_cache[8] = createTextVNode(" 已有账号？", -1)),
        createVNode(_component_el_link, {
          type: "primary",
          onClick: _cache[5] || (_cache[5] = $event => (_ctx.$router.push('/login')))
        }, {
          default: withCtx(() => [...(_cache[7] || (_cache[7] = [
            createTextVNode("去登录", -1)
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
