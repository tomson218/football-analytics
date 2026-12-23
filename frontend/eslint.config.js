import js from '@eslint/js';
import globals from 'globals';
import reactHooks from 'eslint-plugin-react-hooks';
import reactRefresh from 'eslint-plugin-react-refresh';
import tseslint from 'typescript-eslint';
import prettier from 'eslint-config-prettier';
import { defineConfig, globalIgnores } from 'eslint/config';

// A condition in JSX must be a named variable (isOpen), never an expression or a property (a.b, x > 7)
const RENDERS_JSX = ':matches([consequent.type=/^JSX/], [alternate.type=/^JSX/])';
const JSX_CONDITION_NOT_A_VARIABLE = [
    `ConditionalExpression${RENDERS_JSX} > :not(Identifier).test`,
    'LogicalExpression[right.type=/^JSX/] > :not(Identifier).left',
    'JSXExpressionContainer > ConditionalExpression > :not(Identifier).test',
].join(', ');
// {isOpen ? <A /> : null} is written {isOpen && <A />}
// x > 7 || x > 9 is written with one variable per comparison: isAboveMin || isAboveLimit
const COMPARISON_IN_LOGICAL_EXPRESSION = 'LogicalExpression > BinaryExpression';
const TERNARY_WITH_NULL = `ConditionalExpression${RENDERS_JSX}:matches([alternate.raw="null"], [consequent.raw="null"])`;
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
        selector: JSX_CONDITION_NOT_A_VARIABLE,
        message:
            'Move this condition into a named variable above the return (one variable per comparison) and use the variable in JSX.',
    },
    {
        selector: COMPARISON_IN_LOGICAL_EXPRESSION,
        message: 'Give each comparison its own named variable, then combine the variables.',
    },
    {
        selector: TERNARY_WITH_NULL,
        message: 'Use `condition && <Element />` instead of a ternary with null.',
    },
    {
        selector: NESTED_JSX_TERNARY,
        message: 'Do not nest ternaries in JSX. Use a variable or a helper function.',
    },
];

export default defineConfig([
    globalIgnores(['dist', 'test-results', 'playwright-report']),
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
            // Cyclomatic complexity of a function, the same limit as ruff's C901 in the backend
            complexity: ['warn', 6],
        },
    },
    {
        // shadcn/ui keeps a component and its parts (Card, CardHeader, ...) in one file
        files: ['src/components/ui/**/*.tsx'],
        rules: { 'no-restricted-syntax': ['warn', ...SYNTAX_RULES] },
    },
]);
