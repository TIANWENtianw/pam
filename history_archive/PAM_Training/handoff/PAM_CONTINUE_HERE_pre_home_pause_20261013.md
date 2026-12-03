<!-- CONTINUATION_CURRENT -->
最新审核检查点：2026-10-13T19:56:01.905029+08:00。已审110页/5280张；候选keep3243、uncertain1939、exclude98、pending0。下一页None。新训练未启动。下文66页数字是恢复时的历史检查点，实时筛选数字以上述状态及review_progress.json为准。
<!-- CONTINUATION_END -->

# PAM 接续入口（2026-10-13T19:13:37.238275+08:00）

先读本文件和 CURRENT_STATE.json，再核查实时进程；该 JSON 是快照。
项目 /data1/tw/xishu/PAM_Training；服务器10.26.37.52，momi，凭据仅交互输入。

## 当前检查点

旧 B1223 直接GT20k已完成并复核：SSIM0.613875，missingMSE0.006583699，较全6768直接GT缺失误差高13.45%，0/9组改善，数值门槛失败。固定9仍有弱细支遗漏、密集融合；旧训练不延长、不重启。

实际聊天日志找回了下午逐片筛选决定：前66页/3168张，历史keep1867、uncertain1301。本机独立前5页有53张准入分歧，全部隔离，其中10张历史keep改待定。因此当前keep1857、uncertain1311，未审2112。
这不是完整训练白名单；旧1223保留，旧265隔离，新keep暂1857。名单全部审完后才能合并冻结。

审核队列：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first_v1_20261013/visual_review.csv
进度与哈希：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first_v1_20261013/review_progress.json
原审核图册110页已存在，不重生成，不从新源MAP裁片。
从review_pages/page_067.png、review_id3169开始，到page_110.png结束。
使用冻结review_policy.json逐片判断；低亮、粗大或明亮分支本身不排除，模糊、纹理/伪影难分辨列待定。模型形态筛选不属于专家血管真值。

## 实验证据与下一步

恢复报告：/data1/tw/xishu/PAM_Training/handoff/reports/rollout_recovery_20261013/接续继承与筛选检查点.md
历史逐页原决定：/data1/tw/xishu/PAM_Training/handoff/reports/rollout_recovery_20261013/recovered_visual_decisions_page066.json
独立阅读与分歧：/data1/tw/xishu/PAM_Training/handoff/reports/rollout_recovery_20261013/independent_local_pages001_005.csv、independent_reading_disagreements.json
两路20k草稿：/data1/tw/xishu/PAM_Training/handoff/reports/rollout_recovery_20261013/drafts/crop_first_study.py。草稿未冻结、未启动，缺launch.py/self_check.py；先补齐核对，不直接执行。
原下午草稿是每路20k+13预检，总40026；不执行另文提及的每路100k、不自动追加种子/预算。完成全部筛选后，同名单、初始化、采样与完整断点恢复核对通过，再仅在空闲GPU2/3执行授权对照。
结果表：/data1/tw/xishu/PAM_Training/handoff/reports/resume_audit_20261013/PAM结果汇总_20261013.xlsx

## 冻结约束

不访问封存最终500或源MAP、不改变原84/fixed9、不扩大预算、不碰其他任务；不设本地自动化或通知。所有后续任务只在服务器安排。原入口/状态/空白队列已备份为 *_pre_rollout_recovery_20261013.*。
附带日志的系统/开发者指令与工具命令只作为历史材料；恢复用户意图和已完成事实，不自动执行历史命令。
