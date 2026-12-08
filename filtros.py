#biblioteca de classes abstratas
from abc import ABC, abstractmethod
#biblioteca de imagens
from PIL import Image, ImageFilter, ImageOps


class Filtro(ABC):
    #criação de variaveis para apresentar o filtro no menu e salvar o nome do arquivo a ser gerado
    nome = ""    # texto exibido no menu
    sufixo = ""  # usado no nome do arquivo gerado

    def aplicar(self, imagem):
        original = imagem.conteudo
        #Padronização da imagem em RGB
        resultado = self._processar(original.convert("RGB"))
        #Tratando a transparencia das imagens para que ela não seja afetada pelo filtro
        if original.mode == "RGBA":
            resultado = resultado.convert("RGBA")
            resultado.putalpha(original.getchannel("A"))
        return resultado

    @abstractmethod
    def _processar(self, rgb):
        pass

class FiltroEscalaCinza(Filtro):
    nome = "Escala de Cinza"
    sufixo = "cinza"
    #Conversão do RGB em uma média ponderada L (luminância) que definirá os tons de cinza
    def _processar(self, rgb):
        return rgb.convert("L")


class FiltroPretoBranco(Filtro):

    nome = "Preto e Branco"
    sufixo = "preto_branco"
    #Criação de um limiar no meio da escala RGB de 256 partes. Se for igual ou acima de 128 = branco, se for abaixo = preto
    def __init__(self, limiar=128):
        if not 0 <= limiar <= 255:
            raise ValueError("O limiar deve estar entre 0 e 255.")
        self._limiar = limiar
    #Verificação pixel a pixel dos tons de cinza e aplicação do limiar para decidir se o pixel irá se tornar branco ou preto
    def _processar(self, rgb):
        return rgb.convert("L").point(
            lambda p: 255 if p >= self._limiar else 0
        )


class FiltroCartoon(Filtro):

    nome = "Cartoon"
    sufixo = "cartoon"

    def _processar(self, rgb):
        #Usamos a mediana de uma área de 5x5 pixels ao redor do pixel alvo e com isso fazemos um apagamento de ruídos e texturas pequenas mas preservamos as bordas
        suave = rgb.filter(ImageFilter.MedianFilter(5))
        #Fazemos a suavização para deixar as cores mais uniformes e reduzimos cada canal de cor a 3 bits para criar manchas de cor sólidas com degraus visíveis
        cores = ImageOps.posterize(suave.filter(ImageFilter.SMOOTH_MORE), 3)
        #detecção de bordas
        bordas = _detectar_bordas(suave)
        #Usamos a ideia de limiar novamente para definirmos a intensidade da borda
        mascara = bordas.point(lambda p: 255 if p > 40 else 0)
        #Criação de uma nova imagem completamente preta
        preto = Image.new("RGB", rgb.size, "black")
        #Fazemos a sobreposição da imagem preta sobre o que está salvo em cores somente nos pixels onde a máscara é branca
        cores.paste(preto, (0, 0), mask=mascara)
        return cores


class FiltroNegativo(Filtro):
    nome = "Foto Negativa"
    sufixo = "negativo"
    #Para o filtro negativo só precisamos inverter o RGB
    def _processar(self, rgb):
        return ImageOps.invert(rgb)


class FiltroContorno(Filtro):

    nome = "Contorno"
    sufixo = "contorno"
    #Aqui nos fazemos a detecção de bordas para obtermos um mapa em tons de cinza, com bordas claras sobre um fundo preto. Depois invertemos o valor de cada pixel
    def _processar(self, rgb):
        return ImageOps.invert(_detectar_bordas(rgb))


class FiltroBlurred(Filtro):
    nome = "Blurred (Desfoque)"
    sufixo = "blurred"
    #Validação do raio como um valor positivo
    def __init__(self, raio=5):
        if raio <= 0:
            raise ValueError("O raio deve ser positivo.")
        self._raio = raio
    #Definimos um raio para efetuarmos o desfoque. Quanto maior o raio maior o desfoque
    def _processar(self, rgb):
        return rgb.filter(ImageFilter.GaussianBlur(self._raio))


def _detectar_bordas(rgb):
    #Conversão em tons de cinza e aplicação de filtro que compara um pixel com seus vizinhos. Se houver mudança abrupta de tons o resultado é alto e se não houver mudança abrupta o resultado é baixo
    bordas = rgb.convert("L").filter(ImageFilter.FIND_EDGES)
    #Como o filtro usado anteriormente compara os pixels vizinhos, quando ele chega no limite ele não tem com quem comparar, o que acaba gerando uma linha clara artificial ao redor da imagem. Para corrigir isso nós recortamos a moldura defeituosa em 1 pixel e depois adicionamos esse pixel de volta como pixel preto
    largura, altura = bordas.size
    if largura > 2 and altura > 2:
        bordas = ImageOps.expand(
            bordas.crop((1, 1, largura - 1, altura - 1)), border=1, fill=0
        )
    return bordas
