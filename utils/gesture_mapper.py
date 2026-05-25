from typing import Dict


def map_gesture_to_runs(fingers: Dict[str, bool]) -> int:
    thumb = fingers["Thumb"]
    index = fingers["Index"]
    middle = fingers["Middle"]
    ring = fingers["Ring"]
    pinky = fingers["Pinky"]

    # 0
    if not any(fingers.values()):
        return 0

    # 1
    if index and not middle and not ring and not pinky and not thumb:
        return 1

    # 2
    if index and middle and not ring and not pinky and not thumb:
        return 2

    # 3
    if index and middle and ring and not pinky and not thumb:
        return 3

    # 4
    if index and middle and ring and pinky and not thumb:
        return 4

    # 5
    if all([index, middle, ring, pinky, thumb]):
        return 5

    # 6 👍
    if thumb and not index and not middle and not ring and not pinky:
        return 6

    # 7 👍☝️
    if thumb and index and not middle and not ring and not pinky:
        return 7

    # 8 👍✌️
    if thumb and index and middle and not ring and not pinky:
        return 8

    # 9 👍🤟
    if thumb and index and middle and ring and not pinky:
        return 9

    # 10 🤙
    if thumb and pinky and not index and not middle and not ring:
        return 10

    return -1
