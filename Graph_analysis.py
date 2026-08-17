from networkx.readwrite import json_graph
import json
from Scraper import get_work
from pathlib import Path
from config import paper_main, folder
folder = Path(folder)
folder.mkdir(exist_ok=True)

with open(f"{folder}/graph_info.json") as f:
    data = json.load(f)

Dx = json_graph.node_link_graph(data)
shared_papers = [node for node in Dx.nodes if Dx.in_degree(node) > 1]
agregate_papers = [node for node in Dx.nodes if Dx.out_degree(node) > 1]
for paper in shared_papers:
    work = get_work(paper)
    del work['Reference works']
    print(work)
    print(Dx.in_degree(paper))
    print('-'*60)
