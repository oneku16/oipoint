"""Catalog repository — businesses + reviews."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.modules.catalog.domain.entities import Business, CatalogKind, CatalogType, Review
from app.modules.catalog.infra.models import BusinessModel, ReviewModel


def _to_business(m: BusinessModel, *, rating_avg: float = 0.0, rating_count: int = 0) -> Business:
    return Business(
        id=m.id,
        catalog_kind=CatalogKind(m.catalog_kind),
        type=CatalogType(m.type),
        name=m.name,
        description=m.description,
        country=m.country,
        city=m.city,
        address=m.address,
        contact_phone=m.contact_phone,
        contact_whatsapp=m.contact_whatsapp,
        website=m.website,
        price_range=m.price_range,
        latitude=m.latitude,
        longitude=m.longitude,
        verified=m.verified,
        verified_at=m.verified_at,
        created_by=m.created_by,
        created_at=m.created_at,
        rating_avg=rating_avg,
        rating_count=rating_count,
    )


def _to_review(m: ReviewModel) -> Review:
    return Review(
        id=m.id,
        business_id=m.business_id,
        user_id=m.user_id,
        rating=m.rating,
        content=m.content,
        created_at=m.created_at,
    )


class CatalogRepository:
    def __init__(self, session: Session) -> None:
        self.s = session

    # --- businesses ---

    def add_business(self, business: Business) -> Business:
        m = BusinessModel(
            id=business.id,
            catalog_kind=business.catalog_kind.value,
            type=business.type.value,
            name=business.name,
            description=business.description,
            country=business.country,
            city=business.city,
            address=business.address,
            contact_phone=business.contact_phone,
            contact_whatsapp=business.contact_whatsapp,
            website=business.website,
            price_range=business.price_range,
            latitude=business.latitude,
            longitude=business.longitude,
            verified=business.verified,
            verified_at=business.verified_at,
            created_by=business.created_by,
        )
        self.s.add(m)
        self.s.flush()
        return _to_business(m)

    def list_businesses(
        self,
        *,
        catalog_kind: CatalogKind | None = None,
        country: str | None = None,
        city: str | None = None,
        type: CatalogType | None = None,
        verified: bool | None = None,
        q: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Business]:
        stmt = select(BusinessModel)
        if catalog_kind:
            stmt = stmt.where(BusinessModel.catalog_kind == catalog_kind.value)
        if country:
            stmt = stmt.where(func.lower(func.btrim(BusinessModel.country)) == country.lower())
        if city:
            stmt = stmt.where(BusinessModel.city == city)
        if type:
            stmt = stmt.where(BusinessModel.type == type.value)
        if verified is not None:
            stmt = stmt.where(BusinessModel.verified.is_(verified))
        if q:
            ilike = f"%{q}%"
            stmt = stmt.where(
                (BusinessModel.name.ilike(ilike)) | (BusinessModel.description.ilike(ilike))
            )
        stmt = stmt.order_by(
            BusinessModel.verified.desc(), BusinessModel.created_at.desc()
        ).limit(limit).offset(offset)
        rows = self.s.scalars(stmt).all()
        if not rows:
            return []
        ids = [r.id for r in rows]
        ratings_rows = self.s.execute(
            select(ReviewModel.business_id, func.avg(ReviewModel.rating), func.count())
            .where(ReviewModel.business_id.in_(ids))
            .group_by(ReviewModel.business_id)
        ).all()
        ratings: dict[UUID, tuple[float, int]] = {
            row[0]: (float(row[1]), int(row[2])) for row in ratings_rows
        }
        out: list[Business] = []
        for r in rows:
            avg, cnt = ratings.get(r.id, (0.0, 0))
            out.append(_to_business(r, rating_avg=avg, rating_count=cnt))
        return out

    def get_business(self, business_id: UUID) -> Business | None:
        m = self.s.get(BusinessModel, business_id)
        if not m:
            return None
        avg = self.s.scalar(
            select(func.avg(ReviewModel.rating)).where(ReviewModel.business_id == business_id)
        )
        cnt = self.s.scalar(
            select(func.count()).where(ReviewModel.business_id == business_id)
        )
        return _to_business(
            m, rating_avg=float(avg) if avg is not None else 0.0, rating_count=int(cnt or 0)
        )

    def increment_views(self, business_id: UUID) -> bool:
        result = self.s.execute(
            update(BusinessModel)
            .where(BusinessModel.id == business_id)
            .values(views_count=BusinessModel.views_count + 1)
        )
        return bool(result.rowcount)

    def increment_contact_click(self, business_id: UUID) -> bool:
        result = self.s.execute(
            update(BusinessModel)
            .where(BusinessModel.id == business_id)
            .values(contact_clicks_count=BusinessModel.contact_clicks_count + 1)
        )
        return bool(result.rowcount)

    def set_verified(self, business_id: UUID, verified: bool) -> bool:
        result = self.s.execute(
            update(BusinessModel)
            .where(BusinessModel.id == business_id)
            .values(verified=verified, verified_at=func.now() if verified else None)
        )
        return bool(result.rowcount)

    def list_owned_businesses(self, user_id: UUID, *, limit: int = 50, offset: int = 0) -> list[Business]:
        rows = self.s.scalars(
            select(BusinessModel)
            .where(BusinessModel.created_by == user_id)
            .order_by(BusinessModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        if not rows:
            return []
        ids = [r.id for r in rows]
        ratings_rows = self.s.execute(
            select(ReviewModel.business_id, func.avg(ReviewModel.rating), func.count())
            .where(ReviewModel.business_id.in_(ids))
            .group_by(ReviewModel.business_id)
        ).all()
        ratings: dict[UUID, tuple[float, int]] = {
            row[0]: (float(row[1]), int(row[2])) for row in ratings_rows
        }
        out: list[Business] = []
        for r in rows:
            avg, cnt = ratings.get(r.id, (0.0, 0))
            out.append(_to_business(r, rating_avg=avg, rating_count=cnt))
        return out

    def update_business_owned(
        self,
        *,
        business_id: UUID,
        owner_id: UUID,
        type: CatalogType | None,
        name: str | None,
        description: str | None,
        country: str | None,
        city: str | None,
        address: str | None,
        contact_phone: str | None,
        contact_whatsapp: str | None,
        website: str | None,
        price_range: str | None,
        latitude: float | None,
        longitude: float | None,
    ) -> Business | None:
        m = self.s.get(BusinessModel, business_id)
        if not m or m.created_by != owner_id:
            return None
        if type is not None:
            m.type = type.value
        if name is not None:
            m.name = name
        if description is not None:
            m.description = description
        if country is not None:
            m.country = country
        if city is not None:
            m.city = city
        if address is not None:
            m.address = address
        if contact_phone is not None:
            m.contact_phone = contact_phone
        if contact_whatsapp is not None:
            m.contact_whatsapp = contact_whatsapp
        if website is not None:
            m.website = website
        if price_range is not None:
            m.price_range = price_range
        if latitude is not None:
            m.latitude = latitude
        if longitude is not None:
            m.longitude = longitude
        self.s.flush()
        return self.get_business(business_id)

    def delete_business(self, business_id: UUID) -> bool:
        m = self.s.get(BusinessModel, business_id)
        if not m:
            return False
        self.s.delete(m)
        return True

    # --- reviews ---

    def add_review(self, review: Review) -> Review:
        m = ReviewModel(
            id=review.id,
            business_id=review.business_id,
            user_id=review.user_id,
            rating=review.rating,
            content=review.content,
        )
        self.s.add(m)
        self.s.flush()
        return _to_review(m)

    def list_reviews(self, business_id: UUID) -> list[Review]:
        rows = self.s.scalars(
            select(ReviewModel)
            .where(ReviewModel.business_id == business_id)
            .order_by(ReviewModel.created_at.desc())
        ).all()
        return [_to_review(r) for r in rows]

    def review_by_user(self, business_id: UUID, user_id: UUID) -> Review | None:
        m = self.s.scalar(
            select(ReviewModel).where(
                ReviewModel.business_id == business_id, ReviewModel.user_id == user_id
            )
        )
        return _to_review(m) if m else None

    def review_exists(self, review_id: UUID) -> bool:
        return (
            self.s.scalar(select(ReviewModel.id).where(ReviewModel.id == review_id)) is not None
        )
