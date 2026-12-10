# 同类 Skill 调研 · 2026-12-10

围绕 Live2D 工具、资源验证和完成声明取证，查询 `live2d`、`asset validation`、`verification before completion`。SkillsMP 首轮分别返回 9、7、8 项，规范化后共 24 个家族。skills.sh CLI 首轮每项 18 秒超时，随后延长到 40 秒重试，三个查询的双目录均成功。skills.sh 分别返回 22、93、97 项，两目录合并为 233 个初筛家族，详见 [目录快照](catalog-snapshot.json)。另查目录详情页。补充 GitHub 源码检索。以仓库和规范 Skill 路径去重，CLI-Anything 的分发副本不累计，翻译与镜像不累计。

| 参考 Skill 与核读版本 | 观测到的热度及维护 | 借鉴与取舍 |
|---|---|---|
| [HKUDS/CLI-Anything · cli-anything-live2d](https://github.com/HKUDS/CLI-Anything/blob/34f519533bc175d2fe287ab8316b0dd99bb9cc43/skills/cli-anything-live2d/SKILL.md) | skills.sh 436 次安装；GitHub 整库 72,430 星，最近推送 11-20，Apache-2.0。SkillsMP 目录快照 70,866 星 | **保留**按入口枚举依赖、可机器读取的结果。源工具还有批量编辑/撤销/部署权限，本包只实现引用清单，拒绝默认批量改写。 |
| [Ariakage/live2d-agent-kit](https://github.com/Ariakage/live2d-agent-kit/blob/354d95800b7d498246dfb658e0e2ee379c29caa4/SKILL.md) | GitHub 整库 70 星，最近推送 10-22，MIT。领域相关性高，skills.sh 8 次安装 | **改造**为原生、Core、可见画面各自留证；保留原画和原模型的保护。未引入超分、模型权重下载、引擎构建或它的第三方执行链。 |
| [obra/superpowers · verification-before-completion](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/verification-before-completion/SKILL.md) | [skills.sh](https://www.skills.sh/obra/superpowers/verification-before-completion) 安装显示 310.3K；GitHub 整库 335,854 星，最近推送 12-10，MIT | **改造**为每个完成声明引用本轮产物和证据。同次运行并不强制产物哈希发生变化。 |
| [anthropics/skills · webapp-testing](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/webapp-testing/SKILL.md) | [skills.sh](https://www.skills.sh/anthropics/skills/webapp-testing) 安装显示 228.9K；GitHub 整库 206,627 星，最近推送 12-04；该 Skill 子目录许可证 Apache-2.0 | **采用**实际观察界面再作结论的顺序；原方案含服务器进程、浏览器脚本、截屏权限。本包采用官方 Viewer 观察记录，未引入浏览器驱动。 |

领域相关性和受欢迎程度分别筛选。安装数为目录展示的近似值；星数属于整库。没有同口径用户评分或四个候选的对照通过率。仅阅读源文件和元数据，未执行候选代码。第三方平台安全标签不能替代对本包的安全检查。

**原创组合**：为一个绑定记录“输入副本 → Editor 另存 → 目标 SDK 导出 → 精确运行清单 → 官方 Viewer 画面”的证据链。出现许可限制、旧包替代、外置盘回读内置素材时保留可复查的阶段状态。通用规则是路径边界和来源可追踪；特定机器的目录、许可状态、参数数量均不变成固定要求。
