# Live Video to ASCII Visualizer

A Python application that converts live webcam footage or an uploaded
video into animated ASCII art. Each frame is converted to grayscale,
processed for contrast and sharpness, and mapped to characters of
different visual densities. The result is displayed as white characters
on a black background.

## Features

-   Live webcam input or local video-file input.
-   Real-time frame-to-ASCII conversion.
-   Extended ASCII character palette.
-   Contrast enhancement using CLAHE.
-   Image sharpening to help retain visible details.
-   Adjustable character density.
-   Window-aware character-grid sizing that preserves the source video's
    aspect ratio.
-   Pause, resume, and exit controls.

## Requirements

-   Python 3.9 or later recommended.
-   A webcam, or a supported local video file.
-   macOS, Windows, or Linux.
-   Camera permission for the terminal or Python application when using
    a webcam.

## Installation

Open a terminal in the project folder.

Optionally create a virtual environment:

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

``` powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
```

Install the Python dependencies:

``` bash
python -m pip install opencv-python numpy pygame
```

The program also uses Tkinter for the video-file selection dialog.
Tkinter is included with many Python installations; some Linux
distributions package it separately.

## Run

Save the application code as `video_ascii.py`, then run:

``` bash
python video_ascii.py
```

Choose an input source in the terminal:

``` text
1. Live Webcam
2. Upload Video
```

-   Enter `1` to use the webcam.
-   Enter `2` to open a file picker and select a video.

Common formats include MP4, MOV, AVI, and MKV, depending on the codecs
available to OpenCV on the system.

## Keyboard controls

  Key          Action
  ------------ ----------------------------
  `Space`      Pause or resume
  `+` or `=`   Increase character density
  `-`          Decrease character density
  `Esc`        Exit

Increasing character density can reveal more detail, but it also
increases rendering work and may reduce playback speed.

## How it works

1.  **Capture:** OpenCV reads a frame from the webcam or selected video.
2.  **Grayscale conversion:** The frame is converted to grayscale
    brightness values.
3.  **Grid calculation:** The program calculates the character grid
    using the frame's aspect ratio and available window dimensions.
4.  **Resize:** The grayscale frame is resized to the character grid.
5.  **Contrast enhancement:** CLAHE improves local contrast.
6.  **Sharpening:** An unsharp-mask-style operation emphasizes edges.
7.  **Character mapping:** Each brightness value is mapped to a
    character in an ordered ASCII palette.
8.  **Rendering:** Pygame draws the character rows in white on a black
    background.

**Note:** This is a visual ASCII reconstruction of decoded video frames.
It does not display the original video's binary bytes or compressed MP4
bitstream.

## Quality and performance tips

-   Use well-lit footage; low light can hide facial details.
-   Keep the face reasonably large in the camera frame.
-   Use a high-resolution source video where possible.
-   Increase character density for more detail; decrease it if playback
    becomes slow.
-   Use a monospaced font so characters align consistently.
-   Keep the application window large enough for the chosen character
    density.

## Troubleshooting

### Webcam does not open

-   Check that the camera is connected and not exclusively in use by
    another application.
-   Allow camera access for the terminal or Python application in
    operating-system privacy settings.
-   If the camera uses another index, change `cv2.VideoCapture(0)` to
    another index, such as `1`.

### Video file does not open

-   Try another file, preferably a common MP4 file.
-   Check that OpenCV can access the file and its codec.
-   Do not move or delete the video while the program is running.

### Playback is slow

-   Reduce the character-column setting.
-   Try a smaller source video.
-   Close other applications using significant CPU resources.

### ASCII output does not fill the window

-   Confirm that the current code recalculates the character grid from
    the current frame and window dimensions.
-   The program preserves the source aspect ratio. A portrait video will
    naturally leave horizontal space in a landscape window; stretching
    it would distort the image.

## Project structure

``` text
video-ascii-visualizer/
├── video_ascii.py
└── README.md
```

## Dependencies

  Package           Purpose
  ----------------- -------------------------------------------
  `opencv-python`   Webcam/video capture and image processing
  `numpy`           Pixel and brightness calculations
  `pygame`          Window creation and character rendering
  `tkinter`         Video-file selection dialog

## Customization

Settings in `video_ascii.py` that can be adjusted include:

-   `WINDOW_WIDTH` and `WINDOW_HEIGHT`: initial application window size.
-   `ASCII_CHARS`: character palette, ordered from visually sparse to
    visually dense.
-   `DEFAULT_COLUMNS`: initial character-grid density.
-   Font family and font size: character appearance and spacing.
-   CLAHE parameters and sharpening weights: contrast and edge
    enhancement.

Keep the character palette ordered approximately from sparse to dense so
brightness mapping behaves as intended.

## License

Add a license before distributing or publishing this project. Without an
included license, all rights remain with the copyright holder by
default.
