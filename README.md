# AI Rules V2
将本目录全部内容（包括隐藏目录 .github）上传到公开 GitHub 仓库 AI-Rules。QX 订阅 AI-GitHub.list，opt-parser=false，不设置 force-policy。保留原配置 [policy] 及苹果 AI 独立订阅，验证后移除原 AI 本地规则及 OverseasAI 订阅。

每天 Actions 拉取上游并生成 REVIEW.tsv 待审核清单，不自动启用未经审核的公共域名。审核后将规则按原生 QX 格式加入 custom 对应策略文件，Actions 自动生成订阅。首次运行可在 Actions 手动触发；如上游不可用，任务失败且不提交变更。离线生成：python scripts/update_rules.py --offline。

V2 移除 V1 新增的 ai.com、host.livekit.cloud、turn.livekit.cloud（归属或共享依赖风险），原配置规则全部保留。上游 URL 尚未联网验证，首次 Actions 运行需检查。苹果 AI 保留原订阅，待审核后再合并，避免覆盖原有规则。未做真机测试。
