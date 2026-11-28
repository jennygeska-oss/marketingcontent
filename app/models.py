from datetime import datetime, timezone

from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user", server_default="user")
    captions = db.relationship("Caption", back_populates="user")
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
        }


def utcnow():
    return datetime.now(timezone.utc)


class Caption(db.Model):
    __tablename__ = "captions"

    PLATFORMS = ("instagram", "tiktok", "facebook", "pinterest", "linkedin")
    STATUSES = ("draft", "scheduled", "posted")

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    user = db.relationship("User", back_populates="captions")
    hook = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text)
    platform = db.Column(db.String(20), nullable=False)
    hashtags = db.Column(db.String(500))
    status = db.Column(db.String(20), nullable=False, default="draft", server_default="draft")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "hook": self.hook,
            "body": self.body,
            "platform": self.platform,
            "hashtags": self.hashtags,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
