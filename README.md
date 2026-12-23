# imys-maa

《あいりすミスティリア！R》主线自动化，MaaFramework 6.0.0 Python 绑定（Win32 窗口控制器）。
识别和点击全在 Maa pipeline JSON 里，Python 只负责找窗口、加载资源、跑任务和截图。

## 目录

- `main.py`：入口。子命令 `windows` / `check` / `snap` / `run`。
- `interface.json`：Project Interface V2 声明（Win32 控制器 720p、资源 `assets/resource`、任务入口 `Main`），给 MFAAvalonia 这类通用 GUI 读；`main.py` 不读它。
- `run.bat`：双击启动自动化（循环跑 `Main`）；`snap.bat`：双击截当前游戏窗口到 `ref/captures/<时间戳>.png`。
- `assets/resource/pipeline/main_story.json`：流程，`tools/build_pipeline.py` 生成。`Main` 是入口，`next` 列表从上到下匹配，命中的第一个节点执行动作，然后进入它自己的 `next`。
- `assets/resource/image/template/`：720p 模板图（37 张；pipeline 在用 34 张，`episode_new.png`、`quest_start.png`、`tab_normal.png` 是旧版遗留）。
- `tools/build_templates.py`：从 `ref/original`（第一批）裁旧模板。
- `tools/build_templates_batch2.py`：把 `ref/batch2/original`（第二批 1920x1080 截图）缩成 1280x720，裁新模板，并打印跨图匹配分数。
- `tools/build_templates_batch3.py`：把 `ref/batch3/original`（結果報告/续关画面）缩成 1280x720，裁 `result_next_quest.png`。
- `tools/build_templates_batch5.py`：把 `ref/batch5/original`（初回报酬/升级/限定商店/ハード难度）缩成 1280x720，裁 `level_up_title.png`、`shop_heading.png`。
- `tools/build_templates_batch7.py`：裁 `quest_start_text.png`（宽/窄两种「開始」都能匹配）、`next_chapter_btn.png`（章节标题右侧箭头）、`result_quest_select.png`（最终结果页「クエスト選択」绿色按钮内的 104x28 纯文字模板，普通结果页和特殊BOSS结果页通用）。
- `tools/build_templates_batch8.py`：裁启动/错误/标题画面模板：`load_error_title.png`（読み込みエラー）、`download_error_title.png`（ダウンロードエラー）、`exit_confirm_text.png`（退出确认正文）、`first_launch_text.png`（首次启动音量提示正文）、`title_logo.png`（标题 logo）。
- `tools/build_templates_batch9.py`：裁 `comm_error_title.png`（通信エラー，通信超时弹窗标题）。
- `tools/build_templates_batch10.py`：裁 `opening_volume_on.png`（标题待机动画右上角「音量ON」按钮）。
- `tools/build_templates_batch11.py`：裁 `connection_error_title.png`（接続エラー）、`skill_uses_up_title.png`（冥王スキル 使用回数UP）、`communicating_label.png`（通信中 右下角标签，不含会动的省略号）。
- `tools/build_templates_batch12.py`：从 `ref/batch12/original`（冥王LvUP 弹窗 / 特殊BOSS结果页）裁 `player_level_up_title.png`（冥王LvUP！标题）、`episode_clear.png`（关卡列表顶行 CLEAR 徽章），并重裁 `result_quest_select.png`。
- `tools/build_templates_difficulty.py`：从 `batch2/normalized/quest_select.png` 与 `batch5/normalized/hard_difficulty.png` 裁 `episode_new.png`、`diff_normal_selected.png`、`diff_hard_selected.png`（ノーマル → ハード → EXハード 推进用）。
- `tools/build_templates_bp.py`：从 `ref/batch6/normalized/bp_recovery.png` 裁 `bp_heading.png`（BP回復 弹窗用）。
- `tools/build_pipeline.py`：生成 pipeline JSON。
- `tools/check_pipeline.py`：离线看每张参考图命中哪些节点（含 inverse 标记），默认跑 `ref/normalized` + `ref/batch2/normalized` … + `ref/batch12/normalized`，也可传路径。
- `tools/test_pipeline_expectations.py`：回归测试，用静态 dispatcher 从 `Main.next` 沿 next 链模拟真正可达的节点（inverse 节点只在被正向前置列表包住时才算可达），断言 52 张参考图各自只命中预期节点，并检查 next 引用、模板文件、CLEAR/无 NEW 三难度推进、下一章守卫、启动/错误恢复与反相守卫（39 条）。
- `pydeps/`：MaaFw 6.0.0 + numpy + opencv-python-headless + strenum。MaaFramework 原生 DLL 在 `pydeps/maa/bin/`。
- `ref/original`、`ref/normalized`：第一批截图；`ref/batch2`…`ref/batch12`：后续批次截图；`ref/captures`：实机截图。
- `logs/`：每次 `run` 自动新建 `logs/YYYYMMDD-HHMMSS[-N]/maafw.log`，旧合并日志归档在 `logs/legacy/maafw.log`。

