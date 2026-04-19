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

    # Compute and filter savings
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
        # Quick access with defaults
        route_i = customer_route.get(i, -1)
        route_j = customer_route.get(j, -1)

        # Skip if already in the same route or if one route was removed
        if route_i == route_j or route_i not in routes or route_j not in routes:
            continue

        r_i = routes[route_i]
        r_j = routes[route_j]

        # Merge only if capacity constraint is satisfied
        if route_demand[route_i] + route_demand[route_j] <= Q:
            # Check valid merges (start-end or end-start)
            if r_i[-2] == i and r_j[1] == j:
                new_route = r_i[:-1] + r_j[1:]
            elif r_j[-2] == j and r_i[1] == i:
                new_route = r_j[:-1] + r_i[1:]
            else:
                continue  # Invalid merge

            # Update route tracking
            routes[route_i] = new_route
            route_demand[route_i] += route_demand[route_j]
            
            # More efficient updating of customer route mapping
            for customer in r_j:
                if customer != 0:
                    customer_route[customer] = route_i

            # Remove merged route
            del routes[route_j]
            del route_demand[route_j]

    # Print routes
    for route in routes.values():
        print(" ".join(map(str, route)))

    # Compute total distance
    total_distance = sum(D[route[i]][route[i+1]] for route in routes.values() for i in range(len(route)-1))

    # Print performance metrics
    sys.stderr.write(f"Total Distance: {total_distance}\n")
    sys.stderr.write(f"Runtime: {time.time() - start_time:.6f} seconds\n")

if __name__ == "__main__":
    main()