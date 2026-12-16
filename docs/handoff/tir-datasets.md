---
updated: "2026-12-16"
timezone: "Asia/Shanghai"
---

# 带温度信息的 TIR 数据集出处与实测核查记录

本文件记录候选热红外（TIR）数据集的一手出处、数据形态、宣称信息，以及在 `P800-kunlun:/data/cwg/code-base/data/` 实际下载或核查官方源码后的文件级实测结论。

热信息分级口径：
- **L1（标定绝对温度）**：像素直接存储 °C / K、线性温标（如 centi-Kelvin）、或内嵌完整可逆辐射标定参数（FLIR FFF Planck、DJI APP3/4/5 R-JPEG、Sakuma-Hattori、场景全局定标边界或相机官方 `Raw2Celsius`）。
- **L2（未标定 14/16-bit 原始辐射计数）**：无 AGC 压缩，保留单次采集内的线性相对温差，但缺少绝对温标标定系数或存在跨架次零点漂移。
- **L3（派生热特征或标量温度）**：经时序变换（TSR/PCT/PPT）或归一化至 `[0, 1]` 的特征图，或仅提供逐帧标量温度/1D 热电偶而无逐像素 2D 温度场。
- **L4（无物理温度）**：8-bit 经 AGC 映射或伪彩渲染的图像/视频，或纯文本问答标注。

## 一、已落盘并完成文件级实测的数据集总表（`P800-kunlun:/data/cwg/code-base/data/`）

### 1. L1：标定绝对温度（核心可用集，共 12 项）

