# Các so sánh ghép cặp

Khoảng bootstrap theo bản ghi, có điều kiện trên mô hình đã học. Các khoảng không bao gồm bất định chọn cấu hình hoặc ngày mới.

## 5 seed đầu

| Ứng viên − đối chứng | Tiêu chí | ΔV | Khoảng 95% | Khoảng 98,33% |
|---|---|---|---|---|
| `gibbs_hard_spectral` − `gibbs_hard_random` | full | +0.00044 | [-0.01817; +0.01264] | [-0.02208; +0.01575] |
| `gibbs_hard_spectral` − `gibbs_hard_random` | day | +0.00364 | [-0.02314; +0.03112] | [-0.03003; +0.03695] |
| `gibbs_joint_spectral` − `gibbs_joint_random` | full | +0.00807 | [-0.00674; +0.01908] | [-0.00979; +0.02180] |
| `gibbs_joint_spectral` − `gibbs_joint_random` | day | -0.04313 | [-0.08348; -0.00952] | [-0.09142; -0.00158] |
| `map_joint_spectral` − `map_joint_random` | full | +0.03740 | [+0.01664; +0.05492] | [+0.01223; +0.05851] |
| `map_joint_spectral` − `map_joint_random` | day | +0.08147 | [+0.02167; +0.13585] | [+0.00671; +0.14552] |
| `map_joint_spectral_r1` − `map_joint_spectral` | full | +0.04886 | [+0.02033; +0.07103] | [+0.01519; +0.07616] |
| `map_joint_spectral_r1` − `map_joint_spectral` | day | -0.00957 | [-0.07562; +0.04597] | [-0.08613; +0.06253] |
| `map_joint_spectral_r1` − `map_joint_random_r1` | full | +0.00523 | [-0.00818; +0.01617] | [-0.01089; +0.01863] |
| `map_joint_spectral_r1` − `map_joint_random_r1` | day | +0.02390 | [+0.00294; +0.05747] | [-0.00041; +0.06680] |
| `map_overlap_spectral_r1` − `map_joint_spectral_r1` | full | -0.00949 | [-0.01868; +0.00001] | [-0.02108; +0.00238] |
| `map_overlap_spectral_r1` − `map_joint_spectral_r1` | day | -0.02741 | [-0.06919; -0.00302] | [-0.08006; +0.00013] |
| `map_duration_spectral_r1` − `map_overlap_spectral_r1` | full | -0.00054 | [-0.01254; +0.00958] | [-0.01455; +0.01163] |
| `map_duration_spectral_r1` − `map_overlap_spectral_r1` | day | +0.01297 | [+0.00069; +0.02513] | [-0.00186; +0.02826] |
| `map_duration_spectral_r0` − `map_overlap_spectral_r0` | full | -0.02294 | [-0.05003; +0.00121] | [-0.05746; +0.00729] |
| `map_duration_spectral_r0` − `map_overlap_spectral_r0` | day | +0.02291 | [+0.00072; +0.04056] | [-0.00298; +0.04547] |
| `map_sqrt_duration_spectral_r1` − `map_overlap_spectral_r1` | full | -0.00305 | [-0.01319; +0.00654] | [-0.01514; +0.00864] |
| `map_sqrt_duration_spectral_r1` − `map_overlap_spectral_r1` | day | +0.02052 | [-0.00036; +0.06007] | [-0.00187; +0.07085] |
| `map_overlap_spectral_r1` − `map_overlap_shuffle_spectral_r1` | full | -0.00347 | [-0.00918; +0.00154] | [-0.01071; +0.00213] |
| `map_overlap_spectral_r1` − `map_overlap_shuffle_spectral_r1` | day | +0.00732 | [-0.00075; +0.01502] | [-0.00217; +0.01721] |
| `map_duration_spectral_r1` − `map_duration_shuffle_spectral_r1` | full | +0.00064 | [-0.01120; +0.01073] | [-0.01325; +0.01268] |
| `map_duration_spectral_r1` − `map_duration_shuffle_spectral_r1` | day | +0.00753 | [-0.02644; +0.03052] | [-0.03639; +0.03370] |
| `gibbs_joint_spectral` − `source_gibbs` | full | +0.03158 | [+0.01643; +0.04691] | [+0.01330; +0.05106] |
| `gibbs_joint_spectral` − `source_gibbs` | day | -0.01110 | [-0.05587; +0.04516] | [-0.06655; +0.05808] |
| `map_joint_spectral_r1` − `source_gibbs` | full | +0.09315 | [+0.06549; +0.11156] | [+0.06149; +0.11702] |
| `map_joint_spectral_r1` − `source_gibbs` | day | +0.04893 | [+0.02041; +0.06571] | [+0.01653; +0.07096] |
| `map_duration_spectral_r1` − `source_gibbs` | full | +0.08311 | [+0.05404; +0.10282] | [+0.04852; +0.10760] |
| `map_duration_spectral_r1` − `source_gibbs` | day | +0.03449 | [-0.01895; +0.05985] | [-0.03372; +0.06738] |
| `map_joint_spectral` − `source_gibbs` | full | +0.04429 | [+0.01791; +0.06744] | [+0.01160; +0.07275] |
| `map_joint_spectral` − `source_gibbs` | day | +0.05850 | [-0.00647; +0.11828] | [-0.02212; +0.12966] |
| `gibbs_joint_spectral` − `spectral_native` | full | -0.06622 | [-0.08682; -0.03665] | [-0.09280; -0.03077] |
| `gibbs_joint_spectral` − `spectral_native` | day | -0.03565 | [-0.08498; +0.02793] | [-0.09773; +0.04024] |
| `map_joint_spectral_r1` − `spectral_native` | full | -0.00465 | [-0.02502; +0.01582] | [-0.02961; +0.02032] |
| `map_joint_spectral_r1` − `spectral_native` | day | +0.02437 | [-0.00363; +0.04003] | [-0.00887; +0.04572] |
| `map_duration_spectral_r1` − `spectral_native` | full | -0.01469 | [-0.03371; +0.00401] | [-0.03805; +0.00844] |
| `map_duration_spectral_r1` − `spectral_native` | day | +0.00993 | [-0.03906; +0.03508] | [-0.05541; +0.03953] |
| `map_joint_spectral` − `spectral_native` | full | -0.05351 | [-0.07579; -0.02458] | [-0.08223; -0.01892] |
| `map_joint_spectral` − `spectral_native` | day | +0.03395 | [-0.02965; +0.09562] | [-0.04612; +0.10637] |
| `gibbs_joint_spectral` − `pam_l2` | full | -0.02254 | [-0.05487; +0.01236] | [-0.06207; +0.01870] |
| `gibbs_joint_spectral` − `pam_l2` | day | -0.13477 | [-0.18864; -0.07557] | [-0.20143; -0.06606] |
| `map_joint_spectral_r1` − `pam_l2` | full | +0.03902 | [+0.00946; +0.06190] | [+0.00437; +0.06753] |
| `map_joint_spectral_r1` − `pam_l2` | day | -0.07475 | [-0.13760; -0.03793] | [-0.15356; -0.02825] |
| `map_duration_spectral_r1` − `pam_l2` | full | +0.02899 | [-0.00270; +0.05313] | [-0.00734; +0.05896] |
| `map_duration_spectral_r1` − `pam_l2` | day | -0.08919 | [-0.15278; -0.04817] | [-0.16495; -0.03826] |
| `map_joint_spectral` − `pam_l2` | full | -0.00983 | [-0.04561; +0.02616] | [-0.05336; +0.03376] |
| `map_joint_spectral` − `pam_l2` | day | -0.06518 | [-0.13239; -0.00171] | [-0.14820; +0.00765] |

