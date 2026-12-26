"""Spatial connected-defect clustering and defect bounding boxes."""

from collections import deque

def regions(pixels,threshold=35):
    remaining={(y,x) for y,row in enumerate(pixels) for x,value in enumerate(row) if value<threshold}
    shapes=[]
    while remaining:
        queue=deque([min(remaining)]); remaining.remove(queue[0]); points=[]
        while queue:
            y,x=queue.popleft(); points.append((y,x))
            for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
                neighbor=(y+dy,x+dx)
                if neighbor in remaining: remaining.remove(neighbor); queue.append(neighbor)
        ys,xs=zip(*points)
        shapes.append({"pixels":len(points),"box":[min(xs),min(ys),max(xs),max(ys)]})
    return shapes

def analyze(data):
    rows=[]
    for part in data["parts"]:
        defects=regions(part["pixels"])
        count=sum(x["pixels"] for x in defects)
        total=sum(map(len,part["pixels"]))
        ratio=count/max(1,total)
        rows.append({"id":part["id"],"defects":defects,"ratio":ratio,"rejected":ratio>data["max_defect_ratio"]})
    return {"parts":rows,"rejected":sum(x["rejected"] for x in rows)}
