"""A tiny learned LiDAR policy, trained through behavioral cloning (no extra packages)."""
from dataclasses import dataclass
import math
import random
from model import WIDTH, HEIGHT, RADIUS, OBSTACLES, decide, scan_distances, step_pose

ACTIONS = {0: (0.4, 0.0, "Forward"), 1: (0.0, 1.1, "Turn left"), -1: (0.0, -1.1, "Turn right")}

def features(ranges, previous_turn):
    # Perception: reduce 61 LiDAR rays into two informative features and memory.
    front = min(ranges[22:39])
    gap = (sum(ranges[40:]) - sum(ranges[:21])) / 21
    return (front, gap, previous_turn)

@dataclass
class Tree:
    action: int
    feature: int = -1
    threshold: float = 0.0
    left: object = None
    right: object = None

    def predict(self, x):
        if self.feature == -1:
            return self.action
        return (self.left if x[self.feature] <= self.threshold else self.right).predict(x)

def train_tree(rows, depth=5):
    """Learn feature thresholds by minimizing class impurity on demonstrations."""
    labels = (-1, 0, 1)
    counts = {a: sum(y == a for _, y in rows) for a in labels}
    node = Tree(max(labels, key=counts.get))
    if depth == 0 or len(rows) < 8 or counts[node.action] == len(rows):
        return node
    def impurity(count, size):
        return size - sum(n*n for n in count.values()) / size if size else 0.0
    best = (impurity(counts, len(rows)), None, None)
    for feature in range(3):
        ordered = sorted(rows, key=lambda row: row[0][feature])
        left = dict.fromkeys(labels, 0)
        right = counts.copy()
        for i, (x, y) in enumerate(ordered[:-1]):
            left[y] += 1
            right[y] -= 1
            nxt = ordered[i+1][0][feature]
            if x[feature] == nxt or i < 2 or len(rows)-i-1 < 3:
                continue
            score = impurity(left, i+1) + impurity(right, len(rows)-i-1)
            if score < best[0] - 1e-9:
                best = (score, feature, (x[feature]+nxt)/2)
    _, feature, threshold = best
    if feature is None:
        return node
    node.feature, node.threshold = feature, threshold
    node.left = train_tree([r for r in rows if r[0][feature] <= threshold], depth-1)
    node.right = train_tree([r for r in rows if r[0][feature] > threshold], depth-1)
    return node

def demonstrations(n, seed):
    """Collect labeled scans at random collision-free poses in the simulated lab."""
    rng = random.Random(seed)
    rows = []
    while len(rows) < n:
        x = rng.uniform(RADIUS, WIDTH-RADIUS)
        y = rng.uniform(RADIUS, HEIGHT-RADIUS)
        if any(math.hypot(x-ox, y-oy) <= r+RADIUS for ox,oy,r in OBSTACLES):
            continue
        theta = rng.uniform(-math.pi, math.pi)
        scan = scan_distances(x,y,theta)
        previous = rng.choice((-1,0,1))
        _, _, action, _ = decide(scan, previous)
        rows.append((features(scan, previous), action))
    return rows

def train_policy():
    training = demonstrations(1400, 24)
    testing = demonstrations(350, 25)
    tree = train_tree(training)
    accuracy = sum(tree.predict(x)==y for x,y in testing)/len(testing)
    return tree, accuracy, len(training), len(testing)

if __name__ == "__main__":
    tree, accuracy, n_train, n_test = train_policy()
    print(f"Training scans: {n_train}; held-out scans: {n_test}; agreement with expert: {accuracy:.1%}")
