# County archetypes: cluster profiles (scripts/07_clusters/07_cluster_counties.ipynb)

K-means, k = 7, 18 standardized features, seed 467. Cluster ids run from the lowest to the highest mean `svi_overall`.
Labels were derived from the measured profiles and are descriptive, not causal. A label describes the cluster average, not every county in it: counties where residents other than White non-Hispanic, Black non-Hispanic or Hispanic residents are the majority are spread over 6 clusters, because no clustering feature measures that share.

## Cluster summary
| cluster_id | cluster_label | n | pop_share | metro_share | priority_share | stability | ookla_low_sample_share | ms_missing_share | imputed_share | svi_overall_mean | broadband_z | tier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | Low-Vulnerability Older Small-Town | 721 | 0.042 | 0.25 | 0.0 | 0.905 | 0.148 | 0.004 | 0.008 | 0.176 | -0.101 | none |
| 1 | Affluent Well-Connected Metro | 460 | 0.306 | 0.8 | 0.0 | 0.902 | 0.002 | 0.015 | 0.015 | 0.257 | 0.928 | none |
| 2 | Infrastructure-Poor Rural | 434 | 0.018 | 0.13 | 0.12 | 0.848 | 0.092 | 0.002 | 0.005 | 0.544 | -1.18 | watch |
| 3 | Well-Connected Moderate | 675 | 0.096 | 0.28 | 0.04 | 0.887 | 0.015 | 0.003 | 0.003 | 0.589 | 0.211 | none |
| 4 | Dense Diverse Urban | 328 | 0.478 | 0.86 | 0.02 | 0.921 | 0.003 | 0.018 | 0.018 | 0.732 | 0.878 | none |
| 5 | High-Vulnerability Rural, High Hispanic Share | 217 | 0.037 | 0.21 | 0.27 | 0.95 | 0.078 | 0.005 | 0.005 | 0.833 | -0.194 | priority |
| 6 | High-Vulnerability Multiple-Barrier | 309 | 0.023 | 0.2 | 0.7 | 0.929 | 0.078 | 0.006 | 0.01 | 0.883 | -0.744 | priority |

`tier = priority`: cluster mean svi_overall at or above the 75th percentile of counties and mean broadband z below 0. `tier = watch`: at or above the median, with broadband z below 0.

