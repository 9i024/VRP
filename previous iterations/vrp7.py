import sys
import time

def main():
    start_time = time.time()
    
    # More efficient input reading
    lines = sys.stdin.readlines()
    data = []
    for line in lines:
        data.extend(line.strip().split())
    
    if not data:
        return
    
    index = 0
    n = int(data[index])
    index += 1
    Q = int(data[index])
    index += 1
    
    # Faster matrix creation
    D = []
    for i in range(n):
        D.append([int(data[index + j]) for j in range(n)])
        index += n
    
    demand = [int(data[index + i]) for i in range(n)]
    
    # Initialize routes (no change needed here)
    routes = {}
    route_demand = {}
    for i in range(1, n):
        routes[i] = [0, i, 0]
        route_demand[i] = demand[i]
    
    # Pre-computed savings
    savings = []
    for i in range(1, n):
        for j in range(i + 1, n):
            saving = D[0][i] + D[0][j] - D[i][j]
            if saving > 0:
                savings.append((saving, i, j))
    
    # In-place sort for memory efficiency
    savings.sort(reverse=True, key=lambda x: x[0])
    
    customer_route = {i: i for i in range(1, n)}
    
    # Process savings
    for saving, i, j in savings:
        route_i = customer_route.get(i)
        route_j = customer_route.get(j)
        
        if route_i == route_j or route_i not in routes or route_j not in routes:
            continue
        
        r_i = routes[route_i]
        r_j = routes[route_j]
        
        # Merged route capacity check
        if route_demand[route_i] + route_demand[route_j] > Q:
            continue
            
        # Identify valid merge configuration
        valid_merge = False
        new_route = None
        target_route = None
        source_route = None
        
        # Check end-to-start merge
        if r_i[-2] == i and r_j[1] == j:
            new_route = r_i[:-1] + r_j[1:]
            target_route = route_i
            source_route = route_j
            valid_merge = True
        # Check start-to-end merge
        elif r_j[-2] == j and r_i[1] == i:
            new_route = r_j[:-1] + r_i[1:]
            target_route = route_j
            source_route = route_i
            valid_merge = True
            
        # Apply valid merge
        if valid_merge:
            routes[target_route] = new_route
            route_demand[target_route] += route_demand[source_route]
            
            # Update customer_route with more efficient loop
            for customer in routes[source_route]:
                if customer != 0:
                    customer_route[customer] = target_route
            
            # Clean up
            del routes[source_route]
            del route_demand[source_route]
    
    # Print solution
    for route in routes.values():
        print(" ".join(map(str, route)))
    
    # Calculate total distance
    total_distance = sum(D[route[i]][route[i+1]] for route in routes.values() for i in range(len(route)-1))
    
    end_time = time.time()
    sys.stderr.write(f"Total Distance: {total_distance}\n")
    sys.stderr.write(f"Runtime: {end_time - start_time:.6f} seconds\n")

if __name__ == "__main__":
    main()