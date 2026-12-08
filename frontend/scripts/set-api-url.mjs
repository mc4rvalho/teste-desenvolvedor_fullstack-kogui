import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const scriptDirectory = dirname(fileURLToPath(import.meta.url));
const environmentFile = resolve(scriptDirectory, '../src/environments/environment.production.ts');
const apiUrl = (process.env.API_URL || 'http://localhost:8000').replace(/\/$/, '');
const contents = `export const environment = {\n  apiUrl: ${JSON.stringify(apiUrl)},\n};\n`;

writeFileSync(environmentFile, contents, 'utf8');
console.log(`Production API URL configured: ${apiUrl}`);
