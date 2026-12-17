---
updated: "2026-12-17"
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
| **MS²** | `data/MS2/`（已完结 **8/20** 段 `sync_data`，压缩包 154 GB + 解压 + 全量 `odom`） | Shin, Park & Kweon, *Deep Depth Estimation from Thermal Image*, **CVPR 2023**（KAIST） | 双目 FLIR A65C（`256×640` 校正）+ 双目 RGB/NIR + 双 LiDAR + GPS/IMU | **连续视频**（~8.0 Hz；已完整解压 `2021-08-06` 白昼/傍晚 7 段 + `2021-08-13` 夜间 1 段，共 **74,078 帧**） | `uint16` PNG（`I;16`，单帧 1,486–2,284 唯一值，无 AGC）；官方 `Raw2Celsius`（`R=380747, B=1428, F=1, O=-88.539`）实测：白天 `10:59` **27.3–66.0 °C**（中位 39.8–47.2 °C）、傍晚 `17:21` **30.9–47.9 °C**（中位 32.8 °C）、夜间 `22:03` **27.4–39.4 °C**（中位 35.0 °C） | **渲染器训练主力（受限于车载道路域）**：同场景跨昼夜演化、自带双目几何与 LiDAR 深度/位姿；其余 12 段（含雨天）待代理恢复后可补全。 |
| **NIST AMBench 2022 (`AMB2022-03`)** | `data/NIST_AMBench_2022/`（525 MB） | Deisenroth, Mekhontsev, Lane et al., NIST **AM-Bench 2022**（DOI `10.18434/mds2-2716`） | 高速凝视热像仪（`640×304` 12-bit）+ 振镜扫描控制（无可见光） | **高速传热视频**（实拍；27 条激光扫描序列：21 条单道 700 帧 + 6 条多道，其中 `X_pad1` 达 **40,001 帧**） | HDF5 内 `/ThermalData/*/Signal` 为 `uint16`（阈值 >100 DL），内嵌 `/Calibration/ThermalCal` Sakuma-Hattori 标定（`a=0.9655, b=197.2, c=4.392e7, R²=0.9988, RMSE=4.92 °C`，`e=1.0` 对应约 **943–1402 °C**），另附 `Pad_XYPT.h5` 逐点激光坐标与功率（`285 W, 960 mm/s, 67 µm`） | **代码层热传导 PDE 定量验证基准（不适用于通用日常渲染器训练）**：已知精确外加热源与实拍标定温度；若设立独立工业热加工子任务，可用于“热场 → 含蒸气羽流真实热像”。 |
| **FlowBoiling IR** | `data/FlowBoiling_IR/`（27 GB） | Harsh & Zhu, **IJHMT 2026**（Zenodo `25024853`） | Telops M3K 高速红外（`192×256`）+ Phantom 同步高速单色可见光（`1280×1600`） | **高速传热视频**（实拍；**2000 fps** × 500 帧/段，光面 27 段 + 微柱 34 段，含 **20 组**同步 `.cine` + `.hcc`） | 原始 `.hcc`（768 B 文件头 + `192×256 uint16` Mode 2 RT 辐射温度模式）+ 同步无压缩 16-bit `.cine` 可见光 + `file_list.csv` | **已移出当前主线（仅作备选垂直工业资料）**：两相沸腾多相流过于复杂，超出轻量可执行代码求解范围，亦不适用于通用日常渲染器训练。 |
| **IRIS (Singapore)** | `data/IRIS_Singapore/`（**183 GiB，11/11 文件全部完成**） | Lin et al., **Nature Scientific Data 2023**（NUS，DOI `10.1038/s41597-023-02749-0`，Zenodo `7463996`） | FLIR A300（`240×320`，50 mK）+ 气象站 `WS_data.zip` | **低帧率长时序图像**（~10 s 间隔，跨昼夜数月） | FLIR R-JPEG，实测 `FLIR\x00` APP1 FFF 内嵌 `240×320 uint16` 与完整 Planck 参数（`R1=14911.2, B=1396.6, O=-6303, R2=0.0108, E=0.95`）；`2022-10-01` 2,154 帧实测 **24.3–55.1 °C** | **长周期建筑昼夜热惯性 case**：配对气象站辐照/温湿风速；因固定机位与低分辨率，仅作慢速热演化验证，不宜作通用运动渲染主力。 |
| **FLAME 3 (Sycan Marsh)** | `data/FLAME3/`（7.1 GB） | Hopkins et al., arXiv:2412.02831（2024，Kaggle `brycehopkins/flame-3-computer-vision-subset-sycan-marsh`） | DJI M30T（`512×640` 热 + `3000×4000` 可见光） | **无人机四元组图像**（**738 组**：Fire 622 + No Fire 116） | `Thermal/Celsius TIFF` 为直接 **`512×640 float32` °C**，同步配对 `Thermal/Raw JPG`（渲染热图）、`RGB/Corrected FOV`（`512×640` 对齐可见光）、`RGB/Raw`。实测 Fire `-22.79` / 中位 `10.03` / p99 `231.30` / 最高 **`573.02 °C`**；No Fire `-40.56`–`25.62 °C` | **大动态范围温度场→热像映射基准**：天然包含极高温火源与低温林地，且自带成对“物理 °C 场 + 机内渲染 JPG + 对齐 RGB”。 |
| **TSDN (ThermalGaussian)** | `data/TSDN/`（5.1 GB） | *ThermalGaussian / TSDN*（Google Drive `TSDN.zip`，用户浏览器下载转传） | DJI 测温机（`640×512` R-JPEG）+ RGB + 3D Mesh | **跨时段多视角 3D 场景**（5 个昼夜时刻 `AM00/AM10/PM14/PM18/PM22`，共 **835 张**原始 `*_T.JPG` + 315 张 RGB + `mesh.obj` 331.7 MB + `refined_w2c_gt_pose.txt`） | `raw_data/origin_images/*_T.JPG` 字节级核实含 **DJI APP3（655,360 B = `640×512 uint16`）+ APP4（2,560 B）+ APP5（32,768 B）** 完整 DJI Thermal SDK 块；注意 `train/test/CrossTime/Temperature/*.png` 仅为 8-bit RGBA，真温度须从 `origin_images/*.JPG` 解码 | **3D 几何 + 昼夜演化多视角基准**：自带重建网格、精确相机位姿与 5 时刻辐射真值，直接支撑几何-热演化耦合测试。 |
| **RGBT-Scenes** | `data/RGBT-Scenes/`（5.4 GB，3 压缩包全量解压） | *RGBT-Scenes*（Google Drive 3 包：主包、`extend`、`unaligned`，共 10,132 张图） | FLIR A700（`640×480`）与 FLIR E6xt Wifi（`240×180`） | **多视角配对 RGB-T 图像**（多室内外 3D 场景） | 实测确认保留原始 FLIR R-JPEG（但各包比例不同）：`unaligned`（876 张热图，抽检 10/10 含 `FLIR\x00`，**FLIR A700** 未压缩 `640×480 uint16 RAW` + Planck，样例 **19.36–68.61 °C**，中位 20.15 °C）；`extend`（2,496 张，抽检 6/10 含 `FLIR\x00`，**FLIR E6xt** `240×180` 16-bit 无损 JPEG-LS `ffd8 fff7` + Planck）；主包（2,860 张热图，约半数含 `FLIR\x00`，其余如 `Building` 为 8-bit JPEG） | **多视角 3D 场景补充基准**：优先选用 `unaligned` 全量 FLIR A700 场景及 `extend` 含 `FLIR\x00` 场景，使用前须按字节头过滤。 |
| **HADAR (`Dataset-12`)** | `data/HADAR/`（1.2 GB） | Bao et al., *Heat-assisted detection and ranging*, **Nature 2023**（Purdue） | 54 波段 LWIR 路径追踪渲染（`720–1250 cm⁻¹`，无 RGB） | **物理合成静态单帧立方体**（`800×800×54`，路径深度 3，spp 2000，**全漫反射**） | 纯文本矩阵：`temperature_GT.txt`（`800×800 float64`，**24.75–38.00 °C**）、`material_GT.txt`（7 类材质）、`materials.txt`（28 材质 × 54 波段光谱发射率）、`heat_cube.txt`（54 波段辐射立方体，824 MB） | **代码层 $(T, e, X)$ 正演表示与辐射公式验证（不可作真实相机质感渲染目标端）**：单波段逆向分解病态；主库前 10 场景为合成（不含镜面反射），仅第 11 场景为 4 帧实拍。 |
| **ThermEval-D** | `data/ThermEval-D/`（818 MB） | Sustainability Lab（IIT Gandhinagar）, **KDD 2026**（Kaggle `shriayush/thermeval`） | TOPDON TC001 Plus（`256×192`，NETD < 40 mK） | **配对室内外人体/场景图像**（**3,507 对** + SAM/人工标注 CSV） | `Temp_Matrix/Thermal_*.tiff` 为直接 **`256×192 float32` °C**（样例 `Thermal_1.tiff` **22.1–33.5 °C**，中位 26.3 °C），严格配对 `Images/Thermal_*.png` | **单帧外观与实例温度映射补充集**：成对提供浮点 °C 矩阵、渲染热图与分割标注（无视频时序）。 |
| **VisTA-SR** | `data/VisTA-SR/`（3.4 GB，12,388 文件全量完成） | Yun et al., **CVPR 2024 Workshop**（UC Davis，HF `heesup/VisTA-SR`） | FLIR One Pro + FLIR Boson / VarioCAM HD（`502×512`）+ RGB | **高低分热图 + RGB 三元组**（2,605 训练 + 653 验证） | `IR_HIGH` / `IR_LOW` 均为 `uint16` LZW 单通道 TIFF，centi-Kelvin（`raw/100 - 273.15`）：`IR_HIGH` **15.1–71.3 °C**（中位 40.2 °C），`IR_LOW` **23.6–60.5 °C**（中位 41.7 °C） | **单帧外观与分辨率对照补充集**：高低档双热像仪同场配对（农田场景单一，无视频时序）。 |
| **ThermoScenes** | `data/ThermoScenes/`（1.9 GB） | Hassan et al., *ThermoNeRF*, **Adv. Eng. Informatics 2025**（EPFL，Zenodo `10835108`） | FLIR One Pro LT（`640×480`） | **多视角 3D 场景**（10 场景，1,100 对 RGB+热图 + COLMAP `transforms.json`） | `thermal/`（注：`raspberrypi/` 子目录拼写为 `thremal/`）为 `uint8` 灰度图，配场景全局 `temperature_bounds.json`（-62.45 至 87.29 °C，量化步长 0.072–0.322 °C），无逐帧 AGC 漂移 | **室内物理实验多视角基准**：含融冰杯、结冰杯、热水壶、树莓派发热板等清晰热传导/相变对象。 |
| **Charlotte-ThermalFace** | `data/Charlotte-ThermalFace/`（1.5 GB） | Ashrafi et al., arXiv:2205（2022，UNCC） | FLIR A7000（`350×465`，16-bit） | **人脸多环境图像**（10,376 帧 `.tiff` + 10,376 帧灰度热图 `.jpg` + `S1..S10.csv`） | `R*.tiff` 为 `uint16` centi-Kelvin（**21.4–37.6 °C**，中位 25.6 °C，步长 0.01 °C）；`N*.jpg` 为灰度热图预览（非 RGB）；CSV 附 73 关键点与距离、湿度（50–60%）、气流、环境温度（20.0–28.5 °C） | **生物体表热成像与环境参数参照**：仅人脸特写，不宜作主训练集。 |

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

