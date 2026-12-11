import json
from urllib.request import Request, urlopen

data = {
  "lead_source": "organic_search",
  "industry": "technology",
  "employment_status": "employed",
  "location": "europe",
  "number_of_courses_viewed": 4,
  "annual_income": 80304.0,
  "interaction_count": 7,
  "lead_score": 0.74,
}

request = Request(
  "http://localhost:9696/predict",
  data=json.dumps(data).encode("utf-8"),
  headers={"Content-Type": "application/json"},
  method="POST",
)

with urlopen(request) as response:
  result = json.load(response)

print(result)
