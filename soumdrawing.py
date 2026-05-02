# Import necessary libraries
import tkinter as tk  # for GUI interface
from tkinter import colorchooser, filedialog  # for color picking and file saving
from PIL import ImageGrab  # for capturing canvas as image

# Main Drawing Application class
class DrawingApp:
    def __init__(self, root):
        self.root = root #create a window
        self.root.title("Simple Drawing App")  # Title of window

        # Default drawing properties
        self.color = "black"
        self.pen_width = 2
        self.draw_mode = "free"  # Default drawing mode is freehand

        # Variables to hold starting coordinates of shapes
        self.start_x = None
        self.start_y = None
        self.temp_shape = None  # Used to hold preview of shapes while drawing

        # Create the drawing canvas
        self.canvas = tk.Canvas(self.root, bg="white", width=9000, height=600)
        self.canvas.pack()

        # Bind mouse events to canvas
        self.canvas.bind("<ButtonPress-1>", self.on_press)      # Mouse press
        self.canvas.bind("<B1-Motion>", self.on_draw)           # Mouse drag
        self.canvas.bind("<ButtonRelease-1>", self.on_release)  # Mouse release

        # Lists to store drawn actions for undo/redo functionality
        self.actions = []        # Stores drawing history
        self.redo_stack = []     # Stores undone actions for redo
        self.current_stroke = [] # Stores points of the current stroke

        # Create a frame to hold the buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack()

        # Add buttons with corresponding functions
        tk.Button(button_frame, text="Save", command=self.save_canvas).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Undo", command=self.undo).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Redo", command=self.redo).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Clear", command=self.clear_canvas).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Eraser", command=self.use_eraser).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Pencil", command=self.use_pencil).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Color", command=self.choose_color).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Shapes", command=self.show_shape_options).pack(side=tk.LEFT)

        # Slider to adjust pen/eraser size
        self.size_scale = tk.Scale(button_frame, from_=1, to=20, orient=tk.HORIZONTAL, label="Size")
        self.size_scale.set(self.pen_width)  # Set default size
        self.size_scale.pack(side=tk.LEFT)

    # Shape options window (Free Draw, Line, Rectangle, Oval)
    def show_shape_options(self):
        shape_win = tk.Toplevel(self.root)  # Create a new popup window
        #Toplevel() is used to create a new window (a pop-up or child window) separate from the main window.
        shape_win.title("Choose Shape")
        shape_win.geometry("200x110")

        # Buttons for each shape type
        tk.Button(shape_win, text="Free Draw", command=lambda: self.set_shape("free")).pack(fill=tk.X)
        tk.Button(shape_win, text="Line", command=lambda: self.set_shape("line")).pack(fill=tk.X)
        tk.Button(shape_win, text="Rectangle", command=lambda: self.set_shape("rect")).pack(fill=tk.X)
        tk.Button(shape_win, text="Oval", command=lambda: self.set_shape("oval")).pack(fill=tk.X)

    # Change drawing mode
    def set_shape(self, shape_type):
        self.draw_mode = shape_type

    # Use eraser by setting color to white (same as background)
    def use_eraser(self):
        self.color = "white"

    # Use pencil (sets color to black and mode to free draw)
    def use_pencil(self):
        self.color = "black"
        self.draw_mode = "free"

    # Open color picker dialog
    def choose_color(self):
        color = colorchooser.askcolor()[1]  # Returns (RGB, hex)
        if color:
            self.color = color

    # Clear the canvas and history
    def clear_canvas(self):
        self.canvas.delete("all")
        self.actions.clear()
        self.redo_stack.clear()

    # Undo last action
    def undo(self):
        if self.actions:
            self.redo_stack.append(self.actions.pop())  # Move to redo stack
            self.redraw_all()

    # Redo last undone action
    def redo(self):
        if self.redo_stack:
            self.actions.append(self.redo_stack.pop())  # Move back to actions
            self.redraw_all()

    # Redraw everything from history
    def redraw_all(self):
        self.canvas.delete("all")  # Clear canvas
        for action in self.actions:
            if action['type'] == 'free':
                points = action['points']
                for i in range(1, len(points)):
                    self.canvas.create_line(points[i-1][0], points[i-1][1],
                                            points[i][0], points[i][1],
                                            width=action['width'], fill=action['color'],
                                            capstyle=tk.ROUND, smooth=True)
            elif action['type'] == 'line':
                self.canvas.create_line(*action['coords'],
                                        width=action['width'], fill=action['color'])
            elif action['type'] == 'rect':
                self.canvas.create_rectangle(*action['coords'],
                                             outline=action['color'], width=action['width'])
            elif action['type'] == 'oval':
                self.canvas.create_oval(*action['coords'],
                                        outline=action['color'], width=action['width'])

    # Save canvas as PNG image
    def save_canvas(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                 filetypes=[("PNG Image", "*.png")])
        if file_path:
            # Calculate canvas position on screen
            x = self.root.winfo_rootx() + self.canvas.winfo_x()
            y = self.root.winfo_rooty() + self.canvas.winfo_y()
            x1 = x + self.canvas.winfo_width()
            y1 = y + self.canvas.winfo_height()
            # Take screenshot and crop to canvas size
            ImageGrab.grab().crop((x, y, x1, y1)).save(file_path)
            print("Image saved as:", file_path)

    # Mouse button pressed
    def on_press(self, event):
        self.pen_width = self.size_scale.get()  # Get current pen size
        self.start_x = event.x
        self.start_y = event.y
        self.temp_shape = None
        self.current_stroke = []

    # While mouse is being dragged
    def on_draw(self, event):
        if self.draw_mode == "free":
            # Draw line segment from last point to current
            line = self.canvas.create_line(self.start_x, self.start_y, event.x, event.y,
                                           width=self.pen_width, fill=self.color,
                                           capstyle=tk.ROUND, smooth=True)
            self.current_stroke.append((self.start_x, self.start_y))  # Save point
            self.start_x = event.x
            self.start_y = event.y
        else:
            if self.temp_shape:
                self.canvas.delete(self.temp_shape)  # Remove previous preview shape

            # Draw preview of the shape
            coords = (self.start_x, self.start_y, event.x, event.y)
            if self.draw_mode == "line":
                self.temp_shape = self.canvas.create_line(*coords, width=self.pen_width, fill=self.color)
            elif self.draw_mode == "rect":
                self.temp_shape = self.canvas.create_rectangle(*coords, outline=self.color, width=self.pen_width)
            elif self.draw_mode == "oval":
                self.temp_shape = self.canvas.create_oval(*coords, outline=self.color, width=self.pen_width)

    # When mouse button is released
    def on_release(self, event):
        if self.draw_mode == "free":
            self.current_stroke.append((event.x, event.y))  # Add final point
            self.actions.append({
                'type': 'free',
                'points': self.current_stroke,
                'color': self.color,
                'width': self.pen_width
            })
        else:
            coords = (self.start_x, self.start_y, event.x, event.y)
            self.actions.append({
                'type': self.draw_mode,
                'coords': coords,
                'color': self.color,
                'width': self.pen_width
            })
        # Reset after shape is done
        self.redo_stack.clear()
        self.temp_shape = None
        self.start_x = None
        self.start_y = None
        self.current_stroke = []

# Run the application
if __name__ == "__main__":
    root = tk.Tk()  # Create the main window
    app = DrawingApp(root)  # Create instance of app
    root.mainloop()  # Start the Tkinter event loop