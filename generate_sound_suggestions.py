from collections import defaultdict


# -----------------------------
# OBJECT + CATEGORY SOUND MAPS
# -----------------------------

OBJECT_SOUND_MAP = {
    "dog": ["bark", "pant"],
    "cat": ["meow", "purr"],
    "bird": ["chirp", "flap"],
    "car": ["engine", "car_pass"],
    "bicycle": ["bike_chain"],
    "person": ["footsteps", "cloth_rustle"],
    "door": ["door_open", "door_close"],
    "cell phone": ["tap", "notification"],
    "keyboard": ["typing"],
}

OBJECT_CATEGORIES = {
    "animals": ["dog", "cat", "bird", "horse", "cow"],
    "vehicles": ["car", "truck", "bus", "motorcycle", "train", "bicycle"],
    "electronics": ["cell phone", "tv", "laptop", "keyboard"],
    "kitchen": ["bottle", "cup", "fork", "knife", "spoon"],
    "sports": ["sports ball", "skateboard", "surfboard"],
    "human": ["person"]
}

CATEGORY_SOUND_MAP = {
    "animals": ["animal_noise"],
    "vehicles": ["engine"],
    "electronics": ["beep"],
    "kitchen": ["clink"],
    "sports": ["impact"],
    "human": ["footsteps"]
}


# -----------------------------
# MOTION + POSE
# -----------------------------

MOTION_SOUND_MAP = {
    "slow": ["soft_footsteps"],
    "medium": ["footsteps"],
    "fast": ["running", "impact"]
}

POSE_SOUND_MAP = {
    "human_movement": ["cloth_rustle"]
}


# -----------------------------
# INTERACTIONS
# -----------------------------

INTERACTION_SOUNDS = {
    ("person", "door"): ["door_open", "door_close"],
    ("person", "cell phone"): ["tap"],
    ("person", "keyboard"): ["typing"],
    ("person", "sports ball"): ["bounce", "kick"],
}


# -----------------------------
# SOUND VOLUME BASELINES
# -----------------------------

SOUND_BASE_VOLUME = {
    "footsteps": 0.5,
    "soft_footsteps": 0.3,
    "running": 0.8,
    "cloth_rustle": 0.3,
    "engine": 0.8,
    "car_pass": 0.9,
    "bark": 0.7,
    "pant": 0.4,
    "meow": 0.5,
    "purr": 0.3,
    "chirp": 0.4,
    "flap": 0.5,
    "door_open": 0.6,
    "door_close": 0.7,
    "tap": 0.4,
    "typing": 0.5,
    "notification": 0.6,
    "impact": 0.8,
    "bounce": 0.7,
    "kick": 0.8,
    "clink": 0.5,
    "beep": 0.5
}


# -----------------------------
# MAIN FUNCTION
# -----------------------------

def generate_sound_suggestions(detection_output, fps=30):

    sound_events = []

    objects = detection_output.get("objects", [])
    object_motion = detection_output.get("object_motion", [])
    pose_motion = detection_output.get("pose_motion", [])

    motion_by_time = _index_motion(object_motion)
    pose_by_time = _index_pose(pose_motion, fps)

    for obj in objects:
        label = obj.get("label", "").lower()
        start = obj.get("start_sec", 0)
        end = obj.get("end_sec", 0)

        category = _get_category(label)

        # Base sounds
        if label in OBJECT_SOUND_MAP:
            base_sounds = OBJECT_SOUND_MAP[label]
        elif category in CATEGORY_SOUND_MAP:
            base_sounds = CATEGORY_SOUND_MAP[category]
        else:
            base_sounds = []  # No fake fallback sounds

        t = start
        while t <= end:

            motion_category = _get_motion_category(motion_by_time.get(round(t)))
            pose_events = pose_by_time.get(round(t), [])

            sounds = set(base_sounds)

            # Motion sounds
            if motion_category:
                sounds.update(MOTION_SOUND_MAP.get(motion_category, []))

            # Pose sounds
            for pose in pose_events:
                sounds.update(POSE_SOUND_MAP.get(pose.get("label", ""), []))

            # Interaction sounds
            sounds.update(_detect_interactions(objects, t))

            # Create events
            for sound in sounds:
                sound_events.append({
                    "start": round(t, 2),
                    "end": round(min(t + 1, end), 2),
                    "sound": sound,
                    "source": label,
                    "confidence": _confidence(label, motion_category, pose_events),
                    "volume": _final_volume(sound, motion_category)
                })

            t += 1

    return _merge(sound_events)


# -----------------------------
# HELPERS
# -----------------------------

def _get_category(label):
    for category, labels in OBJECT_CATEGORIES.items():
        if label in labels:
            return category
    return "unknown"


def _index_motion(events):
    timeline = defaultdict(list)

    for e in events:
        t = round(e.get("time", 0))
        timeline[t].append(e.get("motion", 0))

    return timeline


def _index_pose(events, fps):
    timeline = defaultdict(list)

    for e in events:
        frame = e.get("frame", 0)
        time = round(frame / fps)
        timeline[time].append(e)

    return timeline


def _get_motion_category(values):
    if not values:
        return None

    avg = sum(values) / len(values)

    if avg < 2:
        return "slow"
    elif avg < 6:
        return "medium"
    else:
        return "fast"


def _volume_from_motion(motion_category):
    if motion_category == "slow":
        return 0.5
    elif motion_category == "medium":
        return 0.8
    elif motion_category == "fast":
        return 1.0
    return 0.6


def _final_volume(sound, motion_category):
    base = SOUND_BASE_VOLUME.get(sound, 0.5)
    motion_scale = _volume_from_motion(motion_category)

    return round(min(base * motion_scale * 1.5, 1.0), 2)


def _detect_interactions(objects, t):
    active = [
        o["label"]
        for o in objects
        if o["start_sec"] <= t <= o["end_sec"]
    ]

    sounds = set()

    for a in active:
        for b in active:
            if a == b:
                continue

            key = tuple(sorted([a, b]))

            if key in INTERACTION_SOUNDS:
                sounds.update(INTERACTION_SOUNDS[key])

    return sounds


def _confidence(label, motion, pose):
    score = 0.3

    if label:
        score += 0.3
    if motion:
        score += 0.25
    if pose:
        score += 0.15

    return round(min(score, 1.0), 2)


def _merge(events):
    merged = []

    events.sort(key=lambda x: (x["sound"], x["start"]))

    for e in events:
        if not merged:
            merged.append(e)
            continue

        last = merged[-1]

        if last["sound"] == e["sound"] and last["end"] >= e["start"]:
            last["end"] = e["end"]
        else:
            merged.append(e)

    return merged