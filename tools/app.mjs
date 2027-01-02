// Gathers what the iPhone and iPad app carries into dist-app. `npm run app` then copies it into the Xcode project.
import { cpSync, rmSync } from 'node:fs';

process.chdir(new URL('..', import.meta.url).pathname);
rmSync('dist-app', { recursive: true, force: true });
for (const f of ['index.html', 'apple-touch-icon.png', 'fonts', 'snd', 'WORD-LIST-COPYRIGHT.txt']) cpSync(f, `dist-app/${f}`, { recursive: true });
