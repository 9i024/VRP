import sys
import time

"""
To use this file with example testcases, run: 

python vrp5.py < 5.in > 5v1.out

This reads input from 1.in and prints output to 1.out. 
"""

def two_opt(route, D, max_iterations=100):
    """Simplified but efficient 2-opt implementation."""
    
    n = len(route)
    
    # Skip optimization for very small routes
    if n <= 4:
        return route
    
    iteration = 0
    improved = True
    
    while improved and iteration < max_iterations:
        improved = False
        iteration += 1
        
        for i in range(1, len(route) - 2):
            # Break early if improvement found
            if improved:
                break
                
            for j in range(i + 1, len(route) - 1):
                # Calculate current and new distances
                current_distance = D[route[i - 1]][route[i]] + D[route[j]][route[j + 1]]
                new_distance = D[route[i - 1]][route[j]] + D[route[i]][route[j + 1]]
                
                if current_distance > new_distance:
                    # Reverse the segment
                    route[i:j + 1] = reversed(route[i:j + 1])
                    improved = True
                    break  # Exit j loop after finding an improvement
    
    return route

def main():
    start_time = time.time()
    data = sys.stdin.read().strip().split()
    if not data:
        return
    index = 0
    
    # Read problem parameters
    n = int(data[index])
    index += 1
    Q = int(data[index])
    index += 1
    
    # Read distance matrix
    D = []
    for i in range(n):
        row = list(map(int, data[index:index + n]))
        D.append(row)
        index += n
    
    # Read demand
    demand = list(map(int, data[index:index + n]))
    index += n
    
    # Initialize routes
    routes = {}
    route_demand = {}
    for i in range(1, n):
        routes[i] = [0, i, 0]
        route_demand[i] = demand[i]
    
    # Clarke-Wright savings algorithm
    savings = []
    for i in range(1, n):
        for j in range(i + 1, n):
            saving = D[0][i] + D[0][j] - D[i][j]
            if saving > 0:  # Only consider positive savings
                savings.append((saving, i, j))
    
    savings.sort(reverse=True, key=lambda x: x[0])
    
    customer_route = {i: i for i in range(1, n)}
    
    # Merge routes based on savings
    for saving, i, j in savings:
        route_i = customer_route.get(i, -1)
        route_j = customer_route.get(j, -1)
        
        if route_i == route_j or route_i not in routes or route_j not in routes:
            continue
        
        r_i = routes[route_i]
        r_j = routes[route_j]
        
        # Check if merge is feasible - endpoints match and capacity not exceeded
        if r_i[-2] == i and r_j[1] == j and (route_demand[route_i] + route_demand[route_j] <= Q):
            new_route = r_i[:-1] + r_j[1:]
            routes[route_i] = new_route
            route_demand[route_i] += route_demand[route_j]
            for customer in r_j:
                if customer != 0:
                    customer_route[customer] = route_i
            del routes[route_j]
            del route_demand[route_j]
        elif r_j[-2] == j and r_i[1] == i and (route_demand[route_i] + route_demand[route_j] <= Q):
            new_route = r_j[:-1] + r_i[1:]
            routes[route_j] = new_route
            route_demand[route_j] += route_demand[route_i]
            for customer in r_i:
                if customer != 0:
                    customer_route[customer] = route_j
            del routes[route_i]
            del route_demand[route_i]
    
    # Apply 2-opt to routes with more than 4 nodes
    optimized_routes = {}
    for route_id, route in routes.items():
        # Adjust max iterations based on route length
        max_iter = 20 if len(route) < 15 else 40
        optimized_routes[route_id] = two_opt(route, D, max_iterations=max_iter)
    
    # Print solution
    for route in optimized_routes.values():
        print(" ".join(map(str, route)))
    
    # Calculate total distance
    total_distance = 0
    for route in optimized_routes.values():
        for i in range(len(route) - 1):
            total_distance += D[route[i]][route[i + 1]]
    
    end_time = time.time()
    sys.stderr.write(f"Total Distance: {total_distance}\n")
    sys.stderr.write(f"Runtime: {end_time - start_time:.6f} seconds\n")

if __name__ == "__main__":
    main()