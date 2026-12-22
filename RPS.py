def player(prev_play, opponent_history=[], state={}):
    ideal_response = {"P": "S", "R": "P", "S": "R"}

    if prev_play == "":
        opponent_history.clear()
        state.clear()
        state["my_history"] = ["R"]
        state["markov_hist"] = ["R"]
        state["pair_counts"] = {a + b: 0 for a in "RPS" for b in "RPS"}
        state["opp_ngrams"] = {}
        state["scores"] = [0.0, 0.0, 0.0, 0.0]
        state["last_preds"] = ["R", "R", "R", "R"]
        return "R"

    for i in range(4):
        hit = 1.0 if state["last_preds"][i] == prev_play else 0.0
        state["scores"][i] = state["scores"][i] * 0.9 + hit

    opponent_history.append(prev_play)

    if len(opponent_history) >= 4:
        key = "".join(opponent_history[-4:-1])
        if key not in state["opp_ngrams"]:
            state["opp_ngrams"][key] = {"R": 0, "P": 0, "S": 0}
        state["opp_ngrams"][key][prev_play] += 1

    my_last = state["my_history"][-1]
    state["markov_hist"].append(my_last)
    last_two = "".join(state["markov_hist"][-2:])
    state["pair_counts"][last_two] += 1

    if len(opponent_history) >= 3:
        key = "".join(opponent_history[-3:])
        if key in state["opp_ngrams"]:
            p0 = max(state["opp_ngrams"][key], key=state["opp_ngrams"][key].get)
        else:
            p0 = "R"
    else:
        p0 = "R"

    p1 = ideal_response[my_last]

    last_ten = state["my_history"][-10:]
    most_freq = max("RPS", key=lambda move: last_ten.count(move))
    p2 = ideal_response[most_freq]

    sub = {my_last + m: state["pair_counts"][my_last + m] for m in "RPS"}
    pred_my_next = max(sub, key=sub.get)[-1]
    p3 = ideal_response[pred_my_next]

    state["last_preds"] = [p0, p1, p2, p3]

    best_idx = state["scores"].index(max(state["scores"]))
    my_move = ideal_response[state["last_preds"][best_idx]]
    state["my_history"].append(my_move)

    return my_move