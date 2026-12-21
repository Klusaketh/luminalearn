def warmer_days(temps):
    waits = [0] * len(temps)
    pending = []
    for day, temp in enumerate(temps):
        while pending and temps[pending[-1]] < temp:
            earlier = pending.pop()
            waits[earlier] = day - earlier
        pending.append(day)
    return waits
