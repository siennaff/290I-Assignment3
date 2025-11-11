from fastapi import FastAPI, File, UploadFile
from typing_extensions import Annotated
import uvicorn
from utils import *
from dijkstra import dijkstra

# create FastAPI app
app = FastAPI()

# global variable for active graph
active_graph = None

@app.get("/")
async def root():
    return {"message": "Welcome to the Shortest Path Solver!"}


@app.post("/upload_graph_json/")
async def create_upload_file(file: UploadFile = File(...)):
    """
    Upload a JSON graph file and set it as the active graph.
    """
    global active_graph

    # 1. check file extension
    filename = file.filename or ""
    if not filename.lower().endswith(".json"):
        return {"Upload Error": "Invalid file type"}

    # 2. parse the json into a Graph using the helper they gave us
    try:
        graph = create_graph_from_json(file)
    except Exception:
        return {"Upload Error": "Invalid JSON content"}

    # 3. store it so the other endpoint can use it
    active_graph = graph

    # 4. success message
    return {"Upload Success": filename}



@app.get("/solve_shortest_path/start_node_id={start_node_id}&end_node_id={end_node_id}")
async def get_shortest_path(start_node_id: str, end_node_id: str):
    """
    Run Dijkstra on the active graph and return the path + distance.
    """
    global active_graph

    # no graph uploaded yet
    if active_graph is None:
        return {"Solver Error": "No active graph, please upload a graph first."}

    # check node IDs exist
    if start_node_id not in active_graph.nodes or end_node_id not in active_graph.nodes:
        return {"Solver Error": "Invalid start or end node ID."}

    # run dijkstra from the start node
    start_node = active_graph.nodes[start_node_id]
    dijkstra(active_graph, start_node)

    end_node = active_graph.nodes[end_node_id]
    total_distance = end_node.dist

    # dijkstra leaves inf if there's no path
    import numpy as np
    if total_distance == np.inf:
        return {
            "shortest_path": None,
            "total_distance": None
        }

    # rebuild path by following prev pointers backward
    path_ids = []
    curr = end_node
    while curr is not None:
        path_ids.append(curr.id)
        curr = curr.prev
    path_ids.reverse()

    return {
        "shortest_path": path_ids,
        "total_distance": float(total_distance)
    }


if __name__ == "__main__":
    print("Server is running at http://localhost:8080")
    uvicorn.run(app, host="0.0.0.0", port=8080)
    