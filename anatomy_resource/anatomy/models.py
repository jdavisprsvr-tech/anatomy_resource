from ..extensions import db


class AnatomyEntry(db.Model):
    __tablename__ = "anatomy_entries"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    body_system = db.Column(db.String(100), nullable=False)
    is_published = db.Column(db.Boolean, nullable=False, default=False)
    image_url = db.Column(db.String(500), nullable=True)
    image_alt = db.Column(db.String(255), nullable=True)
    image_credit = db.Column(db.String(500), nullable=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.now()
    )

    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.now(),
        onupdate=db.func.now()
    )

    user = db.relationship("User", backref="anatomy_entries")