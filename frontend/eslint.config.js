import js from '@eslint/js';
import globals from 'globals';
import reactHooks from 'eslint-plugin-react-hooks';
import reactRefresh from 'eslint-plugin-react-refresh';
import tseslint from 'typescript-eslint';
import prettier from 'eslint-config-prettier';
import { defineConfig, globalIgnores } from 'eslint/config';

// A condition must be a plain variable when it decides which JSX to render
const COMPLEX = ':matches(LogicalExpression, BinaryExpression, CallExpression)';
const RENDERS_JSX = ':matches([consequent.type=/^JSX/], [alternate.type=/^JSX/])';
const COMPLEX_JSX_CONDITION = [
    `ConditionalExpression${RENDERS_JSX} > ${COMPLEX}.test`,
    `LogicalExpression[right.type=/^JSX/] > ${COMPLEX}.left`,
    `JSXExpressionContainer > ConditionalExpression > ${COMPLEX}.test`,
].join(', ');
const NESTED_JSX_TERNARY = 'JSXExpressionContainer ConditionalExpression > ConditionalExpression';

// A top-level function or variable that renders a component
const COMPONENT = `:matches(${[
    'FunctionDeclaration[id.name=/^[A-Z]/]',
    ':matches(ExportNamedDeclaration, ExportDefaultDeclaration)[declaration.type="FunctionDeclaration"][declaration.id.name=/^[A-Z]/]',
    'VariableDeclaration:has(> VariableDeclarator[id.name=/^[A-Z]/]):has(JSXElement)',
    'ExportNamedDeclaration:has(> VariableDeclaration > VariableDeclarator[id.name=/^[A-Z]/]):has(JSXElement)',
].join(', ')})`;
const SECOND_COMPONENT = `Program > ${COMPONENT} ~ ${COMPONENT}`;

const ONE_COMPONENT_RULE = {
    selector: SECOND_COMPONENT,
    message: 'Only one component per file. Move this component to its own file.',
};

const SYNTAX_RULES = [
    {
        selector: 'Identifier[name=/^_+$/]',
        message: 'Do not use `_` as a name. Give the variable a descriptive name.',
    },
    {
        selector: 'ImportNamespaceSpecifier',
        message: "Do not use `import * as X`. Import the specific names, e.g. `import { useState } from 'react'`.",
    },
    {
        selector: COMPLEX_JSX_CONDITION,
        message: 'Move this condition into a named variable above the return and use the variable in JSX.',
    },
    {
        selector: NESTED_JSX_TERNARY,
        message: 'Do not nest ternaries in JSX. Use a variable or a helper function.',
    },
];

export default defineConfig([
    globalIgnores(['dist']),
    {
        files: ['**/*.{ts,tsx}'],
        extends: [
            js.configs.recommended,
            tseslint.configs.recommended,
            reactHooks.configs.flat.recommended,
            reactRefresh.configs.vite,
            prettier,
        ],
        languageOptions: {
            globals: globals.browser,
        },
        rules: {
            'no-restricted-syntax': ['warn', ...SYNTAX_RULES, ONE_COMPONENT_RULE],
        },
    },
    {
        // shadcn/ui keeps a component and its parts (Card, CardHeader, ...) in one file
        files: ['src/components/ui/**/*.tsx'],
        rules: { 'no-restricted-syntax': ['warn', ...SYNTAX_RULES] },
    },
]);
