from collections import deque

from .models import CarpoolRequest, Node, Edge, Offer

def shortest_path(start, end):
    queue = deque()
    queue.append((start, [start]))

    visited = set()

    while queue:
        current, path = queue.popleft()

        if current == end:
            return path

        if current in visited:
            continue

        visited.add(current)

        for edge in current.outgoing_edges.all():
            neighbor = edge.to_node
            queue.append((neighbor, path + [neighbor]))

    return None

def build_full_path(order):
    full_path = []

    for i in range(len(order) - 1):
        segment = shortest_path(order[i], order[i+1])

        if i > 0:
            segment = segment[1:]  

        full_path.extend(segment)

    return full_path


def find_optimal_route(start, end, passengers):
    from itertools import permutations

    middle_nodes = []
    for p, d in passengers:
        middle_nodes.append(p)
        middle_nodes.append(d)

    def is_valid(order):
        pos = {node: i for i, node in enumerate(order)}
        for p, d in passengers:
            if pos[p] > pos[d]:
                return False
        return True

    best_order = None
    best_length = float('inf')

    for perm in permutations(middle_nodes):
        order = [start] + list(perm) + [end]

        if not is_valid(order):
            continue

        length = 0
        valid = True

        for i in range(len(order) - 1):
            segment = shortest_path(order[i], order[i+1])
            if segment is None:
                valid = False
                break
            length += len(segment) - 1

        if valid and length < best_length:
            best_length = length
            best_order = order

    if best_order is None:
        return None

    return build_full_path(best_order)

def nearby_requests(route, driver, radius = 2):
    pickup_index = None
    nearby = []
    route_nodes = [Node.objects.get(name=node_name) for node_name in route]
    # print("Route nodes:", route_nodes)
    for request in CarpoolRequest.objects.filter(status='OPEN'):
        # print('yay')
        if not (Offer.objects.filter(trip__driver=driver, request=request, status='PENDING').exists() or
            Offer.objects.filter(trip__driver=driver, request=request, status='CONFIRMED').exists()):
                print('yay2')
                for i, node in enumerate(route_nodes):
                    print(shortest_path(node, request.pickup_node))
                    if shortest_path(node, request.pickup_node) is not None and len(shortest_path(node, request.pickup_node)) - 1 <= radius and pickup_index is None:
                        pickup_index = i

                    if shortest_path(request.drop_node, node) is not None and len(shortest_path(node, request.drop_node)) - 1 <= radius and pickup_index is not None:
                        print('yay3')
                        print(f"Request {request.id} is nearby with pickup at {request.pickup_node} and drop at {request.drop_node}")
                        nearby.append(request)
                        break
    # print(f"Total nearby requests found: {len(nearby)}")
    return nearby