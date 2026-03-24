import time
from sqlalchemy.orm import Session
from . import models, cache

CACHE_PREFIX = "user:"

# Simulated DB latency
def simulate_latency():
    time.sleep(2)

# GET → Cache Aside
def get_user(db: Session, user_id: int):
    key = f"{CACHE_PREFIX}{user_id}"

    # 1. Check cache
    cached = cache.get_cache(key)
    if cached:
        return {"data": cached, "source": "cache"}

    # 2. Fetch from DB
    simulate_latency()

    user = db.query(models.User).filter(models.User.id == user_id).first()

    if user:
        result = {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }

        # Store in cache
        cache.set_cache(key, result)

        return {"data": result, "source": "database"}

    return {"message": "User not found"}

# POST → Write Through
def create_user(db: Session, user_data):
    user = models.User(**user_data)
    db.add(user)
    db.commit()
    db.refresh(user)

    key = f"{CACHE_PREFIX}{user.id}"
    cache.set_cache(key, user_data)

    return {"data": user_data, "source": "database + cache"}

# PUT → Update + invalidate cache
def update_user(db: Session, user_id: int, user_data):
    user = db.query(models.User).filter(models.User.id == user_id).first()

    if not user:
        return {"message": "User not found"}

    for key, value in user_data.items():
        setattr(user, key, value)

    db.commit()

    # Remove cache (important)
    cache.delete_cache(f"{CACHE_PREFIX}{user_id}")

    return {"data": user_data, "source": "database (cache invalidated)"}