| 数据集 | 远端路径与体积 | 一手出处（作者 / 会议期刊 / 年份） | 相机与分辨率 | 形态 | 实测格式、解码方式与温度范围 | 对物理代码+生成解耦框架的适用性 |
|---|---|---|---|---|---|---|
| **MS²** | `data/MS2/`（217 GB，含 3 段完整 `sync_data` + 全量 `odom` + `proj_depth`） | Shin, Park & Kweon, *Deep Depth Estimation from Thermal Image*, **CVPR 2023**（KAIST） | 双目 FLIR A65C（`256×640` 校正）+ 双目 RGB/NIR + 双 LiDAR + GPS/IMU | **连续视频**（~8.0 Hz；已完整解压白天 10,442 帧 + 傍晚 11,457 帧 + 夜间 7,551 帧，共 **29,450 帧**） | `uint16` PNG（`I;16`，单帧 1,486–2,284 唯一值，无 AGC）；官方 `Raw2Celsius`（`R=380747, B=1428, F=1, O=-88.539`）实测：白天 `10:59` **27.3–66.0 °C**（中位 39.8–47.2 °C）、傍晚 `17:21` **30.9–47.9 °C**（中位 32.8 °C）、夜间 `22:03` **27.4–39.4 °C**（中位 35.0 °C） | **室外车载动态热视频主力基准**：同场景跨昼夜辐射冷却、含双目几何与 LiDAR 深度/位姿，适合动态视角与真实相机外观映射。 |
| **NIST AMBench 2022 (`AMB2022-03`)** | `data/NIST_AMBench_2022/`（525 MB） | Deisenroth, Mekhontsev, Lane et al., NIST **AM-Bench 2022**（DOI `10.18434/mds2-2716`） | 高速凝视热像仪（`640×304` 12-bit）+ 振镜扫描控制 | **高速传热视频**（27 条激光扫描序列：21 条单道 700 帧 + 6 条多道，其中 `X_pad1` 达 **40,001 帧**） | HDF5 内 `/ThermalData/*/Signal` 为 `uint16`（阈值 >100 DL），内嵌 `/Calibration/ThermalCal` Sakuma-Hattori 标定（`a=0.9655, b=197.2, c=4.392e7, R²=0.9988, RMSE=4.92 °C`，`e=1.0` 对应约 **943–1402 °C**），另附 `Pad_XYPT.h5` 逐点激光坐标与功率（`285 W, 960 mm/s, 67 µm`） | **热传导 PDE 正演+红外成像解耦的理想物理基准**：已知精确外加热源 `(X(t), Y(t), P(t))` 与金属材料物性，可直接对比解析/数值传热演化与实测热视频。 |
| **FlowBoiling IR** | `data/FlowBoiling_IR/`（27 GB） | Harsh & Zhu, **IJHMT 2026**（Zenodo `25024853`） | Telops M3K 高速红外（`192×256`）+ Phantom 同步高速可见光（`1280×1600`） | **高速传热视频**（**2000 fps** × 500 帧/段，光面与微柱铜表面介电质流动沸腾） | 原始 `.hcc`（768 B 文件头 + `192×256 uint16` Mode 2 RT 辐射温度模式）+ 同步 `.cine` 可见光 + `file_list.csv` | **毫秒级相变传热高频视频基准**：用于测试强瞬态局部传热动力学与双模态同步对齐。 |
| **IRIS (Singapore)** | `data/IRIS_Singapore/`（93 GB，已完成 `WS_data` + 5 站点全量包，`S16_dataset_4` 续传中） | Lin et al., **Nature Scientific Data 2023**（NUS，DOI `10.1038/s41597-023-02749-0`，Zenodo `7463996`） | FLIR A300（`240×320`，50 mK）+ 气象站 `WS_data.zip` | **低帧率长时序图像**（~10 s 间隔，跨昼夜数月） | FLIR R-JPEG，实测 `FLIR\x00` APP1 FFF 内嵌 `240×320 uint16` 与完整 Planck 参数（`R1=14911.2, B=1396.6, O=-6303, R2=0.0108, E=0.95`）；`2022-10-01` 2,154 帧实测 **24.3–55.1 °C** | **长周期建筑昼夜热惯性基准**：配对气象站辐照/温湿风速，适合验证太阳辐射加热与夜间辐射冷却物理代码。 |
| **FLAME 3 (Sycan Marsh)** | `data/FLAME3/`（7.1 GB） | Hopkins et al., arXiv:2412.02831（2024，Kaggle `brycehopkins/flame-3-computer-vision-subset-sycan-marsh`） | DJI M30T（`512×640` 热 + `3000×4000` 可见光） | **无人机四元组图像**（**738 组**：Fire 622 + No Fire 116） | `Thermal/Celsius TIFF` 为直接 **`512×640 float32` °C**，同步配对 `Thermal/Raw JPG`（渲染热图）、`RGB/Corrected FOV`（`512×640` 对齐可见光）、`RGB/Raw`。实测 Fire `-22.79` / 中位 `10.03` / p99 `231.30` / 最高 **`573.02 °C`**；No Fire `-40.56`–`25.62 °C` | **大动态范围温度场→热像映射基准**：天然包含极高温火源与低温林地，且自带成对“物理 °C 场 + 机内渲染 JPG + 对齐 RGB”。 |
| **TSDN (ThermalGaussian)** | `data/TSDN/`（5.1 GB） | *ThermalGaussian / TSDN*（Google Drive `TSDN.zip`，用户浏览器下载转传） | DJI 测温机（`640×512` R-JPEG）+ RGB + 3D Mesh | **跨时段多视角 3D 场景**（5 个昼夜时刻 `AM00/AM10/PM14/PM18/PM22`，共 **835 张**原始 `*_T.JPG` + 315 张 RGB + `mesh.obj` 331.7 MB + `refined_w2c_gt_pose.txt`） | `raw_data/origin_images/*_T.JPG` 字节级核实含 **DJI APP3（655,360 B = `640×512 uint16`）+ APP4（2,560 B）+ APP5（32,768 B）** 完整 DJI Thermal SDK 块；注意 `train/test/CrossTime/Temperature/*.png` 仅为 8-bit RGBA，真温度须从 `origin_images/*.JPG` 解码 | **3D 几何 + 昼夜演化多视角基准**：自带重建网格、精确相机位姿与 5 时刻辐射真值，直接支撑几何-热演化耦合测试。 |
| **RGBT-Scenes** | `data/RGBT-Scenes/`（5.4 GB，3 压缩包全量解压） | *RGBT-Scenes*（Google Drive 3 包：主包、`extend`、`unaligned`，共 10,132 张图） | FLIR A700（`640×480`）与 FLIR E6xt Wifi（`240×180`） | **多视角配对 RGB-T 图像**（多室内外 3D 场景） | 实测确认保留原始 FLIR R-JPEG（但各包比例不同）：`unaligned`（876 张热图，抽检 10/10 含 `FLIR\x00`，**FLIR A700** 未压缩 `640×480 uint16 RAW` + Planck，样例 **19.36–68.61 °C**，中位 20.15 °C）；`extend`（2,496 张，抽检 6/10 含 `FLIR\x00`，**FLIR E6xt** `240×180` 16-bit 无损 JPEG-LS `ffd8 fff7` + Planck）；主包（2,860 张热图，约半数含 `FLIR\x00`，其余如 `Building` 为 8-bit JPEG） | **多视角 3D 场景补充基准**：优先选用 `unaligned` 全量 FLIR A700 场景及 `extend` 含 `FLIR\x00` 场景，使用前须按字节头过滤。 |
| **HADAR (`Dataset-12`)** | `data/HADAR/`（1.2 GB） | Bao et al., *Heat-assisted detection and ranging*, **Nature 2023**（Purdue） | 54 波段 LWIR 高光谱系统（`720–1250 cm⁻¹`） | **高光谱物理分解立方体**（`800×800×54`） | 纯文本矩阵：`temperature_GT.txt`（`800×800 float64`，**24.75–38.00 °C**）、`material_GT.txt`（7 类材质）、`materials.txt`（28 材质 × 54 波段光谱发射率）、`heat_cube.txt`（54 波段辐射立方体，824 MB） | **发射率与反射解耦理论验证集**：唯一同时给出物理温度 `T`、材质发射率 `e(λ)` 与辐射传输立方体真值的数据。 |
| **ThermEval-D** | `data/ThermEval-D/`（818 MB） | Sustainability Lab（IIT Gandhinagar）, **KDD 2026**（Kaggle `shriayush/thermeval`） | TOPDON TC001 Plus（`256×192`，NETD < 40 mK） | **配对室内外人体/场景图像**（**3,507 对** + SAM/人工标注 CSV） | `Temp_Matrix/Thermal_*.tiff` 为直接 **`256×192 float32` °C**（样例 `Thermal_1.tiff` **22.1–33.5 °C**，中位 26.3 °C），严格配对 `Images/Thermal_*.png` | **低成本消费级热像外观映射集**：成对提供浮点 °C 矩阵与渲染热图，并附带目标分割标注。 |
| **VisTA-SR** | `data/VisTA-SR/`（3.4 GB，12,388 文件全量完成） | Yun et al., **CVPR 2024 Workshop**（UC Davis，HF `heesup/VisTA-SR`） | FLIR One Pro + FLIR Boson / VarioCAM HD（`502×512`）+ RGB | **高低分热图 + RGB 三元组**（2,605 训练 + 653 验证） | `IR_HIGH` / `IR_LOW` 均为 `uint16` LZW 单通道 TIFF，centi-Kelvin（`raw/100 - 273.15`）：`IR_HIGH` **15.1–71.3 °C**（中位 40.2 °C），`IR_LOW` **23.6–60.5 °C**（中位 41.7 °C） | **传感器降质与光学/噪声建模基准**：高低档双热像仪同场配对，可用于建模热像 PSF 与噪声退化。 |
| **ThermoScenes** | `data/ThermoScenes/`（1.9 GB） | Hassan et al., *ThermoNeRF*, **Adv. Eng. Informatics 2025**（EPFL，Zenodo `10835108`） | FLIR One Pro LT（`640×480`） | **多视角 3D 场景**（10 场景，1,100 对 RGB+热图 + COLMAP `transforms.json`） | `thermal/`（注：`raspberrypi/` 子目录拼写为 `thremal/`）为 `uint8` 灰度图，配场景全局 `temperature_bounds.json`（-62.45 至 87.29 °C，量化步长 0.072–0.322 °C），无逐帧 AGC 漂移 | **室内物理实验多视角基准**：含融冰杯、结冰杯、热水壶、树莓派发热板等清晰热传导/相变对象。 |
| **Charlotte-ThermalFace** | `data/Charlotte-ThermalFace/`（1.5 GB） | Ashrafi et al., arXiv:2205（2022，UNCC） | FLIR A7000（`350×465`，16-bit） | **人脸多环境图像**（10,376 帧 `.tiff` + 10,376 帧 `.jpg` + `S1..S10.csv`） | `R*.tiff` 为 `uint16` centi-Kelvin（**21.4–37.6 °C**，中位 25.6 °C，步长 0.01 °C）；CSV 附 73 关键点与距离、湿度（50–60%）、气流、环境温度（20.0–28.5 °C） | **生物体表热成像与环境参数基准**：精度高且含环境温度/距离/气流变量。 |

