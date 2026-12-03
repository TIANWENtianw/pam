# 722k 原始EM100反向轨迹诊断

入口：TRAJECTORY_DIAGNOSTIC_REPORT.md。审核：failure_case_gallery/index.html；fixed26_gallery/index.html。模型/原始数据/旧协议均未修改。

## 数据文件语义

- trajectory_metrics.csv：2352条逐图记录。reverse_state与analytic_hq各6个时刻×168图，final168图，加B0/LQ各84图。所有数值为raw float，不裁剪。t=0仅表示完成原step1之后的终点。
- trajectory_state_summary.csv：4368行，含x_t、解析HQ、噪声预测、被减去的随机增量、终点及B0/LQ的dtype/范围/方差。B_t、sigma_bar、theta、dt、增量方差和原始NPZ定位已附。
- roi/profile/gap_trajectory_results：逐ROI/固定GT线结果；资格失败保留，空白非0误差。原始单峰/双峰规则不变。高噪声/随机状态的interpretation_status禁止作为血管真实性分数。
- seed_consistency.csv：81ROI×13阶段/类型=1053行；含局部响应、峰值、seed差、高频差及GT邻域强度超额。seed_profile_consistency.csv为378条固定GT线×7阶段=2646行，数值“both_measurable”等类别不等于语义A/B/C/D。
- paired_structure_trajectory.csv：两种子在t50/t25/t10/t1/最终均可测的共同子集，123单峰和26双峰；其余失败仍在原始表中。
- standardized_residuals.csv：以真实GT-forward边际标准化的反向状态差，非配对噪声误差。forward_hq_metrics.csv为84图×6时间×8独立GT噪声=4032条逐图指标，不平均预测图。
- candidate_transitions/phenomenon_candidates/stable_intensity_excess_cases是数值复核候选，均非专家真值。trajectory_review_template.csv等待填写，不可自动转为分割GT。
- roi_frequency_distribution.csv和seed_frequency_consistency.csv只描述频带能量/误差及种子高频分布。固定96×96 Hann窗、加权去均值、正交FFT，频带[0,1/16)、[1/16,1/4)、[1/4,sqrt(1/2)] cycles/px；能量单位仍为原强度平方，除窗平方和。主图/主指标不使用这一步处理；不把频谱一致性当血管真实性。
- config_snapshot.yaml采用JSON语法（合法YAML1.2），冻结采样、数据、RNG、指标和解释边界；未修改历史配置。

## 原始浮点轨迹

服务器states/下保存全84、两种子、84个batch NPZ。xt/predicted_noise/noise_increment/analytic_hq形状(2,6,256,256)，times=[100,75,50,25,10,1]；final/gt/lq形状(2,256,256)。float32无量化。cuda_rng_before_initial为16字节CUDA Philox状态；cuda_rng_before_dispersion形状(100,16)，顺序t100…1。

visual_trajectories_777/888.npz为32张Fixed26与ROI来源的并集，包含gt/lq/b0/xt/analytic_hq/final。fixed9_forward_samples.npz为9图×6时间×2个预定MC实现，保留state/epsilon/predicted_noise/analytic_hq以及sample_names/times/mc_indices。GT-forward含GT输入，绝不能部署时当LQ恢复结果。

## 复现

服务器Python环境/data1/tw/xishu/.venv，PyTorch2.6.0+cu124，3090物理GPU2。infer_trajectory.py只允许原722k、Dev84、原EM100；会写本目录派生状态，不会创建优化器。重跑前必须使用另一个新目录，避免覆盖本次证据。本次已完成，交付后不再执行。

evaluate_trajectory.py在服务器读取保存状态，只做CPU评价。analyze_results.py和paired_structure_analysis.py可在已下载本地子集/CSV上整理候选与配对摘要；verify_results.py使用独立公式复核；make_figures.py仅绘图。verify_results的SSIM用显式高斯公式实现，无需本机skimage。

显示：轨迹x_t/解析HQ统一[-1,2]；参考行[0,1]。主ROI图全[-1,2]，不逐图拉伸；剖面曲线保留原始单位且左右seed面板共用y范围。极高噪声反算的窗口饱和比例单独注明。图像最近邻显示不提高实际分辨率；宽度单位px，无微米标定。

已完成CPU/哈希验证，不需要重新进行数据配对审计或训练。19项本轮验证见verification_results.json。原始服务端导出SHA在download_manifest.jsonl；后续CSV仅追加解释/定位列及澄清数值类别命名，未修改指标值，最终交付身份以SHA256SUMS.txt为准。
