
from django.contrib import admin
from django.urls import path, include
from bot.views import whatsapp_webhook, chat_interface, atualizar_mensagens # Importe a nova view
from django.conf import settings               # <--- IMPORTAR ISTO
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('webhook/', whatsapp_webhook),
    path('chat/', chat_interface, name='chat'), # Nova rota
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)