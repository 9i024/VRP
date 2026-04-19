import sys
import time

def main():
    start_time = time.time()

    # Read input data
    data = sys.stdin.read().strip().split()
    if not data:
        return
    index = 0

    # Read number of locations and vehicle capacity
    n = int(data[index])
    index += 1
    Q = int(data[index])
    index += 1

    # Read distance matrix
    D = []
    for i in range(n):
        row = list(map(int, data[index:index+n]))
        D.append(row)
        index += n

    # Read demand
    demand = list(map(int, data[index:index+n]))
    index += n

    # Initialize each customer with its own route
    routes = {i: [0, i, 0] for i in range(1, n)}
    route_demand = {i: demand[i] for i in range(1, n)}
    customer_route = {i: i for i in range(1, n)}

    # Compute savings (but only store the promising ones)
    savings = []
    for i in range(1, n):
        for j in range(i+1, n):
            saving = D[0][i] + D[0][j] - D[i][j]
            # Only store savings that are positive
            if saving > 0:
                savings.append((saving, i, j))

    # Sort savings (descending order)
    savings.sort(reverse=True, key=lambda x: x[0])

    # Efficiently merge routes
    for saving, i, j in savings:
        route_i = customer_route.get(i, -1)
        route_j = customer_route.get(j, -1)

        # Skip if already in the same route or if one route was removed
        if route_i == route_j or route_i not in routes or route_j not in routes:
            continue

        r_i = routes[route_i]
        r_j = routes[route_j]

        # Early check for valid positions (must be at ends)
        valid_merge = False
        if r_i[-2] == i and r_j[1] == j:
            valid_merge = True
        elif r_j[-2] == j and r_i[1] == i:
            valid_merge = True
        
        if not valid_merge:
            continue

        # Merge only if capacity constraint is satisfied
        if route_demand[route_i] + route_demand[route_j] <= Q:
            # Perform the merge
            if r_i[-2] == i and r_j[1] == j:
                new_route = r_i[:-1] + r_j[1:]
            else:  # r_j[-2] == j and r_i[1] == i
                new_route = r_j[:-1] + r_i[1:]

            # Update route tracking
            routes[route_i] = new_route
            route_demand[route_i] += route_demand[route_j]
            
            # Update customer_route mapping (more efficiently)
            for customer in r_j:
                if customer != 0:
                    customer_route[customer] = route_i

            # Remove merged route
            del routes[route_j]
            del route_demand[route_j]

    # Quick local optimization only for promising routes
    for route_id in list(routes.keys()):
        route = routes[route_id]
        if len(route) >= 5:  # Only optimize routes with at least 3 customers
            fast_local_search(route, D)

    # Print routes
    for route in routes.values():
        print(" ".join(map(str, route)))

    # Compute total distance
    total_distance = sum(D[route[i]][route[i+1]] for route in routes.values() for i in range(len(route)-1))

    # Print performance metrics
    sys.stderr.write(f"Total Distance: {total_distance}\n")
    sys.stderr.write(f"Runtime: {time.time() - start_time:.6f} seconds\n")

def fast_local_search(route, D):
    """Very light in-place 2-opt that only looks at obvious improvements."""
    improvements = True
    iterations = 0
    max_iterations = 2  # Very limited iterations
    
    while improvements and iterations < max_iterations:
        improvements = False
        iterations += 1
        
        # Only check a limited number of swaps
        for i in range(1, len(route) - 2):
            # Only check adjacent or near-adjacent segments
            for j in range(i + 1, min(i + 3, len(route) - 1)):
                # Calculate distance change
                current = D[route[i-1]][route[i]] + D[route[j]][route[j+1]]
                new = D[route[i-1]][route[j]] + D[route[i]][route[j+1]]
                
                if new < current:
                    # In-place reversal
                    route[i:j+1] = reversed(route[i:j+1])
                    improvements = True
                    break
            
            if improvements:
                break

if __name__ == "__main__":
    main()