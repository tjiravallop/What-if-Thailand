"""Q numbers in playback order. Cut ranges include both endpoint cues."""
LIVE = (1, 2, 3, 11, 24, 25, 27, 28, 29)
REELS = {
    'motion': ((1, 3), (11, 11), (24, 25), (27, 29)),
    'transport': ((2, 4), (6, 7), (11, 11), (27, 29), (38, 40)),
}

def spans(rows, name):
    return [(int(rows[first-1]['start']), int(rows[last-1]['end'])) for first,last in REELS[name]]
