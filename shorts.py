
import os
import math
import subprocess
from datetime import date
from PIL import Image, ImageDraw, ImageFont

FACTS = [
    ("SPACE FACT", "A day on Venus is longer than its year."),
    ("ANIMAL FACT", "Octopuses have three hearts and blue blood."),
    ("OCEAN FACT", "Most of the ocean remains unexplored."),
    ("ANIMAL FACT", "Wombats produce cube-shaped poop."),
    ("HISTORY FACT", "Cleopatra lived closer to the Moon landing than the building of the Great Pyramid."),
    ("ANIMAL FACT", "Sharks existed before trees appeared on Earth."),
    ("EARTH FACT", "Antarctica is the largest desert on Earth."),
    ("SCIENCE FACT", "Lightning can heat air hotter than the Sun's surface."),
    ("ANIMAL FACT", "Butterflies taste using their feet."),
    ("SPACE FACT", "Saturn is less dense than water.")
]

category, fact = FACTS[date.today().toordinal() % len(FACTS)]

os.makedirs("output", exist_ok=True)
os.makedirs("frames", exist_ok=True)

subprocess.run([
    "espeak-ng", "-v", "en-us", "-s", "150",
    "-w", "output/voice.wav", fact
], check=True)

duration = float(subprocess.check_output([
    "ffprobe", "-v", "error",
    "-show_entries", "format=duration",
    "-of", "csv=p=0", "output/voice.wav"
]).decode().strip())

W, H, FPS = 540, 960, 24
font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font = ImageFont.truetype(font_path, 39)
small = ImageFont.truetype(font_path, 25)

def wrap(draw, text, font, width):
    lines, line = [], ""
    for word in text.split():
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= width:
            line = test
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

total = math.ceil((duration + 2) * FPS)

for frame in range(total):
    im = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(im)

    for y in range(H):
        shade = int(35 + y / H * 65)
        draw.line((0, y, W, y), fill=(8, 15, shade))

    shift = int(30 * math.sin(frame / 15))
    draw.ellipse((350 + shift, 100, 620 + shift, 370),
                 outline=(65, 120, 190), width=5)
    draw.ellipse((-100 - shift, 650, 170 - shift, 920),
                 outline=(65, 120, 190), width=5)

    draw.text((W//2, 260), "DID YOU KNOW?",
              font=small, fill="white", anchor="mm")
    draw.text((W//2, 340), category,
              font=small, fill=(100, 210, 255), anchor="mm")

    lines = wrap(draw, fact, font, 450)
    start = 480 - len(lines) * 55 // 2

    for i, line in enumerate(lines):
        draw.text((W//2, start + i*55), line,
                  font=font, fill="white", anchor="mm")

    draw.text((W//2, 820), "FOLLOW FOR MORE",
              font=small, fill=(100, 210, 255), anchor="mm")

    im.save(f"frames/{frame:04d}.png")

subprocess.run([
    "ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", "frames/%04d.png",
    "-i", "output/voice.wav",
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-vf", "scale=720:1280",
    "-c:a", "aac",
    "-shortest",
    "output/short.mp4"
], check=True)

with open("output/title.txt", "w") as f:
    f.write(category.title() + " You Probably Didn't Know!")

print("SUCCESS: Video created!")
