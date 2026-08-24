import random

import pygame

from ElementoJogo import ElementoJogo, clarear, escurecer

LARGURA_TIRO = 4
ALTURA_TIRO = 12
VELOCIDADE_TIRO = 10
LIMITE_TIROS = 5
COR_NAVE = (225, 45, 55)
COR_ASA = (255, 190, 45)
COR_TIRO = (255, 255, 255)
COR_COCKPIT = (120, 220, 255)
COR_CANHAO = (200, 205, 215)
CORES_CHAMA = [(255, 240, 150), (255, 170, 40), (255, 90, 30)]


class Nave(ElementoJogo):
    def __init__(self, largura_tela, altura_tela, velocidade=6, cor=COR_NAVE):
        # Inicializa a classe base com posição inicial centralizada embaixo
        super().__init__(
            x=largura_tela // 2 - 20,
            y=altura_tela - 60,
            largura=40,
            altura=40,
            cor=cor,
            velocidade=velocidade
        )
        self.largura_tela = largura_tela
        self.altura_tela = altura_tela
        self.vel_x = 0
        self.tiros = []  # Lista que guardará os tiros ativos
        self.tamanho_chama = 0  # Altura atual do fogo do propulsor

    def processar_evento(self, evento):
        """Controla os eventos de teclado para movimentação e disparo."""
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_LEFT, pygame.K_a):
                self.vel_x = -self.velocidade
            elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                self.vel_x = self.velocidade
            elif evento.key == pygame.K_SPACE:
                self.atirar()

        elif evento.type == pygame.KEYUP:
            if evento.key in (pygame.K_LEFT, pygame.K_a) and self.vel_x < 0:
                self.vel_x = 0
            elif evento.key in (pygame.K_RIGHT, pygame.K_d) and self.vel_x > 0:
                self.vel_x = 0

    def mover(self):
        """Aplica o deslocamento horizontal e trava nas bordas da tela."""
        self.rect.x += self.vel_x

        if self.rect.left < 0:
            self.rect.left = 0
        elif self.rect.right > self.largura_tela:
            self.rect.right = self.largura_tela

    def atirar(self):
        """Cria um projétil na ponta da nave e guarda na lista de tiros ativos."""
        if len(self.tiros) >= LIMITE_TIROS:
            return

        tiro = pygame.Rect(
            self.rect.centerx - LARGURA_TIRO // 2,
            self.rect.top,
            LARGURA_TIRO,
            ALTURA_TIRO
        )
        self.tiros.append(tiro)

    def atualizar_tiros(self):
        """Sobe cada tiro e remove da lista os que saem pelo topo da tela."""
        for tiro in self.tiros[:]:
            tiro.y -= VELOCIDADE_TIRO

            if tiro.bottom < 0:
                self.tiros.remove(tiro)

    def atualizar_chama(self):
        """Sorteia o tamanho do fogo do propulsor para dar sensação de movimento."""
        base = 14 if self.vel_x else 8
        self.tamanho_chama = base + random.randint(-3, 3)

    def atualizar(self):
        self.mover()
        self.atualizar_tiros()
        self.atualizar_chama()

    def desenhar_propulsores(self, tela):
        """Desenha as duas turbinas traseiras com a chama animada."""
        largura = self.rect.width
        altura = self.rect.height

        for lado in (-1, 1):
            centro_x = self.rect.centerx + lado * largura * 0.11

            bocal = pygame.Rect(0, 0, largura * 0.15, altura * 0.16)
            bocal.midtop = (centro_x, self.rect.top + altura * 0.84)
            pygame.draw.rect(tela, COR_CANHAO, bocal, border_radius=2)
            pygame.draw.rect(tela, escurecer(COR_CANHAO, 0.5), bocal, width=1, border_radius=2)

            for indice, cor in enumerate(reversed(CORES_CHAMA)):
                escala = 1 - indice * 0.30
                pygame.draw.polygon(tela, cor, [
                    (centro_x - bocal.width * 0.45 * escala, bocal.bottom - 1),
                    (centro_x + bocal.width * 0.45 * escala, bocal.bottom - 1),
                    (centro_x, bocal.bottom + self.tamanho_chama * escala)
                ])

    def desenhar_asas(self, tela, cor_asa):
        """Desenha as asas enflechadas e os canhoes nas pontas."""
        topo = self.rect.top
        centro_x = self.rect.centerx
        largura = self.rect.width
        altura = self.rect.height

        for lado in (-1, 1):
            pygame.draw.polygon(tela, cor_asa, [
                (centro_x + lado * largura * 0.14, topo + altura * 0.42),
                (centro_x + lado * largura * 0.50, topo + altura * 0.78),
                (centro_x + lado * largura * 0.50, topo + altura * 0.96),
                (centro_x + lado * largura * 0.16, topo + altura * 0.86)
            ])

            canhao = pygame.Rect(0, 0, largura * 0.10, altura * 0.40)
            canhao.midtop = (centro_x + lado * largura * 0.43, topo + altura * 0.46)
            pygame.draw.rect(tela, COR_CANHAO, canhao, border_radius=2)
            pygame.draw.rect(tela, escurecer(COR_CANHAO, 0.5), canhao, width=1, border_radius=2)

            pygame.draw.rect(tela, CORES_CHAMA[1], (canhao.x, canhao.y, canhao.width, 3))

    def desenhar_tiros(self, tela):
        """Desenha cada projetil com um nucleo branco e um brilho ao redor."""
        for tiro in self.tiros:
            pygame.draw.rect(tela, escurecer(self.cor, 0.8), tiro.inflate(4, 4), border_radius=3)
            pygame.draw.rect(tela, COR_TIRO, tiro, border_radius=2)

    def desenhar(self, tela):
        # Polimorfismo: a nave e montada com varios poligonos (casco, asas,
        # canhoes, cabine e propulsores) em vez de um triangulo simples.
        topo = self.rect.top
        centro_x = self.rect.centerx
        largura = self.rect.width
        altura = self.rect.height

        cor_escura = escurecer(self.cor, 0.55)
        cor_clara = clarear(self.cor, 0.45)

        self.desenhar_propulsores(tela)
        self.desenhar_asas(tela, COR_ASA)

        # Casco principal
        casco = [
            (centro_x, topo),
            (centro_x + largura * 0.16, topo + altura * 0.42),
            (centro_x + largura * 0.20, topo + altura * 0.92),
            (centro_x - largura * 0.20, topo + altura * 0.92),
            (centro_x - largura * 0.16, topo + altura * 0.42)
        ]
        pygame.draw.polygon(tela, self.cor, casco)

        pygame.draw.polygon(tela, cor_clara, [
            (centro_x, topo + altura * 0.10),
            (centro_x - largura * 0.09, topo + altura * 0.48),
            (centro_x - largura * 0.09, topo + altura * 0.90),
            (centro_x - largura * 0.01, topo + altura * 0.90)
        ])
        pygame.draw.polygon(tela, cor_escura, casco, width=2)

        # Cabine 
        cabine = pygame.Rect(0, 0, largura * 0.26, altura * 0.32)
        cabine.center = (centro_x, topo + altura * 0.45)
        pygame.draw.ellipse(tela, escurecer(COR_COCKPIT, 0.5), cabine)
        pygame.draw.ellipse(tela, COR_COCKPIT, cabine.inflate(-largura * 0.06, -altura * 0.08))
        pygame.draw.ellipse(tela, clarear(COR_COCKPIT, 0.7),
                            cabine.inflate(-largura * 0.16, -altura * 0.22))

        self.desenhar_tiros(tela)
