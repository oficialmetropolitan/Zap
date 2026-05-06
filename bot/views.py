import os
import requests
import json
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage 
from bot.models import Mensagem
from pydub import AudioSegment
import mimetypes

# Aponta o pydub para o ffmpeg.exe local na raiz do projeto
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FFMPEG_PATH = os.path.join(_BASE_DIR, 'ffmpeg.exe')
if os.path.exists(_FFMPEG_PATH):
    AudioSegment.converter = _FFMPEG_PATH

# ACCESS_TOKEN = "EAALdlZBPWpbMBQSHDW7IHKgc4sha4ge3YalCIBtFV0ncFKjF3HHW2k4o3cPg8prt9GgZBd19mZB74C1fCBjC8qiyzCZAICHPNmyxPgWh3Up8jQtGLpuQkwAwSGvBGBosbRBxrlnmOwmK0cLUZANeOGkoBicZAEPBGCmiAZARe625JYtQCxI7i2N5KAYRX2D4g8eIwZDZD" 

ACCESS_TOKEN = "EAFpqjAuwADUBQYGklsaBHlqS7PSBWft8cztnbGfosSDLSZBmPnPZAVFSmZCnRAGaZAAYZBwGNKUOZCZAlyS7yq1s642ddFNLV32ZABtRtmYGJEQ43QBivmZB2mIDeZB4QCjFYS6eY7EoVKBh38tN73SzvZAxSTeIC4C0UweY0TW8LsQVqXUnu7k7ifMxZCV93xPabcvgVzMt3PiqtuVh21F2ZAAm5PTyZCZBkqAG8nUkFbNNAJds3HZAgdzfXQZC12mBMPWQzeN6RaZCCrCIpn67cuvrWKVw0JVUCLl7APXBoWbKipngZDZD"
# PHONE_NUMBER_ID = "943427755518090"

PHONE_NUMBER_ID = '945054158682336'

VERIFY_TOKEN = "ieijeiroldkritu984jhd" 

BASE_URL = "https://graph.facebook.com/v17.0"


def enviar_mensagem_api(numero, texto):
    url = f"{BASE_URL}/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "text",
        "text": {"body": texto}
    }

    return requests.post(url, headers=headers, json=payload)



def enviar_audio_ogg_api(numero, caminho_ogg):

    url_upload = f"{BASE_URL}/{PHONE_NUMBER_ID}/media"
    headers_upload = {
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }

    with open(caminho_ogg, "rb") as f:
        files = {
            "file": ("audio.ogg", f, "audio/ogg"),
            "type": (None, "audio/ogg"),
            "messaging_product": (None, "whatsapp")
        }

        response_upload = requests.post(
            url_upload,
            headers=headers_upload,
            files=files
        )

    if response_upload.status_code != 200:
        print("Erro upload áudio:", response_upload.text)
        return None

    media_id = response_upload.json()["id"]

    url_msg = f"{BASE_URL}/{PHONE_NUMBER_ID}/messages"
    headers_msg = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload_msg = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "audio",
        "audio": {
            "id": media_id,
            "voice": True
        }
    }

    return requests.post(url_msg, headers=headers_msg, json=payload_msg)


def enviar_arquivo_geral(numero, caminho_arquivo, nome_arquivo, tipo_mime):

    url_upload = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/media"
    headers_upload = {"Authorization": f"Bearer {ACCESS_TOKEN}"}

    with open(caminho_arquivo, 'rb') as f:
        files = {
            'file': (nome_arquivo, f, tipo_mime),
            'type': (None, tipo_mime),
            'messaging_product': (None, "whatsapp")
        }
        print(f"Subindo {nome_arquivo} ({tipo_mime})...")
        response_upload = requests.post(url_upload, headers=headers_upload, files=files)

    if response_upload.status_code != 200:
        print("Erro no Upload:", response_upload.text)
        return None

    media_id = response_upload.json()['id']
    print(f"Mídia subiu! ID: {media_id}")


    url_msg = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/messages"
    headers_msg = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    # LÓGICA INTELIGENTE:
    if "image" in tipo_mime:
        # Se for imagem, manda como "image" para aparecer a foto
        data_msg = {
            "messaging_product": "whatsapp",
            "to": numero,
            "type": "image",
            "image": {"id": media_id}
        }
    else:
        # Se for PDF ou qualquer outra coisa, manda como "document"
        data_msg = {
            "messaging_product": "whatsapp",
            "to": numero,
            "type": "document",
            "document": {
                "id": media_id,
                "filename": nome_arquivo # O nome que aparece pro cliente
            }
        }
    
    return requests.post(url_msg, headers=headers_msg, json=data_msg)


