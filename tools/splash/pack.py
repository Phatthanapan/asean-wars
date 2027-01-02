# ย่อภาพจาก /tmp เป็นไฟล์ที่เกมใช้ และพิมพ์ภาพจิ๋วเบลอ (data URI) สำหรับใส่ใน index.html ให้เห็นทันทีก่อนภาพจริงมา
import base64, io
from PIL import Image, ImageFilter
for n, w in [('land', 1920), ('port', 1080)]:
    i = Image.open(f'/tmp/{n}.png').convert('RGB'); i = i.crop((6, 6, i.width - 6, i.height - 6)); i = i.resize((w, round(i.height * w / i.width)), 3)
    i.save(f'site/assets/splash-{n}.webp', quality=74, method=6)
    b = io.BytesIO(); i.filter(ImageFilter.GaussianBlur(24)).resize((32, 18) if n == 'land' else (16, 34), 3).save(b, 'WEBP', quality=45); print(n, 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode())
a, m = [Image.open(f'/tmp/icon_{n}.png').convert('RGB') for n in ('any', 'mask')]
for s in (180, 192, 512): a.resize((s, s), 3).quantize(256, method=2, dither=1).save(f'site/assets/app-{s}.png', optimize=True) if s < 512 else a.resize((s, s), 3).save(f'site/assets/app-{s}.png', optimize=True)
m.resize((512, 512), 3).save('site/assets/app-mask-512.png', optimize=True)
