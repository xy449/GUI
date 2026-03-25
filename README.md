# GUI.py

本仓库仅包含一个 Python 可视化脚本：`GUI.py`。

## 功能说明

运行后会弹出交互式窗口，主要用于：

- 通过输入起点 (X, Y)、线段长度和角度来“绘制线段”
- 在内嵌的 Matplotlib 画布上显示已绘制的线段
- 沿着绘制的线段生成用于采样的随机/等分点
- 将生成的点导出为 CSV 文件（通过保存对话框选择路径）

## 运行方式

在 `input/` 目录下运行：

```bash
python GUI.py
```

界面操作要点：

- `Set Start Point`：设置起点坐标 (X, Y)
- `Add Line`：添加一条线段（填写 `Length` 和 `Angle`，角度单位为度）
- `Generate Random Points`：沿所有已绘制线段生成采样点
- `Finish Drawing to csv`：把采样点保存为 CSV 文件
- `Clear`：清空当前绘图内容

## 依赖环境

脚本依赖：

- `PyQt5`
- `matplotlib`
- `pandas`
- `numpy`

安装示例：

```bash
pip install PyQt5 matplotlib pandas numpy
```

