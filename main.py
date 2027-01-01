
import asyncio
import math
import os
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts

# VIDEO SETTINGS
W, H = 1280, 720
FPS = 20
SCENE_SECONDS = 15
TOTAL_SCENES = 12
FORMAT = os.getenv("VIDEO_FORMAT", "long").lower()

OUT = Path("output")
OUT.mkdir(exist_ok=True)

VOICE = "en-US-GuyNeural"

SCENES = [
    ("DOLLAR DAVE'S BIG DREAM",
     "Meet Dollar Dave. He dreams of building a better financial future. His first goal is to save one thousand dollars.",
     "room", "dream"),
    ("AN EMPTY WALLET",
     "One morning, Dave checks his wallet. There is almost no money inside. He realizes he needs to change his habits.",
     "room", "wallet"),
    ("AN UNEXPECTED PROBLEM",
     "On his way to work, Dave's car suddenly breaks down. An unexpected repair bill creates a big problem.",
     "road", "car"),
    ("A VALUABLE LESSON",
     "Dave understands that emergencies can happen at any time. Without savings, even a small problem can become stressful.",
     "room", "thinking"),
    ("A NEW SAVINGS PLAN",
     "Dave decides to make a simple savings plan. He will save a little money every day and track his progress.",
     "park", "plan"),
    ("FIVE DOLLARS A DAY",
     "He starts with five dollars a day. Instead of spending every dollar, he puts some money aside for tomorrow.",
     "park", "coin"),
    ("SMALL STEPS ADD UP",
     "Every day, Dave adds another coin to his savings jar. Small steps slowly turn into meaningful progress.",
     "room", "jar"),
    ("SMARTER SPENDING",
     "Dave avoids unnecessary shopping. He plans his purchases, compares prices, and focuses on what really matters.",
     "shop", "shopping"),
    ("WATCH THE MONEY GROW",
     "Weeks pass. Dave checks his savings and sees real progress. His discipline is helping him move closer to his goal.",
     "bank", "growth"),
    ("READY FOR EMERGENCIES",
     "Now Dave has money set aside for unexpected expenses. He feels more prepared and less worried about surprises.",
     "road", "safe"),
    ("ONE THOUSAND DOLLARS",
     "At last, Dave reaches his first one thousand dollar savings milestone. His patience and consistency have paid off.",
     "celebration", "success"),
    ("KEEP BUILDING YOUR FUTURE",
     "Remember Dave's journey. Start small, spend wisely, and stay consistent. Your financial future begins with one step.",
     "celebration", "final")
]


def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_background(d, place, frame):
    sky = {
        "room": "#EFC99D",
        "road": "#8ED4F1",
        "park": "#9EDCF0",
        "shop": "#F1D8AE",
        "bank": "#A9D9E8",
        "celebration": "#24366B"
    }.get(place, "#A9D9E8")

    d.rectangle((0, 0, W, H), fill=sky)

    if place == "room":
        d.rectangle((0, 510, W, H), fill="#9B6B50")
        d.rectangle((75, 125, 360, 340), fill="#8BD2E8",
                    outline="#704B35", width=9)
        d.line((215, 125, 215, 340), fill="white", width=7)
        d.line((75, 230, 360, 230), fill="white", width=7)
        d.rectangle((850, 430, 1200, 510), fill="#754B36")

    elif place == "road":
        d.rectangle((0, 430, W, H), fill="#62666C")
        for x in range(0, W, 190):
            d.rectangle((x, 555, x+95, 565), fill="white")
        d.ellipse((950, 80, 1100, 230), fill="#FFD34D")

    elif place == "park":
        d.rectangle((0, 490, W, H), fill="#68B66A")
        for x in (100, 1050):
            d.rectangle((x, 280, x+25, 510), fill="#79502F")
            d.ellipse((x-70, 160, x+100, 360), fill="#278B49")

    elif place == "shop":
        d.rectangle((100, 160, 1180, 530), fill="#FFF0CF")
        d.rectangle((100, 160, 1180, 245), fill="#D65C50")
        for x in (220, 480, 740, 1000):
            d.rectangle((x, 320, x+100, 450), fill="#A9DCEB",
                        outline="#754B35", width=5)

    elif place == "bank":
        d.rectangle((100, 170, 1180, 540), fill="#F5EBD1")
        d.polygon([(70, 170), (640, 60), (1210, 170)],
                  fill="#D9A83E")
        for x in (240, 490, 740, 990):
            d.rectangle((x, 220, x+55, 540), fill="#C49B5A")

    elif place == "celebration":
        for i in range(20):
            x = (i*97 + frame*2) % W
            y = (i*71 + frame) % 430
            d.ellipse((x, y, x+9, y+9), fill="#FFD34D")

    if place != "celebration":
        d.rectangle((0, 650, W, H), fill="#315B45")


