# 兴全基金公开数据

- 这是 EvoWork 自行编写的远程连接器记录，只登记公开 MCP 地址；不包含供应商实现代码、密钥或归档中的技能正文。
- 发现来源：[xq-fund-data](https://github.com/infometa/workbuddyskills/tree/e5ee2e42fa57a880168f5035e812dd9c78bcb62d/connectors/xq-fund-data)；配置按现有客户端的 HTTP 协议编写。
- 地址：https://m.xqfunds.com/qunjiet/service/mcp/workbuddy
- 2026-11-25 完成 `initialize` 和 `tools/list`，协商协议 `2025-11-25`，列出 8 个工具；握手检查未写入数据或代用户登录。随后使用 `search_funds` 完成公开只读样例查询，JSON-RPC 与工具均未返回错误；未调用写入或交易工具。
- 此检查仅证明探测时的握手与工具发现成功，不证明业务数据正确或所有业务调用可用。安装后须由用户审查并信任；服务要求登录、权限不足或不可达时应如实显示原因。
