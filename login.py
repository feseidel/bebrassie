def fetch_round(session, round_id):
    print(f"Lade Runde {round_id}…")

    played_round = api_get(session, f"PlayedRound/{round_id}", {
        "populate": "clubs,scorecard,courseTee,startHole"
    })

    course_id = played_round["scorecard"]["course"]
    tee_id = played_round["courseTee"]["_id"]

    course_holes = api_get(session, "CourseHole", {
        "query": json.dumps({"course": course_id, "courseTee": tee_id}),
        "sort": "holeNumber"
    })

    shots = api_get(session, "Shot", {
        "limit": 999,
        "query": json.dumps({"playedRound": round_id}),
        "sort": "number"
    })

    return {
        "played_round": played_round,
        "course_holes": course_holes,
        "shots": shots
    }
