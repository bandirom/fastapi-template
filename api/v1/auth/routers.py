from fastapi import APIRouter, Depends

from api.v1.auth import views
from api.services.rate_limit import enforce_auth_rate_limit

router = APIRouter(tags=["auth"])


router.add_api_route(
    "/sign-up",
    views.sign_up_view,
    methods=["POST"],
    dependencies=[Depends(enforce_auth_rate_limit("sign-up", limit=10))],
)
router.add_api_route(
    "/sign-in",
    views.sign_in_view,
    methods=["POST"],
    dependencies=[Depends(enforce_auth_rate_limit("sign-in", limit=5))],
)
router.add_api_route(
    "/refresh",
    views.refresh_view,
    methods=["POST"],
    dependencies=[Depends(enforce_auth_rate_limit("refresh", limit=10))],
)
