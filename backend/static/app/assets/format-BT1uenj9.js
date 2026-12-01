function fmtTime(value) {
  if (!value) return ''
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value
  const pad = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function advisorPostTitle(post) {
  const college = post?.details?.college?.trim() || '';
  const name = post?.title?.trim() || '导师';
  const teacher = name.endsWith('老师') ? name : `${name}老师`;
  return `${college}${teacher}怎么样`
}

const SECTION_LABELS = {
  trade: '闲置物品交易',
  lost: '失物招领',
  carpool: '拼车',
  activity: '校园活动',
  gossip: '校园杂谈',
  match: '校园恋爱匹配',
  advisor: '导师评价',
};

const KIND_LABELS = {
  sell: '出售', buy: '求购', exchange: '交换', borrow: '借用',
  lost: '寻物启事', found: '拾物招领',
  offer: '余座招拼', seek: '求拼同行',
  recruit: '社团招新', promotion: '活动宣传', team: '组队报名',
  share: '随手分享', confession: '表白树洞', complaint: '吐槽',
  seeker: '征友',
};

const STATUS_LABELS = {
  pending: '待审核', published: '已发布', rejected: '已驳回',
  removed: '已下架', closed: '已结束',
};

const DEAL_LABELS = {
  reserved: '已预定', agreed: '卖家已同意', completed: '已交接完成', canceled: '已取消',
};

const SIGNUP_LABELS = {
  pending: '待审核', approved: '已通过', rejected: '已拒绝', canceled: '已取消',
};

const REVIEW_STATUS_LABELS = {
  pending: '待审核', published: '已公开', rejected: '未通过', removed: '已下架',
};

const REPORT_STATUS_LABELS = {
  pending: '待处理', valid: '举报成立', invalid: '举报不成立',
};

const COMMENT_STATUS_LABELS = {
  published: '已发布', removed: '已删除',
};

const ROLE_LABELS = {
  student: '学生', admin: '管理员',
};

const REPORT_TARGET_LABELS = {
  post: '帖子', comment: '留言', user: '用户', advisor_review: '导师评价',
};

const ACTION_LABELS = {
  'match.profile': '更新匹配问卷',
  'match.initiate': '发起匹配',
  'match.agree': '同意匹配',
  'match.reject': '拒绝匹配',
  'match.skip': '忽略推荐',
  'match.reveal': '查看匹配联系方式',
  'user.register': '注册账号',
  'user.login': '登录账号',
  'user.refresh': '刷新登录状态',
  'user.logout': '退出登录',
  'user.change_password': '修改密码',
  'user.reset_password': '重置密码',
  'user.deactivate': '注销账号',
  'advisor.create': '创建导师档案',
  'advisor.review_submit': '提交导师评价',
  'advisor.review_delete': '删除导师评价',
  'advisor.approve': '审核通过导师档案',
  'advisor.reject': '驳回导师档案',
  'advisor.remove': '下架导师档案',
  'advisor_review.approve': '审核通过导师评价',
  'advisor_review.reject': '驳回导师评价',
  'advisor_review.remove': '下架导师评价',
  'admin.ban': '封禁用户',
  'admin.unban': '解除封禁',
  'admin.credit': '调整信用分',
  'carpool.invite': '发送同行邀请',
  'carpool.signup': '申请拼车',
  'carpool.approve': '通过拼车申请',
  'carpool.reject': '拒绝拼车申请',
  'carpool.cancel': '取消拼车申请',
  'activity.signup': '申请活动报名',
  'activity.approve': '通过活动报名',
  'activity.reject': '拒绝活动报名',
  'activity.cancel': '取消活动报名',
  'report.create': '提交举报',
  'report.valid': '确认举报成立',
  'report.invalid': '确认举报不成立',
  'post.create': '发布帖子',
  'post.close': '结束帖子',
  'post.update': '修改帖子',
  'post.delete': '删除帖子',
  'post.approve': '审核通过帖子',
  'post.reject': '驳回帖子',
  'post.remove': '下架帖子',
  'auth.code_request': '申请验证码',
  'auth.code_verify': '核验验证码',
  'message.send': '发送站内消息',
  'comment.create': '发表留言',
  'comment.delete': '删除留言',
  'trade.reserve': '预定物品',
  'trade.agree': '卖家同意交易',
  'trade.complete': '完成线下交接',
  'trade.cancel': '取消交易',
  'trade.review': '提交交易评价',
};

const TARGET_LABELS = {
  user: '用户',
  post: '帖子',
  deal: '交易',
  report: '举报',
  review: '导师评价',
  signup: '报名',
  comment: '留言',
  message: '站内消息',
  pair: '恋爱匹配',
};

function targetText(target) {
  if (!target) return '无'
  return String(target)
    .split('->')
    .map((part) => {
      const [kind, id] = part.split(':', 2);
      const label = TARGET_LABELS[kind];
      return label && id ? `${label} #${id}` : '相关对象'
    })
    .join(' → ')
}

function statusType(s) {
  if (s === 'published') return 'success'
  if (s === 'pending') return 'warning'
  if (s === 'rejected' || s === 'removed') return 'danger'
  return 'info'
}

export { ACTION_LABELS as A, COMMENT_STATUS_LABELS as C, DEAL_LABELS as D, KIND_LABELS as K, REVIEW_STATUS_LABELS as R, STATUS_LABELS as S, advisorPostTitle as a, SIGNUP_LABELS as b, SECTION_LABELS as c, REPORT_TARGET_LABELS as d, REPORT_STATUS_LABELS as e, fmtTime as f, ROLE_LABELS as g, statusType as s, targetText as t };
