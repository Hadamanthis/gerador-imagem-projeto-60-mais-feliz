from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import locale
import sys
from dotenv import load_dotenv
import os
import gspread
from google.oauth2.service_account import Credentials

def caminho_base():
    # quando executável PyInstaller, usa a pasta do .exe
    # quando script normal, usa a pasta do arquivo
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

BASE = caminho_base()

load_dotenv(os.path.join(BASE, "config.env"))

CAMINHO_FUNDO = os.path.join(BASE, os.getenv("CAMINHO_FUNDO", "background.jpg"))
NOMES_POR_PAGINA = int(os.getenv("NOMES_POR_PAGINA", "10"))
CREDENCIAIS   = os.path.join(BASE, "credenciais.json")
GOOGLE_SHEET_ABA = os.getenv("GOOGLE_SHEET_ABA", "Alunos")
TURMA            = os.getenv("TURMA", "segunda")

try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.utf8')
except locale.Error:
    # Fallback para Windows se o nome da localidade for diferente
    locale.setlocale(locale.LC_ALL, 'Portuguese_Brazil.1252')

# --- configuração de fontes ---
if sys.platform == "win32":
    font_bold   = "C:/Windows/Fonts/arialbd.ttf"
    font_georgia = "C:/Windows/Fonts/georgiab.ttf"
else:
    font_bold    = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    font_georgia = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# mês: usa override se preenchido, senão mês atual
_mes_override = os.getenv("MES_ALVO", "").strip()
MES_ALVO = int(_mes_override) if _mes_override else datetime.now().month

SHEET_IDS = {
    "segunda": os.getenv("GOOGLE_SHEET_ID_SEGUNDA", ""),
    "quarta":  os.getenv("GOOGLE_SHEET_ID_QUARTA",  ""),
}
GOOGLE_SHEET_ID = SHEET_IDS.get(TURMA, "")

def carregar_alunos():
    escopos = [
        "https://www.googleapis.com/auth/spreadsheets.readonly",
        "https://www.googleapis.com/auth/drive.readonly",
    ]
    creds  = Credentials.from_service_account_file(CREDENCIAIS, scopes=escopos)
    client = gspread.authorize(creds)

    planilha = client.open_by_key(GOOGLE_SHEET_ID)
    aba      = planilha.worksheet(GOOGLE_SHEET_ABA)
    registros = aba.get_all_records()  # lê tudo como lista de dicts usando a primeira linha como chave

    print(f"Turma: {TURMA} | {len(registros)} alunos carregados")
    return registros

# cores baseadas na imagem de referência
COR_TITULO    = (180, 60,  20,  255)   # laranja escuro
COR_SUBTITULO = (180, 140, 10,  255)   # amarelo dourado
COR_NOMES     = (30,  100, 200, 255)   # azul médio
COR_SOMBRA    = (0,   0,   0,  120)   # sombra leve

def get_fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)

def filtrar_aniversariantes(alunos):    
    resultado = []
    for a in alunos:
        dt = datetime.strptime(a["nascimento"], "%d/%m/%Y")  # já no formato novo
        if dt.month == MES_ALVO:
            resultado.append({
                "nome": a["nome"],
                "dia":  dt.strftime("%d")
            })
    resultado.sort(key=lambda a: int(a["dia"]))
    return resultado

def calcular_fonte_nomes(textos, largura_util, altura_por_linha):
    fonte_por_altura  = int(altura_por_linha * 0.70)
    texto_mais_longo  = max(textos, key=len)
    tamanho           = fonte_por_altura
    fonte             = get_fonte(font_bold, tamanho)
    while tamanho > 10:
        bbox = fonte.getbbox(texto_mais_longo)
        if (bbox[2] - bbox[0]) <= largura_util:
            break
        tamanho -= 2
        fonte = get_fonte(font_bold, tamanho)
    return fonte, tamanho

