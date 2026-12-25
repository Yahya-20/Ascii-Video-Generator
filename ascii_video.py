
import cv2
import numpy as np
import pygame
import tkinter as tk
from tkinter import filedialog
import sys
import time

# ==========================================
# CONFIGURATION
# ==========================================

WINDOW_WIDTH = 1600
WINDOW_HEIGHT = 1000

DEFAULT_COLUMNS = 220
columns = DEFAULT_COLUMNS

BACKGROUND = (0, 0, 0)
FOREGROUND = (245, 245, 245)
INFO_COLOR = (130, 130, 130)

# Characters ordered from darkest to brightest
ASCII_CHARS = (
    " .'`^\",:;Il!i><~+_-?][}{1)(|"
    "tfjrxnuvczXYUJCLQ0OZmwqpdbkhao"
    "*#MW&8%B@$"
)



def calculate_grid_size(frame):

    screen_width, screen_height = screen.get_size()

    frame_height, frame_width = frame.shape[:2]

    # Available screen dimensions
    available_width = screen_width - 20
    available_height = screen_height - 55

    # Maximum possible character columns and rows
    max_columns = max(
        40,
        available_width // cell_width
    )

    max_rows = max(
        1,
        available_height // cell_height
    )

    # Calculate columns while preserving aspect ratio
    width_limited_columns = max_columns

    height_limited_columns = int(
        max_rows
        * (frame_width / frame_height)
        * (cell_height / cell_width)
    )

    columns = min(
        width_limited_columns,
        height_limited_columns
    )

    return max(40, columns)


# ==========================================
# SELECT VIDEO SOURCE
# ==========================================

def choose_source():

    print("\n==============================")
    print(" VIDEO TO ASCII VISUALIZER")
    print("==============================")
    print("1. Live Webcam")
    print("2. Upload Video")
    print("==============================")

    choice = input("Select source (1/2): ").strip()

    if choice == "1":

        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            print("Webcam could not be opened.")
            sys.exit()

        return cap, True

    elif choice == "2":

        root = tk.Tk()
        root.withdraw()

        path = filedialog.askopenfilename(
            title="Select a video",
            filetypes=[
                ("Video files", "*.mp4 *.mov *.avi *.mkv"),
                ("All files", "*.*")
            ]
        )

        root.destroy()

        if not path:
            print("No video selected.")
            sys.exit()

        cap = cv2.VideoCapture(path)

        if not cap.isOpened():
            print("Unable to open video.")
            sys.exit()

        return cap, False

    else:
        print("Invalid choice.")
        sys.exit()


# ==========================================
# INITIALIZE VIDEO
# ==========================================

cap, is_webcam = choose_source()

source_fps = cap.get(cv2.CAP_PROP_FPS)

if not source_fps or source_fps <= 0:
    source_fps = 30

# ==========================================
# INITIALIZE PYGAME
# ==========================================

pygame.init()

screen = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT),
    pygame.RESIZABLE
)

pygame.display.set_caption(
    "Live Video to ASCII Visualizer"
)

clock = pygame.time.Clock()

# Monospaced font
font = pygame.font.SysFont(
    "menlo",
    9,
    bold=True
)

info_font = pygame.font.SysFont(
    "menlo",
    13
)

cell_width, cell_height = font.size("M")

# ==========================================
# VARIABLES
# ==========================================

columns = DEFAULT_COLUMNS

paused = False
running = True
loop_video = True

frame = None
ascii_frame = []

frame_number = 0
last_frame_time = 0
start_time = time.time()

# ==========================================
# FRAME TO ASCII CONVERSION
# ==========================================


def convert_to_ascii(frame, columns):

    # 1. Convert to grayscale
    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    height, width = gray.shape

    # 2. Calculate character grid dimensions
    rows = max(
        1,
        int(
            height / width * columns *
            cell_width / cell_height
        )
    )

    # 3. Resize with high-quality interpolation
    resized = cv2.resize(
        gray,
        (columns, rows),
        interpolation=cv2.INTER_AREA
    )

    # 4. Improve local contrast using CLAHE
    clahe = cv2.createCLAHE(
        clipLimit=2.5,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(resized)

    # 5. Sharpen the image
    blurred = cv2.GaussianBlur(
        enhanced,
        (0, 0),
        1.0
    )

    sharpened = cv2.addWeighted(
        enhanced,
        1.6,
        blurred,
        -0.6,
        0
    )

    # 6. Map brightness to ASCII characters
    indices = (
        sharpened.astype(np.float32)
        / 255.0
        * (len(ASCII_CHARS) - 1)
    ).astype(np.int32)

    indices = np.clip(
        indices,
        0,
        len(ASCII_CHARS) - 1
    )

    # 7. Generate character rows
    result = []

    for row in indices:

        line = "".join(
            ASCII_CHARS[index]
            for index in row
        )

        result.append(line)

    return result



# ==========================================
# DISPLAY ASCII FRAME
# ==========================================

def draw_ascii(ascii_lines):

    screen.fill(BACKGROUND)

    # Calculate total ASCII dimensions
    total_height = len(ascii_lines) * cell_height

    # Vertically center the output
    start_y = max(
        5,
        (screen.get_height() - total_height - 35) // 2
    )

    for line in ascii_lines:

        text_surface = font.render(
            line,
            True,
            FOREGROUND
        )

        # Horizontally center each line
        x = (screen.get_width() - text_surface.get_width()) // 2

        screen.blit(
            text_surface,
            (max(5, x), start_y)
        )

        start_y += cell_height

    # Information bar
    screen_height = screen.get_height()

    pygame.draw.rect(
        screen,
        BACKGROUND,
        (0, screen_height - 32,
         screen.get_width(), 32)
    )

    mode = "WEBCAM" if is_webcam else "VIDEO"

    info = (
        f"{mode} | FRAME: {frame_number} | "
        f"FPS: {clock.get_fps():.1f} | "
        f"COLS: {columns} | "
        "SPACE: PAUSE | +/-: DENSITY | ESC: EXIT"
    )

    info_surface = info_font.render(
        info,
        True,
        INFO_COLOR
    )

    screen.blit(
        info_surface,
        (10, screen_height - 25)
    )

    pygame.display.flip()


# ==========================================
# MAIN APPLICATION LOOP
# ==========================================

while running:

    current_time = time.time()

    # Handle keyboard and window events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_SPACE:
                paused = not paused

            elif event.key in (
                pygame.K_PLUS,
                pygame.K_EQUALS,
                pygame.K_KP_PLUS
            ):
                columns = min(300, columns + 10)
                ascii_frame = []

            elif event.key in (
                pygame.K_MINUS,
                pygame.K_KP_MINUS
            ):
                columns = max(40, columns - 10)
                ascii_frame = []

    if not paused:

        should_read = (
            is_webcam or
            current_time - last_frame_time >= 1 / source_fps
        )

        if should_read:

            ret, frame = cap.read()

            if not ret:

                if not is_webcam and loop_video:

                    cap.set(
                        cv2.CAP_PROP_POS_FRAMES,
                        0
                    )

                    ret, frame = cap.read()

                if not ret:
                    running = False
                    continue

            frame_number += 1

            # Automatically fit the entire video to the window
            columns = calculate_grid_size(frame)

            ascii_frame = convert_to_ascii(
                frame,
                columns
            )

            last_frame_time = current_time

    # Display current ASCII frame
    if ascii_frame:
        draw_ascii(ascii_frame)

    clock.tick(60)


# ==========================================
# CLEANUP
# ==========================================

cap.release()

pygame.quit()

print("Visualizer closed successfully.")
