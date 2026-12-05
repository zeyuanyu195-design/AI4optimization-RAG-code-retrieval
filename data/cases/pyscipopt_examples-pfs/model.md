Sets
- M = {1, ..., m}: ordered machines (data/parameters.csv: num_machines)
- J = {1, ..., n}: jobs to be scheduled (data/parameters.csv: num_jobs)
- K = {1, ..., n}: sequence positions in the common permutation

Parameters
- n: number of jobs (data/parameters.csv: num_jobs)
- m: number of machines (data/parameters.csv: num_machines)
- p_{i,j}: processing time of job j on machine i (data/processing_times.csv: processing_time)

Variables
- x_{j,k} in {0, 1}: 1 if job j is assigned to sequence position k, 0 otherwise, for all j in J, k in K
- s_{i,k} >= 0, continuous: start time of the job in sequence position k on machine i, for all i in M, k in K
- f_{i,k} >= 0, continuous: finish time of the job in sequence position k on machine i, for all i in M, k in K

Objective
- min f_{m,n}

Constraints
- Job assignment: sum_{k in K} x_{j,k} = 1, for all j in J
- Position assignment: sum_{j in J} x_{j,k} = 1, for all k in K
- Machine sequencing: f_{i,k} <= s_{i,k+1}, for all i in M, k in {1, ..., n - 1}
- Job routing across machines: f_{i,k} <= s_{i+1,k}, for all i in {1, ..., m - 1}, k in K
- Processing duration: s_{i,k} + sum_{j in J} p_{i,j} * x_{j,k} <= f_{i,k}, for all i in M, k in K
