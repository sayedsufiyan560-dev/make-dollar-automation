
import asyncio
import os
import subprocess
import math
import random
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

FORMAT = os.getenv("VIDEO_FORMAT", "short").lower()
SHORT = FORMAT == "short"

W, H = (720, 1280) if SHORT else (1280, 720)
FPS = 25
OUT = Path("output")
OUT.mkdir(exist_ok=True)

VOICE = "en-US-GuyNeural"

SCENES = [
    ("YOUR FIRST $1,000",
     "Your first thousand dollars can change how you handle unexpected expenses."),
    ("BUILD YOUR SAFETY NET",
     "Without savings, even a small emergency can become a financial crisis."),
    ("START SMALL",
     "Save five dollars every day. Small amounts can build into meaningful savings."),
    ("STAY CONSISTENT",
     "Avoid unnecessary spending. Keep building your emergency fund one step at a time."),
    ("BUILD YOUR FUTURE",
     "Your first thousand dollars is not the finish line. It is the beginning.")
]

def font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def draw_character(draw, x, y, scale, frame):
    bounce = math.sin(frame * 0.16) * 9 * scale
    y += bounce
    r = int(48 * scale)

    # Body and head
    draw.ellipse((x-r, y-r*2, x+r, y),
                 fill="#FFD19A", outline="#583A2A", width=3)
    draw.rounded_rectangle(
        (x-r*1.1, y, x+r*1.1, y+r*2.2),
        radius=int(25*scale), fill="#2878D0",
        outline="#173B68", width=3
    )

    # Eyes and smile
    eye_y = y - r*1.15
    draw.ellipse((x-r*.45, eye_y, x-r*.25, eye_y+r*.2), fill="#222222")
    draw.ellipse((x+r*.25, eye_y, x+r*.45, eye_y+r*.2), fill="#222222")
    draw.arc((x-r*.35, y-r*.95, x+r*.35, y-r*.4),
             0, 180, fill="#713B2B", width=3)

    # Arms
    arm = math.sin(frame * 0.12) * 15 * scale
    draw.line((x-r, y+r*.5, x-r*2, y+r+arm),
              fill="#FFD19A", width=max(5, int(15*scale)))
    draw.line((x+r, y+r*.5, x+r*2, y+r-arm),
              fill="#FFD19A", width=max(5, int(15*scale)))

    # Legs
    draw.line((x-r*.5, y+r*2, x-r*.7, y+r*3),
              fill="#303030", width=max(5, int(17*scale)))
    draw.line((x+r*.5, y+r*2, x+r*.7, y+r*3),
              fill="#303030", width=max(5, int(17*scale)))

def make_frame(title, body, frame, total_frames):
    img = Image.new("RGB", (W, H), "#172B4D")
    draw = ImageDraw.Draw(img)

    # Animated background
    for i in range(12):
        x = (i * 113 + frame * 2) % W
        y = (i * 173) % H
        draw.ellipse((x, y, x+12, y+12), fill="#315078")

    # Ground
    ground = int(H * .82)
    draw.rectangle((0, ground, W, H), fill="#244A43")

    # Floating coins
    for i in range(5):
        x = (i * 137 + frame * 3) % W
        y = int(H*.72) + int(math.sin(frame*.1+i)*15)
        draw.ellipse((x, y, x+35, y+35),
                     fill="#F5C542", outline="#A77814", width=2)
        draw.text((x+10, y+5), "$", font=font(20), fill="#704B0C")

    # Cartoon character
    draw_character(draw, W//2, int(H*.55), W/720, frame)

    # Heading
    heading_font = font(max(25, int(W*.055)))
    draw.text((W//2, int(H*.12)), "MAKE DOLLARS",
              font=font(max(22, int(W*.035))),
              fill="#F5C542", anchor="mm")
    draw.text((W//2, int(H*.23)), title,
              font=heading_font, fill="white",
              anchor="mm", align="center",
              stroke_width=1, stroke_fill="#172B4D")

    # Caption panel
    panel_y = int(H*.84)
    draw.rounded_rectangle(
        (int(W*.06), panel_y, int(W*.94), int(H*.97)),
        radius=22, fill="#FFFFFF"
    )
    lines = textwrap.wrap(body, width=30 if SHORT else 55)
    y = panel_y + 25
    for line in lines[:4]:
        draw.text((W//2, y), line,
                  font=font(max(17, int(W*.026))),
                  fill="#172B4D", anchor="mm")
        y += int(H*.035)

    return img

async def make_voice(text, path):
    tts = edge_tts.Communicate(text, VOICE)
    await tts.save(str(path))

def render_scene(title, body, audio, output):
    temp = OUT / "frames"
    temp.mkdir(exist_ok=True)

    # Generate animated frames
    for frame in range(FPS * 6):
        img = make_frame(title, body, frame, FPS*6)
        img.save(temp / f"frame_{frame:04d}.jpg", quality=88)

    # Create animated video with voice and generated music
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", str(temp / "frame_%04d.jpg"),
        "-i", str(audio),
        "-f", "lavfi", "-i",
        "sine=frequency=110:sample_rate=44100",
        "-filter_complex",
        "[2:a]volume=0.035,lowpass=f=500[music];"
        "[1:a][music]amix=inputs=2:duration=first[a]",
        "-map", "0:v", "-map", "[a]",
        "-c:v", "libx264", "-preset", "ultrafast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest",
        str(output)
    ]
    subprocess.run(cmd, check=True,
                   stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)

async def main():
    segments = []

    for i, (title, body) in enumerate(SCENES):
        audio = OUT / f"voice_{i}.mp3"
        video = OUT / f"scene_{i}.mp4"

        print("Creating scene:", title)
        await make_voice(body, audio)
        render_scene(title, body, audio, video)
        segments.append(video)

    concat = OUT / "concat.txt"
    with open(concat, "w") as f:
        for segment in segments:
            f.write(f"file '{segment.resolve()}'\n")

    final = OUT / (
        "make_dollars_short.mp4" if SHORT
        else "make_dollars_long.mp4"
    )

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat",
        "-safe", "0", "-i", str(concat),
        "-c", "copy", str(final)
    ], check=True)

    print("VIDEO CREATED:", final)

if __name__ == "__main__":
    asyncio.run(main())
