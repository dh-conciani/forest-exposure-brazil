"""Convert Graphical_Abstract.png to TIFF (300 dpi, LZW) and PDF. Usage: python3 to_tif_pdf.py <dir>"""
import sys
from PIL import Image
d = sys.argv[1]
im = Image.open(f"{d}/Graphical_Abstract.png").convert("RGB")
im.save(f"{d}/Graphical_Abstract.tif", dpi=(300, 300), compression="tiff_lzw")
im.save(f"{d}/Graphical_Abstract.pdf", resolution=300)
print(im.size)
