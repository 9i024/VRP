import sys
import time
def two_opt(route, D, max_iter):
    n = len(route)
    if n <= 4:
        return route
    improved = True
    iteration = 0
    while improved and iteration < max_iter:
        improved = False
        iteration += 1
        for i in range(1, len(route) - 2):
            for j in range(i + 1, len(route) - 1):
                # Check if swapping edges reduces distance
                if (D[route[i - 1]][route[i]] + D[route[j]][route[j + 1]]) > (D[route[i - 1]][route[j]] + D[route[i]][route[j + 1]]):
                    route[i:j + 1] = reversed(route[i:j + 1])  # Swap segment
                    improved = True
    return route

def main():
    start_time = time.time()
    data = sys.stdin.read().strip().split()
    if not data:
        return
    index = 0
    
    n = int(data[index])
    index += 1
    Q = int(data[index])
    index += 1
    
    D = []
    for i in range(n):
        row = list(map(int, data[index:index + n]))
        D.append(row)
        index += n
    
    demand = list(map(int, data[index:index + n]))
    index += n
    
    routes = {}
    route_demand = {}
    for i in range(1, n):
        routes[i] = [0, i, 0]
        route_demand[i] = demand[i]
    
    savings = []
    for i in range(1, n):
        for j in range(i + 1, n):
            if D[0][i] >= 0 and D[0][j] >= 0 and D[i][j] >= 0:
                 current_saving = D[0][i] + D[0][j] - D[i][j]
                 if current_saving > 0:
                    savings.append((current_saving, i, j))

    savings.sort(reverse=True, key=lambda x: x[0])
    
    customer_route = {i: i for i in range(1, n)}
    
    for saving, i, j in savings:
        route_i = customer_route[i]
        route_j = customer_route[j]
        if route_i == route_j:
            continue
        
        r_i = routes[route_i]
        r_j = routes[route_j]
        
        if r_i[-2] == i and r_j[1] == j:
            if route_demand[route_i] + route_demand[route_j] <= Q:
                new_route = r_i[:-1] + r_j[1:]
                routes[route_i] = new_route
                route_demand[route_i] += route_demand[route_j]
                for customer in r_j:
                    if customer != 0:
                        customer_route[customer] = route_i
                del routes[route_j]
                del route_demand[route_j]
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
    
    optimized_routes = {}
    for route_id, route in routes.items():
        max_iter = 25 if len(route) < 20 else 50 
        optimized_routes[route_id] = two_opt(route, D, max_iter)
    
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