## 三、已确认的数据角色边界与远端状态（2026-12-17 13:40）

- **职责分工边界（2026-12-17 确认）**：可执行代码层仅输出像素对齐的**几何与运动**（通用结构前提）及**热物理与辐射演化**（温度场、传热演化与必要时的 $(T, e, X)$ 辐射传输），不在代码层假设未知相机参数、传感器噪声或特定 AGC 曲线；真实红外相机纹理、杂波、噪声与整体明暗对比度交由参考帧与神经渲染层处理。
- **三项工业/高光谱数据定位（2026-12-17 确认）**：
  - `HADAR`：采用其 $(T, e, X)$ 正演表示思想与代码层公式验证；因系合成数据且全漫反射，不作真实相机质感的渲染器训练目标端。
  - `NIST AMBench 2022`：作为代码层热传导 PDE 定量验证基准（不适用于通用日常渲染器训练；若设独立工业热加工子任务，可用于含羽流热像映射）。
  - `FlowBoiling_IR`：移出当前主线，仅作备选垂直工业资料。
- **远端队列状态**：
  - 已完结队列：`tir-kaggle-dl`（`ThermEval-D` + `FLAME 3`）、`tir-hfmirror-dl`（`STheReO` + `BoilingBench-7`）、`tir-direct-new`（`NIST AMBench 2022` + `BoilingBench_Lite`）。
  - `MS²`：已完整下载并解压 **8/20 条 `sync_data`（共 74,078 帧同步 L1 双目热视频**，154 GB 压缩包）及全量 `odom`；因本机代理 `127.0.0.1:7890` 上游访问 Dropbox TLS 握手失败（2026-12-17 02:35 起），其余 12 条待代理恢复后按需续传。
  - `tir-extra-dl`：**已全部完结**（2026-12-17 16:46）；`IRIS_Singapore` 11/11 文件共 **183 GiB** 落盘完毕。当前远端无活跃下载 `tmux` 会话。

