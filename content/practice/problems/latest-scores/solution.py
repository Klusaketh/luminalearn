def latest_scores(rows):
    latest = {}
    for student, score in rows:
        latest[student] = score
    return latest
