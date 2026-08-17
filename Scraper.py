from concurrent.futures import ThreadPoolExecutor
import requests
import json
from pathlib import Path
from config import paper_main, folder, depth
import time
folder = Path(folder)
folder.mkdir(exist_ok=True)
BASE_URL = "https://api.openalex.org"
HEADERS = {
    "User-Agent": "MyResearchTool/1.0 (mailto:daniel2008bio@gmail.com)"
}
session = requests.Session()
session.headers.update(HEADERS)

def search_works_by_cited_by(alex_id, per_page=1):
    """Search for scholarly works."""
    url = f"{BASE_URL}/works"

    params = {
        "filter": f"cites:{alex_id}",
    }

    response = session.get(url, params=params)
    response.raise_for_status()

    return response.json()
def get_work(openalex_id, depth = 0):
    """Retrieve a work by OpenAlex ID."""
    url = f"{BASE_URL}/works/{openalex_id}"

    response = requests.get(url, headers=HEADERS)
    try:     
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        global error_count
        error_count += 1
        print(f"Error retrieving work {openalex_id}: {e}")
        return {"Title": "Error", 
                "Open Access": None,
                 "Year": None,
                   "DOI": None, 
                   "Depth": depth,
                   "Reference works": []}
    work = response.json()
    return {"Title": work["display_name"], 
                "Open Access": work['open_access'].get("is_oa"),
                 "Year": work.get("publication_year"),
                   "DOI": work.get("doi"), 
                   "Depth": depth,
                   "Reference works": clean_reference_works(work.get("referenced_works"))}
def Get_several_works(list_of_ids, depth = 0):
    with ThreadPoolExecutor(max_workers=workers_amount) as executor:
        children = list(executor.map(get_work, list_of_ids, [depth] * len(list_of_ids)))
    return dict(zip(list_of_ids, children))

def clean_reference_works(reference_works):
    return [ref[21:] for ref in reference_works]


if __name__ == "__main__":
    count = 0
    times_taken = list()
    workers_amount = 4
    error_count = 0 
    start_time = time.time()
    new_time = start_time
    results = dict()
    results[paper_main] = get_work(paper_main, 0)

    if depth == 0:
        with open(f"{folder}/Scraped_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=4)
    else:
        for d in range(depth):
            print(d)
            print(f'New depth {d}: {time.time() - start_time}')
            for work in list(results.keys()):
                if results[work]["Depth"] == d:
                    referenced_works = results[work]["Reference works"]
                    for i in range(0, len(referenced_works)+1, workers_amount):
                        batch = referenced_works[i:i+workers_amount]
                        batch = [ref_work for ref_work in batch if ref_work not in results]
                        count += 1
                        times_taken.append(round(time.time() - new_time, 3))
                        print(f"Work: {count}  Time taken:{round(time.time() - new_time, 3)}  Time total: {round(time.time()-start_time, 3)}")
                        new_time = time.time()
                        results.update(Get_several_works(batch, d+1))
        full_time = time.time() - start_time
        print(f'Total time taken: {full_time}')
        primary_art = len(results.keys())
        secondary_art = 0
        for i in results.values():
            secondary_art += len(i['Reference works'])
        with open(f"{folder}/Scraped_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=4)
        with open(f"{folder}/Main_overview_of_results.txt", "w", encoding="utf-8") as f:
            f.write(f"""
    Scraped file for {paper_main} on {depth} depth       
    There are {primary_art} primary articles
    There are {secondary_art} secondary articles
    There happened {error_count} errors
    Average time for {workers_amount} files in a thread is {sum(times_taken)/len(times_taken)} seconds
    Full time taken is {full_time} seconds
""")
