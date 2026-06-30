import tkinter as tk

root = tk.Tk()
root.geometry("500x400")
root.title("simple polygon calculator")

canvas = tk.Canvas(root, width=500, height=400, bg="white")
canvas.pack()

textArea = canvas.create_text(100, 30, text="", fill="black", tags="text", font=("Arial", 11))
textCentroid = canvas.create_text(100, 50, text="", fill="black", tags="text", font=("Arial", 11))
textPosition = canvas.create_text(50, 380, text="", fill="black", tags="text", font=("Arial", 10))
resetMessage = canvas.create_text(250, 380, text="Cmd-r to reset canvas", fill="black", tags="text", font=("Arial", 8))

isDrawing = False
start = (0, 0)
coords = []
newLoop = False
polygons = []
intersected = None
lassoCoords = []

def startDrawing(event=None): 
    global isDrawing, start, coords, newLoop, polygons, intersected, lassoCoords
    coords = []
    lassoCoords.clear()
    start = (event.x, event.y)
    coords.append(start)
    lassoCoords.append(start)
    canvas.bind("<Motion>", mouseMoves)  

    if not (newLoop or intersected): 
        canvas.delete("temp")
        canvas.delete("csum")
        sAreas.clear()
        centroids.clear()
        polygons.clear()
    else: 
        canvas.delete("csum")
        newLoop = False
        intersected = False
    
    drawOval(start)
    isDrawing = True
    
sArea = 0
centroids = []
sAreas = []
areas = []

def mouseMoves(event=None): 
    global coords, sArea, centroids, isDrawing, sAreas, polygons, areas, intersected, lassoCoords

    if isDrawing == True: 
        if len(coords) > 10 and isNearStart(event.x, event.y): 
            coords.append(start)
            polygons.append(coords)

            canvas.tag_raise("text", "temp")
            canvas.tag_raise("oval", "polygon")

            sArea = signedPolygonArea(coords)
            centroid = polygonCentroid(coords, sArea)
            centroids.append(centroid)

            sAreas.append(sArea)
            if not areas: 
                areas.append(abs(sArea))
                canvas.create_polygon(coords, 
                    fill="lightblue", 
                    outline="black",
                    tags=("polygon", "temp"))
            else: 
                if containedByPolygon(polygons): 
                    areas.append(-abs(sArea))
                    canvas.create_polygon(coords, 
                    fill="white", 
                    outline="black",
                    tags=("polygon", "temp"))
                else: 
                    areas.append(abs(sArea))
                    canvas.create_polygon(coords, 
                    fill="lightblue", 
                    outline="black",
                    tags=("polygon", "temp"))


                
                
            # if poly is within another hole want it to not draw 

            
            totalArea = addAreas(areas)
            centroidSum = addCentroid(centroids, sAreas, totalArea)
            canvas.itemconfig(textArea, text=f"Area: {totalArea} px^2")
            canvas.itemconfig(textCentroid, text=f"Centroid: {centroidSum}")

            if totalArea != areas[0]: 
                canvas.create_polygon(coords, 
                    fill="white", 
                    outline="black",
                    tags=("polygon", "temp"))
            else: 
                canvas.create_polygon(coords, 
                    fill="lightblue", 
                    outline="black",
                    tags=("polygon", "temp"))
                
            drawCross(centroid)

            if centroidSum != centroid:
                drawCross(centroidSum, 20, "purple", "csum")
            isDrawing = False

        p = (event.x, event.y)
        if not coords:
            coords.append(p)
        else: 
            dx = p[0] - coords[-1][0]
            dy = p[1] - coords[-1][1]
            if dx ** 2 + dy ** 2 >= 5 ** 2: 
                coords.append(p)

        if lassoSelfIntersects(coords) or intersectsPolygons(coords, polygons): 
            intersected = True 
            canvas.delete("lasso", "oval")
            coords.clear()
            isDrawing = False
            return
        
        lassoCoords.append(p)
        canvas.delete("lasso")
        canvas.create_line(lassoCoords, 
            fill="black", 
            width=2, 
            tags=("lasso", "temp"))
        canvas.tag_raise("oval", "lasso")
        
    canvas.itemconfig(textPosition, text=("(" + str(event.x) + ", " + str(event.y) + ")"))

def isNearStart(x, y, threshold=5): 
    s_x, s_y = start
    return abs(x - s_x) < threshold and abs(y - s_y) < threshold

def signedPolygonArea(vertices):
    signedArea = 0

    for i in range(len(vertices)-1): 
        signedArea += vertices[i][0] * vertices[i+1][1] - vertices[i+1][0] * vertices[i][1]

    signedArea /= 2
    return signedArea

