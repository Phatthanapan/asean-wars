// สร้าง CHANGELOG.md จาก site/js/version.js ; ใส่ --notes เพื่อพิมพ์รายการของเวอร์ชันล่าสุด, --version เพื่อพิมพ์เลข
import fs from 'fs';
import { CHANGES, VERSION } from '../site/js/version.js';
const list = c => c.items.map(i => '- ' + i).join('\n'), a = process.argv[2];
if (a === '--version') console.log(VERSION);
else if (a === '--notes') console.log(CHANGES[0].title + '\n\n' + list(CHANGES[0]));
else fs.writeFileSync(new URL('../CHANGELOG.md', import.meta.url), '# รายการอัปเดต\n\n' + CHANGES.map(c => `## ${c.v} (${c.date})\n\n${c.title}\n\n${list(c)}\n`).join('\n'));
