# OpenMinis SideStore 源

非官方订阅源，直接链接 [OpenMinis 官方自签 IPA](https://github.com/OpenMinis/OpenMinis/releases)，包含测试版。请先导出旧版数据。两个版本共用 Bundle ID，请只添加一个。

## Group 推荐版

保留分享、小组件和文件扩展，占用 4 个 App ID。在 SideStore 的 Sources 中添加以下地址。

`https://raw.githubusercontent.com/AlexSin7/openminis-sidestore/main/apps.json`

![Group](apps.png)

## Basic 精简版

仅主程序，占用 1 个 App ID。适用于扩展签名失败或额度不足的情况。

`https://raw.githubusercontent.com/AlexSin7/openminis-sidestore/main/basic.json`

![Basic](basic.png)

GitHub Actions 每 6 小时检查一次最新 IPA 发布。更新前验证官方 SHA256SUMS、GitHub 文件摘要、包标识和扩展数量，从 Info.plist 读取版本及最低系统。校验失败时保留旧源。可在 Actions 手动运行。源更新不代替设备续签。