def draw_dave(d, frame, mood="happy"):
    # Same Dollar Dave character in every scene
    x = 390
    y = 365 + int(math.sin(frame * 0.16) * 7)

    # Legs
    d.line((x-28, y+115, x-45, y+190),
           fill="#252525", width=24)
    d.line((x+28, y+115, x+45, y+190),
           fill="#252525", width=24)

    # Body and blue hoodie
    d.rounded_rectangle((x-85, y, x+85, y+145),
                        radius=35, fill="#2878D0",
                        outline="#173B68", width=5)

    d.text((x, y+65), "DAVE", font=get_font(25),
           fill="white", anchor="mm")

    # Moving arms
    swing = int(math.sin(frame * 0.14) * 22)
    d.line((x-75, y+30, x-140, y+100+swing),
           fill="#F5B77E", width=25)
    d.line((x+75, y+30, x+140, y+100-swing),
           fill="#F5B77E", width=25)

    # Head
    d.ellipse((x-65, y-145, x+65, y-15),
              fill="#F5B77E", outline="#563629", width=5)

    # Hair
    d.arc((x-65, y-160, x+65, y-35),
          180, 350, fill="#35251D", width=19)

    # Eyes
    d.ellipse((x-35, y-100, x-20, y-85), fill="#222222")
    d.ellipse((x+20, y-100, x+35, y-85), fill="#222222")

    # Expression
    if mood == "sad":
        d.arc((x-30, y-65, x+30, y-25),
              190, 340, fill="#713B2B", width=5)
    else:
        d.arc((x-30, y-85, x+30, y-35),
              10, 170, fill="#713B2B", width=5)


def draw_prop(d, action, frame):
    x, y = 900, 445

    if action == "wallet":
        d.rounded_rectangle((x-90, y-45, x+90, y+55),
                            radius=15, fill="#8A4F30",
                            outline="#3C251B", width=5)
        d.text((x, y+85), "EMPTY WALLET",
               font=get_font(24), fill="#8B2020", anchor="mm")

    elif action == "car":
        move = int(math.sin(frame*.12)*20)
        xx = x + move
        d.rounded_rectangle((xx-150, y-50, xx+150, y+60),
                            radius=25, fill="#E64D4D",
                            outline="#7B2525", width=5)
        d.polygon([(xx-95, y-50), (xx-45, y-110),
                   (xx+65, y-110), (xx+105, y-50)],
                  fill="#E64D4D")
        d.rectangle((xx-35, y-95, xx+60, y-58), fill="#9DE0F4")
        for wx in (xx-90, xx+90):
            d.ellipse((wx-30, y+35, wx+30, y+95), fill="#222222")

    elif action in ("coin", "jar"):
        d.rounded_rectangle((x-100, y-100, x+100, y+110),
                            radius=30, fill="#A8D8E8",
                            outline="#34566A", width=6)
        d.rectangle((x-45, y-115, x+45, y-95), fill="#555555")
        for i in range(5):
            yy = y+75-i*35
            if yy > y-95:
                d.ellipse((x-55, yy-15, x+55, yy+15),
                          fill="#F5C542", outline="#9A6A16", width=2)
        coin_y = y-150 + int(math.sin(frame*.16)*15)
        d.ellipse((x-25, coin_y-15, x+25, coin_y+15),
                  fill="#F5C542", outline="#9A6A16", width=3)

    elif action == "growth":
        base = 600
        for i, height in enumerate((75, 135, 210, 300)):
            xx = 770+i*90
            d.rectangle((xx, base-height, xx+55, base),
                        fill="#35A66A")
        d.line((760, 510, 1120, 240), fill="#E4B83C", width=10)

    elif action == "success" or action == "final":
        d.rounded_rectangle((x-150, y-95, x+150, y+100),
                            radius=20, fill="#E6B63D",
                            outline="#855D16", width=6)
        d.text((x, y), "$1,000", font=get_font(55),
               fill="#533B0B", anchor="mm")

    elif action == "safe":
        d.rounded_rectangle((x-115, y-110, x+115, y+110),
                            radius=20, fill="#4A8D70",
                            outline="#24533E", width=7)
        d.text((x, y), "$", font=get_font(95),
               fill="white", anchor="mm")

    elif action == "shopping":
        d.rectangle((x-110, y-100, x+110, y+100),
                    fill="#E6A84A", outline="#805020", width=5)
        d.text((x, y), "SHOP", font=get_font(35),
               fill="#50351A", anchor="mm")

    elif action == "plan" or action == "dream" or action == "thinking":
        d.rounded_rectangle((x-120, y-110, x+120, y+110),
                            radius=15, fill="#FFF4D8",
                            outline="#755B35", width=5)
        d.text((x, y), "SAVE!", font=get_font(38),
               fill="#26734D", anchor="mm")


