---
updated: "2026-12-15"
timezone: "Asia/Shanghai"
---

# 带温度信息的 TIR 数据集出处与实测核查记录

本文件记录调研范围内候选热红外（TIR）数据集的一手出处、数据形态、宣称的辐射/温度信息，以及在 `P800-kunlun:/data/cwg/code-base/data/` 实际下载后的文件级核查结论。

核查口径严格区分四类实际热信息：
1. **标定温度矩阵（°C / K）**：像素直接存储浮点摄氏度/开尔文、线性温标（如 `TemperatureLinear`）或内嵌完整 Planck 标定参数的辐射文件（如 FLIR R-JPEG）。
2. **公式可换算的 14/16-bit 原始辐射计数**：无 AGC 压缩，且官方提供确定性 Planck/线性换算参数（表观辐射温度）。
3. **未标定 14/16-bit 原始计数或派生热特征**：仅保留相对辐射或经时序变换（TSR/PCT/PPT）后的特征图，不可直接还原绝对温度。
4. **8-bit 相对灰度/伪彩视频或图像（或仅文本标注）**：不含逐像素物理温度信息。

## 一、候选数据集一手出处总表

| 数据集 | 论文 / 作者 / 年份与发表处 | 一手链接 / DOI | 相机与传感器 | 形态（视频 / 图像） | 宣称的热信息 | 远端下载状态 |
|---|---|---|---|---|---|---|
| **ThermoScenes** | Hassan et al., *ThermoNeRF: Multimodal Neural Radiance Fields for Thermal Novel View Synthesis*, arXiv:2403.12154 / *Adv. Eng. Informatics* 2025（EPFL） | Zenodo `10.5281/zenodo.10835108`；GitHub `Schindler-EPFL-Lab/thermo-nerf` | FLIR One Pro LT（配对 RGB + LWIR） | 多视角静态场景序列（16 场景：8 建筑 + 8 日常物体） | 逐像素绝对温度（°C，-20 至 120 °C，±3 °C） | 已加入下载队列（781 MB） |
| **HandGestures Thermal Video** | Cenkeramaddi & Yeduri, *Thermal Video Dataset of Hand Gestures*, 2023（UiA） | Zenodo `10.5281/zenodo.10393655` | FLIR Lepton 辐射相机 | 短时手势热视频（3 个 zip，83.7 MB） | 手部皮肤热视频 / 温度矩阵（待实测核查位深与温度） | 已加入下载队列（83.7 MB） |
| **PES2026** | Dejan B. et al., *PES2026 — UAV Thermal Imagery for Buried-Object Anomaly Detection*, 2024–2026（Belgrade, CC-BY-4.0） | Hugging Face `dejanb/pes2026` | DJI Zenmuse H20T（640×512） | 无人机航拍图像（825 张）+ 摄影测量航高/RTK | 16-bit 辐射热 `.tif`（待实测核查是否含 °C / 原始计数） | 已加入下载队列（518 MB） |
| **VisTA-SR** | Yun et al., *VisTA-SR: Improving the Accuracy and Resolution of Low-Cost Thermal Imaging Cameras for Agriculture*, CVPR 2024 Workshop（UC Davis） | Hugging Face `heesup/VisTA-SR`；arXiv:2405.19413；GitHub `heesup/VisTA-SR` | FLIR One Pro（160×120）配 FLIR Boson / VarioCAM HD（640×512 / 1024×768）+ RGB | 农田配对多模态图像三元组（12,388 文件） | 配对低/高分辨率辐射 `.tiff`（待实测核查 dtype 与温标） | 已加入下载队列（3.25 GiB） |
| **CFRP Step-Heating NDT** | Pedrayes, Venegas & Usamentiaga, *Dataset for semantic segmentation in NDT with step-heating thermography for CFRP laminates*, Univ. of Oviedo | Zenodo `10.5281/zenodo.5426793` | 红外热像仪（640×480，原 1000 帧加热–冷却） | 36 组 30 通道多波段特征图（源自主热成像视频） | 经 TSR/PCT/PPT 等处理的 30 通道特征（待实测核查是否含原始温度） | 已加入下载队列（1.32 GiB） |
| **IRIS（Singapore）** | Lin et al., *District-scale surface temperatures generated from high-resolution longitudinal thermal infrared images*, *Nature Scientific Data* 10, 859 (2023)（NUS） | DOI `10.1038/s41597-023-02749-0`；Zenodo `10.5281/zenodo.7463996`（186.7 GB） | FLIR A300（320×240，16-bit，NETD 50 mK） | 固定机位长时序（约 10 s 间隔，136.6 万帧）+ 气象站数据 | 标定城区地表温度（°C / K，FLIR JPEG 提取） | 仅下载气象站 `WS_data.zip`（75 MB）并远程抽样 3 张图像核查格式 |
| **BoilingBench-Multimodal Lite** | NED³ Lab（Univ. of Arkansas）, *BoilingBench-Multimodal Lite* | Zenodo `10.5281/zenodo.22131859` | 高速可见光 + 红外热像仪 | 沸腾相变多模态时序/视频 | 表面重建温度场与热流密度（待按体积核查） | 已加入下载队列（≤ 4 GiB 全量，否则抽样） |
| **FlowBoiling IR** | Harsh & Zhu, *Resolving heat transfer on micropillar surface during dielectric flow boiling using synchronized infrared and high-speed imaging*, *IJHMT* 2026 | Zenodo `10.5281/zenodo.25024853`（27.5 GiB） | 同步高速可见光 + 红外测温相机 | 微柱表面流动沸腾高速视频 | 表面瞬态温度场与传热测量 | 仅先下载 `README.txt` 核查格式（主包 27.5 GiB 待确认） |
| **BAM Long Pulse Thermography** | Averin, Hirsch & Lecompagnon（BAM 德国联邦材料研究所）, 2026 | Zenodo `10.5281/zenodo.18916291`（96.4 GiB） | Taris（微测热计）+ ImageIR 8820 双相机 | 7 组核废料桶主动长脉冲加热–冷却视频序列 | 归一化热序列、PCA/PPT/ICA 与亚表面缺陷掩码 | 仅先下载 `Dataset_description.pdf`（8 MB）核查格式（主包 96.4 GiB 待确认） |
| **DED 316L Melt Pool** | VUB / 316L 定向能量沉积熔池热异常数据集 | Zenodo `10.5281/zenodo.10409569`（40.1 GiB） | 高光谱 / 近红外熔池相机 | 增材制造熔池序列 `.tif` + 工艺 CSV | 熔池热特征与过热/欠热标签 | 暂未拉取（40.1 GiB，按需下载） |
| **MS²** | Shin, Park & Kweon, *Deep Depth Estimation from Thermal Image*, CVPR 2023（KAIST） | GitHub `UkcheolShin/MS2-MultiSpectralStereoDataset`；项目页 Google Sites | 双目 FLIR A65C（640×512，16-bit）+ RGB/NIR/LiDAR | 车载连续多传感器驾驶视频（昼/夜/雨） | **已核实官方代码**：`utils/utils.py` 用 FLIR A65C 默认 Planck 参数（`R=380747, B=1428, F=1, O=-88.539`）由 16-bit raw 换算近似摄氏度 | 托管在 Google Sites/Drive，暂未批量拉取 |
| **ViViD++ / STheReO** | Lee et al., *IEEE RA-L* 2022；Yun et al., *IROS* 2022（KAIST） | ViViD++ / STheReO 项目页 | FLIR A65（640×512，14/16-bit） | 手持/车载连续视频（SLAM/里程计） | 14/16-bit 无 AGC 原始/线性辐射视频（各序列是否开 `TLinear` 需单帧验证） | 暂未拉取 |
| **HADAR** | Bao et al., *Heat-assisted detection and ranging*, *Nature* 2023（Purdue） | GitHub `FanglinBao/HADAR`（OneDrive 托管） | LWIR 立体高光谱成像系统 | 高光谱热立方体序列（合成 1080×1920×54；实拍 260×1500×49） | 极少数同时解耦**温度、发射率与纹理**的高光谱热物理数据 | OneDrive 托管，暂未拉取 |
| **ThermEval-D** | Sustainability Lab（IIT Gandhinagar）, *ThermEval*, KDD 2026 | GitHub `sustainability-lab/thermeval`（仅网站）；数据在 Kaggle `shriayush/thermeval` | TOPDON TC001 Plus（256×192，NETD < 40 mK） | 室内外图像（1000+ 张）+ VQA | `.tiff` + 逐像素摄氏度 `Temp_Matrix`（-20 至 550 °C，±1 °C） | Kaggle 需凭据，未下载 |
| **FLAME 3 & WildFire_VQA** | Hopkins et al., arXiv:2412.02831（2024）；Habibpour et al., arXiv:2604.20190（2026） | FLAME 3 在 Kaggle；HF `mobiiin/WildFire_VQA` | DJI M30T / Mavic 2 EA | 无人机野火图像四元组 | FLAME 3 含单波段浮点 °C 辐射 TIFF；**已核实 HF `mobiiin/WildFire_VQA` 仅含 8 个 JSON 问答文件，不含任何热图** | HF 仓库无图像已排除；FLAME 3 需 Kaggle 凭据 |
| **Charlotte-ThermalFace** | Ashrafi, Azarbayjani & Tabkhi, arXiv:2205.xxxxx（2022，UNCC） | 原 GitHub 已 404；数据托管在 Google Drive 公开文件夹 | FLIR A7000（640×480） | 人脸图像（约 10,376 帧，10 受试者 × 多距离/室温） | 原始 16-bit `TemperatureLinear` + 气温、湿度、风速、物距元数据 | Google Drive，暂未拉取 |
| **DMR-IR** | Silva et al., *J. Med. Imaging Health Inform.* 2014 | DMR-IR / 医学热成像镜像 | FLIR 医用热像仪 | 静态/动态乳腺热图 | 逐像素浮点摄氏度温度矩阵文本 | 暂未拉取 |
| **NIST AM-Bench** | NIST Additive Manufacturing Benchmark | NIST 官方数据门户 | 高速红外 / 双色测温 | 增材制造熔池瞬态传热视频 | 标定绝对辐射温度场，面向传热 PDE 数值验证 | 暂未拉取 |
| **NASA ECOSTRESS / Landsat 8–9** | NASA JPL / USGS | NASA LP DAAC / USGS EarthExplorer / GEE | 星载 5 波段 TIR（70 m）/ TIRS（100 m→30 m） | 全球多时相地表遥感影像 | 绝对开尔文地表温度；ECOSTRESS 另含 5 波段物理发射率 | 需按研究区裁剪获取，暂未拉取 |

## 二、已核实不含物理温度的常见视觉数据集（排雷记录）

- **FLIR ADAS v1 / v2**：14-bit TIFF 为非测温车载配置下的未标定原始计数，无逐帧 Planck 标定与环境参数，不可直接换算绝对温度。
- **LLVIP、M3FD、KAIST Multispectral、TNO、MFNet、LasHeR、RGBT234、IRVAL（`.avi`）、Thermal-IM（`.mp4`）**：均为 8-bit 经 AGC 映射或有损压缩的相对灰度图像/视频，丢失物理温度标度。
- **Hugging Face `mobiiin/WildFire_VQA`**：经文件清单核查，仓库内仅存 8 个 VQA JSON 文件（共 207 MB），不含辐射热 TIFF 图像本体。

## 三、远端实测核查结果（`P800-kunlun:/data/cwg/code-base/data/`）

> 下载任务 `tmux: tir-data-dl` 正在执行，核查完成后由 `code/inspect_tir.py` 输出实测结果并回填本节。
