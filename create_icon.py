from PIL import Image, ImageDraw

# Create a 64x64 image with dark background
size = 64
img = Image.new('RGBA', (size, size), (30, 30, 30, 255))
draw = ImageDraw.Draw(img)

# Draw a keyboard shape
# Main keyboard body
keyboard_color = (60, 60, 60, 255)
draw.rounded_rectangle([8, 20, 56, 52], radius=3, fill=keyboard_color)

# Draw some keys
key_color = (200, 200, 200, 255)
key_size = 6
spacing = 2

# Row 1
for i in range(6):
    x = 12 + i * (key_size + spacing)
    draw.rounded_rectangle([x, 24, x + key_size, 24 + key_size], radius=1, fill=key_color)

# Row 2
for i in range(6):
    x = 12 + i * (key_size + spacing)
    draw.rounded_rectangle([x, 32, x + key_size, 32 + key_size], radius=1, fill=key_color)

# Row 3 (spacebar-like)
draw.rounded_rectangle([14, 40, 50, 46], radius=1, fill=key_color)

# Add a subtle green accent to one key to match the app theme
draw.rounded_rectangle([28, 24, 34, 30], radius=1, fill=(76, 175, 80, 255))

# Save as ICO file
img.save('keyboard_icon.ico', format='ICO', sizes=[(size, size)])
print("Icon created successfully: keyboard_icon.ico")
