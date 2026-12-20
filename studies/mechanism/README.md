# Figure 3. Which conditions occur together?

Run `python -B plot.py` here to render PDF and PNG versions in `../../outputs/`. Panel A has [complete simulated draws](../../synthetic/labels/) and [independent scoring code](../../synthetic/verify_labels.py). Panels B and C use model probabilities. The plot reads only aggregate scores.

Each point is a survey mean over six matched blocks. Each block scores the same 15 item pairs in three age groups. Lower mean absolute error (MAE) in percentage points is better. The delta in each panel is the mean for triangles minus the mean for circles in that panel, calculated before rounding. Panel C uses the original correctly labeled program as its reference, not the reassigned program in B.

## A. Label permutation

The 24 blocks in matched.csv compare three fresh requests per block. The programs received the same numerical rates with correct descriptions (pair_C), IDs (pair_I), or the same descriptions assigned to other columns (pair_S). Each score uses the average of three sampled estimates before absolute deviations are taken. The ID square is a third comparator. The delta compares reassigned and correct descriptions.

## B. Interaction permutation

The columns C and C_wrong in placement_blocks.csv score the 24 correctly labeled models from A using exact probabilities. Each model is compared with a reassignment of the fitted interactions within age. The six item rates are restored. The permutation comes from that block's label comparison. This is a post hoc check.

## C. Fixed count distribution

The columns C and C_counts in law_check_blocks.csv score the same 24 models, after applying the same permutation and additionally restoring the full count distribution along with the six item rates. These exact probability fits can include higher order interactions. The script checks the original and the item-only fits against B using the independently recomputed columns C and C_margins. This is a post hoc check of the same programs.

## Separate analysis of 48 open programs

Section 4.3 and Appendix B report an additional check on the original 96-program experiment. In pair_moments_programs.csv, arms A and B supply 48 open models. The pairwise projection matches each original model's item and pair estimates. Count errors before and after this projection are count_original and count_projected. Those estimates have a different outcome and sample from Figure 3.
