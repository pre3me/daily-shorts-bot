
import os
import math
import subprocess
from datetime import date
from PIL import Image, ImageDraw, ImageFont

FACTS = [
    ("SPACE FACT", "A day on Venus is longer than its entire year."),
    ("ANIMAL FACT", "Octopuses have three hearts and blue blood."),
    ("OCEAN FACT", "Most of the ocean remains unexplored by humans."),
    ("ANIMAL FACT", "Wombats produce cube-shaped poop."),
    ("SPACE FACT", "Neutron stars are incredibly dense. A tiny amount can weigh billions of tons."),
    ("HISTORY FACT", "Cleopatra lived closer to the first Moon landing than to the building of the Great Pyramid."),
    ("ANIMAL FACT", "Sharks existed before trees appeared on Earth."),
    ("EARTH FACT", "Antarctica is the world's largest desert."),
    ("SCIENCE FACT", "A bolt of lightning can heat the air around it hotter than the Sun's surface."),
    ("ANIMAL FACT", "Butterflies taste using sensors on their feet."),
    ("SPACE FACT", "Saturn is less dense than water on average."),
    ("HISTORY FACT", "Oxford University is older than the Aztec Empire.")
]

index = date.today().toordinal() % len(FACTS)
category, fact = FACTS[index]

os.makedirs("output", exist_ok=True)
os.makedirs("frames", exist_ok=True)

subprocess.run([
    "espeak-ng", "-v", "en-us", "-s", "150",
    "-w", "output/voice.wav",
    fact
], check=True)

duration = float(subprocess.check_output([
    "ffprobe", "-v", "error",
    "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1",
    "output/voice.wav"
]).decode().strip())

W, H = 540, 960
FPS = 24
total = math.ceil((duration + 1.5) * FPS)

font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
small = ImageFont.truetype(font_path, 27)
large = ImageFont.truetype(font_path, 43)

def wrap(draw, text, font, max_width):
    words = text.split()
    lines, line = [], ""
    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            line = test
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

for frame in range(total):
    im = Image.new("RGB", (W, H))
    pixels = im.load()

    for y in range(H):
        for x in range(W):
            glow = int(18 * math.sin((x + frame * 2) / 90))
            pixels[x, y] = (
                max(0, 12 + glow),
                max(0, 18 + int(y / H * 12)),
                min(100, 55 + int(y / H * 65))
            )

    draw = ImageDraw.Draw(im)
    shift = int(35 * math.sin(frame / 18))
    draw.ellipse((350 + shift, 100, 620 + shift, 370),
                 outline=(70, 130, 190), width=5)
    draw.ellipse((-100 - shift, 650, 170 - shift, 920),
                 outline=(60, 110, 170), width=5)

    draw.text((W // 2, 260), "DID YOU KNOW?",
              font=small, fill="white", anchor="mm")
    draw.text((W // 2, 350), category,
              font=small, fill=(120, 210, 255), anchor="mm")

    lines = wrap(draw, fact, large, 450)
    line_height = 65
    start_y = 480 - len(lines) * line_height // 2

    for i, line in enumerate(lines):
        draw.text((W // 2, start_y + i * line_height),
                  line, font=large, fill="white", anchor="mm")

    draw.text((W // 2, 820), "FOLLOW FOR MORE",
              font=small, fill=(120, 210, 255), anchor="mm")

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

print("Video created: output/short.mp4")