def make_frame(scene, frame):
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    draw_background(d, scene[2], frame)
    mood = "sad" if scene[3] in ("wallet", "car") else "happy"
    draw_dave(d, frame, mood)
    draw_prop(d, scene[3], frame)

    # Title bar
    d.rounded_rectangle((35, 25, W-35, 105),
                        radius=20, fill="#172B4D")
    d.text((W//2, 65), scene[0],
           font=get_font(37), fill="#FFD34D", anchor="mm")

    # Brand footer
    d.text((W//2, 685), "MAKE DOLLARS",
           font=get_font(18), fill="white", anchor="mm")

    return img


async def create_voice(text, path):
    await edge_tts.Communicate(text, VOICE).save(str(path))


def run_ffmpeg(command):
    subprocess.run(command, check=True)


def render_scene(scene, index, audio, video):
    frames_dir = OUT / f"frames_{index}"
    frames_dir.mkdir(exist_ok=True)

    total_frames = FPS * SCENE_SECONDS

    for frame in range(total_frames):
        image = make_frame(scene, frame)
        image.save(frames_dir / f"frame_{frame:05d}.jpg",
                   quality=82)

    # Pad voice to exactly 15 seconds; add a quiet generated tone.
    run_ffmpeg([
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", str(frames_dir / "frame_%05d.jpg"),
        "-i", str(audio),
        "-f", "lavfi", "-i",
        "sine=frequency=110:sample_rate=44100",
        "-filter_complex",
        "[1:a]apad=pad_dur=15,atrim=duration=15,volume=1[voice];"
        "[2:a]volume=0.018,atrim=duration=15[music];"
        "[voice][music]amix=inputs=2:duration=longest,"
        "atrim=duration=15[a]",
        "-map", "0:v", "-map", "[a]",
        "-t", "15",
        "-c:v", "libx264", "-preset", "ultrafast",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "128k",
        str(video)
    ])


async def main():
    segments = []

    for i, scene in enumerate(SCENES):
        print(f"Creating scene {i+1}/12: {scene[0]}")
        audio = OUT / f"voice_{i}.mp3"
        video = OUT / f"scene_{i}.mp4"

        await create_voice(scene[1], audio)
        render_scene(scene, i, audio, video)
        segments.append(video)

    concat_file = OUT / "concat.txt"
    with open(concat_file, "w") as f:
        for video in segments:
            f.write(f"file '{video.resolve()}'\n")

    final = OUT / (
        "make_dollars_long.mp4"
        if FORMAT == "long" else "make_dollars_short.mp4"
    )

    run_ffmpeg([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-t", "180",
        "-c:v", "libx264", "-preset", "ultrafast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(final)
    ])

    print("VIDEO CREATED:", final)


if __name__ == "__main__":
    asyncio.run(main())
