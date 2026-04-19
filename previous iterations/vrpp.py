import sys
import heapq
import time # Import time module

def two_opt(route, D, max_iter):
    # ... (two_opt function definition remains the same) ...
    n = len(route)
    if n <= 4: return route
    improved = True
    iteration = 0
    while improved and iteration < max_iter:
        improved = False
        iteration += 1
        for i in range(1, n - 2):
            for j in range(i + 1, n - 1):
                if (D[route[i - 1]][route[i]] + D[route[j]][route[j + 1]]) > \
                   (D[route[i - 1]][route[j]] + D[route[i]][route[j + 1]]):
                    route[i:j + 1] = reversed(route[i:j + 1])
                    improved = True
    return route


def main():
    start_time = time.time() #<--- Add start time

    # --- Input Reading ---
    data = sys.stdin.read().strip().split()
    if not data: return
    index = 0
    # Using direct access assuming valid input for submission standard
    n = int(data[index]); index += 1
    Q = int(data[index]); index += 1
    D = [];
    for i in range(n): D.append(list(map(int, data[index:index + n]))); index += n
    demand = list(map(int, data[index:index + n])); index += n

    # --- Construction Heuristic Selection ---
    N_THRESHOLD = 600
    savings = []

    if n <= N_THRESHOLD:
        # Using Standard Clarke-Wright
        for i in range(1, n):
            for j in range(i + 1, n):
                # Assuming valid distances
                current_saving = D[0][i] + D[0][j] - D[i][j]
                if current_saving > 0:
                    savings.append((current_saving, i, j))
    else:
        # Using Pruned Clarke-Wright (K-NN)
        K_NEIGHBORS = 75
        neighbors = {}

        for i in range(1, n):
            customer_distances = []
            for j in range(1, n):
                if i == j: continue
                customer_distances.append((D[i][j], j))

            if customer_distances: # Check list not empty
                num_to_find = min(K_NEIGHBORS, len(customer_distances)) # Ensure k <= list size
                if num_to_find > 0:
                     k_nearest = heapq.nsmallest(num_to_find, customer_distances)
                     neighbors[i] = {neighbor_idx for dist, neighbor_idx in k_nearest}
                else: # Should not happen if n > 1
                     neighbors[i] = set()
            else: # Should only happen if n=1
                 neighbors[i] = set()


        for i in range(1, n):
            for j in neighbors.get(i, set()):
                if j > i:
                    current_saving = D[0][i] + D[0][j] - D[i][j]
                    if current_saving > 0:
                        savings.append((current_saving, i, j))

    # --- Sort Savings ---
    savings.sort(reverse=True, key=lambda x: x[0])

    # --- Initialization ---
    routes = {}
    route_demand = {}
    for i in range(1, n): routes[i] = [0, i, 0]; route_demand[i] = demand[i]
    customer_route = {i: i for i in range(1, n)}

    # --- Merge Loop ---
    # Using direct access based on your fastest version logic
    for saving, i, j in savings:
        if i not in customer_route or j not in customer_route: continue
        route_i_id = customer_route[i]
        route_j_id = customer_route[j]
        if route_i_id == route_j_id: continue
        if route_i_id not in routes or route_j_id not in routes: continue

        if route_demand[route_i_id] + route_demand[route_j_id] > Q: continue

        r_i = routes[route_i_id]; r_j = routes[route_j_id]
        merged = False
        if r_i[-2] == i and r_j[1] == j:
             new_route = r_i[:-1] + r_j[1:]; routes[route_i_id] = new_route
             route_demand[route_i_id] += route_demand[route_j_id]
             for c in r_j:
                 if c != 0: customer_route[c] = route_i_id
             del routes[route_j_id]; del route_demand[route_j_id]; merged = True
        elif not merged and r_j[-2] == j and r_i[1] == i:
             new_route = r_j[:-1] + r_i[1:]; routes[route_j_id] = new_route
             route_demand[route_j_id] += route_demand[route_i_id]
             for c in r_i:
                 if c != 0: customer_route[c] = route_j_id
             del routes[route_i_id]; del route_demand[route_i_id]; merged = True

    # --- Apply 2-Opt ---
    optimized_routes = {}
    for route_id, route_list in routes.items():
        max_iter = 25 if len(route_list) < 20 else 50
        optimized_routes[route_id] = two_opt(list(route_list), D, max_iter)

    # --- Print Solution Routes to stdout ---
    for route in optimized_routes.values():
        print(" ".join(map(str, route)))

    # --- ADDED: Calculate total distance and print stats to stderr ---
    total_distance = 0
    for route in optimized_routes.values(): # optimized_routes is a dictionary
        for i in range(len(route) - 1):
            node1, node2 = route[i], route[i+1]
            if 0 <= node1 < n and 0 <= node2 < n: # Basic index check
                 total_distance += D[node1][node2]
            else:
                 # This case should ideally not happen if routes are built correctly
                 sys.stderr.write(f"Warning: Invalid node index during distance calc: {node1} or {node2} in route {route}\n")

    end_time = time.time() #<--- Add end time measurement

    # Print stats to stderr
    sys.stderr.write(f"N={n}, Used={'Standard CW' if n <= N_THRESHOLD else f'Pruned CW (K={K_NEIGHBORS})'}\n") # Added which method was used
    sys.stderr.write(f"Total Distance: {total_distance}\n")
    sys.stderr.write(f"Runtime: {end_time - start_time:.6f} seconds\n")
    # --- End of added section ---


if __name__ == "__main__":
    main()