## 四、渲染器训练充分性评估与可视化产物（2026-12-17 21:10）

- **充分性结论**：
  - *热物理定量评测与温度守恒监督*：现有 12 项 L1 **基本充分**；主要缺口为**常温/目标尺度（20–120 °C）连续瞬态热扩散与冷却实拍 L1 视频**（公开集普遍缺失），以及 `HADAR` 主库其余 11 个场景。
  - *渲染器（生成模型）训练*：仅靠现有 L1 **不足以训练通用跨场景渲染器**，但**足够基于预训练底座（如 `FLUX.2-klein-4B`）做 LoRA 微调，跑通第一阶段受限域原型**。三个核心局限：(1) 独立场景少，连续 L1 视频集中于 `MS²` 8 条夏季公路（74,078 帧），室内/手持动态 L1 视频为 0；(2) 缺少“粗糙代码代理 → 真实红外”配对，仅靠真值降质易退化为去模糊；(3) 分辨率普遍偏低（`256×192` 至 `256×640`），对弱小目标余量有限。
  - *后续扩展思路（三源混合）*：现有 L1 实拍（温度守恒与评测）+ 可控合成代码配对数据（弥合 Sim-to-Real 域间隙）+ 更广域真实红外数据（如 `MS²` 其余 12 段、`ViViD++`、同盘 `rawIR` 3,697 帧 `1280×1024` RAW/Y 或公开 8-bit 红外集，不强制 L1）。
- **已生成的本地可视化展示页（位于 `code-base/logs/`，未入 Git）**：
  - 全景展示页：`logs/tir_all_datasets.html`（覆盖 9 项常规 L1 + 2 项 L2，含 6 支 H.264 视频与 5 组多样本高清图，存于 `logs/showcase/`）。
  - 专用物理基准专页：`logs/industrial_tir_videos.html`（分两组展示工业高速实拍 `NIST`、`FlowBoiling` 及夜间导航物理合成 `HADAR`，均含原生灰度对照，其中 `FlowBoiling` 含同步 Phantom 可见光 `.cine`）。
  - 静态汇总图：`logs/tir_new_L1_showcase.png`、`logs/tir_corpus_distribution.png`、`logs/tir_raw_vs_vis_L1.png`、`logs/tir_video_other_dist.png`。
