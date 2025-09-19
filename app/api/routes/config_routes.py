import os
import re
from flask import Blueprint, jsonify, request
from ..components import ensure_components_initialized, get_config, get_constants
from ..responses.base import success_response, failed_response, error_response
from ..middleware.auth_middleware import require_api_key

config_bp = Blueprint('config', __name__)
constants = get_constants()


def _dataclass_to_dict(dc):
    return {k: getattr(dc, k) for k in dc.__dataclass_fields__.keys()}

def _format_value(v):
    if isinstance(v, bool):
        return 'True' if v else 'False'
    if isinstance(v, str):
        return repr(v)
    if isinstance(v, tuple):
        return '(' + ', '.join(_format_value(x) if isinstance(x, str) else str(x) for x in v) + ')'
    return str(v)

def _replace_default_in_class(content, class_name, field_name, new_value):
    cls_start = content.find(f'class {class_name}:')
    if cls_start == -1:
        return content
    next_class = content.find('@dataclass', cls_start + 1)
    block_end_alt = content.find('class ', cls_start + 1)
    block_end_candidates = [i for i in [next_class, block_end_alt] if i != -1]
    cls_end = min(block_end_candidates) if block_end_candidates else len(content)
    block = content[cls_start:cls_end]
    pattern = rf'(\n\s*{field_name}\s*:\s*[^=]+=\s*)([^\n]+)'
    new_block, n = re.subn(pattern, rf"\g<1>{new_value}", block)
    if n == 0:
        return content
    return content[:cls_start] + new_block + content[cls_end:]

def _persist_config_updates(cfg, updated_sections):
    config_path = os.path.join(cfg.app_dir, 'config', 'config.py')
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return False
    section_classes = {
        'detection': ('DetectionConfig', cfg.detection),
        'recognition': ('RecognitionConfig', cfg.recognition),
        'quality': ('QualityConfig', cfg.quality),
    }
    for section, fields in updated_sections.items():
        if section not in section_classes:
            continue
        class_name, dc = section_classes[section]
        for field_name in fields.keys():
            val = getattr(dc, field_name)
            content = _replace_default_in_class(content, class_name, field_name, _format_value(val))
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception:
        return False


@config_bp.route('/api/config', methods=['GET'])
@require_api_key
def get_system_config():
    try:
        ensure_components_initialized()
        cfg = get_config()
        sections = {
            'detection': cfg.detection,
            'recognition': cfg.recognition,
            'quality': cfg.quality,
        }
        data = {k: _dataclass_to_dict(v) for k, v in sections.items()}
        return jsonify(success_response(constants.SystemMessages.CONFIG_RETRIEVED, constants.StatusCode.SUCCESS, config=data)), 200
    except Exception as e:
        return jsonify(failed_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500


def _update_dataclass(dc, payload, allowed_keys):
    updated = {}
    for key in allowed_keys:
        if key in payload:
            setattr(dc, key, payload[key])
            updated[key] = payload[key]
    return updated


@config_bp.route('/api/config', methods=['PUT'])
@require_api_key
def update_system_config():
    try:
        ensure_components_initialized()
        cfg = get_config()
        body = request.get_json(silent=True) or {}
        sections = {
            'detection': cfg.detection,
            'recognition': cfg.recognition,
            'quality': cfg.quality,
        }
        updated = {}
        for name, dc in sections.items():
            payload = body.get(name)
            if isinstance(payload, dict):
                changes = _update_dataclass(dc, payload, dc.__dataclass_fields__.keys())
                if changes:
                    updated[name] = changes
        if not updated:
            return jsonify(failed_response(constants.SystemMessages.INVALID_CONFIG, constants.StatusCode.USER_INVALID_DATA)), 400
        _persist_config_updates(cfg, updated)
        return jsonify(success_response(constants.SystemMessages.CONFIG_UPDATED, constants.StatusCode.SUCCESS, updated=updated)), 200
    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500
