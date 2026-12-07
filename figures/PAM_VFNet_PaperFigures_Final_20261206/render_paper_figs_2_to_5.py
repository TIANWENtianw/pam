import csv, sys, warnings
from pathlib import Path
import numpy as np
from scipy.ndimage import uniform_filter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Rectangle

R12 = Path('/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round12_x8_FinalBlindTest_20261204')
R14 = Path('/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round14_ThesisFinalPack_20261204')
R161 = Path('/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round16_1_LowLRStage2_x8_20261206')
OUT = Path('/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_PaperFigures_Final_20261206')
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(R161 / 'source'))
sys.path.insert(1, str(R14 / 'source'))
sys.path.insert(2, str(R12 / 'source'))
import figures16
from score14 import x4_arrays
from protocol14 import load_hq
from skimage.metrics import structural_similarity as ssim_fn

figures16.layout.style('cn')
plt.rcParams['axes.unicode_minus'] = False

def psnr_val(pred, hq):
    mse = float(np.mean((pred.astype(np.float64) - hq.astype(np.float64)) ** 2))
    return 99.0 if mse < 1e-12 else 10.0 * np.log10(1.0 / mse)

def ssim_val(pred, hq):
    return float(ssim_fn(hq.astype(np.float64), pred.astype(np.float64), data_range=1.0))

def load_x8_stack(domain, model_type, group_key):
    if model_type == 'r16':
        base = R161 / 'blind'
        parts = []
        for sh in range(4):
            z = np.load(base / f'shard{sh}' / domain / f'{group_key}_s12345.npz')
            parts.append((z['indices'], z['predictions']))
    elif model_type == 'r12_pred':
        base = R12 / 'blind'
        parts = []
        for sh in range(4):
            fname = f'{group_key}_s0.npz' if group_key == 'Bilinear_x8' else f'{group_key}_s12345.npz'
            z = np.load(base / f'shard{sh}' / domain / fname)
            parts.append((z['indices'], z['predictions']))
    elif model_type == 'r12_ir':
        base = R12 / 'blind'
        parts = []
        for sh in range(4):
            z = np.load(base / f'shard{sh}' / domain / 'IR_SDE_722k_x8_s777.npz')
            parts.append((z['indices'], z['dc']))
    n = sum(len(ix) for ix, _ in parts)
    arr = np.empty((n, 256, 256), dtype=np.float32)
    for ix, pr in parts:
        arr[ix] = pr
    return arr

def load_x8_hq(domain):
    return np.load(R161 / 'blind' / f'{domain}_hq.npy').astype(np.float32)

def pick_hq_roi_and_line(hq, size=96):
    gx = np.abs(np.diff(hq, axis=1, prepend=hq[:, :1]))
    gy = np.abs(np.diff(hq, axis=0, prepend=hq[:1, :]))
    energy = (gx + gy) * (hq > 0.08)
    score = uniform_filter(energy, size=size, mode='constant')
    h, w = hq.shape
    half = size // 2
    sub = score[half:h - half, half:w - half]
    iy, ix = np.unravel_index(np.argmax(sub), sub.shape)
    y0, x0 = int(iy), int(ix)
    crop = hq[y0:y0 + size, x0:x0 + size]
    best_x, best_s = size // 2, -1.0
    for cx in range(int(size * 0.2), int(size * 0.8)):
        col = crop[8:-8, cx]
        s = float(np.sum(np.abs(np.diff(col)))) * float(col.max() - col.min())
        if s > best_s:
            best_s, best_x = s, cx
    return y0, x0, best_x

