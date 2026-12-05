A logistics firm decides how many vehicles of each candidate type to purchase for an express parcel delivery fleet within a capital budget. Each vehicle type has a unit purchase price (in thousands of dollars), a daily parcel delivery capacity (parcels per day), and a top operating speed (in km/h). Vehicle purchases are nonnegative integers, total expenditure across all purchased vehicles cannot exceed the capital budget, and total daily delivery capacity of the purchased fleet must meet or exceed the required daily parcel demand.

A vehicle type belongs to the active fleet only if at least one vehicle of that type is purchased, enforced via a binary fleet-presence indicator bounded above by the integer quantity purchased. Fleet speed performance combines two metrics:
- Overall parcel-weighted fleet speed: the sum across vehicle types of daily capacity times quantity purchased times vehicle speed, divided by the required daily parcel demand.
- Advertised flagship top speed: the exact maximum of vehicle speed times the binary fleet-presence indicator over all candidate vehicle types, so only purchased vehicle types can set the advertised top speed (linearized by selecting one maximum-attaining vehicle type via binary selection indicators).

Determine the integer quantities of each vehicle type to purchase so as to maximize the overall parcel-weighted fleet speed plus the specified marketing weight multiplied by the advertised flagship top speed.

Available input files (paths relative to working directory):
- data/vehicles.csv — candidate express delivery vehicle types. Columns: vehicle, price, capacity, speed.
- data/parameters.csv — scalar planning parameters. Columns: parameter, value. Contains budget, parcels, weight.
