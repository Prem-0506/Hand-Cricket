from typing import Dict, List, Optional

FINGER_NAMES = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
FINGER_TIP_IDS = [4, 8, 12, 16, 20]
FINGER_PIP_IDS = [2, 6, 10, 14, 18]


def _get_handedness(detection_result) -> Optional[str]:
    if not detection_result or not hasattr(detection_result, "handedness"):
        return None

    handedness_data = detection_result.handedness
    if not handedness_data:
        return None

    first = handedness_data[0]
    if hasattr(first, "category_name"):
        return first.category_name
    if hasattr(first, "label"):
        return first.label
    if isinstance(first, (list, tuple)) and first:
        item = first[0]
        if hasattr(item, "category_name"):
            return item.category_name
        if hasattr(item, "label"):
            return item.label

    return None


def fingers_up(detection_result) -> Dict[str, bool]:
    """Return which fingers are raised for the first detected hand."""
    result: Dict[str, bool] = {name: False for name in FINGER_NAMES}
    if not detection_result or not hasattr(detection_result, "hand_landmarks"):
        return result

    landmarks = detection_result.hand_landmarks
    if not landmarks:
        return result

    hand_landmarks = landmarks[0]
    if len(hand_landmarks) < max(FINGER_TIP_IDS) + 1:
        return result

    handedness = (_get_handedness(detection_result) or "Right").lower()
    is_right = handedness == "right"

    for name, tip_id, pip_id in zip(FINGER_NAMES, FINGER_TIP_IDS, FINGER_PIP_IDS):
        tip = hand_landmarks[tip_id]
        pip = hand_landmarks[pip_id]

        if name == "Thumb":
            if is_right:
                result[name] = tip.x > pip.x
            else:
                result[name] = tip.x < pip.x
        else:
            result[name] = tip.y < pip.y

    return result


def count_fingers_up(detection_result) -> int:
    return sum(1 for is_up in fingers_up(detection_result).values() if is_up)


def format_finger_states(finger_states: Dict[str, bool]) -> str:
    if not finger_states:
        return "No hands detected"
    active = [name for name, up in finger_states.items() if up]
    if not active:
        return "No fingers up"
    return "Fingers up: " + ", ".join(active)
