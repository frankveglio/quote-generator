import json
from datetime import date
from pathlib import Path


def numbering(file_path):
    current_year = date.today().year           

    if file_path.exists():                         
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)                  
    else:
        # First run: no state file yet, so we start from scratch
        data = {"year": current_year, "last_number": 0}   

    # New year -> the counter restarts
    if data["year"] != current_year:                     
        data["year"] = current_year
        data["last_number"] = 0

    data["last_number"] += 1                   

    with open(file_path, "w", encoding="utf-8") as f:     
        json.dump(data, f)                       
    return f"{data['year']}-{data['last_number']:03d}"      


if __name__ == "__main__":
    print(numbering(Path("examples/state.json")))