def render_sota_plate(out_stem, suptitle, subtitle, rows_spec, col_headers, highlight_col=3):
    n_cases = len(rows_spec)
    fig_h = 3.55 * n_cases + 1.40
    fig = plt.figure(figsize=(16.2, fig_h), dpi=300)
    fig.suptitle(suptitle, fontsize=12.6, fontweight='bold', color='#0F172A', y=0.985)
    fig.text(0.5, 0.952 if n_cases == 3 else 0.960, subtitle, ha='center', fontsize=8.6, color='#475569')

    top_y = 0.912 if n_cases == 3 else 0.928
    bot_y = 0.042
    outer = GridSpec(n_cases, 1, figure=fig, top=top_y, bottom=bot_y, left=0.055, right=0.985, hspace=0.24)

    prof_styles = [
        ('#64748B', ':',  1.2, col_headers[0]),
        ('#16A34A', '--', 1.3, col_headers[1]),
        ('#7C3AED', '-.', 1.3, col_headers[2]),
        ('#DC2626', '-',  2.0, col_headers[3]),
        ('#111827', '-',  1.6, col_headers[4]),
    ]

    for c_idx, spec in enumerate(rows_spec):
        case_title = spec['title']
        imgs = spec['imgs']
        hq = imgs[-1]
        y0, x0, cut_x = pick_hq_roi_and_line(hq, 96)
        vmax = max(float(np.percentile(hq, 99.6)), 0.25)
        errs = [np.abs(im[y0:y0+96, x0:x0+96] - hq[y0:y0+96, x0:x0+96]) for im in imgs[:-1]]
        emax = max(float(np.percentile(np.concatenate([e.ravel() for e in errs]), 99.2)), 0.12)

        gs = outer[c_idx].subgridspec(3, 6, width_ratios=[1, 1, 1, 1, 1, 2.05], wspace=0.07, hspace=0.08)
        row_tags = ['全图\n256×256', '96×96\n局部放大', '局部绝对\n误差 |Δ|']
        for j in range(5):
            im = imgs[j]
            crop = im[y0:y0+96, x0:x0+96]
            err = np.abs(crop - hq[y0:y0+96, x0:x0+96])
            is_ours = (j == highlight_col)

            ax0 = fig.add_subplot(gs[0, j])
            ax0.imshow(np.clip(im, 0, vmax), cmap='hot', vmin=0, vmax=vmax, interpolation='nearest')
            ax0.add_patch(Rectangle((x0, y0), 96, 96, fill=False, edgecolor='#06B6D4', lw=1.1))
            ax0.set_xticks([]); ax0.set_yticks([])
            for sp in ax0.spines.values():
                sp.set_visible(True); sp.set_edgecolor('#DC2626' if is_ours else '#CBD5E1'); sp.set_linewidth(1.8 if is_ours else 0.6)
            if c_idx == 0:
                ax0.set_title(col_headers[j], fontsize=9.1, fontweight='bold' if is_ours else 'normal',
                              color='#991B1B' if is_ours else '#0F172A', pad=6)
            if j == 0:
                ax0.set_ylabel(f'{case_title}\n{row_tags[0]}', fontsize=7.9, fontweight='bold', color='#1E293B', labelpad=5)

            ax1 = fig.add_subplot(gs[1, j])
            ax1.imshow(np.clip(crop, 0, vmax), cmap='hot', vmin=0, vmax=vmax, interpolation='nearest')
            if j == 4:
                ax1.plot([cut_x, cut_x], [8, 88], color='#22C55E', ls='--', lw=1.3)
            ax1.set_xticks([]); ax1.set_yticks([])
            for sp in ax1.spines.values():
                sp.set_visible(True); sp.set_edgecolor('#DC2626' if is_ours else '#CBD5E1'); sp.set_linewidth(1.8 if is_ours else 0.6)
            if j == 0:
                ax1.set_ylabel(row_tags[1], fontsize=7.5, color='#475569', labelpad=5)

            ax2 = fig.add_subplot(gs[2, j])
            if j < 4:
                ax2.imshow(np.clip(err, 0, emax), cmap='magma', vmin=0, vmax=emax, interpolation='nearest')
                pv, sv = psnr_val(im, hq), ssim_val(im, hq)
                ax2.set_xlabel(f'PSNR {pv:.2f} | SSIM {sv:.3f}', fontsize=7.1,
                               fontweight='bold' if is_ours else 'normal',
                               color='#991B1B' if is_ours else '#334155', labelpad=3)
            else:
                ax2.imshow(np.zeros_like(err), cmap='magma', vmin=0, vmax=emax)
                ax2.text(48, 48, '参考真值\n零误差基准', ha='center', va='center', fontsize=7.5, color='#E2E8F0')
                ax2.set_xlabel('HQ 基准 (1.000)', fontsize=7.1, color='#475569', labelpad=3)
            ax2.set_xticks([]); ax2.set_yticks([])
            for sp in ax2.spines.values():
                sp.set_visible(True); sp.set_edgecolor('#DC2626' if is_ours else '#CBD5E1'); sp.set_linewidth(1.8 if is_ours else 0.6)
            if j == 0:
                ax2.set_ylabel(row_tags[2], fontsize=7.5, color='#475569', labelpad=5)

        axp = fig.add_subplot(gs[:, 5])
        hq_line = hq[y0 + 8:y0 + 88, x0 + cut_x]
        norm_v = max(float(hq_line.max()), 1e-4)
        xs = np.arange(len(hq_line))
        for j in range(5):
            line = imgs[j][y0 + 8:y0 + 88, x0 + cut_x] / norm_v
            col, ls, lw, lab = prof_styles[j]
            axp.plot(xs, line, color=col, ls=ls, lw=lw, label=lab, zorder=5 if j in (3, 4) else 3)
        axp.set_xlim(0, len(hq_line) - 1)
        axp.set_ylim(-0.04, 1.18)
        axp.grid(True, linestyle='--', alpha=0.28, color='#94A3B8')
        axp.set_ylabel('归一化强度', fontsize=7.6, color='#334155')
        axp.tick_params(labelsize=7.3)
        if c_idx == 0:
            axp.set_title('1D 微血管光强剖面线（沿 HQ 绿虚线）', fontsize=8.9, fontweight='bold', color='#0F172A', pad=6)
        if c_idx == n_cases - 1:
            axp.set_xlabel('沿剖面距离（像素）', fontsize=7.8, color='#334155')
        axp.legend(loc='upper right', fontsize=6.4, ncol=2, frameon=True, facecolor='#FFFFFF', edgecolor='#E2E8F0', framealpha=0.88)

    fig.savefig(OUT / f'{out_stem}.png', dpi=300)
    fig.savefig(OUT / f'{out_stem}.pdf')
    plt.close(fig)
    print('SAVED', out_stem, flush=True)