### 2. L2：未标定 14/16-bit 原始辐射计数（无 AGC，无官方绝对 °C 标定，共 2 项）

| 数据集 | 远端路径与体积 | 出处与传感器 | 实测结论 |
|---|---|---|---|
| **STheReO** | `data/STheReO/`（179 MB，已抽拉 372 帧） | Yun et al., **IROS 2022**（KAIST，HF `RPM-Lab/STheReO`）；FLIR A65 | `kaist_afternoon/Thermal`（190 帧）与 `kaist_evening/Thermal`（182 帧）实测为 `258×640 uint16`（`I;16`，样例 `2783–3984`，1,197 唯一值，无 AGC）；未公开本机 Planck 系数，定级 **L2**（注：其原始计数分布与同机构 `MS²` FLIR A65C 一致）。 |
| **PES2026** | `data/PES2026/`（523 MB，825 张） | Dejan B. et al., 2024–2026（HF `dejanb/pes2026`）；DJI H20T | `512×640 uint16` GeoTIFF，但跨架次零点漂移显著（`s2` 中位 14,515、`s9` 中位 19,706），官方明确声明非绝对温度，定级 **L2**。 |

### 3. L3：派生归一化特征或仅含 1D/标量温度（无 2D 绝对温度场，共 3 项）

| 数据集 | 远端路径与体积 | 实测结论 |
|---|---|---|
| **BoilingBench (`HF` + `Lite`)** | `data/BoilingBench_HF/`（28 GB）+ `data/BoilingBench_Lite/`（39 GB，含全部 7 条赛道） | 赛道 1–4 与 6 为高速可见光 `.mp4`、声学 `.npy`/`.wfs` 与 **1D 热电偶时序**（`.npz`/`.lvm`，°C，如 67.5–232.7 °C）；赛道 5 为可见光气泡标注；赛道 7（`Immersion_IR`）为 **渲染 IR `.mp4` + 逐帧最高温 `.csv`（°C）+ 4 路热电偶 `.lvm`**，未公开原 `.seq` 2D 温度场。 |
| **CFRP Step-Heating NDT** | `data/CFRP_StepHeating/`（2.7 GB，36 `.tiff` + 36 掩码） | 实测为 `480×640×30 float32`，数值经 min-max 归一化至 `[0.0, 1.0]`，不可逆推原始 °C。 |
| **BAM Long Pulse Thermography** | `data/BAM_LongPulse_Docs/`（8.0 MB 说明 PDF） | 核查官方 12 页 PDF：`dataset_raw.h5` 存储归一化 `float32` 序列而非绝对 °C，因此未下载 96.4 GiB 主包。 |

