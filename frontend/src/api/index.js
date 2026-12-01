import http from './http'

export const api = {
  // 鉴权
  register: (payload) => http.post('/auth/register', payload),
  login: (payload) => http.post('/auth/login', payload),
  requestVerificationCode: (email) => http.post('/auth/verification/request', { email }),
  resetPassword: (payload) => http.post('/auth/password/reset', payload),
  logout: (refresh_token) => http.post('/auth/logout', refresh_token ? { refresh_token } : {}),
  me: () => http.get('/auth/me'),
  changePassword: (payload) => http.post('/auth/password', payload),

  // 帖子
  sections: () => http.get('/posts/sections'),
  posts: (params) => http.get('/posts', { params }),
  post: (id) => http.get(`/posts/${id}`),
  createPost: (payload) => http.post('/posts', payload),
  updatePost: (id, payload) => http.put(`/posts/${id}`, payload),
  removePost: (id) => http.delete(`/posts/${id}`),
  closePost: (id) => http.post(`/posts/${id}/close`),
  relatedPosts: (id, limit = 5) => http.get(`/posts/${id}/related`, { params: { limit } }),

  // 互动
  comments: (postId) => http.get(`/comments/post/${postId}`),
  addComment: (payload) => http.post('/comments', payload),
  deleteComment: (id) => http.delete(`/comments/${id}`),
  react: (postId, type) => http.post(`/posts/${postId}/reactions/${type}`),
  myReactions: (postId) => http.get(`/posts/${postId}/me-reactions`),

  // 交易
  reserve: (postId, note = '') => http.post(`/trade/posts/${postId}/reserve`, { item_post_id: postId, note }),
  postDeals: (postId) => http.get(`/trade/posts/${postId}/deals`),
  myDeals: () => http.get('/trade/deals/mine'),
  agreeDeal: (id) => http.post(`/trade/deals/${id}/agree`),
  completeDeal: (id, code) => http.post(`/trade/deals/${id}/complete`, { code }),
  cancelDeal: (id) => http.post(`/trade/deals/${id}/cancel`),
  reviewDeal: (id, payload) => http.post(`/trade/deals/${id}/review`, payload),
  myTradeReviews: () => http.get('/trade/reviews/me'),

  // 报名
  carpoolSignup: (postId, payload) => http.post(`/carpool/posts/${postId}/signup`, payload),
  carpoolInvite: (postId, targetPostId) => http.post(`/carpool/posts/${postId}/invite`, {
    target_post_id: targetPostId,
  }),
  carpoolSignups: (postId) => http.get(`/carpool/posts/${postId}/signups`),
  carpoolContacts: (signupId) => http.get(`/carpool/signups/${signupId}/contacts`),
  carpoolReview: (id, action) => http.post(`/carpool/signups/${id}/review`, { action }),
  carpoolCancel: (id) => http.delete(`/carpool/signups/${id}`),
  activitySignup: (postId, payload) => http.post(`/activity/posts/${postId}/signup`, payload),
  activitySignups: (postId) => http.get(`/activity/posts/${postId}/signups`),
  activityReview: (id, action) => http.post(`/activity/signups/${id}/review`, { action }),
  activityCancel: (id) => http.delete(`/activity/signups/${id}`),

  // 匹配
  matchProfile: () => http.get('/match/profile'),
  saveMatchProfile: (payload) => http.put('/match/profile', payload),
  recommendations: (limit = 10, offset = 0) => http.get('/match/recommendations', { params: { limit, offset } }),
  matchPairs: () => http.get('/match/pairs'),
  createPair: (other_id) => http.post('/match/pairs', { other_id }),
  pairAction: (id, action) => http.post(`/match/pairs/${id}/action`, { action }),
  revealPair: (id) => http.post(`/match/pairs/${id}/reveal`),
  skipPair: (id) => http.post(`/match/pairs/${id}/action`, { action: 'skip' }),
  skipCandidate: (other_id) => http.post('/match/skip', { other_id }),

  // 通知
  notifications: (params) => http.get('/notifications', { params }),
  notifyUnread: () => http.get('/notifications/unread-count'),
  notifyRead: (id) => http.post('/notifications/read', null, { params: id ? { notification_id: id } : {} }),

  // 导师评价是 posts 的 advisor 分区，评价作为帖子子资源
  advisorMeta: () => http.get('/posts/advisor/meta'),
  advisorColleges: () => http.get('/posts/advisor/colleges'),
  advisorReviews: (id, params) => http.get(`/posts/${id}/advisor-reviews`, { params }),
  myAdvisorReview: (id) => http.get(`/posts/${id}/advisor-review/mine`),
  submitAdvisorReview: (id, payload) => http.post(`/posts/${id}/advisor-reviews`, payload),
  deleteAdvisorReview: (id) => http.delete(`/posts/advisor-reviews/${id}`),

  // 消息 / 举报 / 上传
  sendMessage: (payload) => http.post('/messages', payload),
  conversations: () => http.get('/messages/conversations'),
  thread: (partnerId, page = 1) => http.get(`/messages/thread/${partnerId}`, { params: { page } }),
  markRead: (partnerId) => http.post(`/messages/read/${partnerId}`),
  messageUnread: () => http.get('/messages/unread-count'),
  report: (payload) => http.post('/reports', payload),
  upload: (file) => {
    const fd = new FormData()
    fd.append('file', file)
    return http.post('/upload/image', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
  },

  // 个人中心
  myPosts: (params) => http.get('/users/me/posts', { params }),
  myFavorites: (params) => http.get('/users/me/favorites', { params }),
  mySignups: () => http.get('/users/me/signups'),
  myStats: () => http.get('/users/me/stats'),
  myReviews: () => http.get('/users/me/reviews'),
  updateProfile: (payload) => http.put('/users/me', payload),
  deactivate: (password) => http.request({ method: 'delete', url: '/users/me', data: { password } }),

  // 管理端
  pendingPosts: (params) => http.get('/admin/posts/pending', { params }),
  reviewPost: (id, payload) => http.post(`/admin/posts/${id}/review`, payload),
  adminUsers: (params) => http.get('/admin/users', { params }),
  banUser: (id, payload) => http.post(`/admin/users/${id}/ban`, payload),
  creditUser: (id, payload) => http.post(`/admin/users/${id}/credit`, payload),
  adminReports: (params) => http.get('/admin/reports', { params }),
  handleReport: (id, payload) => http.post(`/admin/reports/${id}/handle`, payload),
  adminComments: (params) => http.get('/admin/comments', { params }),
  adminLogs: (params) => http.get('/admin/logs', { params }),
  verifyLogs: () => http.get('/admin/logs/verify'),
  adminDeleteComment: (id) => http.delete(`/admin/comments/${id}`),
  adminMaintenance: () => http.post('/admin/maintenance/run'),
  exportUrl: (kind) => `/api/admin/export/${kind}`,
  adminAdvisors: (params) => http.get('/admin/advisors', { params }),
  adminReviewAdvisor: (id, payload) => http.post(`/admin/advisors/${id}/review`, payload),
  adminAdvisorReviews: (params) => http.get('/admin/advisor-reviews', { params }),
  adminReviewAdvisorReview: (id, payload) => http.post(`/admin/advisor-reviews/${id}/review`, payload),
  adminAdvisorStats: () => http.get('/admin/stats/advisors'),
  dashboard: () => http.get('/admin/stats/dashboard'),
  sectionStats: () => http.get('/admin/stats/sections'),
  userGrowth: () => http.get('/admin/stats/users'),
  interactionStats: () => http.get('/admin/stats/interactions'),
}
