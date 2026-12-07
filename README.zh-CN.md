<div align="center">

# 历史地图纪实视频制作 Skill

**一套通用、支持多语言的 1080p 历史地图纪实视频制作 Agent Skill**

[English](./README.md) | 简体中文

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-标准兼容-d42e24?style=flat-square)](./skills/historical-map-documentary/SKILL.md)
[![输出规格](https://img.shields.io/badge/输出规格-1080p_24fps_H.264-121620?style=flat-square)](#核心能力)
[![视频样例](https://img.shields.io/badge/视频样例-观看成片演示-00a1d6?style=flat-square)](https://www.bilibili.com/video/BV16AkXzgEfr/)
[![License: MIT](https://img.shields.io/badge/License-MIT-e6b85c?style=flat-square)](#开源协议)

<br />

<a href="https://www.bilibili.com/video/BV16AkXzgEfr/">
  <img src="./assets/cover_16x9.jpg" alt="16:9 含 4:3 安全区视频封面展示" width="100%" />
</a>

*点击上方封面即可观看完整 1080p 渲染成片样例：[观看完整视频演示](https://www.bilibili.com/video/BV16AkXzgEfr/)*

</div>

---

## 视觉效果展示

| 全画幅暗调片头 | 区域战局地图与复古铁路 |
| :---: | :---: |
| ![全画幅片头](./assets/title_screen.jpg) | ![区域战局地图](./assets/map_region.jpg) |
| **城防攻城态势与同心脉冲激战圈** | **撤退路线与虚线渡江示意** |
| ![城防攻城图](./assets/map_siege.jpg) | ![撤退渡江图](./assets/map_retreat.jpg) |
| **历史档案重点数据卡** | **16:9 视频封面（含 4:3 安全区）** |
| ![历史档案数据卡](./assets/archive_summary.jpg) | ![视频封面](./assets/cover_16x9.jpg) |

---

## 核心能力

1. **史实脚本与出处管理**
   - 规范 5–7 个时间轴章节结构，整理权威档案图片出处、馆藏编号与随片参考资料文档。
2. **多语言神经网络配音与纪实混音**
   - 批量调用 `edge-tts`（支持中文 `zh-CN-YunjianNeural`、英文 `en-US-AndrewNeural` 等多语种音色），配合程序化背景音乐混音并输出精确到毫秒的 `timeline.json`。
3. **2x 超采样复古羊皮纸战史地图**
   - **严禁画面拉伸**：`1:1` 等比缩放高清底图并无缝延展全画幅羊皮纸背景，消除黑边与截断接缝。
   - 支持半透明红/蓝态势控制区、经典黑白交替复古铁路、Catmull-Rom 平滑推进/撤离箭头、同心脉冲激战圈、磨砂羊皮纸地名胶囊与深红/钴蓝金边双行标注牌。
4. **曜石黑蓝 + 鎏金风格统一 HUD**
   - 全画幅压暗大气片头（上下细金线 + 居中衬线鎏金标题）。
   - 全片统一 `74px` 曜石黑蓝顶栏（朱红竖条、章节名、金边日期胶囊与鲜红进度条）。
   - 右侧玻璃态 HUD 卡片（酒红主题胶囊 + 金边高亮当前阶段）与左下角自适应暗色图例。
   - 底部紧凑黑蓝字幕胶囊，内置**防孤字均衡换行算法**，杜绝行尾孤字。
5. **1080p 封装与自动化校验**
   - 使用 `ffmpeg` 封装 `H.264` 视频、无损复制 `AAC` 音轨与章节元数据，同步生成 UTF-8 `.srt` 字幕，并通过校验脚本自动验证分辨率、章节时间点、音轨哈希与地图动态帧变化。
6. **跨平台封面与发布素材包**
   - 一键输出 `1920×1080`（含 4:3 中央安全区）与 `1440×1080` 两套高清封面，并生成 `00:00` 标准章节时间轴（适配 YouTube 及各大视频平台进度条分段）、多版本标题与史料出处简介。

---

## 安装方式

### 使用 `skills` CLI 一键安装（支持 Antigravity / Claude Code / Codex）

```bash
npx skills add ChensirJ/historical-map-documentary-skill
```

### 手动安装

克隆本仓库后，将 `skills/historical-map-documentary` 复制到对应目录即可：

- **Antigravity 全局安装**：`~/.gemini/config/skills/historical-map-documentary`
- **项目级安装**：`.agents/skills/historical-map-documentary`

---

## 仓库结构

```text
.
├── README.md                                   # 英文版说明文档
├── README.zh-CN.md                             # 简体中文说明文档
├── assets/                                     # 视频与封面渲染效果展示图
└── skills/historical-map-documentary/
    ├── SKILL.md                                # Skill 主流程与六阶段操作指南
    ├── references/
    │   ├── design-system.md                    # 配色表、字体层级、1080p 布局与制图规范
    │   └── thumbnail-and-publishing.md         # 跨平台 16:9/4:3 封面规范与发布清单
    └── scripts/
        ├── generate_tts.py                     # Edge TTS 批量旁白合成脚本
        ├── build_audio.py                      # 旁白与背景音乐混音及时间轴生成脚本
        ├── tactical_map_template.py            # 2x 超采样羊皮纸战术地图渲染模板
        ├── render_video_template.py            # 统一 HUD、均衡字幕与 ffconcat/SRT/章节生成模板
        ├── make_cover_template.py              # 16:9（4:3 安全区）与 4:3 封面生成脚本
        └── verify_video.py                     # 1080p/章节/音轨/动态帧自动化校验脚本
```

## 开源协议

MIT
