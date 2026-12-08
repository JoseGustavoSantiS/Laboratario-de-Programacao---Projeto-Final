import os
from PIL import Image


class Imagem:
    def __init__(self, caminho):
        self.caminho = caminho
        self.nome = os.path.basename(caminho)
        self.extensao = os.path.splitext(caminho)[1].lower()

        self.validar()
        self.imagem = self.carregar()

        self.largura = self.imagem.width
        self.altura = self.imagem.height
        self.modo = self.imagem.mode

    def validar(self):
        if not os.path.isfile(self.caminho):
            raise FileNotFoundError("Arquivo não encontrado.")

        if self.extensao not in (".jpg", ".jpeg", ".png"):
            raise ValueError("Extensão inválida.")

    def carregar(self):
        with Image.open(self.caminho) as imagem:
            if imagem.format not in ("JPEG", "PNG"):
                raise ValueError("Formato de imagem inválido.")

            self.formato = imagem.format
            return imagem.copy()

    def copiar(self):
        return self.imagem.copy()

    def salvar(self, imagem, caminho_saida):
        imagem.save(caminho_saida)
        return caminho_saida