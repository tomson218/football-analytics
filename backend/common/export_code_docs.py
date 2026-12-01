"""
export_code_docs.py — Generate the Python code documentation in docs/python/ from the docstrings.

Writes one page for each package and an index (README.md).
Fails when a function has no description or a parameter is not described under `Args:`.

Run from the backend/ directory after changing the code:
    python -m common.export_code_docs
"""
import ast
import re
import sys
from pathlib import Path
from common.constants import BACKEND_DIR, DOCS_DIR

CODE_DOCS_DIR = Path(DOCS_DIR) / "python"

# Package folder -> page title
PACKAGES = {
    "api": "API",
    "common": "Shared code",
    "database": "Data warehouse and ETL",
    "ml_exploratory_analysis": "Machine learning",
    "statistical_analysis": "Statistical analysis",
}


def split_docstring(docstring):
    """Split a docstring into the description and the text of its Args section.

    Args:
        docstring: Cleaned docstring of a function.
    """
    description, _, rest = docstring.partition("Args:\n")
    args = rest.split("\n\n")[0]
    return description.replace("\f", "").strip(), args


def parse_args_section(args):
    """Return the described parameters as {name: description}.

    Args:
        args: Text of the Args section.
    """
    matches = re.findall(r"^ {4}(\w+)(?: \([^)]*\))?:((?:.*)(?:\n {8}.*)*)", args, re.M)
    return {name: " ".join(text.split()) for name, text in matches}


def parse_defaults(function):
    """Return the default values of the parameters as {name: source code}.

    Args:
        function: AST node of the function.
    """
    defaults = function.args.defaults
    names = [arg.arg for arg in function.args.args][len(function.args.args) - len(defaults):]
    return {name: ast.unparse(value) for name, value in zip(names, defaults)}


def parse_function(function, location):
    """Return the name, signature, description and parameters of a function.

    Args:
        function: AST node of the function.
        location: File and line of the function.
    """
    description, args = split_docstring(ast.get_docstring(function) or "")
    described, defaults = parse_args_section(args), parse_defaults(function)
    return {
        "location": location,
        "name": function.name,
        "signature": f"{function.name}({ast.unparse(function.args)})",
        "description": description,
        "params": [(arg.arg, defaults.get(arg.arg, ""), described.get(arg.arg, "")) for arg in function.args.args],
    }


def parse_module(path):
    """Return the path, description and functions of a Python file.

    Args:
        path: Path of the file.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    file = path.relative_to(BACKEND_DIR).as_posix()
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
    docstring = ast.get_docstring(tree) or ""
    return {
        "file": file,
        "description": docstring.split("\n\n")[0].partition(" — ")[2],
        "functions": [parse_function(node, f"{file}:{node.lineno}") for node in nodes],
    }


def parse_package(package):
    """Return the modules of a package that contain functions.

    Args:
        package: Name of the package folder.
    """
    modules = [parse_module(path) for path in sorted((Path(BACKEND_DIR) / package).rglob("*.py"))]
    return [module for module in modules if module["functions"]]


def find_undocumented(function):
    """Return a message for each missing description of a function.

    Args:
        function: Function returned by parse_function.
    """
    missing = [] if function["description"] else [f"{function['location']} {function['name']}: no description"]
    undescribed = [name for name, _, text in function["params"] if not text]
    return missing + [f"{function['location']} {function['name']}: parameter '{name}'" for name in undescribed]


def require_documentation(packages):
    """Stop with an error listing everything that is not documented.

    Args:
        packages: Map of package names to their modules.
    """
    missing = [
        message
        for modules in packages.values()
        for module in modules
        for function in module["functions"]
        for message in find_undocumented(function)
    ]
    if missing:
        sys.exit("Missing documentation:\n" + "\n".join(missing))


def escape_cell(text):
    """Escape the characters that would break a Markdown table.

    Args:
        text: Text of the table cell.
    """
    return text.replace("|", "\\|").replace("<", "&lt;")


def render_default(default):
    """Return the default value as a table cell.

    Args:
        default: Source code of the default value; empty for a required parameter.
    """
    return f"`{escape_cell(default)}`" if default else "required"


def render_params(params):
    """Return the parameters as a Markdown table.

    Args:
        params: (name, default, description) of each parameter.
    """
    if not params:
        return "No parameters.\n"
    rows = [f"| `{name}` | {render_default(default)} | {escape_cell(text)} |" for name, default, text in params]
    return "\n".join(["| Parameter | Default | Description |", "|---|---|---|", *rows]) + "\n"


def render_function(function):
    """Return the Markdown section of a function.

    Args:
        function: Function returned by parse_function.
    """
    return "\n".join([
        f"### `{function['name']}`\n",
        f"```python\n{function['signature']}\n```\n",
        escape_cell(function["description"]).replace("\\|", "|") + "\n",
        render_params(function["params"]),
    ])


def render_module(module):
    """Return the Markdown section of a file.

    Args:
        module: Module returned by parse_module.
    """
    link = f"[`{module['file']}`](../../backend/{module['file']})"
    functions = [render_function(function) for function in module["functions"]]
    return "\n".join([f"## {link}\n", module["description"] + "\n", *functions])


def render_page(title, modules):
    """Return the Markdown page of a package.

    Args:
        title: Title of the page.
        modules: Modules of the package.
    """
    note = "<!-- Generated by common/export_code_docs.py. Do not edit. -->\n"
    return "\n".join([f"# {title}\n", note, *[render_module(module) for module in modules]]).rstrip() + "\n"


def render_index(packages):
    """Return the index page with a link to each package.

    Args:
        packages: Map of package names to their modules.
    """
    rows = [
        f"| [{PACKAGES[name]}]({name}.md) | `backend/{name}/` | {len(modules)} | {sum(len(m['functions']) for m in modules)} |"
        for name, modules in packages.items()
    ]
    return "\n".join([
        "# Python code documentation\n",
        "Every function of the backend with its description and parameters, generated from the docstrings.",
        "The HTTP endpoints are described in [API.md](../API.md).\n",
        "| Page | Folder | Files | Functions |", "|---|---|---|---|", *rows, "",
        "To regenerate, run `python -m common.export_code_docs` from `backend`.", "",
    ])


def write_pages(packages):
    """Save the index and the page of each package.

    Args:
        packages: Map of package names to their modules.
    """
    CODE_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (CODE_DOCS_DIR / "README.md").write_text(render_index(packages), encoding="utf-8")
    for name, modules in packages.items():
        (CODE_DOCS_DIR / f"{name}.md").write_text(render_page(PACKAGES[name], modules), encoding="utf-8")


def main():
    """Check that everything is documented and write the documentation."""
    packages = {name: parse_package(name) for name in PACKAGES}
    require_documentation(packages)
    write_pages(packages)
    print(f"Code docs written to {CODE_DOCS_DIR}")


if __name__ == "__main__":
    main()
