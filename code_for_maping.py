from pathlib import Path
from pyvis.network import Network
import networkx as nx
from networkx.readwrite import json_graph
from config import folder
import json
import csv

folder = Path(folder)
folder.mkdir(exist_ok=True)
with open(f"{folder}/Scraped_results.json", "r") as f:  
    results = json.load(f)


main_works = list(results.keys())
dx_graph = nx.DiGraph()
dx_graph.add_nodes_from(main_works)
for work in main_works:
    dx_graph.nodes[work]['Title'] = results[work]["Title"]
    dx_graph.nodes[work]['Year'] = results[work]["Year"]
    dx_graph.nodes[work]['Open Access'] = results[work]["Open Access"]
    dx_graph.nodes[work]['Depth'] = results[work]["Depth"]
    dx_graph.nodes[work]['DOI'] = results[work]["DOI"]
    for ref_work in results[work]["Reference works"]:
        dx_graph.add_node(ref_work)
        dx_graph.add_edge(work, ref_work, weight=1/(results[work]["Depth"] + 1))  # Weight is inversely proportional to depth
        dx_graph.nodes[ref_work]['group'] = f"Group of {work}"
#Hiding dead end nodes
for node in list(dx_graph.nodes):
    if dx_graph.out_degree(node) == 0 and dx_graph.in_degree(node) == 1:
        dx_graph.nodes[node]['hidden'] = True

with open(f"{folder}/graph_nodes.csv", "w", newline="") as f:
    writer = csv.writer(f)

    writer.writerow(["Id", "Label", "Title", "Year", "Depth", "DOI", "Open Access"])

    for node, data in dx_graph.nodes(data=True):
        writer.writerow([
            node,
            data.get("Title"),          # Label shown in Gephi
            data.get("Title"),
            data.get("Year"),
            data.get("Depth"),
            data.get("DOI"),
            data.get("Open Access")
        ])

# nx.write_edgelist(dx_graph, f"{folder}/graph_edges.csv", delimiter=",", data=False)
with open(f"{folder}/graph_edges.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Source", "Target"])

    for source, target in dx_graph.edges():
        writer.writerow([source, target])