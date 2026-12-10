# Cubism 原生交付验收

用于回答模型交接中的一个问题：**这一次从 Editor 导出的模型，是否在官方 Viewer 中实际通过了约定检查？** Skill 帮助模型师与接入方追踪 CMO3、纹理页、MOC3、运行入口和验收证据。随包脚本可在本地核对引用文件并计算 SHA-256。

## 安装

```sh
npx skills add muyuzy123-pixel/qiaomu-cubism-acceptance
```

## 你可以直接这样说

- “验收这份绑定，先另存新工程，在 Editor 导出指定 SDK 版本，用 Viewer 检查这次的输出。”
- “我只有运行包，请核对资源和哈希，列出还缺哪些原生证据。”
- “模型迁移到了 SSD，但绑定仍读旧盘，请先只读检查路径。”

## 准备与使用

- [ ] 已明确输入文件、只读基线、可写目录和交付规格。
- [ ] 静态检查使用 Python 3.9+ 的 macOS 或 Linux。Windows 可用受控 Linux 环境检查只读副本，Windows 原生可见验收仍在官方软件中执行。
- [ ] 要做原生验收时，操作者已安装适用版本的 Cubism Editor/Viewer，并有支持该工程的许可证。

从 Skill 安装目录执行：

```sh
python3 scripts/check_runtime.py "/path/to/local/export/demo.model3.json"
python3 -m unittest discover -s tests -v
```

检查器只读本地入口及已识别的引用，在标准输出返回 JSON；可将输出另存到新的证据目录。退出 0 表示引用可读，清单记录相对路径、字节数和内容哈希。它不解析 MOC3、不绘制角色、不启动原生软件。文件名和清单可能含客户信息，报告默认保留在本地。原生步骤、层级和验收示例见[验收流程](references/native.md)和[验收单](references/report.md)。

## Troubleshooting

- 找不到纹理或动作：核对相对于入口的位置，保持目录结构，修复候选副本后重新取证。
- 路径越界或引用类型暂不支持：人工检查本地清单。保留报错和版本信息，不自动重写路径。
- Editor 提示许可限制：记录版本与弹窗，暂停保存和导出。已有样本的静态通过不能证明新导出成功。
- 不确定是否真的从外置目录工作：查看[工作区检查](references/workspace.md)并记录运行时实际路径。

## 验证与维护

开发者可用乔木元 Skill 提供的 `validate_skill.py`、`trigger_eval.py`、`release_check.py` 检查包结构、触发边界和发布状态。触发结果为规则级 smoke 测试，见[研究与评测交接](reports/creation-handoff.md)。更新 Cubism 大版本或出现未知引用字段时，用新的合成样例重新评测。

<!-- qiaomu-profile:start -->
## 关于向阳乔木

向阳乔木（乔向阳 / Joe）是一位实践型 AI 产品与内容创作者，长期把前沿 AI 变化转译成可复用的工作流、产品判断、AI 编程实践、AI 搜索实践和 GEO/AI 营销方法。

- 个人网站: https://qiaomu.ai
- 博客: https://blog.qiaomu.ai
- X: https://x.com/vista8
- GitHub: https://github.com/joeseesun/
- 微信公众号: 向阳乔木推荐看

### 支持与关注

| 打赏支持 | 微信公众号 |
|---|---|
| <img src="assets/qiaomu-profile/qiaomu_reward_qr.png" alt="向阳乔木打赏二维码" width="180" /> | <img src="assets/qiaomu-profile/qiaomu_wechat_public_account_qr.jpg" alt="向阳乔木推荐看公众号二维码" width="180" /> |
| 感谢支持乔木持续分享 AI 实践 | 扫码关注「向阳乔木推荐看」 |

<!-- qiaomu-profile:end -->

## License

本包原创脚本和指南采用 MIT。客户模型、官方 SDK、许可证和本地验收证据均由各自权利人管理。乔木元 Skill 用于制作与发布；本包由本仓库维护者独立发布。

乔木元 Skill 的作者与品牌资料：Copyright (c) 向阳乔木。[X](https://x.com/vista8) · [GitHub](https://github.com/joeseesun/)。
