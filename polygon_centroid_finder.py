import tkinter as tk

root = tk.Tk()
root.geometry("500x400")
root.title("simple polygon calculator")

canvas = tk.Canvas(root, width=500, height=400, bg="white")
canvas.pack()

coords = []
start = None
line = None
area = 0
centroid = None

textArea = canvas.create_text(100, 30, text="", fill="black", font=("Arial", 11))
textCentroid = canvas.create_text(100, 50, text="", fill="black", font=("Arial", 11))
resetMessage = canvas.create_text(250, 380, text="Cmd-r to reset canvas", fill="black", font=("Arial", 8))

def lclick(event=None):
    global start, line, coords
    
    if start is None:
        coords.clear()
        start = (event.x, event.y)
        print(start[0], start[1])
        canvas.bind("<Motion>", draw)  
        canvas.delete("temp")    
    
def draw(event=None): 
    global coords, line, start, area, centroid

    if len(coords) > 10 and isNearStart(event.x, event.y): 
        coords.append(start)
        start = None
        canvas.unbind("<Motion>")
        canvas.create_polygon(coords, 
            fill="lightblue", 
            tags="temp")
        area = polygonArea(coords)
        centroid = polygonCentroid(coords, area)
        drawCross(centroid)
        
    else: 
        coords.append((event.x, event.y))

    canvas.delete("lasso")
    line = canvas.create_line(coords, 
        fill="black", 
        width=2, 
        tags=("lasso", "temp"))
    print(event.x, event.y)

def isNearStart(x, y, threshold=5): 
    if start != None: 
        s_x, s_y = start
    return abs(x - s_x) < threshold and abs(y - s_y) < threshold

def polygonArea(vertices):
    sum = 0

    for i in range(0, len(vertices)-2): 
        sum += vertices[i][0] * vertices[i+1][1] - vertices[i+1][0] * vertices[i][1]

    sum = abs(sum/2)
    canvas.itemconfig(textArea, text=f"Area: {sum} px^2")
    return sum

def polygonCentroid(vertices, area):
    c_x = 0
    c_y = 0

    for i in range(0, len(vertices)-2): 
        c_x += (vertices[i][0] + vertices[i+1][0]) * (vertices[i][0] * vertices[i+1][1] - vertices[i+1][0] * vertices[i][1])
    for i in range(0, len(vertices)-2): 
        c_y += (vertices[i][1] + vertices[i+1][1]) * (vertices[i][0] * vertices[i+1][1] - vertices[i+1][0] * vertices[i][1])
    
    c_x = abs((c_x)/(6 * area))
    c_y = abs((c_y)/(6 * area))
    c_x = round(c_x, 2)
    c_y = round(c_y, 2)
    canvas.itemconfig(textCentroid, text=f"Centroid: {c_x, c_y}")
    return (c_x, c_y)

def drawCross(coord, size=20): 
    d = size/2

    crossHor = canvas.create_line(coord[0]-d, coord[1], coord[0]+d, coord[1],
        fill="red", 
        width=3, 
        tag=("cross", "temp"))
    crossVert = canvas.create_line(coord[0], coord[1]-d, coord[0], coord[1]+d,
        fill="red", 
        width=3, 
        tags=("cross", "temp"))

def resetCanvas(event=None):
    global coords, start
    canvas.delete("temp")
    coords.clear()
    start = None
    canvas.unbind("<Motion>")

canvas.bind("<Button-1>", lclick)
root.bind("<Command-r>", resetCanvas)


root.mainloop()



# fix coords so y is as you would expect and not inverted 
# create possibility for a second or more loops 
# need to indicate loop beginning to prevent getting lost
# want to create a detector for self intersection to display error or reset 
# make something to show your mouse coordinates at all times
# make something so you snap onto the centroid if youre close enough
