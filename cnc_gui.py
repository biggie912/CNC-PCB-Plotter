import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os

root = tk.Tk()
root.title("CNC PCB Plotter")
root.geometry("800x650")
root.configure(bg="#1e1e1e")

title = tk.Label(root, text="CNC PCB Plotter",
                font=("Arial", 20, "bold"),
                bg="#1e1e1e", fg="white")
title.pack(pady=10)

image_frame = tk.Frame(root, bg="#2d2d2d",
                       width=400, height=250)
image_frame.pack(pady=5)
image_frame.pack_propagate(False)

image_label = tk.Label(image_frame,
                       text="No image selected",
                       bg="#2d2d2d", fg="gray")
image_label.pack(expand=True)

status_label = tk.Label(root, text="Status: Waiting...",
                       bg="#1e1e1e", fg="yellow",
                       font=("Arial", 10))
status_label.pack(pady=5)

gcode_frame = tk.Frame(root, bg="#1e1e1e")
gcode_frame.pack(pady=5)

gcode_text = tk.Text(gcode_frame, height=8, width=60,
                    bg="#2d2d2d", fg="#00ff00",
                    font=("Courier", 9))
gcode_text.pack()

current_image = None
bw_image = None

def display_image(img):
    img_copy = img.copy()
    img_copy.thumbnail((380, 230))
    photo = ImageTk.PhotoImage(img_copy)
    image_label.configure(image=photo, text="")
    image_label.image = photo

def upload_image():
    global current_image, bw_image
    file_path = filedialog.askopenfilename(
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")]
    )
    if file_path:
        current_image = Image.open(file_path)
        bw_image = None
        display_image(current_image)
        status_label.config(text="Status: Image loaded successfully")

def process_image():
    global current_image, bw_image
    if current_image is None:
        status_label.config(text="Status: Please upload an image first!")
        return
    gray = current_image.convert("L")
    bw = gray.point(lambda x: 0 if x < 128 else 255, "1")
    bw_image = bw.convert("RGB")
    current_image = bw_image
    display_image(bw_image)
    status_label.config(text="Status: Image converted to black & white")

def generate_gcode():
    global bw_image
    if bw_image is None:
        status_label.config(text="Status: Please convert image to B&W first!")
        return

    status_label.config(text="Status: Generating G-code...")
    
    # Resize image for processing
    img = bw_image.convert("L")
    img = img.resize((100, 100))
    
    gcode = []
    gcode.append("G21 ; Set units to mm")
    gcode.append("G90 ; Absolute positioning")
    gcode.append("G28 ; Home all axes")
    gcode.append("M3 S0 ; Pen up")
    
    feed_rate = 1000
    scale = 0.3  # Each pixel = 0.3mm
    
    pixels = img.load()
    width, height = img.size
    
    pen_down = False
    
    for y in range(height):
        for x in range(width):
            pixel = pixels[x, y]
            real_x = round(x * scale, 2)
            real_y = round((height - y) * scale, 2)
            
            if pixel < 128:  # Black pixel - draw
                if not pen_down:
                    gcode.append(f"G0 X{real_x} Y{real_y}")
                    gcode.append("M3 S255 ; Pen down")
                    pen_down = True
                else:
                    gcode.append(f"G1 X{real_x} Y{real_y} F{feed_rate}")
            else:  # White pixel - don't draw
                if pen_down:
                    gcode.append("M3 S0 ; Pen up")
                    pen_down = False
    
    gcode.append("M3 S0 ; Pen up")
    gcode.append("G0 X0 Y0 ; Return home")
    gcode.append("M5 ; End")
    
    # Display in text box
    gcode_text.delete(1.0, tk.END)
    gcode_text.insert(tk.END, "\n".join(gcode))
    
    # Save to file
    save_path = os.path.join(os.path.dirname(__file__), "output.gcode")
    with open(save_path, "w") as f:
        f.write("\n".join(gcode))
    
    status_label.config(text=f"Status: G-code generated! {len(gcode)} lines saved to output.gcode")

# Buttons
btn_frame = tk.Frame(root, bg="#1e1e1e")
btn_frame.pack(pady=10)

upload_btn = tk.Button(btn_frame, text="Upload PCB Image",
                      command=upload_image,
                      bg="#007acc", fg="white",
                      font=("Arial", 11),
                      padx=15, pady=8)
upload_btn.grid(row=0, column=0, padx=5)

process_btn = tk.Button(btn_frame, text="Convert to B&W",
                       command=process_image,
                       bg="#28a745", fg="white",
                       font=("Arial", 11),
                       padx=15, pady=8)
process_btn.grid(row=0, column=1, padx=5)

gcode_btn = tk.Button(btn_frame, text="Generate G-code",
                     command=generate_gcode,
                     bg="#ff6600", fg="white",
                     font=("Arial", 11),
                     padx=15, pady=8)
gcode_btn.grid(row=0, column=2, padx=5)

root.mainloop()