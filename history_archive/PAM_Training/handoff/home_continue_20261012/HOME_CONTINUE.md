最新最终复核（2026-10-12T20:02:13.566823+08:00，香港时间）：672预测对与201批次记录独立复算一致，两噪声固定9已看完。数值失败，阶段关闭，未追加训练。最终报告：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012/final_review/20k细化最终复核与主线收敛.md。

# 在家里Codex接续PAM

更新：2026-10-12T18:17:54.376252+08:00（新加坡时间）。服务器是权威来源，本地Excel及ZIP是下载时快照。

服务器10.26.37.52，用户momi，SSH密码另行交互提供；文件中不含密码。服务器Python为`/data1/tw/xishu/.venv/bin/python`。
主交接：`/data1/tw/xishu/PAM_Training/handoff/PAM_CONTINUE_HERE.md`；状态：`/data1/tw/xishu/PAM_Training/handoff/CURRENT_STATE.json`；最新结果表：`/data1/tw/xishu/PAM_Training/handoff/home_continue_20261012/RESULTS.md`、RESULTS.csv及RESULTS.json。
当前run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012`。控制器PID1242435、worker PID1242470是启动记录，接续时核对命令，不能仅按PID操作。
当前快照：{"state": "complete_waiting_cpu_and_visual_review", "step": 20000, "total_new_updates": 20013, "pid": 1242470, "updated_unix": 1791800230.721444}。评估子状态：{"state": "evaluating", "step": 20000, "draw": 888, "evaluated_pairs": 84, "total_pairs": 84, "pid": 1242470, "updated_unix": 1791800227.7371926}。
进度独立检查到20000步/201记录点；有限日志、采样摘要和冻结哈希一致。
下一步：20k数值门槛未通过。停止细化训练，补两噪声固定9描述和最终归档，保留全训练direct GT主线。

## 可直接复制给家里Codex

继续我的PAM项目，服务器10.26.37.52，用户momi，密码我另行提供。先读取/data1/tw/xishu/PAM_Training/handoff/PAM_CONTINUE_HERE.md、同目录CURRENT_STATE.json，以及home_continue_20261012/RESULTS.md。核查当前20k修正器的实时状态和一次性报告任务，禁止重复启动。若已完成，完成独立数值与777/888各自固定9视觉复核，写最终报告、更新结果表和交接。按冻结门槛分支处理；不扩大现有预算，不追加种子或长跑；封存500及源MAP不访问。只使用空闲GPU2/3，只安排服务器任务，不设置本地自动化或通知。所有证据在服务器，无需办公室电脑路径。

## 只读检查与完成后复核

```bash
cd /data1/tw/xishu/PAM_Training
R=runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012
cat "$R/launch_status.json" "$R/status.json" "$R/corrector_seed23456/status.json"
tail -n 8 "$R/worker.log"
cat "$R/server_review/independent_numeric_review.json" 2>/dev/null
cat handoff/home_continue_20261012/server_report_status.json 2>/dev/null
ps -p 1242435,1242470 -o pid,ppid,etime,args
nvidia-smi -i 2,3 --query-gpu=index,memory.used,utilization.gpu --format=csv
```

原训练控制器已安排CPU self_check。另一个服务器一次性报告任务仅等待本控制器结束后刷新JSON/CSV/Markdown和交接，再退出；不增加更新、种子、通知或定时循环。其PID及状态见server_report_receipt.json/server_report_status.json。若需要手工刷新结果，可执行`/data1/tw/xishu/PAM_Training/handoff/home_continue_20261012/refresh_report.py`（不加--watch），此操作零训练更新，不重启训练。不要重复启动--watch。

完整协议与旧锚点证据索引：`/data1/tw/xishu/PAM_Training/handoff/PAM_PROTOCOL_DETAILS_20261012.md`。这是历史详细协议，实时以当前run为准。
10k锚点最终报告：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor10k_confirm_seed23456_v1_20261012/codex_review_20261012/10k确认最终复核与20k分支.md`。
完成后读取8个eval JSON与CPU server_review；下载终点predictions_20000_777/888.npz和固定9目录即可，不必下载巨大断点或2040缓存。固定9统一灰度[0,1]、误差[0,0.2]，检查严重伪桥接、广泛亮伪影、塌缩，并记录弱细支遗漏和密集区融合。

数值未通过则停止细化，仍可完成固定9描述归档。数值通过也必须完成两噪声视觉；全部通过后独立seed34567的10k+20k配对确认需明确授权新增预算，当前不自动启动。最终500及封存源MAP仍封存。
