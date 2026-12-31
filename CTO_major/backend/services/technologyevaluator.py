import json
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRITERIA_PATH = os.path.join(BASE_DIR, 'data','evaluationcriteria.json')
def load_criteria():
    with open(CRITERIA_PATH, 'r', encoding='utf-8') as file:
        return json.load(file)['criteria']
def calculate_score(technology_scores):
    criteria = load_criteria()
    total_weight = sum(item['weight'] for item in criteria)
    if total_weight!= 100:
        raise ValueError("Total weight of criteria must be 100.")
    results = []
    for tech, rating in technology_scores.items():
        weighted_score = 0
        for criterion in criteria:
            name = criterion['name']
            if name not in rating:
                raise ValueError(
                    f"Missing {name} rating for {tech}"

                )
            r=rating[name]
            if not isinstance(r,(int,float)) or not 1<=r<=5:
                raise ValueError(
                    f"Invalid rating for {tech}: {name}"

                )
            weighted_score+=r*criterion['weight']
        final_score=weighted_score/5
        results.append({
            "tech": tech,
            "score": round(final_score,2)
        })
    return sorted(
        results,
        key=lambda item:item["score"],
        reverse=True
    )
                