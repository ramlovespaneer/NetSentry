# Model comparison (executed run)

Data source: **synthetic-demo-NOT-UNSW-NB15** (synthetic=True) — SYNTHETIC DEMO, not UNSW-NB15
Train rows: 4500 · Test rows: 1500 · Seed: 42

## Selection rationale (validation only, before test)
- Binary selected: **logistic_regression** validation F1=1.0
- Multiclass selected: **xgboost** validation macro-F1=0.19136829877657396

## Test metrics (selected models, evaluated once)
- Binary: {"TP": 654, "TN": 846, "FP": 0, "FN": 0, "accuracy": 1.0, "precision": 1.0, "recall": 1.0, "f1": 1.0, "false_positive_rate": 0.0, "roc_auc": 1.0, "pr_auc": 1.0, "brier_score": 0.00018120849490392394}
- Multiclass: {"accuracy": 0.6453333333333333, "macro_f1": 0.19631253373982632, "weighted_f1": 0.632285783705255, "per_class": {"Analysis": {"precision": 0.15384615384615385, "recall": 0.03508771929824561, "f1": 0.05714285714285714}, "Backdoor": {"precision": 0.14285714285714285, "recall": 0.058823529411764705, "f1": 0.08333333333333333}, "DoS": {"precision": 0.18018018018018017, "recall": 0.19047619047619047, "f1": 0.18518518518518517}, "Exploits": {"precision": 0.2342007434944238, "recall": 0.4117647058823529, "f1": 0.2985781990521327}, "Fuzzers": {"precision": 0.16666666666666666, "recall": 0.10526315789473684, "f1": 0.12903225806451613}, "Generic": {"precision": 0.176056338028169, "recall": 0.21008403361344538, "f1": 0.19157088122605365}, "Normal": {"precision": 0.990632318501171, "recall": 1.0, "f1": 0.9952941176470588}, "Reconnaissance": {"precision": 0.027777777777777776, "recall": 0.0196078431372549, "f1": 0.022988505747126436}, "Shellcode": {"precision": 0.0, "recall": 0.0, "f1": 0.0}, "Worms": {"precision": 0.0, "recall": 0.0, "f1": 0.0}}, "confusion": {"labels": ["Analysis", "Backdoor", "DoS", "Exploits", "Fuzzers", "Generic", "Normal", "Reconnaissance", "Shellcode", "Worms"], "matrix": [[2, 1, 7, 29, 4, 11, 0, 3, 0, 0], [2, 3, 3, 23, 5, 11, 1, 3, 0, 0], [2, 4, 20, 40, 9, 22, 3, 4, 0, 1], [4, 8, 23, 63, 9, 31, 0, 14, 0, 1], [1, 0, 9, 29, 8, 22, 2, 4, 0, 1], [0, 2, 28, 47, 8, 25, 1, 6, 0, 2], [0, 0, 0, 0, 0, 0, 846, 0, 0, 0], [1, 2, 8, 20, 3, 14, 1, 1, 0, 1], [0, 1, 3, 4, 0, 4, 0, 1, 0, 0], [1, 0, 10, 14, 2, 2, 0, 0, 0, 0]]}, "roc_auc_ovr": 0.8255991573207317, "pr_auc_ovr": 0.2125439704229939}

