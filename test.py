import json
import os

images = os.listdir("images")

data = []

for img in images:
    data.append({
        "image": img,
        "rows": []
    })


with open ("ground_truth.json", "w") as f:
    json.dump(data, f, indent=2)

print("Skeleton JSON created!")