def gerar_pagina(aniversariantes, numero_pagina):
    img  = Image.open(CAMINHO_FUNDO).convert("RGBA")
    W, H = img.size
    draw = ImageDraw.Draw(img)

    margem       = W * 0.13          # margem maior para não colidir com decorações
    largura_util = W - (margem * 2)
    x_centro     = W / 2

    # --- áreas ---
    # topo: 22% reservado para bandeirinhas
    # título ocupa de 22% a 38%
    # subtítulo ocupa de 38% a 50%
    # nomes ocupam de 50% a 88% (fundo reservado para decorações)
    y_titulo        = H * 0.23
    y_subtitulo1    = H * 0.30
    y_subtitulo2    = H * 0.35
    area_nomes_topo  = H * 0.38
    area_nomes_fundo = H * 0.87

    altura_area_nomes = area_nomes_fundo - area_nomes_topo
    altura_por_linha  = altura_area_nomes / len(aniversariantes)

    # --- tamanhos de fonte proporcionais ---
    tamanho_titulo    = int(H * 0.055)
    tamanho_subtitulo = int(H * 0.040)

    f_titulo    = get_fonte(font_georgia, tamanho_titulo)
    f_subtitulo = get_fonte(font_bold,    tamanho_subtitulo)

    sombra_titulo = max(2, int(tamanho_titulo * 0.03))

    # --- título: "Projeto 60 + Feliz" ---
    draw.text((x_centro + sombra_titulo, y_titulo + sombra_titulo),
              "Projeto 60 + Feliz", font=f_titulo, fill=COR_SOMBRA, anchor="mm")
    draw.text((x_centro, y_titulo),
              "Projeto 60 + Feliz", font=f_titulo, fill=COR_TITULO, anchor="mm")

    # --- subtítulo em duas linhas como na referência ---
    mes_nome = datetime(2000, MES_ALVO, 1).strftime("%B").upper()

    draw.text((x_centro + sombra_titulo, y_subtitulo1 + sombra_titulo),
              "Os celebrantes", font=f_subtitulo, fill=COR_SOMBRA, anchor="mm")
    draw.text((x_centro, y_subtitulo1),
              "Os celebrantes", font=f_subtitulo, fill=COR_SUBTITULO, anchor="mm")

    draw.text((x_centro + sombra_titulo, y_subtitulo2 + sombra_titulo),
              f"do mês de {mes_nome} são:", font=f_subtitulo, fill=COR_SOMBRA, anchor="mm")
    draw.text((x_centro, y_subtitulo2),
              f"do mês de {mes_nome} são:", font=f_subtitulo, fill=COR_SUBTITULO, anchor="mm")

    # --- nomes ---
    textos = [f"{a['nome']} - {a['dia']}" for a in aniversariantes]
    fonte_nomes, tamanho_nomes = calcular_fonte_nomes(textos, largura_util, altura_por_linha)
    sombra_nomes = max(2, int(tamanho_nomes * 0.03))

    for i, texto in enumerate(textos):
        y_centro = area_nomes_topo + (i * altura_por_linha) + (altura_por_linha / 2)

        draw.text((x_centro + sombra_nomes, y_centro + sombra_nomes),
                  texto, font=fonte_nomes, fill=COR_SOMBRA, anchor="mm")
        draw.text((x_centro, y_centro),
                  texto, font=fonte_nomes, fill=COR_NOMES,  anchor="mm")

    caminho_saida = f"aniversariantes_pagina_{numero_pagina}.png"
    img.save(caminho_saida)
    print(f"Salvo: {caminho_saida} | {len(aniversariantes)} nomes | fonte {tamanho_nomes}px")

# --- executar ---
if __name__ == "__main__":
    mes_nome = datetime(2000, MES_ALVO, 1).strftime("%B").capitalize()

    print("=" * 45)
    print("        Projeto 60 + Feliz")
    print("=" * 45)
    print(f"  Turma:           {TURMA.capitalize()}")
    print(f"  Mês alvo:        {mes_nome}")
    print(f"  Nomes por imagem:{NOMES_POR_PAGINA}")
    print(f"  Imagem de fundo: {os.path.basename(CAMINHO_FUNDO)}")
    print("=" * 45)
    input("\nPressione Enter para gerar as imagens...")
    print()

    alunos          = carregar_alunos()
    aniversariantes = filtrar_aniversariantes(alunos)

    if not aniversariantes:
        print(f"Nenhum aniversariante encontrado para {mes_nome}.")
    else:
        grupos = [aniversariantes[i:i+NOMES_POR_PAGINA]
                for i in range(0, len(aniversariantes), NOMES_POR_PAGINA)]
        for numero, grupo in enumerate(grupos, start=1):
            gerar_pagina(grupo, numero)
        print(f"\nTotal: {len(grupos)} imagem(ns) gerada(s) para {mes_nome}.")

    input("\nPressione Enter para sair...")