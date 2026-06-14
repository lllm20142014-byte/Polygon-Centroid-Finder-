import tkinter as tk

root = tk.Tk()
root.geometry("500x400")
root.title("simple polygon calculator")

canvas = tk.Canvas(root, width=500, height=400, bg="white")
canvas.pack()

coords = []
polygons = []
start = (0, 0)
sArea = 0
areas = []
sAreas = []
centroids = []
isDrawing = False
newLoop = False
intersected = None

textArea = canvas.create_text(100, 30, text="", fill="black", tags="text", font=("Arial", 11))
textCentroid = canvas.create_text(100, 50, text="", fill="black", tags="text", font=("Arial", 11))
textPosition = canvas.create_text(50, 380, text="", fill="black", tags="text", font=("Arial", 10))
resetMessage = canvas.create_text(250, 380, text="Cmd-r to reset canvas", fill="black", tags="text", font=("Arial", 8))



def startDrawing(event=None): 
    global isDrawing, start, coords, newLoop, polygons, intersected 
    coords.clear()
    start = (event.x, event.y)
    coords.append(start)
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
    
def mouseMoves(event=None): 
    global coords, sArea, centroids, isDrawing, sAreas, polygons, areas, intersected 

    if isDrawing == True: 
        if len(coords) > 10 and isNearStart(event.x, event.y): 
            coords.append(start)
            coordsFiltered = distanceFilter(coords)

            polygons.append([])
            if polygons: 
                polygons[-1].append(coordsFiltered)
            else: 
                polygons[0].append(coordsFiltered)

            canvas.tag_raise("text", "temp")
            canvas.tag_raise("oval", "polygon")
            sArea = signedPolygonArea(coordsFiltered)

            sAreas.append(sArea)
            areas.append(sArea)


            centroid = polygonCentroid(coordsFiltered, sArea)
            centroids.append(centroid)
            areaSum = addAreas(sAreas)
            centroidSum = addCentroid(centroids, sAreas, areaSum)
            canvas.itemconfig(textArea, text=f"Area: {areaSum} px^2")
            canvas.itemconfig(textCentroid, text=f"Centroid: {centroidSum}")

            if areaSum != areas[0]: 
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

        else: 
            coords.append((event.x, event.y))
            if lassoSelfIntersects(coords): 
                intersected = True 
                canvas.delete("lasso", "oval")
                coords.clear()
                isDrawing = False
                return
                
        canvas.delete("lasso")
        canvas.create_line(coords, 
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
        c_x = 0
        c_y = 0

        for i in range(len(vertices)-1): 
            c_x += (vertices[i][0] + vertices[i+1][0]) * (vertices[i][0] * vertices[i+1][1] - vertices[i+1][0] * vertices[i][1])
            c_y += (vertices[i][1] + vertices[i+1][1]) * (vertices[i][0] * vertices[i+1][1] - vertices[i+1][0] * vertices[i][1])  
        
        c_x /= 6 * signedArea
        c_y /= 6 * signedArea
        c_x = round(c_x, 2)
        c_y = round(c_y, 2)
        return (c_x, c_y)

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
    coords.clear()
    start = None
    canvas.unbind("<Motion>")

def distanceFilter(points, minDistance=5):
    filtered = []
    for p in points: 
        if not filtered:
            filtered.append(p)
            continue
        dx = p[0] - filtered[-1][0]
        dy = p[1] - filtered[-1][1]
        if dx ** 2 + dy ** 2 >= minDistance ** 2: 
            filtered.append(p)
    if filtered[-1] != filtered[0]: 
        filtered.append(filtered[0])
    return filtered

def addLoop():
    global newLoop
    newLoop = True 

def addAreas(areaList): 
    areaTotal = 0

    for i in range(len(areaList)): 
        areaTotal += areaList[i]
    
    return areaTotal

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
    return False

def lassoSelfIntersects(line):
    if len(line) < 4: 
        return False
    p1, p2 = line[-2], line[-1]

    for i in range(len(line) - 3): 
        if segmentIntersects(p1, p2, line[i], line[i+1]): 
            return True 
    return False




addLoopButton = tk.Button(root, text="Add Loop", command=addLoop)
addLoopButton.place(x=400, y=5)
canvas.bind("<Button-1>", startDrawing)
root.bind("<Command-r>", resetCanvas)


root.mainloop()


# still have all these area lists and stuff that is hard to keep track of / have to clean up
# need ray casting algorithm for polygon detection
# need intersection for polygons already existing




# need to store vertices of every individual polygon
# note: right now, all areas are positive 
# hardcode negative areas for now until i can detect if they are inside something else 
# NEED SELF INTERSECTION DETECTION
# create possibility for a second or more loops, make everything list instead
# create detection for smaller shape drawn before a bigger one and identify biggest one (if inside)
# maybe need area, centroid list and display for total and each individual
# implement ray casting algorithm if applicable here idk
# add way of importing image and tracing area of subject
# consider implementing some kind of density gradient assigning pixel regions with weights
