A regional electricity system operator in Georgia must schedule its power plants hour by hour for one summer day so that the hourly electricity demand (in MWh) is met exactly by the total generation of all plants. Each plant has an hourly generation capacity and belongs to a plant type and uses a fuel type.

In every hour each plant is either on or off. A plant that is off generates nothing; a plant that is on must generate at least a minimum fraction of its capacity and at most its capacity. The minimum fraction and the ramping limit depend on the plant type, and nuclear plants are must-run units that may never generate less than their minimum fraction of capacity in any hour. Between consecutive hours, a plant's generation may increase or decrease by at most its ramp fraction times its capacity. The plant is "started up" in an hour when it changes from off to on and "shut down" when it changes from on to off; a start-up can only be recorded in an hour in which the plant is on, and a shut-down only in an hour in which it is off. No on/off history before the first hour is considered.

Costs come from the fuel type of each plant: a fuel cost per MWh generated, an operating cost for every hour the plant is on, and a start-up cost each time the plant is started; shutting a plant down costs the same as starting it up. In addition, three coal plants cause an hour-dependent public health cost per MWh generated; all other plants have no health cost.

Decide for every plant and hour whether it is on, whether it starts up or shuts down, and how much it generates, so as to minimize the total of fuel, health, operating, start-up and shut-down costs over the day.

Available input files (paths relative to working directory):
- data/plants.csv — one row per power plant. Columns: plant, plant_type, fuel_type, capacity_mwh (maximum generation per hour).
- data/plant_types.csv — operating rules per plant type. Columns: plant_type, min_output_fraction (minimum generation as a fraction of capacity when on), ramp_fraction (maximum hour-to-hour change as a fraction of capacity), must_run (1 if plants of this type must always generate at least their minimum).
- data/fuel_costs.csv — cost data per fuel type for the planning year. Columns: fuel_type, fuel_cost_per_mwh, operating_cost_per_hour_on, startup_cost.
- data/health_costs.csv — hourly health cost of the plants that have one. Columns: plant, hour, health_cost_per_mwh (plants not listed have zero health cost).
- data/demand.csv — one row per hour of the day. Columns: hour (1 to 24), demand_mwh.
