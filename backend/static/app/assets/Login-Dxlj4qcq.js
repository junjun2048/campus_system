import { u as useAuthStore, o as openBlock, c as createElementBlock, a as createBaseVNode, b as createVNode, w as withCtx, d as withModifiers, e as createTextVNode, r as resolveComponent, f as useRouter, g as useRoute, h as withKeys, i as reactive, E as ElMessage, j as ref } from './index-BkA-BC23.js';

const _hoisted_1 = {
  class: "page",
  style: {"max-width":"460px"}
};
const _hoisted_2 = { class: "card" };
const _hoisted_3 = {
  class: "between",
  style: {"margin-top":"14px"}
};
const _hoisted_4 = { class: "muted" };


const _sfc_main = {
  __name: 'Login',
  setup(__props) {

const auth = useAuthStore();
const router = useRouter();
const route = useRoute();
const loading = ref(false);
const form = reactive({ email: '', password: '' });

async function submit() {
  const email = form.email.trim();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return ElMessage.warning('请输入有效邮箱')
  if (!form.password) return ElMessage.warning('请填写密码')
  loading.value = true;
  try {
    const user = await auth.login(email, form.password);
    ElMessage.success('登录成功');
    router.push(route.query.redirect || (user.role === 'admin' ? '/admin' : '/home'));
  } catch (e) {
    /* 拦截器提示 */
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
      _cache[8] || (_cache[8] = createBaseVNode("h2", null, "登录校园墙", -1)),
      createVNode(_component_el_form, {
        model: form,
        "label-position": "top",
        onSubmit: withModifiers(submit, ["prevent"])
      }, {
        default: withCtx(() => [
          createVNode(_component_el_form_item, { label: "邮箱" }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.email,
                "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((form.email) = $event)),
                placeholder: "name@example.com"
              }, null, 8, ["modelValue"])
            ]),
            _: 1
          }),
          createVNode(_component_el_form_item, { label: "密码" }, {
            default: withCtx(() => [
              createVNode(_component_el_input, {
                modelValue: form.password,
                "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((form.password) = $event)),
                type: "password",
                "show-password": "",
                placeholder: "请输入密码",
                onKeyup: withKeys(submit, ["enter"])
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
              createTextVNode(" 登录 ", -1)
            ]))]),
            _: 1
          }, 8, ["loading"])
        ]),
        _: 1
      }, 8, ["model"]),
      createBaseVNode("div", _hoisted_3, [
        createVNode(_component_el_link, {
          type: "primary",
          onClick: _cache[2] || (_cache[2] = $event => (_ctx.$router.push('/forgot-password')))
        }, {
          default: withCtx(() => [...(_cache[5] || (_cache[5] = [
            createTextVNode("忘记密码", -1)
          ]))]),
          _: 1
        }),
        createBaseVNode("span", _hoisted_4, [
          _cache[7] || (_cache[7] = createTextVNode(" 还没有账号？ ", -1)),
          createVNode(_component_el_link, {
            type: "primary",
            onClick: _cache[3] || (_cache[3] = $event => (_ctx.$router.push('/register')))
          }, {
            default: withCtx(() => [...(_cache[6] || (_cache[6] = [
              createTextVNode("去注册", -1)
            ]))]),
            _: 1
          })
        ])
      ])
    ])
  ]))
}
}

};

export { _sfc_main as default };
