"""
test_export_docs.py — Tests of the export docs (api).
"""
import json
from pathlib import Path
from api.export_docs import build_spec, inline_refs
from common.constants import DOCS_DIR


def test_inline_refs_replaces_nested_references():
    openapi_spec = {
        'components': {'schemas': {
            'Outer': {'properties': {'inner': {'$ref': '#/components/schemas/Inner'}}},
            'Inner': {'type': 'number'},
        }},
        'paths': {'/predict': {'schema': {'$ref': '#/components/schemas/Outer'}}},
    }

    result = inline_refs(openapi_spec)['paths']
    expected = {'/predict': {'schema': {'properties': {'inner': {'type': 'number'}}}}}

    assert result == expected


def test_committed_openapi_file_is_up_to_date():
    committed_spec = json.loads((Path(DOCS_DIR) / 'api' / 'openapi.json').read_text(encoding='utf-8'))

    result = committed_spec
    expected = json.loads(json.dumps(build_spec()))

    assert result == expected