### 4. L4：实测无物理温度 / 已排雷（共 5 项）

| 数据集 | 核查状态与实测排雷结论 |
|---|---|
| **ThermoHands** | 已下载 `ThermoHands_Auxiliary.zip`（11 GB，8 序列 11,680 帧热图 + RGB/Depth），实测 `thermal/*.png` 为 `512×640×3 uint8 RGB`（0–255），无伴随温度矩阵；主包不再继续拉取。 |
| **TI-NSD (`Thermal3D-GS`)** | 已下载完整首场景 `apples/`（234 MB，279 帧 + COLMAP 目录），实测 `input/`（`480×720×3 uint8`）与 `images/`（`473×710×3 uint8`）均无 `FLIR`、`APP3` 及 `EXIF` 头，无温度附表。 |
| **HandGestures Thermal Video** | 已全量下载实测全部 29,687 帧（212 MB），全为 `120×160×3 uint8` 普通 JPEG，无辐射头。 |
| **SpeakingFaces** | 核查官方源码 `extract_images_from_videos.m`（`VideoReader(.avi)` 转 8-bit PNG），不含绝对温度，已跳过 2.14 TB 仓库。 |
| **HF `mobiiin/WildFire_VQA`** | 仓库仅含 8 个 VQA JSON 文件，无热红外图像或 TIFF。 |
| **其他常见 8-bit 视觉基准** | FLIR ADAS v1/v2（未标定无 Planck）、LLVIP、M3FD、KAIST Multispectral、TNO、MFNet、LasHeR、RGBT234、IRVAL、Thermal-IM 均不含绝对物理温度标度。 |

