from PIL import Image
im4 = Image.open(r'C:\Users\reva4\.gemini\antigravity\brain\cbce32fd-0ade-4485-a6f9-97c81ad75011\.user_uploaded\media_1794260421085_22840f0c.png')
w, h = im4.size
white_in_box = []
for y in range(h):
    for x in range(w):
        r, g, b = im4.getpixel((x, y))[:3]
        # check if it's inside the blue area
        if r > 200 and g > 200 and b > 200:
            # check neighbor to see if it's surrounded by blue
            is_near_blue = False
            for dy in [-3, 3]:
                ny = y + dy
                if 0 <= ny < h:
                    nr, ng, nb = im4.getpixel((x, ny))[:3]
                    if nb > 120 and nr < 60:
                        is_near_blue = True
            if is_near_blue:
                white_in_box.append((x, y))

if white_in_box:
    ys = [p[1] for p in white_in_box]
    xs = [p[0] for p in white_in_box]
    print(f'Text inside box: Y {min(ys)}..{max(ys)} (h={max(ys)-min(ys)+1}), X {min(xs)}..{max(xs)} (w={max(xs)-min(xs)+1})')
    # Print ascii representation of the letters!
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    crop = im4.crop((min_x - 5, min_y - 2, max_x + 5, max_y + 2))
    cw, ch = crop.size
    for cy in range(0, ch, 2):
        row = ''
        for cx in range(0, cw, 2):
            r, g, b = crop.getpixel((cx, cy))[:3]
            row += '#' if (r > 180 and g > 180 and b > 180) else ' '
        if '#' in row:
            print(row)
