#!/usr/bin/env python3
import sys
import time

def main():
    # Start timer for runtime evaluation
    start_time = time.time()

    # Read all input data from stdin
    data = sys.stdin.read().strip().split()
    if not data:
        return
    index = 0

    # Read number of locations (including depot) and vehicle capacity Q
    n = int(data[index])
    index += 1
    Q = int(data[index])
    index += 1

    # Read the n x n symmetric distance matrix D
    D = []
    for i in range(n):
        row = list(map(int, data[index:index+n]))
        D.append(row)
        index += n

    # Read the demand vector for all n locations (node 0 is the depot)
    demand = list(map(int, data[index:index+n]))
    index += n

    # Initialize: Each customer (node 1 to n-1) has its own route [0, i, 0]
    routes = {}         # key: route identifier, value: list representing the route
    route_demand = {}   # key: route identifier, value: total demand on that route
    for i in range(1, n):
        routes[i] = [0, i, 0]
        route_demand[i] = demand[i]

    # Compute savings for every pair of customers (i, j)
    savings = []
    for i in range(1, n):
        for j in range(i+1, n):
            # Savings if we combine routes that serve i and j:
            saving = D[0][i] + D[0][j] - D[i][j]
            savings.append((saving, i, j))

    # Sort savings in descending order (largest saving first)
    savings.sort(key=lambda x: x[0], reverse=True)

    # Map each customer to the current route id it belongs to.
    customer_route = {i: i for i in range(1, n)}

    # Process each saving, attempting to merge the routes
    for saving, i, j in savings:
        route_i = customer_route[i]
        route_j = customer_route[j]
        
        # Skip if i and j are already in the same route
        if route_i == route_j:
            continue
        
        r_i = routes[route_i]
        r_j = routes[route_j]
        
        # Option 1: i is at the end of its route and j is at the beginning of its route
        if r_i[-2] == i and r_j[1] == j:
            if route_demand[route_i] + route_demand[route_j] <= Q:
                # Merge: remove the trailing depot from r_i and the leading depot from r_j, then join them.
                new_route = r_i[:-1] + r_j[1:]
                routes[route_i] = new_route
                route_demand[route_i] += route_demand[route_j]
                # Update customer to route mapping for all customers in route r_j
                for customer in r_j:
                    if customer != 0:
                        customer_route[customer] = route_i
                # Remove the merged route
                del routes[route_j]
                del route_demand[route_j]
                
        # Option 2: j is at the end of its route and i is at the beginning of its route
        elif r_j[-2] == j and r_i[1] == i:
            if route_demand[route_i] + route_demand[route_j] <= Q:
                new_route = r_j[:-1] + r_i[1:]
                routes[route_j] = new_route
                route_demand[route_j] += route_demand[route_i]
                for customer in r_i:
                    if customer != 0:
                        customer_route[customer] = route_j
                del routes[route_i]
                del route_demand[route_i]
                
    # Print each route on a separate line (each route starts and ends at the depot)
    for route in routes.values():
        print(" ".join(map(str, route)))
    
    # Compute total distance of all routes
    total_distance = 0
    for route in routes.values():
        for i in range(len(route)-1):
            total_distance += D[route[i]][route[i+1]]
    
    # End timer and compute runtime
    end_time = time.time()
    runtime = end_time - start_time
    
    # Print evaluation metrics to stderr (so that they don't interfere with the expected output)
    sys.stderr.write(f"Total Distance: {total_distance}\n")
    sys.stderr.write(f"Runtime: {runtime:.6f} seconds\n")

if __name__ == "__main__":
    main()