
from flask import Blueprint, request, jsonify, g
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..auth.decorators import content_editor_required, token_required
from .models import AnatomyEntry


anatomy_bp = Blueprint("anatomy", __name__, url_prefix="/anatomy_entries")


def entry_to_dict(entry):
    return {
        "id": entry.id,
        "title": entry.title,
        "description": entry.description,
        "body_system": entry.body_system,
        "is_published": entry.is_published,
        "image_url": entry.image_url,
        "image_alt": entry.image_alt,
        "image_credit": entry.image_credit,
        "user_id": entry.user_id,
        "created_at": entry.created_at.isoformat(),
        "updated_at": entry.updated_at.isoformat(),
    }


# PUBLIC: List published anatomy entries
@anatomy_bp.get("/")
def get_entries():
    entries = AnatomyEntry.query.filter_by(
        is_published=True
    ).all()

    return jsonify([entry_to_dict(entry) for entry in entries]), 200


# PUBLIC: Get one published anatomy entry
@anatomy_bp.get("/<int:entry_id>")
def get_entry(entry_id):
    entry = AnatomyEntry.query.filter_by(
        id=entry_id,
        is_published=True
    ).first()

    if not entry:
        return jsonify({
        "code": "NOT_FOUND",
        "message": "Anatomy entry not found"
    }), 404

    return jsonify(entry_to_dict(entry)), 200


# CONTENT EDITOR ONLY: Create an anatomy entry
@anatomy_bp.post("/")
@content_editor_required
def create_entry():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "A valid JSON object is required"
        }), 400

    title = data.get("title")
    description = data.get("description")
    body_system = data.get("body_system")
    is_published = data.get("is_published", False)

    if not all([
        isinstance(title, str) and title.strip(),
        isinstance(description, str) and description.strip(),
        isinstance(body_system, str) and body_system.strip(),
    ]):
       return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Title, description, and body system are required"
    }), 400

    if not isinstance(is_published, bool):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "is_published must be true or false"
    }), 400

    entry = AnatomyEntry(
        title=title.strip(),
        description=description.strip(),
        body_system=body_system.strip(),
        is_published=is_published,
        user_id=g.current_user_id,
    )

    db.session.add(entry)
    db.session.commit()

    return jsonify(entry_to_dict(entry)), 201


# CONTENT EDITOR AND OWNER ONLY: Update an anatomy entry
@anatomy_bp.put("/<int:entry_id>")
@content_editor_required
def update_entry(entry_id):
    entry = db.session.get(AnatomyEntry, entry_id)

    if not entry:
        return jsonify({
        "code": "NOT_FOUND",
        "message": "Anatomy entry not found"
    }), 404

    if entry.user_id != g.current_user_id:
        return jsonify({
        "code": "FORBIDDEN",
        "message": "You do not have permission to modify this anatomy entry"
    }), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "A valid JSON object is required"
        }), 400

    for field in ("title", "description", "body_system"):
        if field in data:
            value = data[field]

            if not isinstance(value, str) or not value.strip():
                return jsonify({
                    "code": "VALIDATION_ERROR",
                    "message": f"{field} must be a non-empty string"
                }), 400

            setattr(entry, field, value.strip())

    if "is_published" in data:
        if not isinstance(data["is_published"], bool):
            return jsonify({
                "code": "VALIDATION_ERROR",
                "message": "is_published must be true or false"
            }), 400

        entry.is_published = data["is_published"]
    db.session.commit()

    return jsonify(entry_to_dict(entry)), 200


# CONTENT EDITOR AND OWNER ONLY: Delete an anatomy entry
@anatomy_bp.delete("/<int:entry_id>")
@content_editor_required
def delete_entry(entry_id):
    entry = db.session.get(AnatomyEntry, entry_id)

    if not entry:
        return jsonify({
        "code": "NOT_FOUND",
        "message": "Anatomy entry not found"
    }), 404

    if entry.user_id != g.current_user_id:
        return jsonify({
        "code": "FORBIDDEN",
        "message": "You do not have permission to modify this anatomy entry"
    }), 403

    db.session.delete(entry)
    db.session.commit()

    return "", 204


# AUTHENTICATED: Get only the current user's anatomy entries
@anatomy_bp.get("/mine")
@token_required
def get_my_entries():
    DEFAULT_PAGE = 1
    DEFAULT_PER_PAGE = 20
    MAX_PER_PAGE = 50

    try:
        page = int(request.args.get("page", DEFAULT_PAGE))
        per_page = int(request.args.get("per_page", DEFAULT_PER_PAGE))
    except (TypeError, ValueError):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "page and per_page must be integers"
        }), 400

    if page < 1:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "page must be greater than or equal to 1"
        }), 400

    if per_page < 1 or per_page > MAX_PER_PAGE:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": f"per_page must be between 1 and {MAX_PER_PAGE}"
        }), 400

    pagination = AnatomyEntry.query.filter_by(
        user_id=g.current_user_id
    ).order_by(
        AnatomyEntry.id.asc()
    ).paginate(
        page=page,
        per_page=per_page,
        max_per_page=MAX_PER_PAGE,
        error_out=False
    )

    return jsonify({
        "items": [
            entry_to_dict(entry)
            for entry in pagination.items
        ],
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages,
        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev
    }), 200
