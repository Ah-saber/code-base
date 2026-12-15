---
updated: "2026-12-15"
timezone: "Asia/Shanghai"
---

# 带温度信息的 TIR 数据集出处与实测核查记录

本文件记录候选热红外（TIR）数据集的一手出处、数据形态、宣称信息，以及在 `P800-kunlun:/data/cwg/code-base/data/` 实际下载或读取官方源码后的文件级核查结论。

核查口径严格区分四类热信息等级：
- **L1（标定绝对温度）**：像素直接存 °C / K、线性温标（如 centi-Kelvin、`TemperatureLinear`），或附带完整可逆温标边界/Planck 参数。
- **L2（未标定 14/16-bit 原始辐射计数）**：无 AGC 压缩，保留单次拍摄内的线性相对温差，但缺少标定系数或存在跨会话零点漂移，不能直接换算绝对 °C。
- **L3（派生热特征）**：原始热视频经时序变换（TSR、PCT、PPT 等）得到的特征图，不可逆推原始温度。
- **L4（无物理温度）**：8-bit 经 AGC 映射/渲染的灰度或伪彩图像/视频，或仅含文本问答标注。

## 一、一手出处与实测核查总表

| 数据集 | 一手出处（作者 / 论文 / 年份与发表处） | 一手链接 / DOI | 相机与分辨率 | 形态（视频 / 图像） | 核查方式与状态 | 实测热信息等级与具体提供内容 |
|---|---|---|---|---|---|---|
| **VisTA-SR** | Yun et al., *VisTA-SR: Improving the Accuracy and Resolution of Low-Cost Thermal Imaging Cameras for Agriculture*, **CVPR 2024 Workshop**（UC Davis，arXiv:2405.19413） | HF `heesup/VisTA-SR`（3.25 GiB，12,388 文件）；GitHub `heesup/VisTA-SR` | FLIR One Pro（对齐至 502×512）+ FLIR Boson / VarioCAM HD（502×512 / 512×512）+ RGB | **图像**（农田配对低/高分热图 + RGB 三元组） | **已实测 `IR_HIGH` 与 `IR_LOW`**（已下 3,460 文件，后台继续拉全量）+ 核查官方 `calibration.py` | **L1（标定绝对温度）**：`IR_HIGH`（30,741–31,807）与 `IR_LOW`（30,527–32,066）实测均为 `uint16` LZW 压缩单通道 TIFF，按 centi-Kelvin（`raw/100 - 273.15`）对应 32.1–47.5 °C，符合加州夏季田间实测温度；官方 `calibration.py` 另附热电偶标定 Planck 公式。 |
| **ThermoScenes** | Hassan et al., *ThermoNeRF: Multimodal Neural Radiance Fields for Thermal Novel View Synthesis*, **Adv. Eng. Informatics 2025** / arXiv:2403.12154（EPFL） | Zenodo `10.5281/zenodo.10835108`（`ThermoScenes.zip`，782 MB）；GitHub `Schindler-EPFL-Lab/thermo-nerf` | FLIR One Pro LT（配对 RGB + LWIR，640×480） | **多视角图像序列**（Zenodo 实测为 10 场景：`heater_water_cup`、`heater_water_kettle`、`melting_ice_cup`、`freezing_ice_cup`、`raspberrypi`、`double_robot`、`trees`、`exhibition_building`、`buildingA_spring/winter`，每场景约 97–122 视角） | **已全量下载解压并实测文件**（`/data/cwg/code-base/data/ThermoScenes/extracted`） | **L1（场景全局定标 °C，8-bit 量化）**：每场景提供 `transforms.json`（COLMAP 位姿）与 `temperature_bounds.json`（如 `heater_water_cup` 23.81–68.57 °C、`melting_ice_cup` -0.37–25.53 °C、`buildingA_spring` -62.45–19.73 °C），全视角共享固定温标、无逐帧 AGC 漂移，按 `pixel/255*(max-min)+min` 线性还原 °C；局限为 `thermal/` 实际存为 `uint8` 灰度图（JPG/PNG，量化步长约 0.10–0.32 °C），非 16-bit 原始辐射。 |
| **PES2026** | Dejan B. et al., *PES2026 — UAV Thermal Imagery for Buried-Object Anomaly Detection*, 2024–2026（Belgrade，CC-BY-4.0） | HF `dejanb/pes2026`（518 MB，825 张） | DJI Zenmuse H20T（640×512，16-bit GeoTIFF） | **图像**（无人机俯拍 825 张 + RTK / 摄影测量航高 `manifest.csv`） | **已全量下载并实测文件**（`/data/cwg/code-base/data/PES2026`，523 MB） | **L2（未标定 16-bit 原始计数，非绝对温度）**：实测 `uint16`（512×640），不同架次存在显著零点偏移（`s2` 中位 14,515、`s8` 中位 17,346、`s9` 中位 19,706）；官方 README 明确注明 **Pixel values are NOT temperature**，仅单架次内近似线性对应相对温差。 |
| **HandGestures Thermal Video** | Cenkeramaddi & Yeduri, *Thermal Video Dataset of Hand Gestures*, 2023（UiA） | Zenodo `10.5281/zenodo.10393655`（83.7 MB 压缩 / 163 MB 解压） | FLIR Lepton（160×120） | **视频拆帧图像序列**（29,687 张 `.jpg`，按手势类别与 Take 分目录） | **已全量下载并实测文件**（`/data/cwg/code-base/data/HandGestures_ThermalVideo`） | **L4（无物理温度，已排雷）**：实测全为 `120×160×3` 的 **`uint8` RGB 普通 JPEG**（像素 5–255），**不含任何 FLIR FFF 或 Planck 辐射头**，无法还原温度。 |
| **MS²** | Shin, Park & Kweon, *Deep Depth Estimation from Thermal Image*, **CVPR 2023**（KAIST） | GitHub `UkcheolShin/MS2-MultiSpectralStereoDataset`；下载页要求填写 Google Form（`forms.gle/BCxnD1oQeHk6r8xv8`） | 双目 FLIR A65C（640×512，16-bit）+ RGB/NIR/LiDAR | **连续视频**（车载多天气昼/夜/雨驾驶序列） | **已核查官方源码 `utils/utils.py` 与下载页**（需表单申请，未直连下载） | **L1 近似（公式可换算表观温度）**：16-bit 原始 PNG，官方 `utils/utils.py` 给出 FLIR A65C 默认 Planck 换算公式 `Raw2Celsius(Raw)`（`R=380747, B=1428, F=1, O=-88.539`），可由原始计数近似换算逐像素摄氏度（未做逐目标发射率补偿）。 |
| **CFRP Step-Heating NDT** | Pedrayes & Usamentiaga, *Dataset for semantic segmentation in NDT with step-heating thermography for CFRP laminates*, 2021（Univ. of Oviedo） | Zenodo `10.5281/zenodo.5426793`（`CFRP_thermograpy_ss_dataset.zip`，1.35 GB） | 红外热像仪（640×480，原 1000 帧阶跃加热–冷却） | **多通道特征图**（由主动热成像视频派生） | **`tmux: tir-extra-dl` 断点续传中**（已下 241 MB / 1.35 GB） | **预计 L3（派生特征）**：论文说明为经 TSR/PCT/PPT 等处理的 30 通道特征图，是否保留原始温度序列待解压后实测确认。 |
| **IRIS（Singapore）** | Lin et al., *District-scale surface temperatures generated from high-resolution longitudinal thermal infrared images*, **Nature Scientific Data 2023**（NUS） | DOI `10.1038/s41597-023-02749-0`；Zenodo `10.5281/zenodo.7463996`（186.7 GB，11 文件） | FLIR A300（320×240，16-bit，50 mK） | **低帧率长时序图像**（约 10 s 间隔，136.6 万帧，跨数月）+ 气象站 `WS_data.zip`（74.6 MB） | **已排入 `tmux: tir-extra-dl`**（按文件体积从小到大直连拉取全量，先拉 `WS_data.zip` 与最小站点包） | **宣称 L1（标定地表温度 °C / K）**：论文采用 `flirextractor` 从 FLIR JPEG 提取逐像素地表温度；下载首个站点包后即复核 R-JPEG 头。 |
| **FlowBoiling IR** | Harsh & Zhu, *Resolving heat transfer on micropillar surface during dielectric flow boiling...*, **IJHMT 2026** | Zenodo `10.5281/zenodo.25024853`（27.5 GiB，3 文件） | 同步高速可见光 + 红外测温相机 | **高速传热视频**（光面与微柱表面沸腾，2000 fps × 500 帧） | **已排入 `tmux: tir-extra-dl`**（随 `CFRP` 后拉取 `README.txt`、`smooth` 12.2 GiB 与 `pillar` 15.3 GiB） | **宣称 L1（瞬态表面温度场与热流密度）**：原始未处理相机文件，下载后核查具体解码格式。 |
| **BAM Long Pulse Thermography** | Averin, Hirsch & Lecompagnon, *Defect Detection in Nuclear Waste Barrel Cutouts Using Long Pulse Thermography*, **BAM 2026** | Zenodo `10.5281/zenodo.18916291`（96.4 GiB，3 文件） | Taris 微测热计 + ImageIR 8820 双相机 | **主动热成像加热–冷却视频序列**（7 组试件） | `Dataset_description.pdf`（8.3 MB）已下 6.4 MB，待 `tir-data-dl` 续传后核实是否含绝对温度 | **宣称 L1/L3（热序列 + PCA/PPT/ICA + 缺陷掩码）**：待说明 PDF 确认温标格式后再决定是否拉取 96.4 GiB 主包。 |
| **DED 316L Melt Pool** | VUB / 316L 定向能量沉积熔池高光谱热异常数据集 | Zenodo `10.5281/zenodo.10409569`（40.1 GiB，7 文件） | 高光谱 / 近红外熔池相机 | **增材制造熔池序列**（`.tif` + 工艺 CSV） | 已核实总体积 40.1 GiB，优先级低于 LWIR，暂未下载 | 偏近红外/高光谱熔池热特征与过热/欠热异常标签，非长波日常/工业热像。 |
| **HADAR** | Bao et al., *Heat-assisted detection and ranging*, **Nature 2023**（Purdue） | GitHub `FanglinBao/HADAR`；Purdue SharePoint 直链（`Dataset-12.zip`、说明文本及主目录） | LWIR 立体高光谱成像系统（54 波段 `720–1250 cm⁻¹`） | **高光谱热立方体**（`Dataset-12` 800×800×54；主库含 10 合成 + 1 实拍场景） | **已下载解压并实测 `Dataset-12`**（`/data/cwg/code-base/data/HADAR`，1.2 GiB） | **L1（温度 + 54 波段光谱发射率 + 辐射立方体三者解耦真值）**：实测 `temperature_GT.txt` 为 `800×800 float64`（24.75–38.00 °C）、`material_GT.txt` 含 7 类材质、`materials.txt` 含 28 种材质 × 54 波段发射率曲线、`heat_cube.txt` 为 54 波段辐射强度（864 MB）。 |
| **ViViD++ / STheReO** | Lee et al., **IEEE RA-L 2022**；Yun et al., **IROS 2022**（KAIST） | `visibilitydataset.github.io`（需 `.edu` 表单申请）；`sites.google.com/view/rpmsthereo` | FLIR A65（640×512，14/16-bit） | **连续视频**（车载/手持多传感器 SLAM） | 已核查官网入口（ViViD++ 需机构邮箱申请，未下载） | **预计 L1/L2**：同属 KAIST FLIR A65 体系，具体是否含 Planck 参数或 `TLinear` 需单序列抽检。 |
| **ThermEval-D** | Sustainability Lab（IIT Gandhinagar）, *ThermEval*, **KDD 2026** | 仅托管在 Kaggle `shriayush/thermeval`（GitHub `AyushShrivstava/ThermEval_KDD` 仅代码） | TOPDON TC001 Plus（256×192，NETD < 40 mK） | **图像**（1000+ 张室内外人体与场景）+ VQA | **受 Kaggle 鉴权阻断**（服务器无 `kaggle.json`，无法匿名下载） | **宣称 L1（标定 °C）**：`.tiff` + 逐像素摄氏度 `Temp_Matrix`（-20 至 550 °C，±1 °C）。 |
| **FLAME 3 & WildFire_VQA** | Hopkins et al., arXiv:2412.02831（2024）；Habibpour et al., arXiv:2604.20190（2026） | FLAME 3 在 IEEE DataPort（需登录）与 Kaggle；HF `mobiiin/WildFire_VQA` | DJI M30T / Mavic 2 EA | **图像**（无人机野火四元组） | **已核查**：`WildFire_VQA` 仅 8 个 JSON（**无热图**）；FLAME 3 受 IEEE/Kaggle 账号登录阻断 | **FLAME 3 宣称 L1**（浮点 °C 辐射 TIFF，至 500–1000 °C）；**HF `WildFire_VQA` 为 L4（纯 JSON 问答，已排除）**。 |
| **Charlotte-ThermalFace** | Ashrafi, Azarbayjani & Tabkhi, arXiv:2205（2022，UNCC） | Google Drive 公开目录 `1UE4BsRsJBSEyLtcAkMQ_jYIBKwKjwyQc`（`Charlotte-ThermalFace.zip` + `S1..S10.csv`） | FLIR A7000（465×350，16-bit） | **人脸图像**（10,376 帧 `.tiff` + 10,376 帧配对 `.jpg`，10 受试者 × 多距离/室温） | **已全量下载解压并实测文件**（`/data/cwg/code-base/data/Charlotte-ThermalFace`，512 MB） | **L1（标定 16-bit centi-Kelvin 绝对温度）**：实测 `R*.tiff` 为 `350×465 uint16`（如 `R111010.tiff` 数值 29,634–30,916，按 `raw/100 - 273.15` 得 23.19–36.01 °C，精度 0.01 °C）；`S1..S10.csv` 附 73 个面部关键点及 `Distance`、`RH`、`Airflow`、`env-temp`、`Sensation`。 |
| **DMR-IR** | Silva et al., *J. Med. Imaging Health Inform.* 2014 | DMR-IR / 公开医学镜像 | FLIR 医用热像仪 | **医学图像**（静态/动态乳腺热图） | 文献核查，暂未下载 | **宣称 L1**：直接提供逐像素浮点摄氏度温度矩阵文本文件。 |
| **NIST AM-Bench** | NIST Additive Manufacturing Benchmark | NIST 官方数据门户 | 高速红外 / 双色测温 | **高速传热视频**（激光熔池瞬态演化） | 文献核查，暂未下载 | **宣称 L1**：标定绝对辐射温度场，专为传热 PDE 数值验证构建。 |
| **ECOSTRESS / Landsat 8–9** | NASA JPL / USGS | NASA LP DAAC / USGS / Google Earth Engine | 星载 5 波段 TIR（70 m）/ TIRS（100 m→30 m） | **多时相遥感影像**（全球陆表） | 官网核查，暂未下载 | **L1（绝对开尔文 + 发射率）**：ECOSTRESS 同时提供地表温度（K）与 5 波段物理发射率。 |

