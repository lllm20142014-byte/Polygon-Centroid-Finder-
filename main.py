import tkinter as tk

root = tk.Tk()
root.geometry("500x400")
root.title("simple polygon calculator")

canvas = tk.Canvas(root, width=500, height=400, bg="white")
canvas.pack()

coords = []
start = None
sArea = 0
centroid = None
isDrawing = False
newLoop = False

textArea = canvas.create_text(100, 30, text="", fill="black", tags="text", font=("Arial", 11))
textCentroid = canvas.create_text(100, 50, text="", fill="black", tags="text", font=("Arial", 11))
textPosition = canvas.create_text(50, 380, text="", fill="black", tags="text", font=("Arial", 10))
resetMessage = canvas.create_text(250, 380, text="Cmd-r to reset canvas", fill="black", tags="text", font=("Arial", 8))



def startDrawing(event=None): 
    global isDrawing, start, coords, newLoop
    coords.clear()
    start = (event.x, event.y)
    coords.append(start)
    canvas.bind("<Motion>", mouseMoves)  

    if not newLoop: 
        canvas.delete("temp")  
    else: 
        newLoop = False
    
    drawOval(start)
    isDrawing = True
    
def mouseMoves(event=None): 
    global coords, sArea, centroid, isDrawing

    if isDrawing == True: 
        if len(coords) > 10 and isNearStart(event.x, event.y): 
            coords.append(start)
            coordsFiltered = distanceFilter(coords)
            canvas.create_polygon(coords, 
                fill="lightblue", 
                outline="black",
                tags=("polygon", "temp"))
            canvas.tag_raise("text", "temp")
            canvas.tag_raise("oval", "polygon")
            sArea = signedPolygonArea(coordsFiltered)
            centroid = polygonCentroid(coordsFiltered, sArea)
            canvas.itemconfig(textArea, text=f"Area: {abs(sArea)} px^2")
            canvas.itemconfig(textCentroid, text=f"Centroid: {centroid}")
            drawCross(centroid)
            isDrawing = False
        else: 
            coords.append((event.x, event.y))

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

def drawCross(coord, size=20): 
    d = size/2

    canvas.create_line(coord[0]-d, coord[1], coord[0]+d, coord[1],
        fill="red", 
        width=3, 
        tag=("cross", "temp"))
    canvas.create_line(coord[0], coord[1]-d, coord[0], coord[1]+d,
        fill="red", 
        width=3, 
        tags=("cross", "temp"))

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
    

addLoopButton = tk.Button(root, text="Add Loop", command=addLoop)
addLoopButton.place(x=400, y=5)
canvas.bind("<Button-1>", startDrawing)
root.bind("<Command-r>", resetCanvas)


root.mainloop()


# create possibility for a second or more loops, make everything list instead
# maybe need area, centroid list and display for total and each individual
# implement ray casting algorithm if applicable here idk
# add way of importing image and tracing area of subject
# consider implementing some kind of density gradient assigning pixel regions with weights
