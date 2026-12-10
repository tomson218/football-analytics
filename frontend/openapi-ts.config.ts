import { defineConfig } from '@hey-api/openapi-ts';

export default defineConfig({
    input: '../docs/api/openapi.json',
    output: { path: 'src/api/generated', entryFile: false },
    // Only the types and schemas of the models are needed, not those of every endpoint
    parser: { filters: { operations: { exclude: ['/.*/'] }, orphans: true } },
    plugins: ['@hey-api/typescript', 'zod'],
});
