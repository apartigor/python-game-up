import random
import pygame
from ElementoJogo import ElementoJogo

VIDAS_ASTEROIDE = 1
VELOCIDADE_MINIMA = 2
VELOCIDADE_MAXIMA = 5
ALTURA_MINIMA_SURGIMENTO = -150
ALTURA_MAXIMA_SURGIMENTO = -50


class Asteroid(ElementoJogo):
    def __init__(self, largura_tela, altura_tela, velocidade=5, cor=(200, 50, 50)):
        self.largura_tela = largura_tela
        self.altura_tela = altura_tela
        self.raio = 20

        super().__init__(
            x=0,
            y=0,
            largura=self.raio * 2,
            altura=self.raio * 2,
            cor=cor,
            velocidade=velocidade
        )
        self.iniciar_status()

    def iniciar_status(self):
        """Sorteia uma nova posição acima da tela e a velocidade de queda."""
        self.rect.x = random.randint(0, self.largura_tela - self.rect.width)
        self.rect.y = random.randint(ALTURA_MINIMA_SURGIMENTO, ALTURA_MAXIMA_SURGIMENTO)
        self.velocidade = random.randint(VELOCIDADE_MINIMA, VELOCIDADE_MAXIMA)
        self.vidas = VIDAS_ASTEROIDE

    def atingir(self):
        """Aplica o dano de um tiro. Retorna True quando o asteroide é destruído."""
        self.vidas -= 1

        if self.vidas <= 0:
            self.iniciar_status()
            return True

        return False

    def mover(self):
        self.rect.y += self.velocidade

        # Reinicia no topo caso passe reto pelo fundo da tela
        if self.rect.top > self.altura_tela:
            self.iniciar_status()

    def desenhar(self, tela):
        # Polimorfismo: desenha o asteroide como círculo
        pygame.draw.circle(tela, self.cor, self.rect.center, self.raio)
