from PIL import Image

img = Image.open("./invoice-sample.png")
img.thumbnail((768, 768))
img.save("invoice_small.png")
