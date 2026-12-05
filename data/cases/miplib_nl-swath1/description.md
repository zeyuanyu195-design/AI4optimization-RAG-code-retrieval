A radar surveillance center plans activity levels across candidate actions `1..N_ACTIONS` for an airborne sensor platform to minimize total weighted mission cost, using weights from `data/objective_terms.csv` (`0` if omitted).

Action domains follow three contiguous index ranges from `data/parameters.csv`:
- Quantity actions (`QUANTITY_ACTION_START..QUANTITY_ACTION_END`): continuous `>= 0` (unbounded above).
- Share actions (`SHARE_ACTION_START..SHARE_ACTION_END`): continuous in `[0, 1]`.
- Commitment actions (`COMMITMENT_ACTION_START..COMMITMENT_ACTION_END`): binary `{0, 1}`.

Five operational rule families govern the plan:
1. Coverage packages (`N_COVERAGE_PACKAGES`): For each package in `data/coverage_package_options.csv`, the activity sum over its listed actions equals `1`.
2. Configuration packages (`N_CONFIGURATION_PACKAGES`): For each package in `data/configuration_package_options.csv`, the activity sum over its listed actions equals `1`.
3. Route continuity checkpoints: For `ci` in `0..N_PATH_CHECKPOINTS - 1`, set `lane = ci // CHECKPOINTS_PER_LANE` and `off = ci % CHECKPOINTS_PER_LANE`. The raw leave window starts at `ls = CHECKPOINT_LEAVE_WINDOW_FIRST_ACTION_ID + ci * CHECKPOINT_LEAVE_WINDOW_STEP` with length `CHECKPOINT_LEAVE_WINDOW_LENGTH`, minus one disabled block of size `dbs = DISABLED_BLOCK_SIZE` starting at `ls + lane * DISABLED_BLOCK_SHIFT_PER_LANE`. The enter set joins singleton `CHECKPOINT_SINGLETON_FIRST_ACTION_ID + ci` with the `CHECKPOINT_ENTER_AP_LENGTH`-term progression starting at `CHECKPOINT_ENTER_AP_FIRST_ACTION_ID + ci` (step `CHECKPOINT_ENTER_AP_STEP`); when `lane >= 1`, progression slice `[dbs*(lane-1) : dbs*lane]` is replaced by `dbs` terms from `CHECKPOINT_ENTER_REPLACEMENT_BASE_ACTION_ID + dbs*(lane-1) + off` with step `CHECKPOINT_ENTER_REPLACEMENT_STEP`. Leaving and entering activity sums must match at every checkpoint.
4. Time-window budgets: Reusable block `b` (`0..N_TIME_BLOCKS - 1`) spans `TIME_BLOCK_SIZE` consecutive actions from `TIME_BLOCK_FIRST_ACTION_ID + b * TIME_BLOCK_STEP`. For every ordered pair `pb != mb`, `UNIT_WEIGHT` times block `pb` minus `UNIT_WEIGHT` times block `mb` plus `COARSE_WEIGHT` times the companion set is at most `TIME_WINDOW_RHS`, where the companion set has `TIME_WINDOW_COARSE_BLOCK_COUNT` blocks of size `TIME_WINDOW_COARSE_BLOCK_SIZE` at stride `TIME_WINDOW_COARSE_BLOCK_STRIDE` from `TIME_WINDOW_COARSE_BASE_ACTION_ID + mb * TIME_BLOCK_SIZE + pb * TIME_WINDOW_COARSE_PLUS_STRIDE`.
5. Disabled actions: All actions in checkpoint disabled blocks and tail range `DISABLED_TAIL_START_ACTION_ID..DISABLED_TAIL_END_ACTION_ID` are fixed to `0`.

Available input files:
- `data/parameters.csv` — scalar indexing and policy parameters (`parameter, value`).
- `data/objective_terms.csv` — nonzero mission cost weights (`action_id, score_weight`).
- `data/coverage_package_options.csv` — coverage package memberships (`coverage_package_id, action_id`).
- `data/configuration_package_options.csv` — configuration package memberships (`configuration_package_id, action_id`).
