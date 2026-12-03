# 足球 · 点球大战

用 pygame 写的一个 2D 足球小游戏，把足球对战和点球大战放在同一个程序里。进入菜单后选球队和模式，踢完足球如果打平，会自动进点球决胜。

## 一、项目内容

- 足球对战：本地双人，2 分钟倒计时，打平进点球
- 点球大战：单独模式，5 轮，平了进突然死亡
- 6 支球队可选，有球员、国旗、音效和动画

## 二、功能

| 模块 | 说明 |
|---|---|
| 选队菜单 | 6 支国家队，左右换队、上下换行、回车开始 |
| 足球对战 | 2 分钟限时，玩家1 WASD+T，玩家2 方向键+K，双方各有 3 名 AI 队友 |
| 点球大战 | 鼠标滑动射门和扑救，5 轮 + 突然死亡 |
| 阵容 | 每队 1 名守门员 + 5 名罚球手 |
| 画面 | 斜视透视的球场、观众看台、彩带特效 |
| 音效 | 踢球声（内嵌音频，加载失败时用合成音） |
| exe | 打包成单文件，Windows 上双击就能玩 |

## 三、运行环境

- Python 3.8 以上（开发时用的是 3.13）
- pygame 2.6.1

```bash
pip install -r requirements.txt
```

## 四、怎么运行

**直接跑源码：**

```bash
python penalty_battle.py
```

**Windows 下双击 exe（不用装 Python）：**

仓库根目录有 `足球点球大战.exe`，双击运行。想自己重新打包的话看最后一节。

**菜单操作**

- 左右方向键 / A D：切换当前行的球队或模式
- 上下方向键 / W S：在球队和模式之间切换
- 回车 / 空格，或点"开始比赛"：进入游戏

**足球对战**

- 玩家1（黄队）：`W A S D` 移动，`T` 射门
- 玩家2（红队）：`方向键` 移动，`K` 射门
- 时间到打平，自动进点球

**点球大战**

- 射门：按住鼠标滑动，方向决定角度，滑动距离决定力度
- 扑救：对方射门时滑动鼠标控制守门员

## 五、测试

```bash
python tests/test_smoke.py
```

脚本用无头模式（dummy 音视频驱动）跑，检查模块能不能加载、菜单能不能渲染、点球各状态有没有报错、AI 参数是否对称。全部通过会输出 `ALL TESTS PASSED`。实际跑过的结果在 `TEST_RESULTS.md`。

## 六、关键实现

- **状态机**：`STATE_MENU / AIM / RUNUP / SHOOTING / KEEPER / AI_RUNUP / AI_SHOOT / REBOUND / TRANSITION / RESULT / GAMEOVER`，由 `main()` 分发到对应的 `handle_*` 和绘制函数。
- **斜视透视**：`present_perspective()` 把离屏画布逐行缩放贴到窗口，做出远端窄、近端宽的效果；`screen_to_scene()` 把鼠标坐标换算回去，保证瞄准准确。
- **AI**：内嵌足球代码里的 `robot / robot_B / defence / defence2` 用 `detected()` 判断射门、传球和巡航，`ch_sp()` 根据半场调整速度，红黄两队参数对称。
- **资源内嵌**：足球源码、图片和音效都用 base64 放进 Python 文件，运行时解压到临时目录，做到单文件分发。
- **打包兼容**：`ASSET_DIR` 在 PyInstaller 环境下改用 `sys._MEIPASS`；显式 `import pygame.locals` 解决动态加载的足球代码在 exe 里找不到模块的问题。

## 七、重新打包 exe

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --clean --name 足球点球大战 \
  --add-data "flags;flags" --hidden-import pygame.locals penalty_battle.py
```

生成的 exe 在 `dist/` 目录。

## 八、AI 使用情况

开发过程中用了豆包 WorkBuddy 辅助，具体做了什么、自己又改了哪些，见 `AI_USAGE.md`。
