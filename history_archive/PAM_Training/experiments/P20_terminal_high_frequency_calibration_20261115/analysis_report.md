# P2.0 终态高频保真校准最小配对实验

状态：**P20_E1_REJECTED**。完成时间：2026-11-15T10:06:55.357915+08:00。共同候选checkpoint：25000。

E0与E1均scratch，global batch4/四卡/每卡1，157个train组4296张；39个validation组936张。原100k权重未用作初始化，P1.9 B0没有作为本轮公平对照。

新增唯一约束为terminal-step proxy多尺度HP，sigma1/2、reflect/truncate4、未观测mask。每update独立选1/4全局训练样本。原始reverse-mean L1基础目标不变。lambda只用128个train batch冻结。完整100步A1验证，monitor draws777/888/999，full draw777。

| 指标，Raw未观测域 | E0 | E1 | E1−E0，39组配对bootstrap95%CI |
| --- | --- | --- | --- |
| MAE | 0.02609696438476503 | 0.027324967915741277 | 0.001228003530976251; [0.0009418981006371844, 0.0015585763837443276] |
| RMSE | 0.04550031110131023 | 0.048019463560083096 | 0.002519152458772866; [0.0021688496411034156, 0.002921648817614922] |
| Gradient_MAE | 0.012796597974889764 | 0.013585238231631233 | 0.0007886402567414668; [0.0006492933333504965, 0.0009473999244306816] |
| HP1_MAE | 0.013176592039150031 | 0.013643366256865233 | 0.00046677421771519807; [0.00021888953020805863, 0.0007607040704038163] |
| HP2_MAE | 0.02067639235781266 | 0.02165940749629354 | 0.0009830151384808696; [0.0007102192637558829, 0.001298463449680343] |
| direction_cosine | 0.8763739872182197 | 0.8609873449873218 | -0.015386642230898017; [-0.01812795578726596, -0.012843094992666193] |
| direction_angle_degrees | 19.459282136828204 | 20.954538146839543 | 1.4952560100113388; [1.2979791779953727, 1.7054729661743442] |
| direction_coverage | 1.0 | 1.0 | 0.0; [0.0, 0.0] |
| out_of_range_fraction | 0.12284300714476494 | 0.15557536155070337 | 0.0327323544059384; [0.02862829398565482, 0.03684802715594953] |
| HP1_energy_ratio | 0.8723751754383449 | 1.0054693001204602 | 0.13309412468211557; [0.11414525356266063, 0.15385438056668266] |
| HP2_energy_ratio | 0.9077709083510042 | 0.988952390932784 | 0.08118148258177979; [0.07190001677771231, 0.09158743188556014] |

