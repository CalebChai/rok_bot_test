# rok_auto_v2 Windows 最小闭环版

这个版本把你原来的单文件测试脚本拆成模块化框架：

- `core/window_locator.py`：查找并激活 BlueStacks 窗口
- `core/capture_dxcam.py`：DXcam 截模拟器客户区
- `core/coordinate_mapper.py`：客户区坐标转 Windows 屏幕坐标
- `core/action_pyautogui.py`：pyautogui 点击、按键、滑动
- `vision/template_matcher.py`：OpenCV 模板匹配
- `vision/recognizer.py`：输出 ScreenState
- `tasks/open_close_test_task.py`：打开微信并关闭微信的最小任务状态机
- `core/global_fsm.py`：全局状态机

## 使用步骤

1. 安装依赖：

```powershell
cd rok_auto_v2
python -m pip install -r requirements.txt
```

2. 放入模板图片：

```text
assets/templates/wechat_icon.png
assets/templates/wechat_inside.png
```

3. 确认 BlueStacks 窗口标题：

默认是：

```text
BlueStacks App Player
```

如果不一样，修改：

```text
config/window.json
```

4. 运行：

```powershell
python main.py
```

## 注意

- 这个版本不使用 ADB。
- 必须保证模拟器窗口在前台，不能被遮挡。
- 如果识别失败，先检查模板是否裁剪正确，再调低 `config/templates.json` 里的 threshold。
- 这是最小闭环框架，不是完整 ROK 自动化任务。