## 10 seed

| Ứng viên − đối chứng | Tiêu chí | ΔV | Khoảng 95% | Khoảng 98,33% |
|---|---|---|---|---|
| `gibbs_joint_spectral` − `gibbs_joint_random` | full | +0.01254 | [-0.00082; +0.02266] | [-0.00327; +0.02503] |
| `gibbs_joint_spectral` − `gibbs_joint_random` | day | -0.05561 | [-0.09382; -0.02015] | [-0.10215; -0.01036] |
| `map_joint_spectral_r1` − `map_joint_spectral` | full | +0.04886 | [+0.02033; +0.07103] | [+0.01519; +0.07616] |
| `map_joint_spectral_r1` − `map_joint_spectral` | day | -0.00986 | [-0.07599; +0.04530] | [-0.08596; +0.06209] |
| `map_overlap_spectral_r1` − `map_joint_spectral_r1` | full | -0.00949 | [-0.01868; +0.00001] | [-0.02108; +0.00238] |
| `map_overlap_spectral_r1` − `map_joint_spectral_r1` | day | -0.02719 | [-0.06893; -0.00250] | [-0.08078; +0.00056] |
| `map_duration_spectral_r1` − `map_overlap_spectral_r1` | full | -0.00054 | [-0.01254; +0.00958] | [-0.01455; +0.01163] |
| `map_duration_spectral_r1` − `map_overlap_spectral_r1` | day | +0.01222 | [-0.00022; +0.02483] | [-0.00276; +0.02754] |
| `gibbs_joint_spectral` − `spectral_native` | full | -0.06838 | [-0.08728; -0.03949] | [-0.09348; -0.03442] |
| `gibbs_joint_spectral` − `spectral_native` | day | -0.04714 | [-0.09909; +0.02107] | [-0.11149; +0.03310] |
| `map_joint_spectral_r1` − `spectral_native` | full | -0.00465 | [-0.02502; +0.01582] | [-0.02961; +0.02032] |
| `map_joint_spectral_r1` − `spectral_native` | day | +0.02441 | [-0.00372; +0.04027] | [-0.00904; +0.04597] |
| `map_duration_spectral_r1` − `spectral_native` | full | -0.01469 | [-0.03371; +0.00401] | [-0.03805; +0.00844] |
| `map_duration_spectral_r1` − `spectral_native` | day | +0.00944 | [-0.03962; +0.03475] | [-0.05612; +0.03932] |
| `map_joint_spectral` − `spectral_native` | full | -0.05351 | [-0.07579; -0.02458] | [-0.08223; -0.01892] |
| `map_joint_spectral` − `spectral_native` | day | +0.03427 | [-0.02925; +0.09607] | [-0.04581; +0.10667] |
| `gibbs_joint_spectral` − `pam_l2` | full | -0.02470 | [-0.05621; +0.00933] | [-0.06319; +0.01574] |
| `gibbs_joint_spectral` − `pam_l2` | day | -0.14682 | [-0.20108; -0.08439] | [-0.21477; -0.07477] |
| `map_joint_spectral_r1` − `pam_l2` | full | +0.03902 | [+0.00946; +0.06190] | [+0.00437; +0.06753] |
| `map_joint_spectral_r1` − `pam_l2` | day | -0.07527 | [-0.13802; -0.03806] | [-0.15394; -0.02867] |
| `map_duration_spectral_r1` − `pam_l2` | full | +0.02899 | [-0.00270; +0.05313] | [-0.00734; +0.05896] |
| `map_duration_spectral_r1` − `pam_l2` | day | -0.09024 | [-0.15364; -0.04893] | [-0.16542; -0.03921] |
| `map_joint_spectral` − `pam_l2` | full | -0.00983 | [-0.04561; +0.02616] | [-0.05336; +0.03376] |
| `map_joint_spectral` − `pam_l2` | day | -0.06541 | [-0.13233; -0.00224] | [-0.14845; +0.00827] |
