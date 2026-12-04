// The generator writes `import * as z`, which this project does not allow
import { readFileSync, writeFileSync } from 'node:fs';

const file = 'src/api/generated/zod.gen.ts';
const code = readFileSync(file, 'utf8').replace(
  "import * as z from 'zod'",
  "import { z } from 'zod'",
);

if (code.includes('import *')) {
  throw new Error(`${file} still contains "import *". Update fix-generated.js.`);
}

writeFileSync(file, code);
