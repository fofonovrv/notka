from ninja_extra import NinjaExtraAPI
from ninja_jwt.controller import NinjaJWTDefaultController
from apps.system_api.views import router as system_router
from apps.notes.api import router as notes_router

# Один экземпляр, один namespace. Этого достаточно.
api = NinjaExtraAPI(
    title="Notka API",
    version="1.0.0",
    urls_namespace="notka_v1"
)

api.register_controllers(NinjaJWTDefaultController)
api.add_router("/notes/", notes_router, tags=["Notes"])
api.add_router("/", system_router, tags=["System"])