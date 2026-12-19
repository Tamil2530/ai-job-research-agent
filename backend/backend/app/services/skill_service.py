def find_matching_skill(req_skill, user_skill):
    user_skill_lower = [s.lower() for s in user_skill]
    return [s for s in req_skill if s.lower() in user_skill_lower]


def find_missing_skill(req_skill, user_skill):
    user_skill_lower = [s.lower() for s in user_skill]
    return [s for s in req_skill if s.lower() not in user_skill_lower]


def cal_skill_match(req_skill, user_skill):
    if not req_skill:
        return 0
    matched = find_matching_skill(req_skill, user_skill)
    return round((len(matched) / len(req_skill)) * 100, 2)