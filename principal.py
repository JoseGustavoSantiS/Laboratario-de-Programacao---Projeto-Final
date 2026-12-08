import os
from urllib.parse import urlparse

from imagem import Imagem
from download import Download, DownloadError
from filtros import (
    FiltroEscalaCinza,
    FiltroPretoBranco,
    FiltroCartoon,
    FiltroNegativo,
    FiltroContorno,
    FiltroBlurred,
)

EXTENSOES_VALIDAS = (".jpg", ".jpeg", ".png")


class Principal:
    def __init__(self):
        self.imagem = None            # objeto Imagem atualmente selecionado
        self.download = Download()
        self.filtros = [
            FiltroEscalaCinza(),
            FiltroPretoBranco(),
            FiltroCartoon(),
            FiltroNegativo(),
            FiltroContorno(),
            FiltroBlurred(),
        ]
        self.geradas = []             # caminhos das imagens geradas na sessão
        self.ultima_listagem = []     # nomes mostrados na última listagem (opção 3)

    # ------------------------------------------------------------------ menu
    def exibir_menu(self):
        print("\n===== Manipulador de Imagens =====")
        if self.imagem is not None:
            print(f"Imagem atual: {self.imagem.caminho}")
        print("1. Informar o caminho da imagem")
        print("2. Escolher o filtro a ser aplicado")
        print("3. Listar arquivos de imagens do diretório corrente")
        print("4. Sair")

    def executar(self):
        while True:
            self.exibir_menu()
            try:
                opcao = input("Escolha uma opção: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nEncerrando...")
                break

            if opcao == "1":
                self.informar_caminho()
            elif opcao == "2":
                self.escolher_filtro()
            elif opcao == "3":
                self.listar_imagens()
            elif opcao == "4":
                print("Encerrando o programa. Até logo!")
                break
            else:
                print("Opção inválida. Digite 1, 2, 3 ou 4.")

    # -------------------------------------------------------------- opção 1
    @staticmethod
    def _eh_url(texto):
        """True se o texto parece uma URL http(s)."""
        partes = urlparse(texto)
        return partes.scheme in ("http", "https") and bool(partes.netloc)

    def informar_caminho(self):
        entrada = input(
            "Caminho local, URL da imagem ou número da lista (opção 3): "
        ).strip().strip('"').strip("'")

        if not entrada:
            print("Nenhum caminho informado.")
            return

        # Atalho: número escolhido na listagem da opção 3
        if entrada.isdigit() and self.ultima_listagem:
            posicao = int(entrada)
            if 1 <= posicao <= len(self.ultima_listagem):
                entrada = self.ultima_listagem[posicao - 1]
            else:
                print("Número fora da lista.")
                return

        if self._eh_url(entrada):
            try:
                print("Baixando imagem...")
                caminho = str(self.download.baixar(entrada))
                print(f"Imagem baixada e salva em: {caminho}")
            except (DownloadError, OSError, ValueError) as e:
                print(f"Não foi possível baixar a imagem: {e}")
                return
        else:
            caminho = entrada
            if not os.path.isfile(caminho):
                print("Arquivo não encontrado. Verifique o caminho informado.")
                return

        self._carregar(caminho)

    def _carregar(self, caminho):
        """Valida extensão e conteúdo e define a imagem atual."""
        if not caminho.lower().endswith(EXTENSOES_VALIDAS):
            print("Formato não suportado. Use arquivos .jpg, .jpeg ou .png.")
            return
        try:
            candidata = Imagem(caminho)
        except (OSError, ValueError) as e:
            print(f"O arquivo não é uma imagem válida: {e}")
            return
        self.imagem = candidata
        print(f"Imagem selecionada: {caminho}")

    # -------------------------------------------------------------- opção 2
    def _gerar_caminho_saida(self, sufixo):
        """Monta um nome de arquivo único no diretório atual para a imagem filtrada."""
        assert self.imagem is not None
        nome_base = os.path.splitext(self.imagem.nome)[0]
        extensao = self.imagem.extensao
        caminho_saida = f"{nome_base}_{sufixo}{extensao}"

        contador = 1
        while os.path.exists(caminho_saida):
            caminho_saida = f"{nome_base}_{sufixo}_{contador}{extensao}"
            contador += 1

        return caminho_saida

    def escolher_filtro(self):
        if self.imagem is None:
            print("Nenhuma imagem selecionada. Use a opção 1 primeiro.")
            return

        print("\nFiltros disponíveis:")
        for i, filtro in enumerate(self.filtros, 1):
            print(f"{i}. {filtro.nome}")
        print("0. Voltar")

        try:
            escolha = int(input("Escolha o filtro: ").strip())
        except ValueError:
            print("Digite apenas o número do filtro.")
            return

        if escolha == 0:
            return
        if not 1 <= escolha <= len(self.filtros):
            print("Filtro inexistente.")
            return

        filtro = self.filtros[escolha - 1]
        try:
            resultado = filtro.aplicar(self.imagem)
            caminho_saida = self._gerar_caminho_saida(filtro.sufixo)
            caminho_saida = self.imagem.salvar(resultado, caminho_saida)
        except (OSError, ValueError) as e:
            print(f"Erro ao aplicar o filtro: {e}")
            return

        self.geradas.append(caminho_saida)
        print(f"Filtro '{filtro.nome}' aplicado. Imagem salva em: {caminho_saida}")
        self.listar_geradas()

    def listar_geradas(self):
        """Mostra as imagens geradas nesta sessão."""
        print("\nImagens geradas nesta sessão:")
        for i, caminho in enumerate(self.geradas, 1):
            print(f"{i}. {caminho}")

    # -------------------------------------------------------------- opção 3
    def listar_imagens(self):
        try:
            arquivos = sorted(
                f for f in os.listdir(".")
                if os.path.isfile(f) and f.lower().endswith(EXTENSOES_VALIDAS)
            )
        except OSError as e:
            print(f"Erro ao ler o diretório: {e}")
            return

        self.ultima_listagem = arquivos
        if not arquivos:
            print("Nenhuma imagem .jpg/.png encontrada no diretório atual.")
            return

        print("\nImagens no diretório atual:")
        for i, nome in enumerate(arquivos, 1):
            print(f"{i}. {nome}")
        print("(Para usar uma delas, escolha a opção 1 e digite o número.)")


if __name__ == "__main__":
    Principal().executar()