## 怎么跑

1. 游戏窗口开着（16:9，短边会被缩到 720，输出 1280x720 画布）。
2. 双击 `run.bat` 启动；控制台里 Ctrl+C 停止。
3. 卡住时双击 `snap.bat` 截一张图，丢给 `tools/check_pipeline.py <截图路径>` 看它命中什么。

```
python main.py windows
python main.py check
python main.py snap --name home
python main.py run
python tools\check_pipeline.py
python tools\test_pipeline_expectations.py
```

默认 Win32 截图 `background`（FramePool | PrintWindow），输入 `seize`。
黑屏/卡住试 `run --capture foreground`，点击不生效试 `--input send-message` 或 `--input post-message`。
窗口按标题子串 `あいりすミスティリア` 查找，也可 `--hwnd 0x...`。

## 通用 GUI（MFAAvalonia）

`D:\Games\MAATool\StellaMAA` 那份就是 MFAAvalonia 打包出来的桌面端（`MaaStellaSora.exe` 是改名的壳，`interface.json` 同样是 Project Interface V2）；拖节点、看识别框用的是另一个工具 MaaPipelineEditor。

本项目的 `interface.json` 已按 PI V2 写好：控制器 `Win32`（`UnityWndClass` + `あいりすミスティリア`，短边 720，`Background` 截图、`Seize` 输入），资源 `assets/resource`，任务入口 `Main`。官方 Windows x64 版 MFAAvalonia v2.16.6 已下载解压在 `D:\Games\MAATool\MFAAvalonia\v2.16.6\MFAAvalonia.exe`（还没整合进本项目）。用法：把 `interface.json` 和 `assets` 放进与 `MFAAvalonia.exe` 同级的目录（它运行库要 .NET 10），启动后选「桌面端」控制器和游戏窗口，再勾「主线自动化」。要看识别框/改节点，用 MaaPipelineEditor 打开 `assets/resource/pipeline/main_story.json`。

这个 GUI 目录目前还没和本项目打包到一块；`run.bat` 走的仍是命令行 `main.py`。

## 当前流程覆盖

`Main` 循环里按下列优先级匹配（每轮命中第一个就点）：

