from io import BytesIO
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
from PIL import Image, UnidentifiedImageError


class DownloadError(Exception):
    """Erro ocorrido durante o download ou a validação da imagem."""


class Download:
    """Baixa imagens públicas e salva localmente arquivos JPEG ou PNG."""

    EXTENSOES_POR_FORMATO = {
        "JPEG": ".jpg",
        "PNG": ".png",
    }

    def __init__(self, timeout=30):
        self.timeout = timeout

    def baixar(self, url, pasta="."):
        """
        Baixa e valida uma imagem JPEG ou PNG.

        Args:
            url: URL pública da imagem.
            pasta: diretório onde o arquivo será salvo.

        Returns:
            Caminho (Path) do arquivo salvo.

        Raises:
            DownloadError: se a URL, o download ou a imagem forem inválidos.
        """
        partes_url = urlparse(url)

        if partes_url.scheme not in ("http", "https") or not partes_url.netloc:
            raise DownloadError("Informe uma URL válida, iniciada por http:// ou https://.")

        try:
            resposta = requests.get(url, timeout=self.timeout)
            resposta.raise_for_status()
            conteudo = resposta.content

            if not conteudo:
                raise DownloadError("O endereço não retornou nenhum conteúdo.")

            # O Pillow verifica o formato real do arquivo, não apenas a extensão da URL.
            with Image.open(BytesIO(conteudo)) as imagem:
                formato = imagem.format

                if formato not in self.EXTENSOES_POR_FORMATO:
                    raise DownloadError(
                        "Formato não aceito. A imagem precisa ser JPEG ou PNG."
                    )

                imagem.verify()

            diretorio = Path(pasta)
            diretorio.mkdir(parents=True, exist_ok=True)

            # Usa o nome da URL, sem permitir que partes de caminho virem diretórios.
            nome_url = unquote(Path(partes_url.path.replace("\\", "/")).name)
            nome_base = Path(nome_url).stem if nome_url else "imagem"

            if not nome_base or nome_base in (".", ".."):
                nome_base = "imagem"

            extensao = self.EXTENSOES_POR_FORMATO[formato]
            destino = diretorio / f"{nome_base}{extensao}"

            # Evita sobrescrever arquivos existentes.
            contador = 1
            while destino.exists():
                destino = diretorio / f"{nome_base}_{contador}{extensao}"
                contador += 1

            destino.write_bytes(conteudo)
            return destino

        except DownloadError:
            raise
        except requests.RequestException as erro:
            raise DownloadError(f"Não foi possível baixar a imagem: {erro}") from erro
        except (UnidentifiedImageError, OSError, ValueError) as erro:
            raise DownloadError(
                f"O arquivo baixado não é uma imagem JPEG ou PNG válida: {erro}"
            ) from erro
