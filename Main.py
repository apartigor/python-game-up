import pygame
from Nave import Nave
from Asteroid import Asteroid
from Hud import Hud

LARGURA_TELA = 800
ALTURA_TELA = 600
FPS = 60
QUANTIDADE_ASTEROIDES = 4
VIDAS_INICIAIS = 3
COR_FUNDO = (15, 15, 25)
OPCAO_RETOMAR = "RETOMAR"
OPCAO_SAIR = "SAIR DO JOGO"
OPCOES_PAUSA = [OPCAO_RETOMAR, OPCAO_SAIR]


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
        self.opcao_pausa = 0

        # Elementos do jogo
        self.hud = Hud(self.largura, self.altura)
        self.nave = Nave(self.largura, self.altura)
        self.asteroides = []

        for _ in range(QUANTIDADE_ASTEROIDES):
            self.asteroides.append(Asteroid(self.largura, self.altura))

    def reiniciar(self):
        self.pontos = 0
        self.vidas = VIDAS_INICIAIS
        self.estado = "jogando"
        self.nave = Nave(self.largura, self.altura)
        self.hud.reiniciar()

        for asteroide in self.asteroides:
            asteroide.iniciar_status()

    def pausar(self):
        self.estado = "pausado"
        self.opcao_pausa = 0
        self.nave.vel_x = 0

    def confirmar_pausa(self):
        if OPCOES_PAUSA[self.opcao_pausa] == OPCAO_SAIR:
            self.rodando = False
        else:
            self.estado = "jogando"

    def processar_evento_pausa(self, evento):
        if evento.type != pygame.KEYDOWN:
            return

        if evento.key == pygame.K_ESCAPE:
            self.estado = "jogando"
        elif evento.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a):
            self.opcao_pausa = (self.opcao_pausa - 1) % len(OPCOES_PAUSA)
        elif evento.key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d):
            self.opcao_pausa = (self.opcao_pausa + 1) % len(OPCOES_PAUSA)
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.confirmar_pausa()

    def processar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False

            match self.estado:
                case "jogando":
                    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                        self.pausar()
                    else:
                        self.nave.processar_evento(evento)
                case "pausado":
                    self.processar_evento_pausa(evento)
                case "game_over":
                    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_r:
                        self.reiniciar()

    def checar_colisoes(self):
        for asteroide in self.asteroides:
            for tiro in self.nave.tiros[:]:
                if tiro.colliderect(asteroide.rect):
                    self.nave.tiros.remove(tiro)

                    if asteroide.atingir():
                        self.pontos += self.hud.registrar_destruicao(asteroide.centro_explosao)

                    break

            if self.nave.rect.colliderect(asteroide.rect):
                asteroide.iniciar_status()
                self.vidas -= 1
                self.hud.registrar_dano()

                if self.vidas <= 0:
                    self.estado = "game_over"

    def atualizar(self):
        if self.estado == "pausado":
            return

        self.hud.atualizar(self.pontos)

        if self.estado != "jogando":
            return

        self.nave.atualizar()

        for asteroide in self.asteroides:
            asteroide.mover()

        self.checar_colisoes()

    def desenhar(self):
        self.tela.fill(COR_FUNDO)
        self.nave.desenhar(self.tela)

        for asteroide in self.asteroides:
            asteroide.desenhar(self.tela)

        self.hud.desenhar(self.tela, self.vidas, VIDAS_INICIAIS)

        if self.estado == "pausado":
            self.hud.desenhar_pausa(self.tela, OPCOES_PAUSA, self.opcao_pausa)
        elif self.estado == "game_over":
            self.hud.desenhar_game_over(self.tela, self.pontos)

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