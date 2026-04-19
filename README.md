# Vehicle Routing Optimisation using Clarke–Wright Savings and 2-Opt

## Overview

This project implements a two-phase heuristic solution to the Capacitated Vehicle Routing Problem (CVRP), designed to balance solution quality with computational efficiency.

The algorithm:

* Minimises total travel distance
* Reduces the number of vehicles used
* Enforces strict capacity constraints
* Produces valid depot-based routes

The implementation combines a greedy construction heuristic (Clarke–Wright) with a local search refinement step (2-Opt), enabling strong performance across small to medium-sized instances.

## Problem Definition

The Capacitated Vehicle Routing Problem (CVRP) requires determining optimal delivery routes from a central depot to a set of customers.

Constraints:

* Each route starts and ends at the depot (node `0`)
* Each customer has a demand
* Each vehicle has a maximum capacity `Q`
* Total demand on a route must not exceed `Q`

## Methodology

The solution follows a two-phase approach:

1. Route Construction – Clarke–Wright Savings Algorithm
2. Route Refinement – 2-Opt Local Search

## Phase 1 – Clarke–Wright Savings Algorithm

### Savings Function

For each pair of customers `i` and `j`, the algorithm computes:

```
s(i, j) = D(0, i) + D(0, j) - D(i, j)
```

Where:

* `D(a, b)` is the distance between nodes `a` and `b`
* `0` represents the depot

Only positive savings are considered.

### Initialisation

Each customer starts as an individual route:

```
0 → i → 0
```

Data structures:

* `routes`: maps route ID → route sequence
* `route_demand`: total demand per route
* `customer_route`: tracks which route each customer belongs to

### Savings Computation

* Iterate through all customer pairs `(i, j)`
* Compute savings if distances are valid
* Store `(saving, i, j)` tuples
* Sort in descending order of savings

### Greedy Route Merging

Savings are processed in descending order.

For each `(saving, i, j)`:

1. Identify routes containing `i` and `j`
2. Skip if both belong to the same route
3. Check feasibility before merging

### Merge Conditions

A merge is allowed only if:

#### 1. Structural Validity

One of the following must hold:

* `i` is at the end of its route and `j` is at the start of its route:

  ```
  r_i[-2] == i and r_j[1] == j
  ```

* OR the reverse:

  ```
  r_j[-2] == j and r_i[1] == i
  ```

This ensures only route endpoints are merged.

#### 2. Capacity Constraint

```
route_demand[i] + route_demand[j] ≤ Q
```

### Route Merge Operation

Routes are merged by removing duplicate depot nodes:

```
new_route = r_i[:-1] + r_j[1:]
```

After merging:

* Route demand is updated
* Customer-to-route mappings are updated
* Old route entries are removed

## Phase 2 – 2-Opt Local Search

### Objective

Improve each constructed route by removing unnecessary detours.

### Algorithm

For each route:

1. Select two edges `(A → B)` and `(C → D)`
2. Replace with `(A → C)` and `(B → D)`
3. Accept the swap if it reduces total distance

### Implementation Details

From the implementation :

* Applied to each route after construction
* Iterative improvement until:

  * No further improvement, or
  * Maximum iterations reached

Adaptive iteration limits:

* `max_iter = 25` for small routes
* `max_iter = 50` for larger routes

This balances optimisation quality with runtime.

## Input Format

The program reads from **standard input**:

```
n Q
D[0][0] D[0][1] ... D[0][n-1]
...
D[n-1][0] ... D[n-1][n-1]
demand[0] demand[1] ... demand[n-1]
```

Where:

* `n` = number of nodes (including depot)
* `Q` = vehicle capacity
* `D` = distance matrix (n × n)
* `demand[i]` = demand of node `i`

Notes:

* Node `0` is the depot
* `demand[0]` is typically `0`

## Output Format

Each line represents one route:

```
0 i j k ... 0
```

* Routes start and end at depot `0`
* Each route is printed on a new line

## How to Run

### 1. Prepare Input File

Example `input.txt`:

```
5 75
0 10 20 30 40
10 0 15 25 35
20 15 0 18 28
30 25 18 0 12
40 35 28 12 0
0 10 20 15 25
```

### 2. Run the Program

```bash
python vrpfinal.py < input.txt
```

### 3. Optional Profiling

```bash
python -m cProfile -o profile_stats vrpfinal.py < input.txt
```

Then inspect:

```python
import pstats
p = pstats.Stats('profile_stats')
p.sort_stats('cumulative').print_stats(15)
```

## Time Complexity

| Component           | Complexity            |
| ------------------- | --------------------- |
| Savings computation | O(n²)                 |
| Sorting savings     | O(n² log n)           |
| Route merging       | up to O(n³)           |
| 2-Opt refinement    | depends on iterations |

### Overall

* Typical case: O(n² log n)
* Worst case: O(n³)

## Performance Characteristics

* Rapid reduction in number of routes due to greedy merging
* 2-Opt provides consistent distance improvements
* Low overhead for refinement compared to construction phase

## Design Trade-offs

### Strengths

* Efficient and scalable for moderate problem sizes
* Deterministic and interpretable
* Modular design allows easy extension

### Limitations

* Only route endpoints can be merged
* Greedy ordering may miss globally optimal merges

## Profiling and Runtime Analysis

To evaluate the computational trade-offs between route construction and refinement, Python profiling was conducted using `cProfile`.

### Methodology

```bash
python -m cProfile -o profile_stats vrpfinal.py < input.txt
```
The profiling results were analysed using:

```python
import pstats
p = pstats.Stats('profile_stats')
p.sort_stats('cumulative').print_stats(15)
```

### Key Finding

The profiling results show that the **Clarke–Wright route construction dominates the runtime**, while the **2-Opt local search contributes negligible overhead**.

This is consistent with the algorithmic structure:

* Clarke–Wright performs ( O(n^2) ) savings computation and sorting
* 2-Opt operates on already reduced route sizes

### Implication

This validates an important design decision:

* 2-Opt provides **consistent route quality improvements**
* It incurs **minimal additional computational cost**
* Therefore, it is effectively a **"free" optimisation step**

### Profiling Output

![Profiling Results](./assets/Profiling.jpg)

## Alternative Approaches Explored

### Nearest Neighbour

* Faster construction
* Significantly worse route quality

### K-Nearest Neighbour Pruning

* Reduced computation for large inputs
* Required dataset-specific tuning
* Poor generalisability

## Conclusion

This project demonstrates a structured and practical approach to solving CVRP using a hybrid heuristic framework.

* Clarke–Wright efficiently constructs feasible routes
* 2-Opt improves route quality with minimal overhead
* Combined approach delivers strong performance under realistic constraints

## Reference Implementation

Core implementation available in:

* `vrpfinal.py` 