## 二、需人工填表 / 登录 / 浏览器下载的候选数据源

以下数据因官方鉴权、机构表单或网站反爬限制，无法由远端无头脚本直接拉取，已留存官方入口供按需补充：
- **HADAR 其余 11 个主场景（Purdue SharePoint）**：https://purdue0-my.sharepoint.com/:f:/g/personal/sjape_purdue_edu/Enhca6JZUlNOm5BEIDnj7N0B_jNzZB0eE7ha_fCJtkDPgA?e=GIBcFL （`Dataset-12` 已完成）。
- **ViViD++（KAIST，需 `.edu` 表单）**：https://forms.gle/o1boKS4LL6jzCR137
- **MIT Pool Boiling（Mendeley `10.17632/kxhfd34jnb.1`，直连返回 HTTP 403）**：https://data.mendeley.com/datasets/kxhfd34jnb/1
- **FLAME 3 其余多火场全量包（IEEE DataPort）**：https://ieee-dataport.org/open-access/flame-3-radiometric-thermal-uav-imagery-wildfire-management （Sycan Marsh 四元组 738 组已通过 Kaggle 完整落盘）。
- **ECOSTRESS（NASA Earthdata Login，地表温度 K + 5 波段发射率）**：https://urs.earthdata.nasa.gov/

## 三、远端同步与后台队列收尾状态（2026-12-16 20:15）

- 已完成全部重点下载队列：`tir-kaggle-dl`（`ThermEval-D` + `FLAME 3`）、`tir-hfmirror-dl`（`STheReO` + `BoilingBench-7`）、`tir-direct-new`（`NIST AMBench 2022` + `BoilingBench_Lite`）。
- `tir-ms2-dl`：已完成 3 段完整昼/傍晚/夜 `sync_data`（29,450 帧 L1 双目热视频）解压，正收尾解压 `proj_depth`（因本地代理 `127.0.0.1:22082` 于 18:01 停止监听，后续未下完分包保留原 `.tar.bz2` 待代理恢复后可按需断点补全）。
- `tir-extra-dl`：`IRIS_Singapore` 已完成 `WS_data.zip` + 5 个完整站点包（78 GB），`S16_dataset_4.zip` 持续直连断点续传中（14.45 / 18.4 GB）。
