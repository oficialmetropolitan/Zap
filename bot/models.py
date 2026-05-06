from django.db import models

class Contato(models.Model):
    numero = models.CharField(max_length=20, unique=True)
    nome = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.nome} ({self.numero})"

class Mensagem(models.Model):
    # --- CAMPOS ANTIGOS (ESSENCIAIS) ---
    contato = models.CharField(max_length=20)
    texto = models.TextField(blank=True, null=True)
    arquivo = models.FileField(upload_to='zap_media/', blank=True, null=True)
    
    tipo_choices = [
        ('recebida', 'Recebida'),
        ('enviada', 'Enviada')
    ]
    tipo = models.CharField(max_length=10, choices=tipo_choices)
    data_hora = models.DateTimeField(auto_now_add=True)

    # --- NOVOS CAMPOS (STATUS / TIQUES AZUIS) ---
    id_whatsapp = models.CharField(max_length=100, null=True, blank=True)
    status_entrega = models.CharField(max_length=20, default='sent') 

    def __str__(self):
        return f"{self.contato}: {self.texto[:20] if self.texto else 'Arquivo'}"
    
    class Meta:
        ordering = ['data_hora']