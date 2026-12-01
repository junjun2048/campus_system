import { u as useAuthStore, q as watch, p as onMounted, o as openBlock, c as createElementBlock, b as createVNode, w as withCtx, j as ref, r as resolveComponent, f as useRouter, a as createBaseVNode, s as unref, e as createTextVNode, t as toDisplayString, F as Fragment, x as renderList, l as createBlock, m as createCommentVNode, i as reactive, n as api, E as ElMessage } from './index-BkA-BC23.js';
import { f as fmtTime, b as SIGNUP_LABELS } from './format-BT1uenj9.js';
import { P as PostCard } from './PostCard-CTeTj8jd.js';

const _hoisted_1 = { class: "page" };
const _hoisted_2 = { class: "card" };
const _hoisted_3 = { class: "grid-2" };
const _hoisted_4 = { class: "muted" };
const _hoisted_5 = { class: "num" };
const _hoisted_6 = { class: "card" };
const _hoisted_7 = { class: "between" };
const _hoisted_8 = { class: "card" };
const _hoisted_9 = { class: "card" };


const _sfc_main = {
  __name: 'Profile',
  setup(__props) {

const auth = useAuthStore();
const router = useRouter();
const tab = ref('info');
const form = reactive({ nickname: '', email: '', phone: '', avatar: '' });
const pwd = reactive({ old_password: '', new_password: '' });
const reviews = ref({ items: [], average: null });
const deactivateVisible = ref(false);
const deactivatePassword = ref('');
const stats = ref({});
const statLabel = {
  credit: '信用分', posts: '发布总数', published: '已发布',
  likes_received: '获赞总数', views_received: '被浏览', favorites: '我的收藏',
};
const myPosts = ref([]);
const favorites = ref([]);
const signups = ref({ carpools: [], activities: [] });

async function loadInfo() {
  form.nickname = auth.user?.nickname || '';
  form.email = auth.user?.email || '';
  form.phone = auth.user?.phone || '';
  form.avatar = auth.user?.avatar || '';
  stats.value = await api.myStats();
  reviews.value = await api.myReviews();
}

async function uploadAvatar({ file }) {
  const res = await api.upload(file);
  form.avatar = res.url;
  const user = await api.updateProfile({ ...form });
  auth.user = user;
  ElMessage.success('头像已更新');
}

async function doDeactivate() {
  if (!deactivatePassword.value) {
    return ElMessage.warning('请输入密码')
  }
  await api.deactivate(deactivatePassword.value);
  ElMessage.success('账号已注销');
  await auth.logout();
  router.push('/home');
}
async function loadPosts() { myPosts.value = (await api.myPosts({ page: 1, page_size: 50 })).items; }
async function loadFav() { favorites.value = (await api.myFavorites({ page: 1, page_size: 50 })).items; }
async function loadSignups() { signups.value = await api.mySignups(); }

async function save() {
  const user = await api.updateProfile({ ...form });
  auth.user = user;
  ElMessage.success('资料已更新');
}
async function changePwd() {
  await api.changePassword({ ...pwd });
  ElMessage.success('密码已修改，请重新登录');
  pwd.old_password = ''; pwd.new_password = '';
}

watch(tab, async (t) => {
  if (t === 'posts') await loadPosts();
  if (t === 'favorites') await loadFav();
  if (t === 'signups') await loadSignups();
});

onMounted(loadInfo);

return (_ctx, _cache) => {
  const _component_el_input = resolveComponent("el-input");
  const _component_el_form_item = resolveComponent("el-form-item");
  const _component_el_avatar = resolveComponent("el-avatar");
  const _component_el_button = resolveComponent("el-button");
  const _component_el_upload = resolveComponent("el-upload");
  const _component_el_form = resolveComponent("el-form");
  const _component_el_divider = resolveComponent("el-divider");
  const _component_el_tag = resolveComponent("el-tag");
  const _component_el_empty = resolveComponent("el-empty");
  const _component_el_rate = resolveComponent("el-rate");
  const _component_el_tab_pane = resolveComponent("el-tab-pane");
  const _component_el_table_column = resolveComponent("el-table-column");
  const _component_el_table = resolveComponent("el-table");
  const _component_el_tabs = resolveComponent("el-tabs");
  const _component_el_dialog = resolveComponent("el-dialog");

  return (openBlock(), createElementBlock("div", _hoisted_1, [
    createVNode(_component_el_tabs, {
      modelValue: tab.value,
      "onUpdate:modelValue": _cache[6] || (_cache[6] = $event => ((tab).value = $event))
    }, {
      default: withCtx(() => [
        createVNode(_component_el_tab_pane, {
          label: "我的资料",
          name: "info"
        }, {
          default: withCtx(() => [
            createBaseVNode("div", _hoisted_2, [
              createVNode(_component_el_form, {
                model: form,
                "label-width": "90px",
                style: {"max-width":"520px"}
              }, {
                default: withCtx(() => [
                  createVNode(_component_el_form_item, { label: "用户名" }, {
                    default: withCtx(() => [
                      createVNode(_component_el_input, {
                        "model-value": unref(auth).user?.username,
                        disabled: ""
                      }, null, 8, ["model-value"])
                    ]),
                    _: 1
                  }),
                  createVNode(_component_el_form_item, { label: "头像" }, {
                    default: withCtx(() => [
                      createVNode(_component_el_upload, {
                        "show-file-list": false,
                        "http-request": uploadAvatar,
                        accept: "image/*"
                      }, {
                        default: withCtx(() => [
                          createVNode(_component_el_avatar, {
                            size: 56,
                            src: form.avatar || ''
                          }, {
                            default: withCtx(() => [
                              createTextVNode(toDisplayString((unref(auth).user?.nickname || unref(auth).user?.username || '?')[0]), 1)
                            ]),
                            _: 1
                          }, 8, ["src"]),
                          createVNode(_component_el_button, {
                            link: "",
                            type: "primary",
                            style: {"margin-left":"10px"}
                          }, {
                            default: withCtx(() => [...(_cache[10] || (_cache[10] = [
                              createTextVNode("上传头像", -1)
                            ]))]),
                            _: 1
                          })
                        ]),
                        _: 1
                      })
                    ]),
                    _: 1
                  }),
                  createVNode(_component_el_form_item, { label: "昵称" }, {
                    default: withCtx(() => [
                      createVNode(_component_el_input, {
                        modelValue: form.nickname,
                        "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((form.nickname) = $event))
                      }, null, 8, ["modelValue"])
                    ]),
                    _: 1
                  }),
                  createVNode(_component_el_form_item, { label: "邮箱" }, {
                    default: withCtx(() => [
                      createVNode(_component_el_input, {
                        modelValue: form.email,
                        "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((form.email) = $event))
                      }, null, 8, ["modelValue"])
                    ]),
                    _: 1
                  }),
                  createVNode(_component_el_form_item, { label: "手机" }, {
                    default: withCtx(() => [
                      createVNode(_component_el_input, {
                        modelValue: form.phone,
                        "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((form.phone) = $event))
                      }, null, 8, ["modelValue"])
                    ]),
                    _: 1
                  }),
                  createVNode(_component_el_button, {
                    type: "primary",
                    onClick: save
                  }, {
                    default: withCtx(() => [...(_cache[11] || (_cache[11] = [
                      createTextVNode("保存资料", -1)
                    ]))]),
                    _: 1
                  })
                ]),
                _: 1
              }, 8, ["model"]),
              createVNode(_component_el_divider, null, {
                default: withCtx(() => [...(_cache[12] || (_cache[12] = [
                  createTextVNode("修改密码", -1)
                ]))]),
                _: 1
              }),
              createVNode(_component_el_form, {
                model: pwd,
                "label-width": "90px",
                style: {"max-width":"520px"}
              }, {
                default: withCtx(() => [
                  createVNode(_component_el_form_item, { label: "原密码" }, {
                    default: withCtx(() => [
                      createVNode(_component_el_input, {
                        modelValue: pwd.old_password,
                        "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((pwd.old_password) = $event)),
                        type: "password",
                        "show-password": ""
                      }, null, 8, ["modelValue"])
                    ]),
                    _: 1
                  }),
                  createVNode(_component_el_form_item, { label: "新密码" }, {
                    default: withCtx(() => [
                      createVNode(_component_el_input, {
                        modelValue: pwd.new_password,
                        "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((pwd.new_password) = $event)),
                        type: "password",
                        "show-password": ""
                      }, null, 8, ["modelValue"])
                    ]),
                    _: 1
                  }),
                  createVNode(_component_el_button, { onClick: changePwd }, {
                    default: withCtx(() => [...(_cache[13] || (_cache[13] = [
                      createTextVNode("修改密码", -1)
                    ]))]),
                    _: 1
                  })
                ]),
                _: 1
              }, 8, ["model"])
            ]),
            createBaseVNode("div", _hoisted_3, [
              (openBlock(true), createElementBlock(Fragment, null, renderList(stats.value, (v, k) => {
                return (openBlock(), createElementBlock("div", {
                  class: "stat-card",
                  key: k
                }, [
                  createBaseVNode("div", _hoisted_4, toDisplayString(statLabel[k] || k), 1),
                  createBaseVNode("div", _hoisted_5, toDisplayString(v), 1)
                ]))
              }), 128))
            ]),
            createBaseVNode("div", _hoisted_6, [
              createBaseVNode("div", _hoisted_7, [
                _cache[14] || (_cache[14] = createBaseVNode("h3", { style: {"margin":"0"} }, "我收到的交易评价", -1)),
                (reviews.value.average)
                  ? (openBlock(), createBlock(_component_el_tag, {
                      key: 0,
                      type: "success"
                    }, {
                      default: withCtx(() => [
                        createTextVNode("平均 " + toDisplayString(reviews.value.average) + " 星", 1)
                      ]),
                      _: 1
                    }))
                  : createCommentVNode("", true)
              ]),
              (!reviews.value.items?.length)
                ? (openBlock(), createBlock(_component_el_empty, {
                    key: 0,
                    description: "还没有收到评价",
                    "image-size": 60
                  }))
                : createCommentVNode("", true),
              (openBlock(true), createElementBlock(Fragment, null, renderList(reviews.value.items, (r) => {
                return (openBlock(), createElementBlock("div", {
                  key: r.deal_id + '-' + r.from_user_id,
                  class: "muted",
                  style: {"padding":"6px 0"}
                }, [
                  createVNode(_component_el_rate, {
                    "model-value": r.rating,
                    disabled: "",
                    size: "small"
                  }, null, 8, ["model-value"]),
                  createTextVNode(" " + toDisplayString(r.comment || '（未填写评价内容）') + " · " + toDisplayString(unref(fmtTime)(r.created_at)), 1)
                ]))
              }), 128))
            ]),
            createBaseVNode("div", _hoisted_8, [
              _cache[16] || (_cache[16] = createBaseVNode("h3", { style: {"margin-top":"0"} }, "账号注销", -1)),
              _cache[17] || (_cache[17] = createBaseVNode("div", { class: "muted" }, " 注销后：邮箱、手机号、头像等个人信息会被清除，登录密码会被随机化，账号将无法再登录； 已发布内容会以「已注销用户」形式保留。此操作不可撤销。 ", -1)),
              createVNode(_component_el_button, {
                type: "danger",
                plain: "",
                style: {"margin-top":"10px"},
                onClick: _cache[5] || (_cache[5] = $event => (deactivateVisible.value = true))
              }, {
                default: withCtx(() => [...(_cache[15] || (_cache[15] = [
                  createTextVNode("注销我的账号", -1)
                ]))]),
                _: 1
              })
            ])
          ]),
          _: 1
        }),
        createVNode(_component_el_tab_pane, {
          label: "我的帖子",
          name: "posts"
        }, {
          default: withCtx(() => [
            (openBlock(true), createElementBlock(Fragment, null, renderList(myPosts.value, (p) => {
              return (openBlock(), createBlock(PostCard, {
                key: p.id,
                post: p
              }, null, 8, ["post"]))
            }), 128)),
            (!myPosts.value.length)
              ? (openBlock(), createBlock(_component_el_empty, {
                  key: 0,
                  description: "还没有发布过帖子"
                }))
              : createCommentVNode("", true)
          ]),
          _: 1
        }),
        createVNode(_component_el_tab_pane, {
          label: "我的收藏",
          name: "favorites"
        }, {
          default: withCtx(() => [
            (openBlock(true), createElementBlock(Fragment, null, renderList(favorites.value, (p) => {
              return (openBlock(), createBlock(PostCard, {
                key: p.id,
                post: p
              }, null, 8, ["post"]))
            }), 128)),
            (!favorites.value.length)
              ? (openBlock(), createBlock(_component_el_empty, {
                  key: 0,
                  description: "还没有收藏"
                }))
              : createCommentVNode("", true)
          ]),
          _: 1
        }),
        createVNode(_component_el_tab_pane, {
          label: "我的报名",
          name: "signups"
        }, {
          default: withCtx(() => [
            createBaseVNode("div", _hoisted_9, [
              _cache[18] || (_cache[18] = createBaseVNode("h4", null, "拼车报名", -1)),
              createVNode(_component_el_table, {
                data: signups.value.carpools,
                size: "small"
              }, {
                default: withCtx(() => [
                  createVNode(_component_el_table_column, {
                    prop: "title",
                    label: "拼车帖"
                  }),
                  createVNode(_component_el_table_column, {
                    prop: "seats",
                    label: "座位",
                    width: "80"
                  }),
                  createVNode(_component_el_table_column, {
                    label: "状态",
                    width: "100"
                  }, {
                    default: withCtx(({ row }) => [
                      createTextVNode(toDisplayString(unref(SIGNUP_LABELS)[row.status] || '未知状态'), 1)
                    ]),
                    _: 1
                  }),
                  createVNode(_component_el_table_column, {
                    prop: "note",
                    label: "备注"
                  })
                ]),
                _: 1
              }, 8, ["data"]),
              _cache[19] || (_cache[19] = createBaseVNode("h4", { style: {"margin-top":"16px"} }, "活动报名", -1)),
              createVNode(_component_el_table, {
                data: signups.value.activities,
                size: "small"
              }, {
                default: withCtx(() => [
                  createVNode(_component_el_table_column, {
                    prop: "title",
                    label: "活动帖"
                  }),
                  createVNode(_component_el_table_column, {
                    label: "状态",
                    width: "100"
                  }, {
                    default: withCtx(({ row }) => [
                      createTextVNode(toDisplayString(unref(SIGNUP_LABELS)[row.status] || '未知状态'), 1)
                    ]),
                    _: 1
                  }),
                  createVNode(_component_el_table_column, {
                    prop: "note",
                    label: "备注"
                  })
                ]),
                _: 1
              }, 8, ["data"])
            ])
          ]),
          _: 1
        })
      ]),
      _: 1
    }, 8, ["modelValue"]),
    createVNode(_component_el_dialog, {
      modelValue: deactivateVisible.value,
      "onUpdate:modelValue": _cache[9] || (_cache[9] = $event => ((deactivateVisible).value = $event)),
      title: "确认注销账号",
      width: "420px"
    }, {
      footer: withCtx(() => [
        createVNode(_component_el_button, {
          onClick: _cache[8] || (_cache[8] = $event => (deactivateVisible.value = false))
        }, {
          default: withCtx(() => [...(_cache[20] || (_cache[20] = [
            createTextVNode("取消", -1)
          ]))]),
          _: 1
        }),
        createVNode(_component_el_button, {
          type: "danger",
          onClick: doDeactivate
        }, {
          default: withCtx(() => [...(_cache[21] || (_cache[21] = [
            createTextVNode("确认注销", -1)
          ]))]),
          _: 1
        })
      ]),
      default: withCtx(() => [
        _cache[22] || (_cache[22] = createBaseVNode("div", { class: "muted" }, "请输入你的登录密码以确认注销：", -1)),
        createVNode(_component_el_input, {
          modelValue: deactivatePassword.value,
          "onUpdate:modelValue": _cache[7] || (_cache[7] = $event => ((deactivatePassword).value = $event)),
          type: "password",
          "show-password": "",
          style: {"margin-top":"10px"}
        }, null, 8, ["modelValue"])
      ]),
      _: 1
    }, 8, ["modelValue"])
  ]))
}
}

};

export { _sfc_main as default };
