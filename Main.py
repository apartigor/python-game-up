import pygame
from Nave import Nave
from Asteroid import Asteroid

LARGURA_TELA = 800
ALTURA_TELA = 600
FPS = 60
QUANTIDADE_ASTEROIDES = 4
VIDAS_INICIAIS = 3
COR_FUNDO = (15, 15, 25)
COR_TEXTO = (240, 240, 240)
COR_GAME_OVER = (255, 80, 80)


class Jogo:
    def __init__(self, largura=LARGURA_TELA, altura=ALTURA_TELA):
        pygame.init()
        self.largura = largura
        self.altura = altura
        self.tela = pygame.display.set_mode((self.largura, self.altura))
        pygame.display.set_caption("Space Shooter")

        self.clock = pygame.time.Clock()
        self.fps = FPS
        self.rodando = True
        self.pontos = 0
        self.vidas = VIDAS_INICIAIS
        self.estado = "jogando"

        self.fonte = pygame.font.SysFont("arial", 22)
        self.fonte_titulo = pygame.font.SysFont("arial", 48, True)

        # Elementos do jogo
        self.nave = Nave(self.largura, self.altura)
        self.asteroides = []

        for _ in range(QUANTIDADE_ASTEROIDES):
            self.asteroides.append(Asteroid(self.largura, self.altura))

    def reiniciar(self):
        self.pontos = 0
        self.vidas = VIDAS_INICIAIS
        self.estado = "jogando"
        self.nave = Nave(self.largura, self.altura)

        for asteroide in self.asteroides:
            asteroide.iniciar_status()

    def processar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False

            match self.estado:
                case "jogando":
                    self.nave.processar_evento(evento)
                case "game_over":
                    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_r:
                        self.reiniciar()

    def checar_colisoes(self):
        for asteroide in self.asteroides:
            for tiro in self.nave.tiros[:]:
                if tiro.colliderect(asteroide.rect):
                    self.nave.tiros.remove(tiro)

                    if asteroide.atingir():
                        self.pontos += 1

                    break

            if self.nave.rect.colliderect(asteroide.rect):
                asteroide.iniciar_status()
                self.vidas -= 1

                if self.vidas <= 0:
                    self.estado = "game_over"

    def atualizar(self):
        if self.estado != "jogando":
            return

        self.nave.atualizar()

        for asteroide in self.asteroides:
            asteroide.mover()

        self.checar_colisoes()

    def desenhar_painel(self):
        painel = self.fonte.render(f"Pontos: {self.pontos}    Vidas: {self.vidas}", True, COR_TEXTO)
        self.tela.blit(painel, (10, 10))

    def desenhar_game_over(self):
        titulo = self.fonte_titulo.render("GAME OVER", True, COR_GAME_OVER)
        aviso = self.fonte.render("Pressione R para jogar novamente", True, COR_TEXTO)

        self.tela.blit(titulo, (self.largura // 2 - titulo.get_width() // 2, self.altura // 2 - 50))
        self.tela.blit(aviso, (self.largura // 2 - aviso.get_width() // 2, self.altura // 2 + 20))

    def desenhar(self):
        self.tela.fill(COR_FUNDO)
        self.nave.desenhar(self.tela)

        for asteroide in self.asteroides:
            asteroide.desenhar(self.tela)

        self.desenhar_painel()

        if self.estado == "game_over":
            self.desenhar_game_over()

        pygame.display.flip()

    def executar(self):
        while self.rodando:
            self.clock.tick(self.fps)
            self.processar_eventos()
            self.atualizar()
            self.desenhar()

        pygame.quit()


if __name__ == "__main__":
    jogo = Jogo()
    jogo.executar()