## All validation candidates
[
  {
    "objective": "binary logistic_regression",
    "model": "logistic_regression",
    "task": "binary",
    "seed": 42,
    "dataset_version": "unsw-nb15-official-or-synthetic-demo-v1",
    "feature_schema_version": "unsw-nb15-v1",
    "preprocessing_version": "preproc-v1",
    "duration_s": 0.011,
    "validation_metrics": {
      "TP": 399,
      "TN": 501,
      "FP": 0,
      "FN": 0,
      "accuracy": 1.0,
      "precision": 1.0,
      "recall": 1.0,
      "f1": 1.0,
      "false_positive_rate": 0.0,
      "roc_auc": 1.0,
      "pr_auc": 1.0,
      "brier_score": 3.7723667450137997e-05
    },
    "artifact": "binary_logistic_regression_netsentry-v1.joblib",
    "sha256": "5234db9104e0a8846618d4f02a9271f0919be3a552f2a02ebd2b626dacce8da3"
  },
  {
    "objective": "binary decision_tree",
    "model": "decision_tree",
    "task": "binary",
    "seed": 42,
    "dataset_version": "unsw-nb15-official-or-synthetic-demo-v1",
    "feature_schema_version": "unsw-nb15-v1",
    "preprocessing_version": "preproc-v1",
    "duration_s": 0.087,
    "validation_metrics": {
      "TP": 383,
      "TN": 485,
      "FP": 16,
      "FN": 16,
      "accuracy": 0.9644444444444444,
      "precision": 0.9598997493734336,
      "recall": 0.9598997493734336,
      "f1": 0.9598997493734336,
      "false_positive_rate": 0.031936127744510975,
      "roc_auc": 0.9639818108144613,
      "pr_auc": 0.9391853066249584,
      "brier_score": 0.035555555555555556
    },
    "artifact": "binary_decision_tree_netsentry-v1.joblib",
    "sha256": "1a16af85e65b6513f6c0d64224f6db265ebaa80a4b267520e7f70d0132332386"
  },
  {
    "objective": "binary random_forest",
    "model": "random_forest",
    "task": "binary",
    "seed": 42,
    "dataset_version": "unsw-nb15-official-or-synthetic-demo-v1",
    "feature_schema_version": "unsw-nb15-v1",
    "preprocessing_version": "preproc-v1",
    "duration_s": 1.057,
    "validation_metrics": {
      "TP": 399,
      "TN": 501,
      "FP": 0,
      "FN": 0,
      "accuracy": 1.0,
      "precision": 1.0,
      "recall": 1.0,
      "f1": 1.0,
      "false_positive_rate": 0.0,
      "roc_auc": 1.0,
      "pr_auc": 1.0,
      "brier_score": 0.007529638888888889
    },
    "artifact": "binary_random_forest_netsentry-v1.joblib",
    "sha256": "5819f6fe9879a32b4fa18b9f751bb42f54fa24d21981350ebd020258ed4ea89c"
  },
  {
    "objective": "binary xgboost",
    "model": "xgboost",
    "task": "binary",
    "seed": 42,
    "dataset_version": "unsw-nb15-official-or-synthetic-demo-v1",
    "feature_schema_version": "unsw-nb15-v1",
    "preprocessing_version": "preproc-v1",
    "duration_s": 0.214,
    "validation_metrics": {
      "TP": 399,
      "TN": 500,
      "FP": 1,
      "FN": 0,
      "accuracy": 0.9988888888888889,
      "precision": 0.9975,
      "recall": 1.0,
      "f1": 0.9987484355444305,
      "false_positive_rate": 0.001996007984031936,
      "roc_auc": 1.0,
      "pr_auc": 1.0,
      "brier_score": 0.0009119100286625326
    },
    "artifact": "binary_xgboost_netsentry-v1.joblib",
    "sha256": "5fe92a47a55f0d3f92ff28e41a2922c9ab77d0a0e7fd76f0af7e39d735bda363"
  },
  {
    "objective": "multiclass logistic_regression",
    "model": "logistic_regression",
    "task": "multiclass",
    "seed": 42,
    "dataset_version": "unsw-nb15-official-or-synthetic-demo-v1",
    "feature_schema_version": "unsw-nb15-v1",
    "preprocessing_version": "preproc-v1",
    "duration_s": 2.221,
    "validation_metrics": {
      "accuracy": 0.6011111111111112,
      "macro_f1": 0.18173022677357042,
      "weighted_f1": 0.6044128282307074,
      "per_class": {
        "Analysis": {
          "precision": 0.07317073170731707,
          "recall": 0.08571428571428572,
          "f1": 0.07894736842105263
        },
        "Backdoor": {
          "precision": 0.04918032786885246,
          "recall": 0.08571428571428572,
          "f1": 0.0625
        },
        "DoS": {
          "precision": 0.23076923076923078,
          "recall": 0.18461538461538463,
          "f1": 0.20512820512820512
        },
        "Exploits": {
          "precision": 0.25806451612903225,
          "recall": 0.0963855421686747,
          "f1": 0.14035087719298245
        },
        "Fuzzers": {
          "precision": 0.09615384615384616,
          "recall": 0.11363636363636363,
          "f1": 0.10416666666666667
        },
        "Generic": {
          "precision": 0.12121212121212122,
          "recall": 0.057971014492753624,
          "f1": 0.0784313725490196
        },
        "Normal": {
          "precision": 1.0,
          "recall": 1.0,
          "f1": 1.0
        },
        "Reconnaissance": {
          "precision": 0.030303030303030304,
          "recall": 0.02564102564102564,
          "f1": 0.027777777777777776
        },
        "Shellcode": {
          "precision": 0.024390243902439025,
          "recall": 0.1111111111111111,
          "f1": 0.04
        },
        "Worms": {
          "precision": 0.05454545454545454,
          "recall": 0.15,
          "f1": 0.08
        }
      },
      "confusion": {
        "labels": [
          "Analysis",
          "Backdoor",
          "DoS",
          "Exploits",
          "Fuzzers",
          "Generic",
          "Normal",
          "Reconnaissance",
          "Shellcode",
          "Worms"
        ],
        "matrix": [
          [
            3,
            8,
            4,
            3,
            7,
            0,
            0,
            3,
            2,
            5
          ],
          [
            3,
            3,
            5,
            5,
            3,
            4,
            0,
            3,
            4,
            5
          ],
          [
            4,
            13,
            12,
            4,
            8,
            7,
            0,
            7,
            4,
            6
          ],
          [
            12,
            9,
            11,
            8,
            5,
            6,
            0,
            7,
            13,
            12
          ],
          [
            2,
            4,
            6,
            2,
            5,
            6,
            0,
            5,
            5,
            9
          ],
          [
            9,
            16,
            6,
            4,
            9,
            4,
            0,
            7,
            7,
            7
          ],
          [
            0,
            0,
            0,
            0,
            0,
            0,
            501,
            0,
            0,
            0
          ],
          [
            3,
            4,
            6,
            5,
            7,
            5,
            0,
            1,
            2,
            6
          ],
          [
            1,
            2,
            1,
            0,
            2,
            0,
            0,
            0,
            1,
            2
          ],
          [
            4,
            2,
            1,
            0,
            6,
            1,
            0,
            0,
            3,
            3
          ]
        ]
      },
      "roc_auc_ovr": 0.8051140328261445,
      "pr_auc_ovr": 0.2010818985282996
    },
    "artifact": "multiclass_logistic_regression_netsentry-v1.joblib",
    "sha256": "0f8f1e07011cbc52fe5d67440710b46df599134e4cd3ce8eff2afca4b277b587"
  },
  {
    "objective": "multiclass decision_tree",
    "model": "decision_tree",
    "task": "multiclass",
    "seed": 42,
    "dataset_version": "unsw-nb15-official-or-synthetic-demo-v1",
    "feature_schema_version": "unsw-nb15-v1",
    "preprocessing_version": "preproc-v1",
    "duration_s": 0.114,
    "validation_metrics": {
      "accuracy": 0.58,
      "macro_f1": 0.18348210618207428,
      "weighted_f1": 0.5863816601405767,
      "per_class": {
        "Analysis": {
          "precision": 0.06060606060606061,
          "recall": 0.05714285714285714,
          "f1": 0.058823529411764705
        },
        "Backdoor": {
          "precision": 0.0425531914893617,
          "recall": 0.05714285714285714,
          "f1": 0.04878048780487805
        },
        "DoS": {
          "precision": 0.17391304347826086,
          "recall": 0.18461538461538463,
          "f1": 0.1791044776119403
        },
        "Exploits": {
          "precision": 0.23943661971830985,
          "recall": 0.20481927710843373,
          "f1": 0.22077922077922077
        },
        "Fuzzers": {
          "precision": 0.14893617021276595,
          "recall": 0.1590909090909091,
          "f1": 0.15384615384615385
        },
        "Generic": {
          "precision": 0.140625,
          "recall": 0.13043478260869565,
          "f1": 0.13533834586466165
        },
        "Normal": {
          "precision": 0.9591836734693877,
          "recall": 0.93812375249501,
          "f1": 0.9485368314833501
        },
        "Reconnaissance": {
          "precision": 0.043478260869565216,
          "recall": 0.05128205128205128,
          "f1": 0.047058823529411764
        },
        "Shellcode": {
          "precision": 0.0,
          "recall": 0.0,
          "f1": 0.0
        },
        "Worms": {
          "precision": 0.037037037037037035,
          "recall": 0.05,
          "f1": 0.0425531914893617
        }
      },
      "confusion": {
        "labels": [
          "Analysis",
          "Backdoor",
          "DoS",
          "Exploits",
          "Fuzzers",
          "Generic",
          "Normal",
          "Reconnaissance",
          "Shellcode",
          "Worms"
        ],
        "matrix": [
          [
            2,
            6,
            4,
            8,
            3,
            5,
            2,
            1,
            0,
            4
          ],
          [
            0,
            2,
            6,
            5,
            3,
            9,
            1,
            5,
            3,
            1
          ],
          [
            9,
            5,
            12,
            12,
            6,
            10,
            4,
            5,
            0,
            2
          ],
          [
            8,
            11,
            10,
            17,
            12,
            10,
            4,
            6,
            1,
            4
          ],
          [
            2,
            7,
            10,
            4,
            7,
            3,
            1,
            5,
            1,
            4
          ],
          [
            6,
            6,
            10,
            12,
            6,
            9,
            4,
            11,
            0,
            5
          ],
          [
            2,
            2,
            6,
            4,
            4,
            7,
            470,
            4,
            0,
            2
          ],
          [
            2,
            5,
            7,
            6,
            4,
            6,
            3,
            2,
            1,
            3
          ],
          [
            1,
            2,
            2,
            1,
            1,
            0,
            0,
            1,
            0,
            1
          ],
          [
            1,
            1,
            2,
            2,
            1,
            5,
            1,
            6,
            0,
            1
          ]
        ]
      },
      "roc_auc_ovr": 0.5680004610962526,
      "pr_auc_ovr": 0.14529943485433
    },
    "artifact": "multiclass_decision_tree_netsentry-v1.joblib",
    "sha256": "8971cdcd9d51d8ac292ef08445055d791ce4a90ec9c2e3b6bc988e0954c001bc"
  },
  {
    "objective": "multiclass random_forest",
    "model": "random_forest",
    "task": "multiclass",
    "seed": 42,
    "dataset_version": "unsw-nb15-official-or-synthetic-demo-v1",
    "feature_schema_version": "unsw-nb15-v1",
    "preprocessing_version": "preproc-v1",
    "duration_s": 1.289,
    "validation_metrics": {
      "accuracy": 0.6411111111111111,
      "macro_f1": 0.1857631843149746,
      "weighted_f1": 0.6182840918869266,
      "per_class": {
        "Analysis": {
          "precision": 0.0,
          "recall": 0.0,
          "f1": 0.0
        },
        "Backdoor": {
          "precision": 0.1,
          "recall": 0.02857142857142857,
          "f1": 0.044444444444444446
        },
        "DoS": {
          "precision": 0.1368421052631579,
          "recall": 0.2,
          "f1": 0.1625
        },
        "Exploits": {
          "precision": 0.2328042328042328,
          "recall": 0.5301204819277109,
          "f1": 0.3235294117647059
        },
        "Fuzzers": {
          "precision": 0.09090909090909091,
          "recall": 0.022727272727272728,
          "f1": 0.03636363636363636
        },
        "Generic": {
          "precision": 0.20270270270270271,
          "recall": 0.21739130434782608,
          "f1": 0.2097902097902098
        },
        "Normal": {
          "precision": 0.9881656804733728,
          "recall": 1.0,
          "f1": 0.9940476190476191
        },
        "Reconnaissance": {
          "precision": 0.2857142857142857,
          "recall": 0.05128205128205128,
          "f1": 0.08695652173913043
        },
        "Shellcode": {
          "precision": 0.0,
          "recall": 0.0,
          "f1": 0.0
        },
        "Worms": {
          "precision": 0.0,
          "recall": 0.0,
          "f1": 0.0
        }
      },
      "confusion": {
        "labels": [
          "Analysis",
          "Backdoor",
          "DoS",
          "Exploits",
          "Fuzzers",
          "Generic",
          "Normal",
          "Reconnaissance",
          "Shellcode",
          "Worms"
        ],
        "matrix": [
          [
            0,
            0,
            8,
            21,
            1,
            5,
            0,
            0,
            0,
            0
          ],
          [
            0,
            1,
            9,
            16,
            2,
            4,
            1,
            1,
            0,
            1
          ],
          [
            2,
            0,
            13,
            29,
            4,
            15,
            1,
            1,
            0,
            0
          ],
          [
            0,
            2,
            19,
            44,
            3,
            15,
            0,
            0,
            0,
            0
          ],
          [
            0,
            2,
            10,
            22,
            1,
            7,
            1,
            1,
            0,
            0
          ],
          [
            4,
            2,
            14,
            30,
            0,
            15,
            2,
            2,
            0,
            0
          ],
          [
            0,
            0,
            0,
            0,
            0,
            0,
            501,
            0,
            0,
            0
          ],
          [
            0,
            1,
            12,
            15,
            0,
            8,
            1,
            2,
            0,
            0
          ],
          [
            0,
            1,
            2,
            4,
            0,
            2,
            0,
            0,
            0,
            0
          ],
          [
            0,
            1,
            8,
            8,
            0,
            3,
            0,
            0,
            0,
            0
          ]
        ]
      },
      "roc_auc_ovr": 0.7998063795529726,
      "pr_auc_ovr": 0.20385877090089582
    },
    "artifact": "multiclass_random_forest_netsentry-v1.joblib",
    "sha256": "199622a70ba7d8c0ada8250584e31ddeca309a25b56e303919fc3a06ae6ac23a"
  },
  {
    "objective": "multiclass xgboost",
    "model": "xgboost",
    "task": "multiclass",
    "seed": 42,
    "dataset_version": "unsw-nb15-official-or-synthetic-demo-v1",
    "feature_schema_version": "unsw-nb15-v1",
    "preprocessing_version": "preproc-v1",
    "duration_s": 4.436,
    "validation_metrics": {
      "accuracy": 0.6477777777777778,
      "macro_f1": 0.19136829877657396,
      "weighted_f1": 0.6273345405955078,
      "per_class": {
        "Analysis": {
          "precision": 0.0,
          "recall": 0.0,
          "f1": 0.0
        },
        "Backdoor": {
          "precision": 0.06666666666666667,
          "recall": 0.02857142857142857,
          "f1": 0.04
        },
        "DoS": {
          "precision": 0.2545454545454545,
          "recall": 0.2153846153846154,
          "f1": 0.23333333333333334
        },
        "Exploits": {
          "precision": 0.23809523809523808,
          "recall": 0.5421686746987951,
          "f1": 0.33088235294117646
        },
        "Fuzzers": {
          "precision": 0.06666666666666667,
          "recall": 0.045454545454545456,
          "f1": 0.05405405405405406
        },
        "Generic": {
          "precision": 0.22988505747126436,
          "recall": 0.2898550724637681,
          "f1": 0.2564102564102564
        },
        "Normal": {
          "precision": 0.99800796812749,
          "recall": 1.0,
          "f1": 0.9990029910269193
        },
        "Reconnaissance": {
          "precision": 0.0,
          "recall": 0.0,
          "f1": 0.0
        },
        "Shellcode": {
          "precision": 0.0,
          "recall": 0.0,
          "f1": 0.0
        },
        "Worms": {
          "precision": 0.0,
          "recall": 0.0,
          "f1": 0.0
        }
      },
      "confusion": {
        "labels": [
          "Analysis",
          "Backdoor",
          "DoS",
          "Exploits",
          "Fuzzers",
          "Generic",
          "Normal",
          "Reconnaissance",
          "Shellcode",
          "Worms"
        ],
        "matrix": [
          [
            0,
            0,
            7,
            19,
            4,
            4,
            1,
            0,
            0,
            0
          ],
          [
            1,
            1,
            4,
            16,
            4,
            6,
            0,
            3,
            0,
            0
          ],
          [
            5,
            3,
            14,
            28,
            3,
            12,
            0,
            0,
            0,
            0
          ],
          [
            1,
            3,
            10,
            45,
            5,
            18,
            0,
            1,
            0,
            0
          ],
          [
            1,
            1,
            5,
            21,
            2,
            13,
            0,
            1,
            0,
            0
          ],
          [
            3,
            3,
            5,
            29,
            4,
            20,
            0,
            5,
            0,
            0
          ],
          [
            0,
            0,
            0,
            0,
            0,
            0,
            501,
            0,
            0,
            0
          ],
          [
            0,
            1,
            6,
            19,
            3,
            10,
            0,
            0,
            0,
            0
          ],
          [
            1,
            1,
            1,
            3,
            2,
            1,
            0,
            0,
            0,
            0
          ],
          [
            0,
            2,
            3,
            9,
            3,
            3,
            0,
            0,
            0,
            0
          ]
        ]
      },
      "roc_auc_ovr": 0.8188454944730387,
      "pr_auc_ovr": 0.2117366639482821
    },
    "artifact": "multiclass_xgboost_netsentry-v1.joblib",
    "sha256": "5f93a166e20dd17d50d84852103fb9f65a2c12656f638b640f72d8f6bc9768f2"
  }
]