def chat_interface(request):
    numeros_brutos = Mensagem.objects.order_by().values_list("contato", flat=True)
    lista_contatos = sorted(set(numeros_brutos))

    contato_selecionado = request.GET.get("selecionado")
    mensagens = Mensagem.objects.filter(
        contato=contato_selecionado
    ).order_by("data_hora") if contato_selecionado else []

    if request.method == "POST":
        numero_destino = request.POST.get("numero")
        texto_enviar = request.POST.get("mensagem")
        arquivo_audio = request.FILES.get("arquivo_audio")
        arquivo_anexo = request.FILES.get("arquivo_anexo")

        if not numero_destino:
            return redirect("/chat/")

        resp = None
        nova_msg = Mensagem(contato=numero_destino, tipo="enviada")

        # =========================
        # CASO 1 — ÁUDIO (NOTA DE VOZ)
        # =========================
        if arquivo_audio:
            nova_msg.arquivo = arquivo_audio
            nova_msg.texto = "[Nota de voz enviada]"
            nova_msg.save()

            caminho_original = nova_msg.arquivo.path
            caminho_ogg = os.path.splitext(caminho_original)[0] + "_final.ogg"

            try:
                print("Convertendo áudio para padrão WhatsApp...")

                audio = AudioSegment.from_file(caminho_original)
                audio = audio.set_channels(1).set_frame_rate(48000)

                audio.export(
                    caminho_ogg,
                    format="ogg",
                    codec="libopus",
                    bitrate="24k"
                )

                resp = enviar_audio_ogg_api(numero_destino, caminho_ogg)

            except Exception as e:
                print("ERRO NA CONVERSÃO:", e)
                # Fallback: não tenta mandar áudio errado
                resp = None

        # =========================
        # CASO 2 — ARQUIVO / IMAGEM
        # =========================
        elif arquivo_anexo:
            nova_msg.arquivo = arquivo_anexo
            nova_msg.texto = f"[Arquivo: {arquivo_anexo.name}]"
            nova_msg.save()

            caminho = nova_msg.arquivo.path
            tipo_mime = mimetypes.guess_type(caminho)[0] or "application/octet-stream"

            resp = enviar_arquivo_geral(
                numero_destino,
                caminho,
                nova_msg.arquivo.name,
                tipo_mime
            )

        # =========================
        # CASO 3 — TEXTO
        # =========================
        elif texto_enviar:
            nova_msg.texto = texto_enviar
            nova_msg.save()
            
            resp = enviar_mensagem_api(numero_destino, texto_enviar)
            if resp and resp.status_code == 200:
                resposta_json = resp.json()
                # A API devolve: {'messages': [{'id': 'wamid.HBg...'}]}
                if 'messages' in resposta_json:
                    id_zap = resposta_json['messages'][0]['id']
                    
                    # Atualiza a mensagem no banco com esse ID
                    nova_msg.id_whatsapp = id_zap
                    nova_msg.status_entrega = 'sent' # Já marca como enviado (1 tique)
                    nova_msg.save()

        # =========================
        # FEEDBACK META
        # =========================
        if resp and resp.status_code not in [200, 201]:
            print("Erro Meta:", resp.text)

        return redirect(f"/chat/?selecionado={numero_destino}")

    return render(request, "chat.html", {
        "lista_contatos": lista_contatos,
        "mensagens": mensagens,
        "selecionado": contato_selecionado,
    })



@csrf_exempt
def whatsapp_webhook(request):

    # Verificação
    if request.method == "GET":
        mode = request.GET.get("hub.mode")
        token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")

        if mode == "subscribe" and token == VERIFY_TOKEN:
            return HttpResponse(challenge, status=200)

        return HttpResponse("Token inválido", status=403)

    if request.method == "POST":
        try:
            body = json.loads(request.body.decode("utf-8"))
            entry = body["entry"][0]
            changes = entry["changes"][0]
            value = changes["value"]

            if "messages" in value:
                for message in value["messages"]:
                    numero = message["from"]
                    tipo = message["type"]

                    if tipo == "text":
                        conteudo = message["text"]["body"]
                    elif tipo == "audio":
                        conteudo = "[Nota de voz recebida]"
                    else:
                        conteudo = f"[{tipo} recebido]"

                    Mensagem.objects.create(
                        contato=numero,
                        texto=conteudo,
                        tipo="recebida"
                    )

        except Exception as e:
            print("Erro webhook:", e)

        return HttpResponse("EVENT_RECEIVED", status=200)

def atualizar_mensagens(request, numero):

    mensagens = Mensagem.objects.filter(contato=numero).order_by("data_hora")
    
    return render(request, 'lista_mensagens.html', {
        'mensagens': mensagens
    })