| 节点 | 画面 | 动作 |
|---|---|---|
| `LOAD_ERROR_RETRY` | 「読み込みエラー」弹窗（提示失败时清缓存） | 点左边棕色「再読み込み」重试；不点右边タイトルに戻る，弹窗滞留时约 4 秒重试一次 |
| `CONNECTION_ERROR_RETRY` | 「接続エラー」弹窗（E07-…，网络连接确认） | 点左边棕色「リトライ」重试；不点右边タイトルに戻る |
| `DOWNLOAD_ERROR_CONFIRM` | 标题画面上的「ダウンロードエラー」弹窗（E04-00-1834-3002） | 点绿色「確認」退回标题 |
| `EXIT_CANCEL` | 「ゲームを終了します。よろしいですか？」退出确认 | 点左边棕色「いいえ」取消退出，保住游戏进程 |
| `FIRST_LAUNCH_CONFIRM` | 首次启动音量提示（BGM 50 / 効果音 100 / ボイス 100 + 两个勾选项） | 保留默认设置，点底部绿色「確認」 |
| `COMM_ERROR_CONFIRM` | 「通信エラー」弹窗（通信がタイムアウトしました / E09-…） | 点弹窗中间绿色「確認」；结果页按钮仍在弹窗背后可见，所以它排在 RESULT_* 前面 |
| `COMMUNICATING_WAIT` | 右下角「通信中...」标签（全屏黑画面只露这个标签） | 只识别、不点击；有它时整轮等待，避免网络忙/阻塞时把点击穿透到下层 |
| `TITLE_STANDBY_TAP` | 标题待机动画（全屏动画，右上角只有「音量ON」按钮） | 识别右上角音量按钮，点屏幕中央 `[620,340,40,40]` 把标题唤醒到正常标题画面；还在待机就每轮继续点 |
| `TITLE_START` | 干净标题画面（只有 logo，无任何弹窗） | 识别标题 logo，点底部中央「ゲームスタート」按钮区 `[600,566,80,28]`；按钮没淡入前那里是空白，点了无害，下轮再试 |
| `REWARD_CLOSE` | 初回クリア報酬弹窗「閉じる」 | 点击（ROI 避开出撃確認的同名按钮） |
| `BP_RECOVERY_USE` | BP 不足时的「BP回復」弹窗 | 点下方绿色「使用」吃一瓶 BP回復薬（不点上方的フレアライト、不点閉じる）；next 去掉自己，弹窗滞留不会连吃第二瓶 |
| `SHOP_LIMITED_CLOSE` | 10章通关后的「限定ショップ開放」弹窗 | 点左边的「閉じる」（不点 ショップへ） |
| `LEVEL_UP_CONTINUE` | 冥王スキルLvUP 全屏过场「画面タップで次へ進みます」 | 点屏幕中央继续（可连续多页） |
| `PLAYER_LEVEL_UP_CLOSE` | 結果報告上的「冥王LvUP！」弹窗（冥王Lv103→104，AP/BP全回复） | 点弹窗底部棕色「閉じる」；排在 `RESULT_*` 前面，背后结果页按钮不会抢走 |
| `SKILL_USES_UP_CONTINUE` | 冥王スキル 使用回数UP 全屏过场（下方写 画面タップで次へ進みます） | 点屏幕中央继续（标题模板和 LvUP 不同，单独识别） |
| `RESULT_NEXT` | 結果報告右下「次へ」 | 点击 |
| `BATTLE_FAIL_RETRY` | 战斗失败弹窗「再挑戦」 | 点击（失败不耗 BP） |
| `FORMATION_CONFIRM` | 出撃パーティー编队「決定」 | 点击 |
| `SORTIE` | 出撃確認绿色「出撃」 | 点击 |
| `RESULT_NEXT_QUEST` | 結果報告右下「次のクエスト」 | 点击；排在 `SORTIE` 后，避免续关画面误点 |
| `RESULT_QUEST_SELECT` | 結果報告只剩「スキップ/クエスト選択」（没有「次のクエスト」，最终章和特殊BOSS结果都一样） | 点绿色「クエスト選択」回选关页（104x28 纯文字模板兼容两种按钮布局）；排在 `RESULT_NEXT_QUEST` 后 |
| `STORY_SCAN` | 剧情对话框「▶▶ Scan」 | 点击；之后 next 列表不含自己，防反复开关快进 |
| `HOME_SORTIE` | 主界面右下「出撃」图标 | 点击图标下半「出撃」文字区 |
| `MAIN_STORY` | 出击页「メインストーリー」书签 | 点击 |
| `CHAPTER_10` | 10 章「果実」卡片 | 点击（模板固定第 10 章） |
| `QUEST_SELECT` | 关卡选择界面（用紧凑「開始」文字模板，作为画面标记） | 只识别、不点击；next 为 `[TOP_CLEARED, PICK_EPISODE]`：顶行有 CLEAR 走 TOP_CLEARED，没有 CLEAR 走 PICK_EPISODE |
| `TOP_CLEARED` | 列表顶行（第一话行）出现「CLEAR」徽章（ROI `[25,145,330,100]`，阈值 0.85，不看 NEW） | 只识别、不点击；next 依次 `TO_HARD` → `TO_EX` → `NEXT_CHAPTER` |
| `PICK_EPISODE` | 顶行没有 CLEAR 徽章（`episode_clear` + `inverse: true`；有 NEW 或没任何徽章都算未通关） | 点第一话行内侧 `[190,186,12,12]` → `START_QUEST`；只挂在 `QUEST_SELECT.next` / `NORMAL_READY.next`，不在 Main / AFTER_START |
| `TO_HARD` | 顶行 CLEAR 且「ノーマル」页签高亮（蓝色） | 点「ハード」页签 → 回 `MASTER` |
| `TO_EX` | 顶行 CLEAR 且「ハード」页签高亮（绿色） | 点「EXハード」页签 → 回 `MASTER` |
| `NEXT_CHAPTER` | 顶行 CLEAR 且当前是「EXハード」（红/粉高亮，两难度页签都不命中） | 点章节标题（如「果実」「流星」）右侧箭头进下一章；next 只等 `NORMAL_READY`，旧 EX 画面加载滞留时不会连点箭头跳章 |
| `NORMAL_READY` | 下一章切到「ノーマル」页签（`diff_normal_selected` 高亮） | 只识别、不点击；next `[PICK_EPISODE]` 选新章第一话（新章第一话未通关，有无 NEW 都行） |
| `START_QUEST` | 同上（紧凑「開始」文字模板） | 点固定安全框 `[930,646,24,18]`（宽/窄两种開始按钮都在里面）；next = `AFTER_START`（后续状态 + 末尾 `QUEST_SELECT` 重试守卫） |
| `BATTLE_MODE_AUTO` | 战斗左上「オート」 | 仅识别，不动 |
| `BATTLE_MODE_SEMI` | 战斗左上「セミオート」 | 点击切回自动 |
| `BATTLE_MODE_MANUAL` | 战斗左上「手動」 | 点击切回自动 |
| `BATTLE_MODE_COMMAND` | 战斗左上「コマンド」 | 点击切回自动 |

