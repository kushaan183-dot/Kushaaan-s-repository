# ================================
# DANCE CLASS JUDGE
# ================================

# ---------- SETUP (given to you) ----------
import numpy as np

# The pose AI's arm points for one dancer at three moments, as (x, y, sure) in pixels.
# 5 and 6 = shoulders, 7 and 8 = elbows, 9 and 10 = wrists.
moments = {
    "Moment 1": {5: (220, 200, 0.9), 7: (160, 197, 0.8), 9: (100, 195, 0.9),
                 6: (300, 200, 0.9), 8: (360, 198, 0.9), 10: (420, 196, 0.8)},
    "Moment 2": {5: (220, 200, 0.9), 7: (180, 160, 0.9), 9: (150, 110, 0.7),
                 6: (300, 200, 0.9), 8: (350, 170, 0.8), 10: (400, 140, 0.9)},
    "Moment 3": {5: (220, 200, 0.9), 7: (160, 200, 0.6), 9: (100, 200, 0.1),
                 6: (300, 200, 0.9), 8: (360, 200, 0.9), 10: (420, 200, 0.2)},
}
TARGET = [180, 180, 0, 0]        # the teacher's pose, a T-pose: left upper, left lower, right upper, right lower
print("Moments:", len(moments), " target:", TARGET)

# ---------- PART 1: unsure points ----------
print("\nPART 1: Unsure points")
for name, points in moments.items():
    unsure = sorted(point for point, (_, _, confidence) in points.items() if confidence < 0.3)
    print(name, unsure)

# ---------- PART 2: arm angles ----------
print("\nPART 2: Arm angles")
def arm_angles(points):
    def direction(start, end):
        start_x, start_y, _ = points[start]
        end_x, end_y, _ = points[end]
        angle = np.degrees(np.arctan2(end_y - start_y, end_x - start_x))
        return (angle + 360) % 360

    return [
        direction(5, 7),
        direction(7, 9),
        direction(6, 8),
        direction(8, 10),
    ]

moment_angles = {}
for name, points in moments.items():
    angles = arm_angles(points)
    moment_angles[name] = angles
    print(name, [int(round(angle)) for angle in angles])

# ---------- PART 3: scores ----------
print("\nPART 3: Scores")
def score(points, target):
    if any(confidence < 0.3 for _, _, confidence in points.values()):
        return 0

    angles = arm_angles(points)
    differences = [abs((angle - target_angle + 180) % 360 - 180)
                   for angle, target_angle in zip(angles, target)]
    return max(0, int(round(100 - np.mean(differences))))

scores = {}
for name, points in moments.items():
    scores[name] = score(points, TARGET)
    print(name, scores[name])

# ---------- PART 4: the judge ----------
print("\nPART 4: The judge")
best_moment = max(scores, key=scores.get)
best_score = scores[best_moment]
result = "PASS" if best_score >= 80 else "TRY AGAIN"
print(best_moment, best_score, result)

while input("\nPress 1 to quit: ").strip() != "1":
    print("Please press 1 to quit.")
