import json


def generate_clean_timeline(raw_hits, gap_threshold=1.5):
    """
    Groups individual frame detections into continuous time blocks.
    gap_threshold: If the same object is seen within X seconds, merge them.
    """
    if not raw_hits:
        return []

    # Sort hits by label, then by time
    raw_hits.sort(key=lambda x: (x['label'], x['time']))

    clean_timeline = []
    current_event = None

    for hit in raw_hits:
        # Start a new event if none exists
        if current_event is None:
            current_event = {
                "label": hit['label'],
                "start_sec": hit['time'],
                "end_sec": hit['time']
            }
            continue

        # Check if we should merge with current event
        same_label = hit['label'] == current_event['label']
        is_close_in_time = (hit['time'] - current_event['end_sec']) <= gap_threshold

        if same_label and is_close_in_time:
            current_event['end_sec'] = hit['time']
        else:
            # Save old event and start new one
            clean_timeline.append(current_event)
            current_event = {
                "label": hit['label'],
                "start_sec": hit['time'],
                "end_sec": hit['time']
            }

    # Add the final event
    if current_event:
        clean_timeline.append(current_event)

    return clean_timeline

def suggest_motion_sounds(objects, motion):

    suggestions = []

    for obj in objects:

        label = obj["label"]

        start = obj["start_sec"]
        end = obj["end_sec"]

        for m in motion:

            if start <= m["time"] <= end:

                if label == "dog":

                    suggestions.append({

                        "sound": "bark",

                        "time": m["time"]

                    })

                if label == "cat":

                    suggestions.append({

                        "sound": "meow",

                        "time": m["time"]

                    })

                if label == "person":

                    suggestions.append({

                        "sound": "footsteps",

                        "time": m["time"]

                    })

    return suggestions