## Feature means with 95% bootstrap confidence intervals (original units, imputed values included)
| feature | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| svi_overall | 0.18 [0.17, 0.18] | 0.26 [0.24, 0.27] | 0.54 [0.53, 0.56] | 0.59 [0.58, 0.60] | 0.73 [0.72, 0.75] | 0.83 [0.81, 0.85] | 0.88 [0.87, 0.89] |
| svi_socioeconomic | 0.21 [0.20, 0.22] | 0.23 [0.21, 0.24] | 0.59 [0.57, 0.61] | 0.59 [0.58, 0.60] | 0.67 [0.65, 0.69] | 0.79 [0.76, 0.81] | 0.87 [0.86, 0.88] |
| svi_household | 0.30 [0.29, 0.32] | 0.27 [0.25, 0.29] | 0.56 [0.54, 0.59] | 0.59 [0.57, 0.61] | 0.56 [0.53, 0.59] | 0.80 [0.77, 0.83] | 0.75 [0.73, 0.77] |
| svi_minority | 0.24 [0.23, 0.25] | 0.52 [0.50, 0.54] | 0.42 [0.39, 0.44] | 0.40 [0.38, 0.41] | 0.78 [0.77, 0.80] | 0.89 [0.87, 0.90] | 0.84 [0.83, 0.85] |
| svi_housing_transport | 0.24 [0.23, 0.25] | 0.38 [0.36, 0.41] | 0.47 [0.44, 0.49] | 0.57 [0.56, 0.59] | 0.76 [0.74, 0.77] | 0.67 [0.63, 0.71] | 0.77 [0.75, 0.79] |
| fcc_avail_25_3 | 0.81 [0.80, 0.82] | 0.94 [0.93, 0.94] | 0.49 [0.47, 0.51] | 0.87 [0.86, 0.88] | 0.95 [0.94, 0.95] | 0.81 [0.79, 0.84] | 0.67 [0.65, 0.69] |
| fcc_avail_100_20 | 0.72 [0.71, 0.74] | 0.91 [0.90, 0.91] | 0.36 [0.34, 0.38] | 0.82 [0.81, 0.83] | 0.92 [0.91, 0.93] | 0.71 [0.68, 0.74] | 0.60 [0.57, 0.62] |
| adoption_rate | 0.84 [0.83, 0.84] | 0.90 [0.90, 0.91] | 0.78 [0.77, 0.78] | 0.82 [0.82, 0.82] | 0.87 [0.87, 0.88] | 0.80 [0.79, 0.81] | 0.72 [0.71, 0.73] |
| ms_usage_2020 | 0.33 [0.32, 0.34] | 0.66 [0.65, 0.67] | 0.15 [0.14, 0.16] | 0.41 [0.40, 0.43] | 0.64 [0.62, 0.65] | 0.31 [0.29, 0.33] | 0.20 [0.18, 0.21] |
| ookla_dl_mbps | 131.09 [127.02, 134.77] | 225.83 [222.44, 229.31] | 88.86 [84.82, 92.84] | 182.39 [178.59, 186.05] | 235.89 [232.38, 239.50] | 142.28 [134.60, 150.32] | 142.69 [135.06, 150.23] |
| log_pop_density | 0.78 [0.73, 0.83] | 1.93 [1.88, 1.98] | 0.66 [0.59, 0.72] | 1.33 [1.30, 1.37] | 2.25 [2.18, 2.32] | 0.68 [0.60, 0.76] | 1.10 [1.06, 1.14] |
| log_median_income | 4.82 [4.82, 4.83] | 4.93 [4.93, 4.94] | 4.73 [4.72, 4.73] | 4.75 [4.74, 4.75] | 4.83 [4.82, 4.84] | 4.75 [4.74, 4.76] | 4.64 [4.64, 4.65] |
| acs_bachelors_plus | 0.23 [0.23, 0.24] | 0.38 [0.37, 0.39] | 0.17 [0.17, 0.18] | 0.20 [0.19, 0.20] | 0.32 [0.31, 0.33] | 0.17 [0.17, 0.18] | 0.15 [0.15, 0.16] |
| acs_disability_rate | 0.15 [0.14, 0.15] | 0.12 [0.12, 0.12] | 0.20 [0.20, 0.20] | 0.19 [0.18, 0.19] | 0.14 [0.13, 0.14] | 0.16 [0.15, 0.16] | 0.19 [0.19, 0.20] |
| acs_age65_plus | 0.22 [0.22, 0.23] | 0.17 [0.17, 0.18] | 0.23 [0.22, 0.23] | 0.20 [0.20, 0.21] | 0.15 [0.15, 0.16] | 0.16 [0.16, 0.17] | 0.19 [0.19, 0.19] |
| acs_renter_rate | 0.22 [0.21, 0.22] | 0.27 [0.26, 0.28] | 0.23 [0.23, 0.24] | 0.27 [0.26, 0.27] | 0.40 [0.39, 0.41] | 0.31 [0.30, 0.32] | 0.31 [0.30, 0.32] |
| acs_black_nh | 0.01 [0.01, 0.02] | 0.06 [0.05, 0.07] | 0.05 [0.04, 0.06] | 0.05 [0.04, 0.05] | 0.19 [0.17, 0.20] | 0.03 [0.03, 0.04] | 0.38 [0.36, 0.40] |
| acs_hispanic | 0.04 [0.04, 0.05] | 0.09 [0.08, 0.09] | 0.07 [0.06, 0.08] | 0.06 [0.06, 0.06] | 0.16 [0.14, 0.17] | 0.48 [0.45, 0.51] | 0.05 [0.05, 0.06] |

## Stability
| cluster_id | cluster_label | n_counties | stability_mean | stability_median | share_unstable | kept_by_weighted_kmeans | kept_by_gmm | kept_by_ward | consensus_mean |
|---|---|---|---|---|---|---|---|---|---|
| 0 | Low-Vulnerability Older Small-Town | 721 | 0.905 | 0.99 | 0.168 | 0.997 | 0.592 | 0.786 | 0.828 |
| 1 | Affluent Well-Connected Metro | 460 | 0.902 | 0.99 | 0.159 | 0.372 | 0.524 | 0.483 | 0.579 |
| 2 | Infrastructure-Poor Rural | 434 | 0.848 | 0.99 | 0.276 | 0.857 | 0.359 | 0.717 | 0.699 |
| 3 | Well-Connected Moderate | 675 | 0.887 | 0.98 | 0.207 | 0.074 | 0.422 | 0.493 | 0.48 |
| 4 | Dense Diverse Urban | 328 | 0.921 | 0.99 | 0.134 | 0.323 | 0.637 | 0.631 | 0.638 |
| 5 | High-Vulnerability Rural, High Hispanic Share | 217 | 0.95 | 1.0 | 0.092 | 0.276 | 0.871 | 0.7 | 0.707 |
| 6 | High-Vulnerability Multiple-Barrier | 309 | 0.929 | 0.99 | 0.12 | 0.0 | 0.909 | 0.57 | 0.609 |
