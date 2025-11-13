from django.urls import path

from .consumers import ChatConsumer

websocket_urlpatterns = [
    path('ws/chat/<str:chat_type>/<uuid:identifier>/', ChatConsumer.as_asgi()),
]

