
from django.contrib import admin
from django.urls import path, include
from bot.views import whatsapp_webhook, chat_interface, atualizar_mensagens # Importe a nova view
from django.conf import settings               # <--- IMPORTAR ISTO
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('webhook/', whatsapp_webhook),   # com barra (verificação do Meta)
    path('webhook', whatsapp_webhook),    # sem barra (POST do Meta)
    path('chat/', chat_interface, name='chat'),
    path('chat/mensagens/<str:numero>/', atualizar_mensagens, name='atualizar_mensagens'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)