## 二、已核实不含物理温度的常见视觉数据集（排雷）

- **HandGestures Thermal Video（Zenodo `10393655`）**：已下载实测全部 29,687 帧，均为 `120×160×3` 普通 `uint8` RGB JPEG，无任何辐射元数据，网传“温度矩阵”系误传。
- **Hugging Face `mobiiin/WildFire_VQA`**：已核查仓库全部 10 个文件，仅含 8 个 VQA JSON 问答文件，不含任何辐射热 TIFF。
- **FLIR ADAS v1 / v2**：14-bit TIFF 为非测温车载配置下的未标定原始计数，缺少逐帧 Planck 与环境标定参数，不可换算绝对温度。
- **LLVIP、M3FD、KAIST Multispectral、TNO、MFNet、LasHeR、RGBT234、IRVAL（`.avi`）、Thermal-IM（`.mp4`）**：均为 8-bit 经 AGC 压缩或有损编码视频/图像，不含物理温度标度。

## 三、远端下载与仓库状态记录（`P800-kunlun`）

数据写入 `/data/cwg/code-base/data/`（不入 Git，仅追踪 `.gitkeep`）：
- **已完成并实测（6 个数据集）**：
  - `HADAR` `Dataset-12`（1.2 GiB，已解压至 `data/HADAR/Dataset-12/Fig6_Data/`，**L1 800×800 float64 物理温度 + 7 类材质 + 54 波段发射率与辐射立方体**）。
  - `Charlotte-ThermalFace`（512 MB，10,376 帧 `R*.tiff` + 10,376 帧 `N*.jpg` + `S1..S10.csv`，**L1 16-bit centi-Kelvin 绝对温度 0.01 °C 精度 + 完整环境参数**）。
  - `ThermoScenes`（782 MB 压缩包已完整解压至 `data/ThermoScenes/extracted/ThermoScenes/`，10 场景，**L1 场景定标 °C / 8-bit 量化**）。
  - `PES2026`（523 MB，825 张 16-bit GeoTIFF，**L2 未标定原始计数，非绝对温度**）。
  - `HandGestures_ThermalVideo`（163 MB，29,687 帧，**L4 普通 8-bit RGB JPEG，无温度信息**，已排雷，后续可直接清理释放空间）。
- **后台持续下载中（两个活跃 `tmux` 队列并行）**：
  - `tmux: tir-data-dl`（HF 代理）：`VisTA-SR`（3.25 GiB，已下 5,500+/12,388 文件，1.7 GiB，已实测 `IR_HIGH`/`IR_LOW` 均为 **L1 16-bit centi-Kelvin**），完成后自动拉取 `BoilingBench_Lite` 与说明文档；日志 `/data/cwg/code-base/logs/tir_download.log`。
  - `tmux: tir-extra-dl`（Zenodo 直连，带自动断点续传）：`CFRP_StepHeating`（续传中，1.35 GB）→ `FlowBoiling_IR`（27.5 GiB）→ `IRIS_Singapore`（186.7 GB，从小包到大包）。
- **需人工鉴权/表单（无法匿名直连）**：`ThermEval-D`（Kaggle）、`FLAME 3`（Kaggle / IEEE DataPort）、`MS²`（Google Form `forms.gle/BCxnD1oQeHk6r8xv8`）、`ViViD++`（`.edu` 表单申请）。
