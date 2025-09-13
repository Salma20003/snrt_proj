import os
import django
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application
import ton_app.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ton_projet.settings')
django.setup()

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            ton_app.routing.websocket_urlpatterns
        )
    ),
})
