# 电视直播源

在电视 App 的“添加订阅”或“导入网络播放列表”中，按 App 支持的格式填入以下地址：

- M3U：`https://raw.githubusercontent.com/lofx-lee/lives/main/live.m3u`
- TXT：`https://raw.githubusercontent.com/lofx-lee/lives/main/live.txt`

播放列表由 GitHub Actions 更新；仓库中的修改推送到 `main` 分支后，以上地址会读取对应的文件。
