
import asyncio
import os
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

FORMAT = os.getenv("VIDEO_FORMAT", "long").lower()
SHORT = FORMAT == "short"

W, H = (1080, 1920) if SHORT else (1920, 1080)
OUT = Path("output")
OUT.mkdir(exist_ok=True)

SCENES = [
    ("YOUR FIRST $1,000", "Your first thousand dollars can change how you handle unexpected expenses."),
    ("BUILD YOUR SAFETY NET", "Without savings, even a small emergency can become a financial crisis."),
    ("START SMALL", "Save five dollars every day. Small amounts can build into meaningful savings."),
    ("STAY CONSISTENT", "Avoid unnecessary spending. Keep building your emergency fund one step at a time."),
    ("BUILD YOUR FUTURE", "Your first thousand dollars is not the finish line. It is the beginning.")
]

VOICE = "en-US-GuyNeural"

def font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

async def make_voice(text, path):
    tts = edge_tts.Communicate(text, VOICE)
    await tts.save(str(path))

def make_image(title, body, path):
    img = Image.new("RGB", (W, H), "#f5f5f5")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, W, int(H * 0.025)), fill="#c49a35")
    draw.text((W//2, int(H*.22)), "MAKE DOLLARS",
              font=font(max(25, W//38)), fill="#b18a2c", anchor="mm")

    draw.text((W//2, int(H*.43)), title,
              font=font(max(35, W//15)), fill="#111111",
              anchor="mm", align="center")

    lines = textwrap.wrap(body, width=24 if SHORT else 48)
    y = int(H*.57)
    for line in lines:
        draw.text((W//2, y), line,
                  font=font(max(22, W//35)),
                  fill="#333333", anchor="mm")
        y += max(45, W//24)

    draw.text((W//2, int(H*.91)), "BUILD YOUR FINANCIAL FUTURE",
              font=font(max(17, W//65)), fill="#777777", anchor="mm")

    img.save(path)

def render_segment(image, audio, video):
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", str(image),
        "-i", str(audio), "-c:v", "libx264",
        "-tune", "stillimage", "-c:a", "aac",
        "-b:a", "128k", "-shortest",
        "-pix_fmt", "yuv420p", "-r", "25",
        str(video)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)

async def main():
    segments = []

    for i, (title, body) in enumerate(SCENES):
        image = OUT / f"scene_{i}.jpg"
        audio = OUT / f"voice_{i}.mp3"
        video = OUT / f"segment_{i}.mp4"

        make_image(title, body, image)
        await make_voice(body, audio)
        render_segment(image, audio, video)
        segments.append(video)

    with open(OUT / "concat.txt", "w") as f:
        for segment in segments:
            f.write(f"file '{segment.resolve()}'\n")

    final = OUT / ("make_dollars_short.mp4" if SHORT
                   else "make_dollars_long.mp4")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(OUT / "concat.txt"), "-c", "copy",
        str(final)
    ], check=True)

    print("VIDEO CREATED:", final)

if __name__ == "__main__":
    asyncio.run(main())