## 25k门槛
{
  "at": "2026-11-15T07:45:41.499178+08:00",
  "status": "REJECTED",
  "checks": {
    "MAE_noninferior": false,
    "HP1_CI_upper_negative": false,
    "Gradient_MAE_no_more_than_1pct": false,
    "direction_cosine_drop_no_more_than_0p01": false,
    "observed_MAE_no_more_than_1pct": true,
    "out_of_range_fraction_no_more_than_0p01": false
  },
  "all_pass": false,
  "E0_unobserved_reference": {
    "MAE": 0.02450781342773126,
    "MSE": 0.0021200531096221813,
    "RMSE": 0.043340157782153825,
    "Bias": -0.0015094430054185953,
    "Gradient_MAE": 0.012000913782387245,
    "HP1_MAE": 0.012408364105826516,
    "HP2_MAE": 0.019419924662276093,
    "HP1_energy_ratio": 0.8839841279332173,
    "HP2_energy_ratio": 0.9110355060757359,
    "direction_cosine": 0.8720669797618723,
    "direction_angle_degrees": 19.826222028988553,
    "direction_coverage": 1.0,
    "out_of_range_fraction": 0.13432065378679964,
    "below_zero_fraction": 0.1328724570423789,
    "above_one_fraction": 0.001448196744420703
  },
  "delta_E1_minus_E0": {
    "MAE": {
      "estimate": 0.0010692266660548848,
      "CI95": [
        0.0007667080230093276,
        0.001387858149281893
      ],
      "defined_groups": 39,
      "negative_groups": 3,
      "positive_groups": 36
    },
    "MSE": {
      "estimate": 0.0002413835874682685,
      "CI95": [
        0.00018175059457968304,
        0.00031036485787047495
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "RMSE": {
      "estimate": 0.002346432146280989,
      "CI95": [
        0.0019839555366000334,
        0.002736550571845849
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "Bias": {
      "estimate": 0.000577970041307021,
      "CI95": [
        0.0004722975885974007,
        0.000693216627937626
      ],
      "defined_groups": 39,
      "negative_groups": 1,
      "positive_groups": 38
    },
    "Gradient_MAE": {
      "estimate": 0.0007091919196252194,
      "CI95": [
        0.0005568523148770337,
        0.0008671572536974126
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "HP1_MAE": {
      "estimate": 0.0003346213664442913,
      "CI95": [
        9.893735908601394e-05,
        0.000597799128809569
      ],
      "defined_groups": 39,
      "negative_groups": 17,
      "positive_groups": 22
    },
    "HP2_MAE": {
      "estimate": 0.0008300149234993842,
      "CI95": [
        0.0005484904848532285,
        0.0011283504286018341
      ],
      "defined_groups": 39,
      "negative_groups": 5,
      "positive_groups": 34
    },
    "HP1_energy_ratio": {
      "estimate": 0.12744151307784118,
      "CI95": [
        0.10568260624227026,
        0.14898151429342574
      ],
      "defined_groups": 39,
      "negative_groups": 2,
      "positive_groups": 37
    },
    "HP2_energy_ratio": {
      "estimate": 0.08049613679225683,
      "CI95": [
        0.07090487890968121,
        0.09080524271738029
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "direction_cosine": {
      "estimate": -0.015084147529654835,
      "CI95": [
        -0.017730625556885832,
        -0.012575364790967705
      ],
      "defined_groups": 39,
      "negative_groups": 39,
      "positive_groups": 0
    },
    "direction_angle_degrees": {
      "estimate": 1.4755163339976516,
      "CI95": [
        1.2734157771873729,
        1.6853767485125313
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "direction_coverage": {
      "estimate": 0.0,
      "CI95": [
        0.0,
        0.0
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 0
    },
    "out_of_range_fraction": {
      "estimate": 0.0367625237416904,
      "CI95": [
        0.030758385871097464,
        0.0426628960503472
      ],
      "defined_groups": 39,
      "negative_groups": 1,
      "positive_groups": 38
    },
    "below_zero_fraction": {
      "estimate": 0.036616132107668564,
      "CI95": [
        0.030607591359137574,
        0.04254967322716344
      ],
      "defined_groups": 39,
      "negative_groups": 1,
      "positive_groups": 38
    },
    "above_one_fraction": {
      "estimate": 0.00014639163402184233,
      "CI95": [
        4.636932981659539e-05,
        0.00030720680867165235
      ],
      "defined_groups": 39,
      "negative_groups": 3,
      "positive_groups": 27
    }
  },
  "observed_delta": {
    "MAE": {
      "estimate": -0.0014292139386196988,
      "CI95": [
        -0.0015454177490868246,
        -0.0013009830075565558
      ],
      "defined_groups": 39,
      "negative_groups": 39,
      "positive_groups": 0
    },
    "MSE": {
      "estimate": -1.0250578143413686e-05,
      "CI95": [
        -1.1159931342429453e-05,
        -9.263124503290289e-06
      ],
      "defined_groups": 39,
      "negative_groups": 38,
      "positive_groups": 1
    },
    "RMSE": {
      "estimate": -0.0016641638491012524,
      "CI95": [
        -0.0018047834424515267,
        -0.0015065793140186107
      ],
      "defined_groups": 39,
      "negative_groups": 38,
      "positive_groups": 1
    },
    "Bias": {
      "estimate": 0.0001833420545798327,
      "CI95": [
        7.823563839702363e-05,
        0.0002885214921197223
      ],
      "defined_groups": 39,
      "negative_groups": 12,
      "positive_groups": 27
    },
    "Gradient_MAE": {
      "estimate": 0.0007915952206835258,
      "CI95": [
        0.0006284694445422954,
        0.0009617879200893457
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "HP1_MAE": {
      "estimate": -0.0002282436250902607,
      "CI95": [
        -0.0003687466366562753,
        -7.911728877050909e-05
      ],
      "defined_groups": 39,
      "negative_groups": 29,
      "positive_groups": 10
    },
    "HP2_MAE": {
      "estimate": -0.00021779066844674158,
      "CI95": [
        -0.0003711681939658191,
        -6.126083473357659e-05
      ],
      "defined_groups": 39,
      "negative_groups": 29,
      "positive_groups": 10
    },
    "HP1_energy_ratio": {
      "estimate": -0.011597457082789538,
      "CI95": [
        -0.03152492030906728,
        0.0068044587201593985
      ],
      "defined_groups": 39,
      "negative_groups": 23,
      "positive_groups": 16
    },
    "HP2_energy_ratio": {
      "estimate": -0.004038872905121518,
      "CI95": [
        -0.009793377774015819,
        0.0017595946203097662
      ],
      "defined_groups": 39,
      "negative_groups": 24,
      "positive_groups": 15
    },
    "direction_cosine": {
      "estimate": -0.018952545930049157,
      "CI95": [
        -0.022329636942049477,
        -0.015772734575830984
      ],
      "defined_groups": 39,
      "negative_groups": 39,
      "positive_groups": 0
    },
    "direction_angle_degrees": {
      "estimate": 1.7435880385676596,
      "CI95": [
        1.4850395267202505,
        2.012297137113679
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "direction_coverage": {
      "estimate": 0.0,
      "CI95": [
        0.0,
        0.0
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 0
    },
    "out_of_range_fraction": {
      "estimate": -0.0003123052439458718,
      "CI95": [
        -0.004951759620949073,
        0.004114934589788099
      ],
      "defined_groups": 39,
      "negative_groups": 19,
      "positive_groups": 20
    },
    "below_zero_fraction": {
      "estimate": -0.00013563368055555773,
      "CI95": [
        -0.004716713408119653,
        0.0042766168925836776
      ],
      "defined_groups": 39,
      "negative_groups": 20,
      "positive_groups": 19
    },
    "above_one_fraction": {
      "estimate": -0.0001766715633903134,
      "CI95": [
        -0.0004458522524928776,
        0.0001328514512108263
      ],
      "defined_groups": 39,
      "negative_groups": 15,
      "positive_groups": 5
    }
  }
}

## 完整validation候选门槛
{
  "status": "REJECTED",
  "checks": {
    "MAE_noninferior": false,
    "HP1_CI_upper_negative": false,
    "Gradient_MAE_no_more_than_1pct": false,
    "direction_cosine_drop_no_more_than_0p01": false,
    "observed_MAE_no_more_than_1pct": true,
    "out_of_range_fraction_no_more_than_0p01": false,
    "HP2_no_more_than_1pct": false
  },
  "all_pass": false,
  "E0_unobserved_reference": {
    "MAE": 0.02609696438476503,
    "MSE": 0.002341084585677617,
    "RMSE": 0.04550031110131023,
    "Bias": -0.0016466288174950328,
    "Gradient_MAE": 0.012796597974889764,
    "HP1_MAE": 0.013176592039150031,
    "HP2_MAE": 0.02067639235781266,
    "HP1_energy_ratio": 0.8723751754383449,
    "HP2_energy_ratio": 0.9077709083510042,
    "direction_cosine": 0.8763739872182197,
    "direction_angle_degrees": 19.459282136828204,
    "direction_coverage": 1.0,
    "out_of_range_fraction": 0.12284300714476494,
    "below_zero_fraction": 0.12164017984330484,
    "above_one_fraction": 0.0012028273014601139
  },
  "delta_E1_minus_E0": {
    "MAE": {
      "estimate": 0.001228003530976251,
      "CI95": [
        0.0009418981006371844,
        0.0015585763837443276
      ],
      "defined_groups": 39,
      "negative_groups": 2,
      "positive_groups": 37
    },
    "MSE": {
      "estimate": 0.00027360949144994656,
      "CI95": [
        0.0002049111803200824,
        0.00035919856810827253
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "RMSE": {
      "estimate": 0.002519152458772866,
      "CI95": [
        0.0021688496411034156,
        0.002921648817614922
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "Bias": {
      "estimate": 0.0006243673274224864,
      "CI95": [
        0.0005591234167737564,
        0.0006895156325380826
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "Gradient_MAE": {
      "estimate": 0.0007886402567414668,
      "CI95": [
        0.0006492933333504965,
        0.0009473999244306816
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "HP1_MAE": {
      "estimate": 0.00046677421771519807,
      "CI95": [
        0.00021888953020805863,
        0.0007607040704038163
      ],
      "defined_groups": 39,
      "negative_groups": 12,
      "positive_groups": 27
    },
    "HP2_MAE": {
      "estimate": 0.0009830151384808696,
      "CI95": [
        0.0007102192637558829,
        0.001298463449680343
      ],
      "defined_groups": 39,
      "negative_groups": 2,
      "positive_groups": 37
    },
    "HP1_energy_ratio": {
      "estimate": 0.13309412468211557,
      "CI95": [
        0.11414525356266063,
        0.15385438056668266
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "HP2_energy_ratio": {
      "estimate": 0.08118148258177979,
      "CI95": [
        0.07190001677771231,
        0.09158743188556014
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "direction_cosine": {
      "estimate": -0.015386642230898017,
      "CI95": [
        -0.01812795578726596,
        -0.012843094992666193
      ],
      "defined_groups": 39,
      "negative_groups": 39,
      "positive_groups": 0
    },
    "direction_angle_degrees": {
      "estimate": 1.4952560100113388,
      "CI95": [
        1.2979791779953727,
        1.7054729661743442
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "direction_coverage": {
      "estimate": 0.0,
      "CI95": [
        0.0,
        0.0
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 0
    },
    "out_of_range_fraction": {
      "estimate": 0.0327323544059384,
      "CI95": [
        0.02862829398565482,
        0.03684802715594953
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "below_zero_fraction": {
      "estimate": 0.03261089270610756,
      "CI95": [
        0.028463107812778228,
        0.03676907661633614
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "above_one_fraction": {
      "estimate": 0.00012146169983084046,
      "CI95": [
        5.861592089009082e-05,
        0.00020380090784143516
      ],
      "defined_groups": 39,
      "negative_groups": 3,
      "positive_groups": 33
    }
  },
  "observed_delta": {
    "MAE": {
      "estimate": -0.0013688139780631224,
      "CI95": [
        -0.001471101122914075,
        -0.0012494183305760832
      ],
      "defined_groups": 39,
      "negative_groups": 38,
      "positive_groups": 1
    },
    "MSE": {
      "estimate": -9.80711474914645e-06,
      "CI95": [
        -1.0570326325852366e-05,
        -8.911170602652476e-06
      ],
      "defined_groups": 39,
      "negative_groups": 38,
      "positive_groups": 1
    },
    "RMSE": {
      "estimate": -0.0015880952894316719,
      "CI95": [
        -0.001714963466664713,
        -0.001440586169172438
      ],
      "defined_groups": 39,
      "negative_groups": 38,
      "positive_groups": 1
    },
    "Bias": {
      "estimate": 0.00021519008645711773,
      "CI95": [
        0.0001501080908015311,
        0.00027976914890301283
      ],
      "defined_groups": 39,
      "negative_groups": 7,
      "positive_groups": 32
    },
    "Gradient_MAE": {
      "estimate": 0.0008745433704254212,
      "CI95": [
        0.0007303726824651319,
        0.001035422918822177
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "HP1_MAE": {
      "estimate": -0.00013737861227369635,
      "CI95": [
        -0.00027160875550023036,
        1.5862232879042152e-05
      ],
      "defined_groups": 39,
      "negative_groups": 27,
      "positive_groups": 12
    },
    "HP2_MAE": {
      "estimate": -0.00012810011897918232,
      "CI95": [
        -0.0002616324071764815,
        1.7221920428665007e-05
      ],
      "defined_groups": 39,
      "negative_groups": 26,
      "positive_groups": 13
    },
    "HP1_energy_ratio": {
      "estimate": -0.000674882175421608,
      "CI95": [
        -0.01854811298005632,
        0.016564097589467815
      ],
      "defined_groups": 39,
      "negative_groups": 18,
      "positive_groups": 21
    },
    "HP2_energy_ratio": {
      "estimate": -0.00032230255150756694,
      "CI95": [
        -0.006255126584149717,
        0.005551642404406426
      ],
      "defined_groups": 39,
      "negative_groups": 18,
      "positive_groups": 21
    },
    "direction_cosine": {
      "estimate": -0.019666832696605543,
      "CI95": [
        -0.022875239026622318,
        -0.016640659293648757
      ],
      "defined_groups": 39,
      "negative_groups": 39,
      "positive_groups": 0
    },
    "direction_angle_degrees": {
      "estimate": 1.7774085741738521,
      "CI95": [
        1.5579789642853388,
        2.005804903693676
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 39
    },
    "direction_coverage": {
      "estimate": 0.0,
      "CI95": [
        0.0,
        0.0
      ],
      "defined_groups": 39,
      "negative_groups": 0,
      "positive_groups": 0
    },
    "out_of_range_fraction": {
      "estimate": -0.0027901413094284194,
      "CI95": [
        -0.0059367057604667465,
        0.00018051669128939384
      ],
      "defined_groups": 39,
      "negative_groups": 22,
      "positive_groups": 17
    },
    "below_zero_fraction": {
      "estimate": -0.0026195558727297005,
      "CI95": [
        -0.005779475024622731,
        0.0003371475089309495
      ],
      "defined_groups": 39,
      "negative_groups": 22,
      "positive_groups": 17
    },
    "above_one_fraction": {
      "estimate": -0.00017058543669871794,
      "CI95": [
        -0.0003033629849425747,
        -3.4162733289930624e-05
      ],
      "defined_groups": 39,
      "negative_groups": 21,
      "positive_groups": 8
    }
  }
}

39个source_group配对bootstrap，5000次percentile95%区间，seed20261115；先逐样本再组内池化像素指标，各draw指标先在组内平均，再组等权。方向缺失保留N/A和覆盖率。原始P1.9滤波、方向阈值和评价代码只读复用，未按结果改参数。多项结构区间是探索性描述。

25k通过才继续E1到50k；否则E1停止25k，E0仍跑50k基准曲线，但公平的full comparison仅用共同25k。门槛通过时预先固定共同50k为候选，不看结果挑有利节点。12k/25k/50k monitor保留所有已运行节点；失败日志和拒绝证据不删除。

若HP1改善而MAE超出非劣门槛，存在高频过增强风险；若MAE非劣但HP1未改善，未证明校准有效；若只能量接近1而高通/方向不改善，仅表示响应幅度变化。无论是否通过，都不是独立外层OOF泛化结论。

没有新Fold2–5/F1、NAFNet训练、融合或OOF权重替换。当前internal validation用于本轮方法诊断，未来泛化必须对未参与训练/验证/方法选择的外层来源组从头训练。本轮完成即停止，不自动开始P2.1。

全部原始资产与冻结源文件SHA复核通过；原P1.9输出未修改。训练checkpoint/RNG/Lion/scheduler状态、逐步loss和base RNG配对收据保存在服务器，离线不依赖本地回调。训练及验证GPU耗时见logs/job_timings.json。

## 资源检查修正记录
首次CPU预检在无GPU计算进程、四卡显存15MiB但GPU3瞬时1%利用率时保守停止。三次独立只读复核均为0%且无训练/计算进程。保留初次源码与失败日志后，将启动安全条件明确为无任何compute PID、每卡显存<=64MiB、利用率<=1%；并补齐CPU审计在GPU检查前落盘。该修改发生在任何GPU单元测试、校准和正式训练之前，未修改科学指标、batch、LR、lambda或draw。证据见00_preflight/resource_check_correction.json及resource_recheck.json。


## 子任务资源采样窗口补充

四卡unit tests已通过后，torchrun退出与下一次nvidia-smi利用率采样之间的时间不足一秒，GPU1仍显示上一秒自身测试的54%利用率，compute进程为空且显存已回到15MiB。保留该停止证据；控制器在自己的GPU子任务成功退出后固定等待2秒供驱动采样/上下文释放，再按完全相同的空闲门槛检查下一任务。不是等待或抢占他人GPU；若出现外部compute PID仍立即停止。不重跑已通过的unit tests，不改训练配置或科学判据。记录见controller_recovery_v3_receipt.json。
