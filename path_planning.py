"""A* global planning and waypoint tracking on the demo's known static map."""
import heapq
import math
from model import WIDTH, HEIGHT, OBSTACLES, RADIUS

START = (1.0, 2.5)
GOAL = (7.25, 3.75)
RESOLUTION = 0.25
CLEARANCE = RADIUS + 0.20

def distance(a, b):
    return math.hypot(a[0]-b[0], a[1]-b[1])

def segment_clear(a, b):
    """Check the whole segment against the boundary and inflated obstacles."""
    for x,y in (a,b):
        if not (CLEARANCE <= x <= WIDTH-CLEARANCE and CLEARANCE <= y <= HEIGHT-CLEARANCE):
            return False
    dx,dy=b[0]-a[0],b[1]-a[1]
    length_sq=dx*dx+dy*dy
    for x,y,r in OBSTACLES:
        t=0 if length_sq==0 else max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/length_sq))
        closest=(a[0]+t*dx,a[1]+t*dy)
        if distance((x,y),closest)<r+CLEARANCE:
            return False
    return True

def astar(start=START, goal=GOAL):
    """Find a route through an 8-connected grid using f = g + h."""
    def grid(p): return tuple(round(v/RESOLUTION) for v in p)
    def world(p): return tuple(v*RESOLUTION for v in p)
    first,last=grid(start),grid(goal)
    if not segment_clear(start,world(first)) or not segment_clear(goal,world(last)):
        raise ValueError("Start or goal is blocked")
    queue=[(0,first)]
    cost={first:0.0}
    parent={}
    while queue:
        _,node=heapq.heappop(queue)
        if node==last:
            chain=[node]
            while chain[-1]!=first: chain.append(parent[chain[-1]])
            route=[world(p) for p in reversed(chain)]
            route[0],route[-1]=start,goal
            # Remove unnecessary intermediate waypoints where direct visibility is safe.
            compact=[route[0]]
            i=0
            while i<len(route)-1:
                j=len(route)-1
                while j>i+1 and not segment_clear(route[i],route[j]): j-=1
                if not segment_clear(route[i],route[j]):
                    raise ValueError("No safe path segment")
                compact.append(route[j])
                i=j
            return compact
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):
            nxt=(node[0]+dx,node[1]+dy)
            a,b=world(node),world(nxt)
            if not segment_clear(a,b): continue
            new_cost=cost[node]+distance(a,b)
            if new_cost < cost.get(nxt,math.inf):
                cost[nxt]=new_cost
                parent[nxt]=node
                heapq.heappush(queue,(new_cost+distance(b,world(last)),nxt))
    raise ValueError("No path found")

def track(pose, route, index):
    """Waypoint controller. Stop at the goal; rotate before driving if misaligned."""
    x,y,theta=pose
    while index<len(route) and distance((x,y),route[index])<0.10:
        index+=1
    if index>=len(route): return 0.0,0.0,index
    tx,ty=route[index]
    e=(math.atan2(ty-y,tx-x)-theta+math.pi)%(2*math.pi)-math.pi
    w=max(-1.4,min(1.4,2.5*e))
    v=0.0 if abs(e)>0.30 else min(0.42,1.5*distance((x,y),(tx,ty)))*(1-abs(e)/0.35)
    return v,w,index
