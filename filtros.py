from abc import ABC, abstractmethod
from PIL import Image, ImageFilter, ImageOps


class Filtro(ABC):
    nome = ""    # texto exibido no menu
    sufixo = ""  # usado no nome do arquivo gerado

    def aplicar(self, imagem):
        original = imagem.copiar()
        resultado = self._processar(original.convert("RGB"))
        if original.mode == "RGBA":
            resultado = resultado.convert("RGBA")
            resultado.putalpha(original.getchannel("A"))
        return resultado

    @abstractmethod
    def _processar(self, rgb: Image.Image) -> Image.Image:
        pass


class FiltroEscalaCinza(Filtro):
    nome = "Escala de Cinza"
    sufixo = "cinza"

    def _processar(self, rgb: Image.Image) -> Image.Image:
        return rgb.convert("L")


class FiltroPretoBranco(Filtro):
    nome = "Preto e Branco"
    sufixo = "preto_branco"

    def __init__(self, limiar=128):
        if not 0 <= limiar <= 255:
            raise ValueError("O limiar deve estar entre 0 e 255.")
        self._limiar = limiar

    def _processar(self, rgb: Image.Image) -> Image.Image:
        tabela = [255 if p >= self._limiar else 0 for p in range(256)]
        return rgb.convert("L").point(tabela)


class FiltroCartoon(Filtro):
    nome = "Cartoon"
    sufixo = "cartoon"

    def _processar(self, rgb: Image.Image) -> Image.Image:
        suave = rgb.filter(ImageFilter.MedianFilter(5))
        cores = ImageOps.posterize(suave.filter(ImageFilter.SMOOTH_MORE), 3)
        bordas = _detectar_bordas(suave)
        tabela = [255 if p > 40 else 0 for p in range(256)]
        mascara = bordas.point(tabela)
        preto = Image.new("RGB", rgb.size, "black")
        cores.paste(preto, (0, 0), mask=mascara)
        return cores


class FiltroNegativo(Filtro):
    nome = "Foto Negativa"
    sufixo = "negativo"

    def _processar(self, rgb: Image.Image) -> Image.Image:
        return ImageOps.invert(rgb)


class FiltroContorno(Filtro):
    nome = "Contorno"
    sufixo = "contorno"

    def _processar(self, rgb: Image.Image) -> Image.Image:
        return ImageOps.invert(_detectar_bordas(rgb))


class FiltroBlurred(Filtro):
    nome = "Blurred (Desfoque)"
    sufixo = "blurred"

    def __init__(self, raio=5):
        if raio <= 0:
            raise ValueError("O raio deve ser positivo.")
        self._raio = raio

    def _processar(self, rgb: Image.Image) -> Image.Image:
        return rgb.filter(ImageFilter.GaussianBlur(self._raio))


def _detectar_bordas(rgb: Image.Image) -> Image.Image:
    bordas = rgb.convert("L").filter(ImageFilter.FIND_EDGES)
    largura, altura = bordas.size
    if largura > 2 and altura > 2:
        bordas = ImageOps.expand(
            bordas.crop((1, 1, largura - 1, altura - 1)), border=1, fill=0
        )
    return bordas