import sys, os; from PIL import Image
o, b = sys.argv[1:]; i = Image.open(b + '/g_out.webp'); print(i.size, i.mode, os.path.getsize(b + '/g_out.webp')); i.save(o + '/g_out.webp', quality=72, method=6); print(os.path.getsize(o + '/g_out.webp'))
