# Angela 自有化 Tailscale（嵌入式 tsnet）

本仓是 [Tailscale](https://github.com/tailscale/tailscale) 官方代码的自有化
维护版，供 AngelaMihomo 嵌入式组网使用。许可证 BSD-3-Clause（见 LICENSE），
上游版权与致谢保留。

- 基底：官方 v1.106.7（VERSION.txt）
- 模块路径保留 `tailscale.com`，AngelaMihomo 侧以 replace 接入本仓，
  树内 import 与上游一致，跟版合并最干净。
- 移植自 MetaCubeX/tailscale fork（基底 1.102.3）的 patch：
  系统网络注入（`tsnet.Server.SystemDialer` / `SystemPacketListener` /
  `ExtraRootCAs` / `LookupHook` / `Netstack()`）、前置代理接线
  （控制面 / DERP / OAuth / ACME / portmapper / cloudinfo）、
  隐私禁用默认关（logtail、client/usermetrics、debug、dbus、
  networkmanager、resolved、syspolicy、webclient、useproxy 改为
  `ts_enable_*` opt-in）、DNS hook 与云解析回落移除、netmon 主动
  reconcile、fallback UDP handler。
- 丢弃的 fork patch：模块改名、metacubex 依赖 fork、Go 1.20 回退、
  JSON v1 保留、内嵌依赖副本——官方新版 + Go 1.27 工具链下不再需要。
- 裁剪：`tools/strip-unreachable.py` 删除 tsnet 可达集之外的包，
  `go mod tidy` 收 go.mod。每次跟版 rebase 后重跑。

## 跟版流程

1. 官方新版 tag 上 cherry-pick 本仓 patch 提交（angela: 与 fork 原作者提交）。
2. 解冲突、规范化 import、跑 strip 脚本与 `go mod tidy`。
3. `go build ./tsnet/` + 相关包测试 + windows/darwin/android 交叉编译。
4. AngelaMihomo 独立分支接线、全矩阵、真机三件（绿点在线 / peer 列表 /
   出口 IP 真变 + rx 增长）验收后才进正式线。
