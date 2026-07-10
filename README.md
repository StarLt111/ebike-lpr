```md
# 电动车车牌识别程序


!https://img.shields.io/badge/Python-3.x-blue
!https://img.shields.io/badge/OpenCV-4.x-green
!https://img.shields.io/badge/OCR-PaddleOCR-orange

基于 **OpenCV + PaddleOCR** 的电动车车牌自动识别系统，覆盖"图像预处理 → 车牌定位 → 透视矫正 → OCR"完整链路，在轻微雨 / 雪 / 雾干扰下仍可稳定提取车牌号。

---

## 📑 目录

- #项目概述
- #系统架构
- #项目结构
- #快速开始
- #参数说明
- #技术细节
- #输出说明
- #依赖环境
- #注意事项
- #示例结果
- #后续改进
- #参考文献

---

## 项目概述

| 环节 | 做什么 |
|---|---|
| 图像预处理 | 去噪、灰度化、自适应二值化、形态学操作 |
| 车牌定位 | Canny 边缘 + 轮廓筛选（宽高比 / 面积） |
| 图像矫正 | 透视变换，输出 1400×900 |
| 字符识别 | PaddleOCR（`lang='en'`，带方向检测） |

技术栈：**Python · OpenCV · NumPy · PaddleOCR**

---

## 系统架构

### 核心类：`ImagePreprocessor`

| 方法 | 职责 |
|---|---|
| `denoise_image()` | 四选一去噪（gaussian / median / bilateral / nlmeans） |
| `gray_converter()` | BGR → Gray |
| `binarize_image()` | 自适应阈值二值化 |
| `morph_image()` | 开 / 闭运算，核大小可调 |
| `locate_license_plate()` | 返回车牌 ROI + 四点 box |
| `perspective_transformation()` | 透视矫正 |
| `recognize_with_paddleocr()` | OCR 识别 + 结果过滤 |

---

## 项目结构

```text
.
├── main.py                 # 主流程入口
├── output/                 # 各阶段中间结果（自动生成）
│   ├── denoise_*.jpg
│   ├── gray_*.jpg
│   ├── binarize_*.jpg
│   ├── morph_*.jpg
│   ├── cut_*.jpg
│   └── change_*.jpg
└── README.md
```

---

### 主流程（Mermaid）

```mermaid
flowchart LR
    A[输入原图] --> B[去噪]
    B --> C[灰度化]
    C --> D[自适应二值化]
    D --> E[形态学操作]
    E --> F[车牌定位]
    F --> G[透视矫正]
    G --> H[PaddleOCR]
    H --> I[输出车牌号 + 置信度]
```

> 💡 伪代码原稿（LaTeX `algorithmic`）已转为上图流程；如需对照原稿见 `report.tex`。

---

## 参数说明

### 去噪方法怎么选？

| 方法 | 适用场景 | 代价 |
|---|---|---|
| `gaussian` | 一般高斯噪声 | 边缘略糊 |
| `median` | 椒盐噪声 | —— |
| `bilateral` | **默认推荐**，保边缘 | 稍慢 |
| `nlmeans` | 强噪声、追求质量 | 最慢 |

### 形态学核 `size`

- 偏小 → 去噪不彻底
- 偏大 → 字符粘连（**建议 8–12**）

---

## 技术细节

### 车牌定位

1. Canny 边缘检测
2. `findContours` + 最小外接矩形
3. 筛选条件：
   - 宽高比 **1.5 – 3**
   - 面积 **> 30000 px²**
4. 凸包验证四边形

### 透视矫正

- 自动判长边方向（水平 / 垂直）
- `cv2.getPerspectiveTransform`
- 输出固定 **1400 × 900**

### OCR 配置

```python
PaddleOCR(
    use_textline_orientation=True,  # 方向检测
    lang='en'                       # 车牌字符用英数模型即可
)
```

---

## 输出说明

`./output/` 下按前缀区分阶段：

| 前缀 | 含义 |
|---|---|
| `denoise_` | 去噪 |
| `gray_` | 灰度 |
| `binarize_` | 二值 |
| `morph_` | 形态学 |
| `cut_` | 定位裁剪 |
| `change_` | 透视矫正后 |

---

## 依赖环境

```txt
opencv-python>=4.8
numpy
paddlepaddle          # CPU 版即可
paddleocr>=2.7
matplotlib            # 可选，可视化用
```

> ⚠️ Paddle 系安装较慢，建议先装 `paddlepaddle` 再装 `paddleocr`，避免拉错版本。

---

## 注意事项

- 车牌占画面比例不要太小的图（< 100×30 区域识别率会掉）
- 强光反光 / 严重倾斜 → 透视矫正仍会歪，建议拍的时候稍微正对
- 雾天测试过可用，但**浓雾 + 运动模糊**叠加会翻车，属已知局限

---

## 示例结果

系统在轻微雨雪雾干扰下仍可识别：

| 样本 | 识别结果 | 置信度 |
|---|---|---|
| 图 1 | PV1611 | 1.00 |
| 图 2 | DH1671 | 0.96 |
| 图 3 | A37612 | 0.94 |
| 图 4 | GZ7025 | 1.00 |
| 图 5 | 740939 | 1.00 |
| 图 6 | GV5063 | 1.00 |

<details>
<summary>🖼️ 点击查看处理前后对比</summary>

| 处理前 | 处理后（矫正 + OCR 区域） |
|---|---|
| !222.png | !111.png |

</details>

---

## 后续改进

- [ ] **多车牌支持**：当前单 ROI，扩展 `locate_*` 返回 list
- [ ] **OCR 后校验**：车牌号正则（如粤 A·xxxxx）过滤误识
- [ ] **端侧部署**：Paddle Lite 迁到 Android / 树莓派
- [ ] **YOLO 替换定位**：当前靠轮廓+宽高比，复杂背景容易漏，可换检测模型

---

## 参考文献

1. B 站．电动车车牌识别实战教程．https://bilibili.com
2. 51CTO．OpenCV 车牌识别与透视变换矫正．https://51cto.com

---