`QUEST_SELECT → [TOP_CLEARED | PICK_EPISODE]` 是链式的：`QUEST_SELECT` 用 `quest_start_text`（93x50 紧凑「開始」文字）作画面标记（ROI `[760,560,520,160]`），宽開始（无スキップ）和窄開始（有スキップ）都能匹配（最低 0.958）。`TOP_CLEARED` 和 `PICK_EPISODE` 共用顶行 ROI `[25,145,330,100]` 和 `episode_clear.png`（80x30 CLEAR 徽章，阈值 0.85）。顶行有 CLEAR 就走 `TOP_CLEARED.next`：ノーマル高亮 → 点ハード；ハード高亮 → 点EXハード；EX高亮（两页签都不命中）→ 点 `NEXT_CHAPTER`。顶行没有 CLEAR（不管有没有 NEW）→ `PICK_EPISODE` 的 inverse 命中，点第一话行 → `START_QUEST`。所以“有些未通关不显示 NEW”也按未通关处理，通关只看 CLEAR。
`QUEST_SELECT` 和 `TOP_CLEARED` 是 `DoNothing` 画面标记；`PICK_EPISODE` 用 `episode_clear` + `inverse: true`，但只作为 `QUEST_SELECT.next` / `NORMAL_READY.next` 的子节点出现，不在 `MAIN` / `AFTER_START` 里，剧情/加载/战斗画面即使也“没有 CLEAR”也到不了它。`NEXT_CHAPTER.next` 只等 `NORMAL_READY`（`diff_normal_selected`，阈值 0.85；旧 EX 画面最高 0.724 不命中），等新章回到ノーマル后由 `NORMAL_READY.next → PICK_EPISODE` 选第一话；点完箭头后不回 `QUEST_SELECT`，旧 EX 全 CLEAR 帧不会连点箭头。
`AFTER_START` = 除 `QUEST_SELECT` 外的所有 MASTER 节点 + 末尾 `QUEST_SELECT`（重试守卫）。点中 開始 后若加载中画面还停在选关页，前置后续状态都不命中，末尾 `QUEST_SELECT` 命中 → `PICK_EPISODE` 再点第一话 → `START_QUEST` 再点開始（用户要求：没点中默认重复点第一话）。画面已切到剧情/战斗时，前面 `STORY_SCAN` / `BATTLE_MODE_*` / `RESULT_*` 等直接接上，不会落到 QUEST_SELECT。
2026-12-23 修 BUG（`新建文件夹/BUG.txt`）：旧版 `PICK_EPISODE` 只认 `NEW` 徽章，并把“首行没 NEW”直接当三难度全 CLEAR 去切难度/点下一章；新一章首话未通关但不显示 NEW 时会被跳过。现在以顶行 `CLEAR` 徽章为唯一通关判据，无 CLEAR 一律选第一话；`NEXT_CHAPTER` 条件也改为“EX 且顶行 CLEAR”。MaaFramework 6.0.0 的 `And` 识别不会对子节点里的 `inverse` 做反转（内联和引用节点都实测被忽略），所以改用顶层 `inverse` 节点并靠 next 链做上下文守卫。
BP 规则（用户 23:02 确认）：没 BP 弹「BP回復」图、无二次确认；默认吃 **第二项 BP回復薬（下方绿色「使用」按钮）**，不吃第一项フレアライト。`BP_RECOVERY_USE.next` 去掉自己，弹窗滞留时不会连吃第二瓶。旧版「只点閉じる」已替换。
已读剧情的 Skip：用户说一般打到过才会出现 Skip，没打过的要快进看；Skip 本身不点。已过剧情界面（右上 Skip + 底部 Scan）和跳过确认弹窗（いいえ/はい）都只命中 `STORY_SCAN`，`STORY_SCAN.next` 不含自己，不会反复开关 Scan。
战斗模式（用户确认）：本质看 PPT，只有一个模式切换按钮；三个非自动节点点了之后会把自身从 next 列表去掉一轮，如果点一下循环切模式（手動→コマンド→セミオート→オート）不会停在某个模式上连点。
启动/错误恢复（2026-12-23 新增 batch8 + batch9 + batch10 + batch11）：这九个节点排在 `Main.next` 最前面（LOAD/CONNECTION/DOWNLOAD/EXIT/FIRST_LAUNCH/COMM_ERROR/COMMUNICATING/TITLE_STANDBY/TITLE_START），任何状态下出现错误弹窗、待机动画、通信中或掉回标题都能被接住；`COMM_ERROR_CONFIRM` 必须在 `RESULT_*` 之前，否则会被背后仍亮着的结果页按钮抢走。`EXIT_CANCEL` 只是取消退出，删游戏、清缓存这类按钮一个都不点。`TITLE_START` 的干净标题参考图里还没出现「ゲームスタート」按钮（只在错误/退出遮挡图底部看到过），所以是“识别 logo + 点底部按钮预定位置”，按钮淡入后会点到它。`TITLE_STANDBY_TAP` 只匹配右上角 ROI 里的「音量ON」按钮，点屏幕中央唤醒正常标题画面，不会误点音量按钮本身。`COMMUNICATING_WAIT` 只识别右下角「通信中」，存在时什么都不点。

