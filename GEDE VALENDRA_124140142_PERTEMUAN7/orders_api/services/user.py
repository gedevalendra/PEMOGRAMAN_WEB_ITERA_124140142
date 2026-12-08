from typing import List, Optional

from ..models.user import User


class UserService:
    """Service layer untuk operasi logika bisnis User."""

    @staticmethod
    def get_all_users(dbsession) -> List[User]:
        """Mengambil seluruh user yang masih aktif."""
        return (
            dbsession.query(User)
            .filter(User.is_active == True)  # noqa: E712
            .order_by(User.id.asc())
            .all()
        )

    @staticmethod
    def get_user_by_id(dbsession, user_id: int) -> Optional[User]:
        """Mengambil user berdasarkan ID."""
        return dbsession.get(User, user_id)

    @staticmethod
    def get_user_by_email(dbsession, email: str) -> Optional[User]:
        """Mengambil user berdasarkan alamat email."""
        return dbsession.query(User).filter(User.email == email).first()

    @staticmethod
    def create_user(dbsession, user_data: dict) -> User:
        """Membuat user baru."""
        user = User(**user_data)
        dbsession.add(user)
        dbsession.flush()
        return user

    @staticmethod
    def update_user(dbsession, user: User, update_data: dict) -> User:
        """Memperbarui data user yang sudah ada."""
        for field, value in update_data.items():
            setattr(user, field, value)
        dbsession.add(user)
        dbsession.flush()
        return user

    @staticmethod
    def delete_user(dbsession, user: User) -> None:
        """Soft delete user (mengubah is_active menjadi False)."""
        user.is_active = False
        dbsession.add(user)
        dbsession.flush()