with warnings.catch_warnings():
    warnings.filterwarnings('error', message='Glyph .*missing from font')

    # Figure 2: x4 SOTA (Duke #5, #179 + Lab #4, #5)
    from protocol14 import LINEAR as X4_LIN, FD as X4_FD, DC as X4_DC
    _, _, x4_duke_hq = load_hq('duke')
    _, _, x4_lab_hq = load_hq('lab')
    x4_duke = x4_arrays('duke')[2]
    x4_lab = x4_arrays('lab')[2]
    print('X4_KEYS:', list(x4_duke.keys()), flush=True)

    rows_fig2 = [
        {'title': 'Duke #5\n(公开集)',  'imgs': [x4_duke[X4_LIN, 0][5],   x4_duke[X4_FD, 12345][5],   x4_duke[X4_DC, 777][5],   x4_duke['R2_Comp', 12345][5],   x4_duke_hq[5]]},
        {'title': 'Duke #179\n(公开集)','imgs': [x4_duke[X4_LIN, 0][179], x4_duke[X4_FD, 12345][179], x4_duke[X4_DC, 777][179], x4_duke['R2_Comp', 12345][179], x4_duke_hq[179]]},
        {'title': 'Lab #4\n(活体皮层)', 'imgs': [x4_lab[X4_LIN, 0][4],    x4_lab[X4_FD, 12345][4],    x4_lab[X4_DC, 777][4],    x4_lab['R2_Comp', 12345][4],    x4_lab_hq[4]]},
        {'title': 'Lab #5\n(活体皮层)', 'imgs': [x4_lab[X4_LIN, 0][5],    x4_lab[X4_FD, 12345][5],    x4_lab[X4_DC, 777][5],    x4_lab['R2_Comp', 12345][5],    x4_lab_hq[5]]},
    ]
    render_sota_plate(
        'Fig2_X4_SOTA_Comparison',
        '图 2  ×4 稀疏采样（6.25% 采样率）双域外部 SOTA 横向对比（Duke 公开集 + 自研小鼠皮层活体）',
        '全盲测统计均值 — Duke 500：PAM-VFNet PSNR 31.27 dB / SSIM 0.8977（超 FD-UNet +0.63 dB、超 IR-SDE +2.07 dB）；Lab 24：34.98 dB / 0.9253（超 FD-UNet +1.73 dB、超 IR-SDE +2.99 dB）',
        rows_fig2,
        ['双线性插值 ×4', 'FD-UNet (2020) ×4', 'IR-SDE ×4 + 硬DC', 'PAM-VFNet ×4 (本文)', 'HQ (参考真值)']
    )

    # Figure 3: x8 Duke SOTA (Duke #5, #179, #88)
    d_hq  = load_x8_hq('duke')
    d_lin = load_x8_stack('duke', 'r12_pred', 'Bilinear_x8')
    d_fd  = load_x8_stack('duke', 'r12_pred', 'V11_FDUNet_Orig2020_x8')
    d_ir  = load_x8_stack('duke', 'r12_ir',   'IR_SDE_722k_x8')
    d_a   = load_x8_stack('duke', 'r16', 'A')
    d_ab  = load_x8_stack('duke', 'r16', 'A+B')
    d_ac  = load_x8_stack('duke', 'r16', 'A+C')
    d_abc = load_x8_stack('duke', 'r16', 'A+B+C')

    rows_fig3 = [
        {'title': 'Duke #5',   'imgs': [d_lin[5],   d_fd[5],   d_ir[5],   d_abc[5],   d_hq[5]]},
        {'title': 'Duke #179', 'imgs': [d_lin[179], d_fd[179], d_ir[179], d_abc[179], d_hq[179]]},
        {'title': 'Duke #88',  'imgs': [d_lin[88],  d_fd[88],  d_ir[88],  d_abc[88],  d_hq[88]]},
    ]
    render_sota_plate(
        'Fig3_X8_Duke_SOTA_Comparison',
        '图 3  ×8 极端稀疏采样（1.56% 采样率）Duke 公开封存测试集横向对比（代表性密集毛细血管案例）',
        'Duke 500 封存盲测均值（35 独立来源）：PAM-VFNet PSNR 25.68 dB / SSIM 0.7192 / 双线分离 40.06% / 假骨架 4.10 / 观测误差 0.000000 / 56.67 ms（较 IR-SDE 快 74×）',
        rows_fig3,
        ['双线性插值 ×8', 'FD-UNet (2020) ×8', 'IR-SDE (722k) ×8 + 硬DC', 'PAM-VFNet ×8 (本文)', 'HQ (参考真值)']
    )

    # Figure 4: x8 Lab SOTA (Lab #8, #18, #20)
    l_hq  = load_x8_hq('lab')
    l_lin = load_x8_stack('lab', 'r12_pred', 'Bilinear_x8')
    l_fd  = load_x8_stack('lab', 'r12_pred', 'V11_FDUNet_Orig2020_x8')
    l_ir  = load_x8_stack('lab', 'r12_ir',   'IR_SDE_722k_x8')
    l_abc = load_x8_stack('lab', 'r16', 'A+B+C')

    rows_fig4 = [
        {'title': 'Lab #8\n(视场 03)',  'imgs': [l_lin[8],  l_fd[8],  l_ir[8],  l_abc[8],  l_hq[8]]},
        {'title': 'Lab #18\n(视场 04)', 'imgs': [l_lin[18], l_fd[18], l_ir[18], l_abc[18], l_hq[18]]},
        {'title': 'Lab #20\n(视场 04)', 'imgs': [l_lin[20], l_fd[20], l_ir[20], l_abc[20], l_hq[20]]},
    ]
    render_sota_plate(
        'Fig4_X8_Lab_SOTA_Comparison',
        '图 4  ×8 极端稀疏采样（1.56% 采样率）自研小鼠皮层活体封存测试集横向对比（跨设备泛化验证）',
        '自研 Lab 24 封存盲测均值（3 独立视场）：PAM-VFNet PSNR 26.64 dB / SSIM 0.7612 / 2 px 对比 25.81% / 假骨架 5.07（全场最低）/ 观测误差 0.000000',
        rows_fig4,
        ['双线性插值 ×8', 'FD-UNet (2020) ×8', 'IR-SDE (722k) ×8 + 硬DC', 'PAM-VFNet ×8 (本文)', 'HQ (参考真值)']
    )

    # Figure 5: Combined 3-Part Ablation Panel (Table + Interaction + Visuals)
    with (R161 / 'tables' / 'table4_3_v16_factorial.csv').open(encoding='utf-8-sig', newline='') as f:
        fac = list(csv.DictReader(f))
    duke_means = {r['group']: r for r in fac if r['domain'] == 'duke' and r['kind'] == 'mean'}
    duke_deltas = {r['display']: r for r in fac if r['domain'] == 'duke' and r['kind'] == 'net delta'}

    def stars(p_str):
        if not p_str: return ''
        p = float(p_str)
        if p < 1e-3: return '★★★'
        if p < 1e-2: return '★★'
        if p < 5e-2: return '★'
        return ''

    def fmt_v(r, k, pct=False, dec=2):
        sc = 100.0 if pct else 1.0
        return f'{float(r[k])*sc:.{dec}f} ± {float(r[k+"_sd"])*sc:.{dec}f}'

    def fmt_d(r, k, ref, pct=False, dec=2):
        sc = 100.0 if pct else 1.0
        return f'{float(r[k])*sc:+.{dec}f} {stars(r.get(f"{k}_holm_vs_{ref}", ""))}'.strip()

    fig = plt.figure(figsize=(16.5, 16.5), dpi=300)
    fig.suptitle('图 5  ×8 稀疏采样下 PAM-VFNet 严格正交消融实验综合分析（Duke 封存测试集，500 张图像，35 个独立来源）',
                 fontsize=13.0, fontweight='bold', color='#0F172A', y=0.988)

    gs_main = GridSpec(3, 1, figure=fig, height_ratios=[1.12, 0.70, 1.40], top=0.955, bottom=0.025, left=0.038, right=0.985, hspace=0.22)

    # Panel (a): Three-line table
    axt = fig.add_subplot(gs_main[0])
    axt.set_xlim(0, 100); axt.set_ylim(0, 100); axt.axis('off')
    axt.text(0.4, 99.0, '(a) 严格控制变量 2×2 正交模块消融三线表与来源级 Holm 显著性检验（6 项正向指标 × 4 条路径 = 24/24 全正）',
             fontsize=10.3, fontweight='bold', color='#0F172A', va='top')

    mean_rows = [
        ('PAM-VFNet-Base（基准底座）', '—', '—', duke_means['A'], False),
        ('Base + S2 密行交错采样', '✓', '—', duke_means['A+B'], False),
        ('Base + MDSA 与跨倍率蒸馏', '—', '✓', duke_means['A+C'], False),
        ('PAM-VFNet（本文完整方法）', '✓', '✓', duke_means['A+B+C'], True),
    ]
    delta_rows = [
        ('加入 S2 采样净增量（基准 → +S2）', 'A+B − A', 'A'),
        ('加入 MDSA 与蒸馏净增量（基准 → +MDSA/蒸馏）', 'A+C − A', 'A'),
        ('加入 MDSA 与蒸馏净增量（+S2 → 完整方法）', 'A+B+C − A+B', 'A+B'),
        ('加入 S2 采样净增量（+MDSA/蒸馏 → 完整方法）', 'A+B+C − A+C', 'A+C'),
    ]
    xs = [0.8, 27.6, 35.6, 45.6, 55.0, 64.0, 73.0, 81.8, 90.6, 99.0]
    hdrs = ['模型配置', 'S2 采样', 'MDSA+蒸馏', 'PSNR (dB) ↑', 'SSIM ↑', '细线保持 (%) ↑', '双线分离 (%) ↑', '2 px 对比 (%) ↑', '方向命中 (%) ↑', '假骨架 (/1k) ↓']
    axt.plot([0.3, 99.7], [90.2, 90.2], color='#111827', lw=1.5)
    for j, (x, h) in enumerate(zip(xs, hdrs)):
        ha = 'left' if j == 0 else ('center' if j in (1, 2) else 'right')
        axt.text(x, 85.0, h, fontsize=8.8, fontweight='bold', color='#111827', ha=ha, va='center')
    axt.plot([0.3, 99.7], [80.0, 80.0], color='#111827', lw=0.8)

    axt.add_patch(Rectangle((0.3, 48.2), 99.4, 7.0, facecolor='#EFF6FF', edgecolor='none', zorder=0))
    for y, (lab, bc, cc, r, bold) in zip([73.8, 66.4, 59.0, 51.6], mean_rows):
        vs = [fmt_v(r, 'psnr', False, 2), fmt_v(r, 'ssim', False, 4), fmt_v(r, 'intact_retained', True, 2),
              fmt_v(r, 'pair_separated', True, 2), fmt_v(r, 'contrast_2_ratio', True, 2),
              fmt_v(r, 'direction_hit', True, 2), fmt_v(r, 'unsupported_skeleton_per_1k', False, 2)]
        axt.text(xs[0], y, lab, fontsize=8.8, fontweight='bold' if bold else 'normal', color='#1E3A8A' if bold else '#0F172A', ha='left', va='center')
        axt.text(xs[1], y, bc, fontsize=10.0, fontweight='bold' if bc=='✓' else 'normal', color='#1D4ED8' if bc=='✓' else '#9CA3AF', ha='center', va='center')
        axt.text(xs[2], y, cc, fontsize=10.0, fontweight='bold' if cc=='✓' else 'normal', color='#B91C1C' if cc=='✓' else '#9CA3AF', ha='center', va='center')
        for k, v in enumerate(vs):
            axt.text(xs[3+k], y, v, fontsize=8.7, fontweight='bold' if (bold and k<6) else 'normal',
                     color='#1E3A8A' if (bold and k<6) else '#111827', ha='right', va='center')

    axt.plot([0.3, 99.7], [46.0, 46.0], color='#475569', lw=0.7)
    for idx, (y, (lab, dkey, ref)) in enumerate(zip([39.6, 32.6, 25.6, 18.6], delta_rows)):
        if idx % 2 == 1:
            axt.add_patch(Rectangle((0.3, y - 3.3), 99.4, 6.6, facecolor='#F8FAFC', edgecolor='none', zorder=0))
        r = duke_deltas[dkey]
        vs = [fmt_d(r, 'psnr', ref, False, 3), fmt_d(r, 'ssim', ref, False, 4), fmt_d(r, 'intact_retained', ref, True, 2),
              fmt_d(r, 'pair_separated', ref, True, 2), fmt_d(r, 'contrast_2_ratio', ref, True, 2),
              fmt_d(r, 'direction_hit', ref, True, 2), fmt_d(r, 'unsupported_skeleton_per_1k', ref, False, 2)]
        axt.text(xs[0], y, lab, fontsize=8.5, color='#1F2937', ha='left', va='center')
        for k, v in enumerate(vs):
            good = (k < 6 and v.startswith('+')) or (k == 6 and v.startswith('-'))
            axt.text(xs[3+k], y, v, fontsize=8.5, fontweight='bold' if ('★★★' in v and k<6) else 'normal',
                     color='#065F46' if good else '#4B5563', ha='right', va='center')
    axt.plot([0.3, 99.7], [13.5, 13.5], color='#111827', lw=1.5)
    axt.text(0.5, 9.0, '注：全部配置严格共享 1,024 采样点、5 通道物理归一化 NAFNet 底座、硬 DC（最大观测误差 = 0.000000）与纯 L1 双阶段训练调度；星号为 35 独立来源 49 项 Holm 校正（★ p<0.05，★★ p<0.01，★★★ p<0.001）。',
             fontsize=7.9, color='#475569', va='top')

    # Panel (b): 6-Panel Interaction Chart
    gs_b = gs_main[1].subgridspec(1, 6, wspace=0.35)
    fig.text(0.038, 0.594, '(b) 2×2 正交模块协同交互效应（蓝线：无 MDSA 与蒸馏；红线：加入 MDSA 与跨倍率蒸馏；6 项指标全部呈正协同发散）',
             fontsize=10.3, fontweight='bold', color='#0F172A')
    specs_b = [
        ('psnr', 'PSNR (dB)', False, 2),
        ('ssim', 'SSIM', False, 4),
        ('intact_retained', '细线保持率 (%)', True, 1),
        ('pair_separated', '双线分离率 (%)', True, 1),
        ('contrast_2_ratio', '2 px 对比 (%)', True, 1),
        ('direction_hit', '位置走向命中 (%)', True, 1),
    ]
    for j, (k, title, pct, dec) in enumerate(specs_b):
        ax = fig.add_subplot(gs_b[0, j])
        sc = 100.0 if pct else 1.0
        y00, e00 = float(duke_means['A'][k])*sc, float(duke_means['A'][k+'_sd'])*sc
        y10, e10 = float(duke_means['A+B'][k])*sc, float(duke_means['A+B'][k+'_sd'])*sc
        y01, e01 = float(duke_means['A+C'][k])*sc, float(duke_means['A+C'][k+'_sd'])*sc
        y11, e11 = float(duke_means['A+B+C'][k])*sc, float(duke_means['A+B+C'][k+'_sd'])*sc
        ax.errorbar([0, 1], [y00, y10], yerr=[e00, e10], fmt='-o', color='#2563EB', lw=1.9, ms=5.0, capsize=3.0)
        ax.errorbar([0, 1], [y01, y11], yerr=[e01, e11], fmt='-s', color='#DC2626', lw=2.1, ms=5.4, capsize=3.0)
        span = max(y11 - y00, 1e-6)
        ax.set_ylim(y00 - 0.18*span, y11 + 0.30*span)
        ax.set_xlim(-0.25, 1.28)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(['规则 8×8\n(基准)', 'S2 交错\n(+S2)'], fontsize=7.8)
        ax.set_title(title, fontsize=9.1, fontweight='bold', pad=6, color='#111827')
        ax.grid(axis='y', ls='--', alpha=0.32, color='#94A3B8')
        ax.tick_params(labelsize=7.5)
        st = stars(duke_deltas['A+B+C − A+B'].get(f'{k}_holm_vs_A+B', ''))
        ax.annotate(f'{y11:.{dec}f}{st}', xy=(1, y11), xytext=(0.90, y11 + 0.10*span),
                    ha='center', va='bottom', fontsize=7.7, fontweight='bold', color='#991B1B')

    # Panel (c): Visual Ablation Progression on Duke #5 & Duke #179
    fig.text(0.038, 0.376, '(c) 典型微血管局部消融递进可视化（上：96×96 血管细节放大；下：局部绝对误差热图，颜色越暗误差越小）',
             fontsize=10.3, fontweight='bold', color='#0F172A')
    gs_c = gs_main[2].subgridspec(2, 1, hspace=0.22)
    abl_headers = ['PAM-VFNet-Base\n(基准底座)', 'Base + S2\n密行交错采样', 'Base + MDSA\n与跨倍率蒸馏', 'PAM-VFNet\n(本文完整方法)', 'HQ\n(参考真值)']
    abl_cases = [
        ('Duke #5',   [d_a[5],   d_ab[5],   d_ac[5],   d_abc[5],   d_hq[5]]),
        ('Duke #179', [d_a[179], d_ab[179], d_ac[179], d_abc[179], d_hq[179]]),
    ]
    for ci, (cname, cimgs) in enumerate(abl_cases):
        hq = cimgs[-1]
        y0, x0, _ = pick_hq_roi_and_line(hq, 96)
        vmax = max(float(np.percentile(hq, 99.6)), 0.25)
        errs = [np.abs(im[y0:y0+96, x0:x0+96] - hq[y0:y0+96, x0:x0+96]) for im in cimgs[:-1]]
        emax = max(float(np.percentile(np.concatenate([e.ravel() for e in errs]), 99.2)), 0.12)
        sub = gs_c[ci].subgridspec(2, 5, wspace=0.07, hspace=0.08)
        for j in range(5):
            im = cimgs[j]
            crop = im[y0:y0+96, x0:x0+96]
            err = np.abs(crop - hq[y0:y0+96, x0:x0+96])
            is_ours = (j == 3)
            ax1 = fig.add_subplot(sub[0, j])
            ax1.imshow(np.clip(crop, 0, vmax), cmap='hot', vmin=0, vmax=vmax, interpolation='nearest')
            ax1.set_xticks([]); ax1.set_yticks([])
            for sp in ax1.spines.values():
                sp.set_visible(True); sp.set_edgecolor('#DC2626' if is_ours else '#CBD5E1'); sp.set_linewidth(1.8 if is_ours else 0.6)
            if ci == 0:
                ax1.set_title(abl_headers[j], fontsize=8.8, fontweight='bold' if is_ours else 'normal',
                              color='#991B1B' if is_ours else '#0F172A', pad=5)
            if j == 0:
                ax1.set_ylabel(f'{cname}\n96×96 细节', fontsize=8.0, fontweight='bold', color='#1E293B', labelpad=5)

            ax2 = fig.add_subplot(sub[1, j])
            if j < 4:
                ax2.imshow(np.clip(err, 0, emax), cmap='magma', vmin=0, vmax=emax, interpolation='nearest')
                pv, sv = psnr_val(im, hq), ssim_val(im, hq)
                ax2.set_xlabel(f'PSNR {pv:.2f} | SSIM {sv:.3f}', fontsize=7.4,
                               fontweight='bold' if is_ours else 'normal',
                               color='#991B1B' if is_ours else '#334155', labelpad=3)
            else:
                ax2.imshow(np.zeros_like(err), cmap='magma', vmin=0, vmax=emax)
                ax2.text(48, 48, '参考真值\n零误差基准', ha='center', va='center', fontsize=7.6, color='#E2E8F0')
                ax2.set_xlabel('HQ 基准 (1.000)', fontsize=7.4, color='#475569', labelpad=3)
            ax2.set_xticks([]); ax2.set_yticks([])
            for sp in ax2.spines.values():
                sp.set_visible(True); sp.set_edgecolor('#DC2626' if is_ours else '#CBD5E1'); sp.set_linewidth(1.8 if is_ours else 0.6)
            if j == 0:
                ax2.set_ylabel('局部误差 |Δ|', fontsize=7.6, color='#475569', labelpad=5)

    fig.savefig(OUT / 'Fig5_Ablation_Combined_PaperPanel.png', dpi=300)
    fig.savefig(OUT / 'Fig5_Ablation_Combined_PaperPanel.pdf')
    plt.close(fig)
    print('SAVED Fig5_Ablation_Combined_PaperPanel', flush=True)

print('ALL_PAPER_FIGS_2_TO_5_DONE', flush=True)
