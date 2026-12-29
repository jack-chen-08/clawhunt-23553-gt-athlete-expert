from PIL import Image, ImageDraw, ImageFont
W, H = 640, 560
im = Image.new("RGB", (W, H), (250, 250, 248))
d = ImageDraw.Draw(im)
d.rounded_rectangle([8, 8, W - 8, H - 8], radius=26, outline=(232, 92, 24), width=14)
d.rectangle([22, H - 108, W - 22, H - 22], fill=(232, 92, 24))
d.rounded_rectangle([8, 8, W - 8, H - 8], radius=26, outline=(232, 92, 24), width=14)

F = "/mnt/c/Windows/Fonts/arialbd.ttf"
f_top = ImageFont.truetype(F, 46)
f_bot = ImageFont.truetype(F, 40)

# auto-fit the main number inside the safe area
safe_w = W - 2 * 80
size = 300
while size > 60:
    f_num = ImageFont.truetype(F, size)
    box = d.textbbox((0, 0), "23553", font=f_num)
    if box[2] - box[0] <= safe_w and box[3] - box[1] <= 250:
        break
    size -= 4

box = d.textbbox((0, 0), "23553", font=f_num)
tw, th = box[2] - box[0], box[3] - box[1]
num_cy = 300
d.text(((W - tw) / 2 - box[0], num_cy - th / 2 - box[1]), "23553", font=f_num, fill=(20, 20, 20))

b = d.textbbox((0, 0), "ATHLETE", font=f_top)
d.text(((W - b[2] + b[0]) / 2 - b[0], 64), "ATHLETE", font=f_top, fill=(232, 92, 24))

b = d.textbbox((0, 0), "GT 23553", font=f_bot)
d.text(((W - b[2] + b[0]) / 2 - b[0], H - 92), "GT 23553", font=f_bot, fill=(255, 255, 255))

im.save("/mnt/c/Users/Administrator/gt23553/bib_23553.png")
print("BIB", (W, H), "fontsize", size, "text_w", tw)
