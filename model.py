"""Small 2-D differential-drive and range sensor model (not Gazebo)."""
import math

WIDTH, HEIGHT = 8.0, 5.0
RADIUS = 0.23
OBSTACLES = [(3.1, 2.5, 0.52), (6.15, 3.6, 0.58), (5.3, 0.95, 0.4)]
ANGLES = [math.radians(-90 + 3*i) for i in range(61)]
MAX_RANGE = 6.0

def scan_distances(x, y, theta):
    result = []
    for a in ANGLES:
        dx, dy = math.cos(theta+a), math.sin(theta+a)
        hits = [MAX_RANGE]
        for p, d, limit in [(x, dx, WIDTH), (y, dy, HEIGHT)]:
            if abs(d) > 1e-9:
                t = ((limit if d > 0 else 0)-p)/d
                if t >= 0:
                    hits.append(t)
        for ox, oy, r in OBSTACLES:
            cx, cy = ox-x, oy-y
            projection = cx*dx + cy*dy
            discriminant = r*r - (cx*cx + cy*cy - projection*projection)
            if discriminant >= 0:
                hit = projection - math.sqrt(discriminant)
                if hit >= 0:
                    hits.append(hit)
        result.append(max(0.02, min(hits)))
    return result

def decide(ranges, turn=0):
    """The controller: front clearance + direction with more free space."""
    front = min(ranges[22:39])
    if front < 0.72 or (turn and front < 0.90):
        if not turn:
            turn = 1 if sum(ranges[40:]) >= sum(ranges[:21]) else -1
        return 0.0, 1.1*turn, turn, front
    return 0.40, 0.0, 0, front

def step_pose(pose, v, w, dt):
    x,y,theta = pose
    theta = (theta+w*dt+math.pi)%(2*math.pi)-math.pi
    nx, ny = x+v*dt*math.cos(theta), y+v*dt*math.sin(theta)
    clear = RADIUS < nx < WIDTH-RADIUS and RADIUS < ny < HEIGHT-RADIUS
    clear = clear and all(math.hypot(nx-ox,ny-oy)>r+RADIUS for ox,oy,r in OBSTACLES)
    return (nx,ny,theta) if clear else (x,y,theta)
