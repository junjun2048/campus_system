"""业务异常与错误码。统一由全局异常处理器转成 {code,msg,data}。"""


class BizError(Exception):
    def __init__(self, code: int, msg: str, http_status: int = 400):
        self.code = code
        self.msg = msg
        self.http_status = http_status
        super().__init__(msg)


# 通用
ERR_PARAM = 4000            # 参数错误
ERR_PWD_WEAK = 4001         # 密码强度不足
ERR_CONTACT = 4002          # 联系方式风控命中
ERR_UNAUTHORIZED = 4010     # 未登录 / 令牌无效
ERR_TOKEN_EXPIRED = 4011    # 令牌过期
ERR_FORBIDDEN = 4030        # 无权限
ERR_BANNED = 4031           # 账号被封禁
ERR_NOT_FOUND = 4040        # 资源不存在
ERR_CONFLICT = 4090         # 状态冲突

# 业务
ERR_STATE = 4200            # 状态机不允许的操作
ERR_DUPLICATE = 4201        # 重复操作（重复报名/重复预定等）
ERR_MATCH_LOCKED = 4300     # 匹配未双向同意，禁止解密
