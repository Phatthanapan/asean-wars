// โหลดข้อมูลแผนที่โลกจริงใน Node (ถอด webp ด้วย python3 + Pillow)
import fs from 'fs'; import { execFileSync } from 'child_process';
const px = (f, mode) => new Uint8Array(execFileSync('python3', ['-c', `import sys\nfrom PIL import Image\nsys.stdout.buffer.write(Image.open(sys.argv[1]).convert(sys.argv[2]).tobytes())`, f, mode], { maxBuffer: 1 << 26 }));
export async function loadNode() { const g = await import('../site/js/geo.js'); g.setGeo(JSON.parse(fs.readFileSync('site/assets/world.json')), px('site/assets/elev.webp', 'L'), px('site/assets/biome.webp', 'RGB')); return g; }
