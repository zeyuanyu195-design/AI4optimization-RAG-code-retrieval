A hospital schedules nurses across `num_days` days spanning complete weekends. Each day offers work shifts plus `"None"` (day off). Each nurse holds a subset of skills and may declare daily preferences (`day_off`, `day_on`, `shift_on`, `shift_off`) with violation penalties. Minimum staffing demand is specified per day, work shift, and skill.

Each nurse receives one daily assignment and, when working, performs one held skill. Assigned nurses plus penalized shortfall meet demand, and hard forbidden multi-day shift sequences are prohibited.

Soft rules penalize:
- Total working days outside `[min, max]` and worked weekends above `max` (working any shift on a weekend's Friday/Saturday/Sunday marks it worked).
- Consecutive working days and consecutive days off outside `[min, max]`: `max + 1`-day windows penalize excess days, and interior streaks shorter than `min` (excluding day 1 and `num_days`) incur per-streak penalties.
- Consecutive identical work shifts and consecutive worked weekends above `max` in `max + 1` windows.
- Identical-weekend mismatches (binary penalty if any weekend day's assignment differs from its first day).

Minimize total shortfall, roster-rule, and preference penalties.

Available input files:
- data/instance.json: `instance_metadata.num_days`, `shifts`, `skills`, `nurses` (`id`, `skills`, `preferences`), `weekends` (`week`, `friday`/`saturday`/`sunday`), `demand`, `constraints` (`hard_constraints`, `soft_constraints`), `unsatisfied_demand_penalty`.
