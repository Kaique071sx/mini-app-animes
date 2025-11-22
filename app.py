from flask import Flask, request, render_template, jsonify
import secrets
import json
import os

app = Flask(__name__)

# Base de dados simples em memória (podes salvar em .json se quiseres persistencia)
# Exemplo de estrutura: {"naruto": "https://link-do-naruto.m3u8"}
ANIMES_DB = {
    "naruto": "https://cdn-s01.mywallpaper-4k-image.net/stream/n/naruto-shippuden-dublado/01.mp4/index.m3u8",
    "dragon-ball": "https://cdn-s01.mywallpaper-4k-image.net/stream/d/dragon-ball-z-dublado/01.mp4/index.m3u8"
}

# Armazena tokens válidos temporariamente
TOKENS_VALIDOS = []

def gerar_token():
    # Gera um token de 30 caracteres (letras e numeros)
    token = secrets.token_urlsafe(20)
    TOKENS_VALIDOS.append(token)
    # Numa versão mais avançada, removeríamos tokens antigos, mas para simples serve.
    return token

@app.route('/')
def index():
    return "Servidor de Anime Online! 🚀"

# Rota 1: API para o Bot pedir um link seguro
# O Bot chama isso: /api/gerar_link?anime=naruto
@app.route('/api/gerar_link', methods=['GET'])
def api_gerar_link():
    anime_id = request.args.get('anime')
    
    if anime_id in ANIMES_DB:
        token = gerar_token()
        # Retorna a URL que o Bot vai colocar no botão do Mini App
        # Substitua 'seusite.com' pelo seu domínio real ou IP
        link_player = f"/assistir?anime={anime_id}&token={token}"
        return jsonify({"status": "ok", "url": link_player})
    else:
        return jsonify({"status": "erro", "msg": "Anime não encontrado"}), 404

# Rota 2: O Site (Player) que abre no Mini App
@app.route('/assistir')
def assistir():
    anime_id = request.args.get('anime')
    token = request.args.get('token')

    # Verificação simples de segurança
    if token not in TOKENS_VALIDOS:
        return "<h1>Acesso Negado: Token Inválido ou Expirado</h1>", 403
    
    if anime_id not in ANIMES_DB:
        return "<h1>Anime não encontrado</h1>", 404

    url_video = ANIMES_DB[anime_id]
    
    # Remove o token usado para não ser usado 2 vezes (opcional)
    TOKENS_VALIDOS.remove(token)

    return render_template('player.html', video_url=url_video, anime_nome=anime_id)

if __name__ == '__main__':
    # Debug=True para facilitar o desenvolvimento
    app.run(host='0.0.0.0', port=5000, debug=True)