## 已验证 / 未验证

已验证（离线 + 只读识别，2026-12-23 深夜更新）：52 张参考图（第一批 9 + 第二批 12 + 第三批 2 + 第四批 1 + 第五批 4 + 第六批 1 + 第七批 11 + 第八批 5 + 第九批 1 + 第十批 1 + 第十一批 3 + 第十二批 2）按静态 dispatcher 从 Main.next 走，各自命中预期节点，回归测试 `ALL PASS`；`main.py check` 能加载 38 个节点（37 个模板节点）；39 条转换/CLEAR三难度/下一章/BP/启动错误恢复/反相保护断言通过。
新批次关键分数：`quest_start_text` 在宽開始画面 0.999–1.000，在窄開始（带スキップ）画面 0.958–0.959；`next_chapter_btn` 在所有选关画面 0.971–1.000，其余非选关画面最高 0.457；`result_quest_select` 改为 104x28 纯文字后，在普通最终结果页 1.000、特殊BOSS结果页 0.996、普通结果页背景 0.998（`RESULT_NEXT_QUEST` 排前面所以仍点次のクエスト）、通信エラー背景 0.998（被 `COMM_ERROR_CONFIRM` 抢先）；BP 下方「使用」目标框 `[930,368,48,28]` 已用 batch6 实机截图和 batch7 两张 BP 弹窗图核对；已过剧情/跳过确认都只命中 `STORY_SCAN`（~0.99）；`menu.png` 不命中任何节点。
第八批关键分数：五个新模板在各自画面上都是 1.000，其他画面的最高分分别为 `load_error_title` 0.534、`download_error_title` 0.449、`exit_confirm_text` 0.507、`first_launch_text` 0.364、`title_logo` 0.363，阈值都是 0.85；五张新画面各自只命中一个对应节点，旧画面没有多出任何误命中。点击目标框都画图核对过落在对应按钮内；`TITLE_START` 的 `[600,566,80,28]` 在干净标题图上是底部空白区（等「ゲームスタート」淡入后点的就是它）。
第九批：`comm_error_title` 155x38 在通信エラー画面 1.000，其他画面最高 0.735（読み込みエラー）；阈值 0.85；通信エラー画面同时命中 `COMM_ERROR_CONFIRM`（主选）、`RESULT_NEXT_QUEST`、`RESULT_QUEST_SELECT`（弹窗背后的结果页按钮仍然可见/可匹配），`Main.next` 先命中 `COMM_ERROR_CONFIRM`；目标 `[616,478,48,22]` 落在弹窗中间绿色「確認」按钮内（按钮绿色区域实测 x 552..728、y 471..507）。
第十批：`opening_volume_on` 132x52 在标题待机动画画面 1.000，其他画面最高 0.492；阈值 0.85；该画面只命中 `TITLE_STANDBY_TAP`。判定只在该模板的右上 ROI `[1110,0,170,90]` 里找，点击目标 `[620,340,40,40]` 在屏幕中央，避开右上角音量按钮。
第十一批：`connection_error_title` 155x38 在本画面 1.000、其他最高 0.771（通信エラー，模板阈值 0.85 不会误命中）；`skill_uses_up_title` 380x145 在本画面 1.000、其他最高 0.345；`communicating_label` 90x38 在本画面 1.000、其他最高 0.455；三张新画面各自只命中对应节点；连接错误的 `[480,480,40,18]` 落在左边棕色「リトライ」内；使用回数UP 的 `[600,336,80,48]` 是屏幕中央安全点击区。
第十二批：`player_level_up_title` 200x40 在冥王LvUP弹窗 1.000、其他画面最高 0.421；`episode_clear` 80x30 在 batch7 四张顶行 CLEAR 画面（normal/hard/ex all-CLEAR、ex_hard）都是 1.000，其他画面最高 0.460；普通结果页/特殊BOSS结果页都命中 `RESULT_QUEST_SELECT`，特殊BOSS结果只有该节点；冥王LvUP弹窗只命中 `PLAYER_LEVEL_UP_CLOSE`；弹窗关闭目标 `[600,502,48,20]` 落在棕色「閉じる」内，特殊BOSS结果按钮目标 `[1170,666,40,20]` 落在绿色「クエスト選択」内。
反相识别验证（只读，不点击）：用真实游戏窗口 + MaaFramework 6.0.0 绑 Win32Controller，临时 bundle 节点全为 DoNothing。`episode_clear` 在窗口上不存在（top-row ROI 分数 0.308）时，inverse 节点成功命中并推进到下一个节点；用当前截图里必然存在的模板测试（分数 1.0）时，inverse 节点 1.5 秒内不命中、任务超时失败，符合预期。没有运行主流程点击。