def polygonCentroid(vertices, signedArea):
        cx = 0
        cy = 0

        for i in range(len(vertices)-1): 
            cx += (vertices[i][0] + vertices[i+1][0]) * (vertices[i][0] * vertices[i+1][1] - vertices[i+1][0] * vertices[i][1])
            cy += (vertices[i][1] + vertices[i+1][1]) * (vertices[i][0] * vertices[i+1][1] - vertices[i+1][0] * vertices[i][1])  
        
        cx /= 6 * signedArea
        cy /= 6 * signedArea
        cx = round(cx, 2)
        cy = round(cy, 2)
        return (cx, cy)

def drawCross(coord, size=10, color="red", tag="temp"): 
    d = size/2

    canvas.create_line(coord[0]-d, coord[1], coord[0]+d, coord[1],
        fill=color, 
        width=3, 
        tags=("cross", tag))
    canvas.create_line(coord[0], coord[1]-d, coord[0], coord[1]+d,
        fill=color, 
        width=3, 
        tags=("cross", tag))

def drawOval(coord, r=4):
    canvas.create_oval(coord[0]-r, coord[1]-r, coord[0]+r, coord[1]+r, 
        fill="red", 
        outline="black",
        tags=("oval", "temp"))

def resetCanvas(event=None):
    global coords, start
    canvas.delete("temp")
    coords = []
    start = None
    canvas.unbind("<Motion>")

def addLoop():
    global newLoop
    newLoop = True 

def addAreas(areaList): 
    total = 0

    for i in range(len(areaList)): 
        total += areaList[i]
    
    return total

def addCentroid(centroidList, areaList, areaTotal):
    ctx, cty = (0, 0)

    for i in range(len(areaList)): 
        ctx += areaList[i] * centroidList[i][0]
        cty += areaList[i] * centroidList[i][1]
    ctx /= areaTotal
    cty /= areaTotal
        
    return (round(ctx, 2), round(cty, 2))
    
def segmentIntersects(p1, p2, p3, p4): 
    def crossZ(o, a, b): 
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    
    d1 = crossZ(p1, p2, p3)
    d2 = crossZ(p1, p2, p4)
    d3 = crossZ(p3, p4, p1)
    d4 = crossZ(p3, p4, p2)

    if ((d1 < 0 and d2 > 0) or (d1 > 0 and d2 < 0)) and ((d3 < 0 and d4 > 0) or (d3 > 0 and d4 < 0)): 
        return True 
    print(d1, d2, d3, d4)
    return False

def lassoSelfIntersects(line):
    if len(line) < 4: 
        return False
    p1, p2 = line[-2], line[-1]

    for i in range(len(line) - 3): 
        p3, p4 = line[i], line[i+1]
        if p1 == p3 or p2 == p4: 
            continue
        if segmentIntersects(p1, p2, p3, p4): 
            return True 
    return False

def intersectsPolygons(line, polys):
    if len(line) < 4 or len(polys) == 0: 
        return False
    p1, p2 = line[-2], line[-1]

    for i, poly in enumerate(polys):
        for j in range(len(poly) - 1): 
            p3, p4 = polys[i][j], polys[i][j+1]
            if p1 == p3 or p2 == p4: 
                continue
            if segmentIntersects(p1, p2, p3, p4): 
                return True 
    return False
        
def pointInPolygon(x, y, poly): 
    inside = False 

    for i in range(len(poly) - 1): 
        x1, y1 = poly[i]
        x2, y2 = poly[i + 1]
        if ((y1 > y) != (y2 > y)) and (x < (y - y1) * (x2 - x1)/(y2 - y1 + 1e-9) + x1): 
            inside = not inside 
    return inside 

def containedByPolygon(polys): 
    global centroid

    cx, cy = centroid
    for i in range(len(polys)):
        if pointInPolygon(cx, cy, polys[i]): 
            return True
    return False



addLoopButton = tk.Button(root, text="Add Loop", command=addLoop)
addLoopButton.place(x=400, y=5)
canvas.bind("<Button-1>", startDrawing)
root.bind("<Command-r>", resetCanvas)


root.mainloop()


# some problem with centroid assigning 
# do i need sAreas, check if the orientation matters there or something


# maybe separate polygons and holes into separate categories 

# still have all these area lists and stuff that is hard to keep track of / have to clean up
# need ray casting algorithm for polygon detection
# need intersection for polygons already existing


# need to store vertices of every individual polygon
# note: right now, all areas are positive 
# hardcode negative areas for now until i can detect if they are inside something else 
