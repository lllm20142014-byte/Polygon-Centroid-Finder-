import tkinter as tk

root = tk.Tk()
root.geometry("500x400")
root.title("simple polygon calculator")

canvas = tk.Canvas(root, width=500, height=400, bg="white")
canvas.pack()

coords = []
start = None
area = 0
centroid = None
isDrawing = False

textArea = canvas.create_text(100, 30, text="", fill="black", tags="text", font=("Arial", 11))
textCentroid = canvas.create_text(100, 50, text="", fill="black", tags="text", font=("Arial", 11))
textPosition = canvas.create_text(50, 380, text="", fill="black", tags="text", font=("Arial", 10))
resetMessage = canvas.create_text(250, 380, text="Cmd-r to reset canvas", fill="black", tags="text", font=("Arial", 8))


def startDrawing(event=None): 
    global isDrawing, start, coords
    coords.clear()
    start = (event.x, event.y)
    coords.append(start)
    canvas.bind("<Motion>", mouseMoves)  
    canvas.delete("temp")  
    drawOval(start)
    isDrawing = True
    
def mouseMoves(event=None): 
    global coords, area, centroid, isDrawing

    if isDrawing == True: 
        if len(coords) > 10 and isNearStart(event.x, event.y): 
            coords.append(start)
            canvas.create_polygon(coords, 
                fill="lightblue", 
                tags=("polygon", "temp"))
            canvas.tag_raise("text", "temp")
            canvas.tag_raise("oval", "polygon")
            area, centroid = rasterAreaCentroid(coords)
            canvas.itemconfig(textArea, text=f"Area: {area} px^2")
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
        print(event.x, event.y)
        
    canvas.itemconfig(textPosition, text=("(" + str(event.x) + ", " + str(event.y) + ")"))

def isNearStart(x, y, threshold=5): 
    s_x, s_y = start
    return abs(x - s_x) < threshold and abs(y - s_y) < threshold

if False:
    def signedPolygonArea(vertices):
        signedArea = 0

        for i in range(len(vertices)-2): 
            signedArea += vertices[i][0] * vertices[i+1][1] - vertices[i+1][0] * vertices[i][1]

        signedArea /= 2
        return signedArea

    def polygonCentroid(vertices, signedArea):
        c_x = 0
        c_y = 0

        for i in range(len(vertices)-2): 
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

from PIL import Image, ImageDraw

def rasterAreaCentroid(vertices, size=(root.winfo_width(), root.winfo_height())): 
    img = Image.new("1", size, 0)
    draw = ImageDraw.Draw(img)
    draw.polygon(vertices, fill=1)
    pixels = img.load()
    c_x = 0
    c_y = 0
    count = 0

    for y in range(size[1]): 
        for x in range(size[0]):
            if pixels[x, y]:
                c_x += x
                c_y += y 
                count += 1
    
    if count == 0: 
        return None
    
    return count, (c_x/count, c_y/count)

    





canvas.bind("<Button-1>", startDrawing)
root.bind("<Command-r>", resetCanvas)


root.mainloop()


# everything below 10000 px^2 seems inconsistent or incorrect 
# doesn't work if drawing is very small
# create possibility for a second or more loops 
# want to create a detector for self intersection to display error or reset 
# consider implementing some kind of density gradient assigning pixel regions with weights