未实机验证（没有启动自动化跑图）：新 CLEAR/无NEW 三难度推进和 `NEXT_CHAPTER` 新章加载的真机链路；`PLAYER_LEVEL_UP_CLOSE` 实机点「閉じる」；`BP_RECOVERY_USE` 真扣一瓶 BP回復薬且不会连吃；`RESULT_QUEST_SELECT` 在特殊BOSS结果页的实机点击；窄開始（带スキップ）画面实机点 `[930,646,24,18]`；`START_QUEST → STORY_SCAN` 修复后的实机重跑；新增的 `LOAD_ERROR_RETRY`（再読み込み后是否恢复）、`CONNECTION_ERROR_RETRY`（リトライ后是否恢复）、`DOWNLOAD_ERROR_CONFIRM`、`EXIT_CANCEL`（点いいえ是否真的留在标题）、`FIRST_LAUNCH_CONFIRM`、`TITLE_START`（干净标题画面按钮淡入/点击是否生效）、`COMM_ERROR_CONFIRM`（点確認后是回标题还是重试）、`TITLE_STANDBY_TAP`（点屏幕中央是否真能唤醒标题；待机动画淡出期间会多按一次）、`SKILL_USES_UP_CONTINUE`（点中央是否推进）、`COMMUNICATING_WAIT`（通信中标签期间等待是否正确/是否一直不消失）。
已知限制：`CHAPTER_10` 仍固定为第 10 章卡片（只在从主界面进选章页时用）；章内推进走 `NEXT_CHAPTER` 不需要换模板，但若下次从主界面冷启动时选章页已翻到别的章节，需要补章节卡片/翻页逻辑。BP 回复药=0 时弹窗行为、最终章已无下一章时箭头状态还没截图。

## 可补的截图

- BP 回復薬=0 或最终章没有下一章时的画面（目前未知会怎样）。
- 主界面进选章页时若当前章不在第 10 章那张卡上，需要一张选章页全窗口截图来补章节识别/翻页。
- 实机运行卡住时，双击 `snap.bat` 截全窗口丢进 `tools/check_pipeline.py <路径>` 看命中什么。

## 注意

- 无限循环任务（`timeout: -1`）；停在未覆盖画面会保持轮询等待，不会乱点，Ctrl+C 结束。
- 日志级别 `info`；排查用 `--log-level debug`。
- 所有坐标和模板都基于 1280x720 客户区（Maa 自己缩放，窗口尺寸变化不用改）。
