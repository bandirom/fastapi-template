from fastapi import APIRouter

from api.v1.auth import views

router = APIRouter(tags=["auth"])


router.add_api_route("/sign-up", views.sign_up_view, methods=["POST"])
router.add_api_route("/sign-in", views.sign_in_view, methods=["POST"])
router.add_api_route("/refresh", views.refresh_view, methods=["POST"])
