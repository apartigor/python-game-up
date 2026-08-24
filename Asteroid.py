import math
import random

import pygame

from ElementoJogo import ElementoJogo, clarear, escurecer, misturar

VIDAS_ASTEROIDE = 3
VELOCIDADE_MINIMA = 2
VELOCIDADE_MAXIMA = 5
ALTURA_MINIMA_SURGIMENTO = -150
ALTURA_MAXIMA_SURGIMENTO = -50

CORES_DANO = [
    (140, 140, 150),
    (215, 130, 45),
    (205, 55, 45)
]

QUANTIDADE_VERTICES = 11
IRREGULARIDADE = 0.35
QUANTIDADE_CRATERAS = 4
ROTACAO_MAXIMA = 2.5
FRAMES_IMPACTO = 4
FRAMES_EXPLOSAO = 16
COR_FLASH = (255, 255, 255)
COR_EXPLOSAO_INICIO = (255, 235, 130)
COR_EXPLOSAO_FIM = (190, 45, 25)


class Asteroid(ElementoJogo):
    def __init__(self, largura_tela, altura_tela, velocidade=5, cor=CORES_DANO[0]):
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
        self.centro_explosao = self.rect.center
        self.iniciar_status()

    def sortear_formato(self):
        """Sorteia o polígono irregular e as crateras da rocha."""
        self.fatores_raio = []

        for _ in range(QUANTIDADE_VERTICES):
            self.fatores_raio.append(
                random.uniform(1 - IRREGULARIDADE, 1 + IRREGULARIDADE)
            )

        self.crateras = []

        for _ in range(QUANTIDADE_CRATERAS):
            angulo = random.uniform(0, 2 * math.pi)
            distancia = random.uniform(0.15, 0.50)
            tamanho = random.uniform(0.11, 0.20)
            self.crateras.append((angulo, distancia, tamanho))

    def iniciar_status(self):
        """Sorteia nova posição acima da tela, velocidade, formato e reseta o dano."""
        self.rect.x = random.randint(0, self.largura_tela - self.rect.width)
        self.rect.y = random.randint(ALTURA_MINIMA_SURGIMENTO, ALTURA_MAXIMA_SURGIMENTO)
        self.velocidade = random.randint(VELOCIDADE_MINIMA, VELOCIDADE_MAXIMA)
        self.vidas = VIDAS_ASTEROIDE

        self.cor = CORES_DANO[0]
        self.angulo = random.uniform(0, 360)
        self.velocidade_rotacao = random.uniform(-ROTACAO_MAXIMA, ROTACAO_MAXIMA)
        self.sortear_formato()

        self.timer_impacto = 0
        self.timer_explosao = 0

    def atingir(self):
        """Aplica o dano de um tiro. Retorna True quando o asteroide é destruído."""
        self.vidas -= 1

        if self.vidas <= 0:
            centro = self.rect.center
            self.iniciar_status()

            self.centro_explosao = centro
            self.timer_explosao = FRAMES_EXPLOSAO
            return True

        estagio = min(VIDAS_ASTEROIDE - self.vidas, len(CORES_DANO) - 1)
        self.cor = CORES_DANO[estagio]
        self.timer_impacto = FRAMES_IMPACTO
        return False

    def mover(self):
        self.rect.y += self.velocidade
        self.angulo += self.velocidade_rotacao

        if self.timer_impacto > 0:
            self.timer_impacto -= 1

        if self.timer_explosao > 0:
            self.timer_explosao -= 1

        # Reinicia no topo caso passe reto pelo fundo da tela
        if self.rect.top > self.altura_tela:
            self.iniciar_status()

    def calcular_pontos(self, centro, raio):
        """Converte os fatores sorteados nos vértices do polígono já rotacionado."""
        pontos = []
        passo = 2 * math.pi / len(self.fatores_raio)

        for indice, fator in enumerate(self.fatores_raio):
            angulo = math.radians(self.angulo) + passo * indice
            pontos.append((
                centro[0] + math.cos(angulo) * raio * fator,
                centro[1] + math.sin(angulo) * raio * fator
            ))

        return pontos

    def desenhar_crateras(self, tela, cor_base):
        """Desenha as crateras acompanhando a rotação do asteroide."""
        centro = self.rect.center
        cor_buraco = escurecer(cor_base, 0.55)
        cor_borda = clarear(cor_base, 0.30)

        for angulo_base, distancia, tamanho in self.crateras:
            angulo = angulo_base + math.radians(self.angulo)
            posicao = (
                int(centro[0] + math.cos(angulo) * self.raio * distancia),
                int(centro[1] + math.sin(angulo) * self.raio * distancia)
            )
            raio_cratera = max(2, int(self.raio * tamanho))

            pygame.draw.circle(tela, cor_borda, (posicao[0] - 1, posicao[1] - 1), raio_cratera)
            pygame.draw.circle(tela, cor_buraco, posicao, raio_cratera)

    def desenhar_explosao(self, tela):
        """Desenha o núcleo, a onda de choque e os estilhaços da destruição."""
        progresso = 1 - self.timer_explosao / FRAMES_EXPLOSAO
        cor = misturar(COR_EXPLOSAO_INICIO, COR_EXPLOSAO_FIM, progresso)
        centro = self.centro_explosao

        for indice in range(8):
            angulo = math.radians(indice * 45 + 20)
            distancia = self.raio * (0.8 + 2.2 * progresso)
            posicao = (
                int(centro[0] + math.cos(angulo) * distancia),
                int(centro[1] + math.sin(angulo) * distancia)
            )
            pygame.draw.circle(tela, COR_EXPLOSAO_INICIO, posicao,
                               max(1, int(5 * (1 - progresso))))

        raio_onda = int(self.raio * (0.6 + 1.6 * progresso))
        pygame.draw.circle(tela, cor, centro, raio_onda,
                           width=max(1, int(7 * (1 - progresso))))

        raio_nucleo = int(self.raio * 0.9 * (1 - progresso))
        if raio_nucleo > 0:
            pygame.draw.circle(tela, cor, centro, raio_nucleo)
            pygame.draw.circle(tela, clarear(COR_EXPLOSAO_INICIO, 0.5), centro,
                               max(1, int(raio_nucleo * 0.55)))

    def desenhar(self, tela):
        # Polimorfismo: o asteroide é um polígono irregular que gira, com crateras
        # e cor conforme o dano acumulado.
        if self.timer_explosao > 0:
            self.desenhar_explosao(tela)

        # Pisca em branco no frame do impacto
        cor_atual = COR_FLASH if self.timer_impacto > 0 else self.cor
        pontos = self.calcular_pontos(self.rect.center, self.raio)

        pygame.draw.polygon(tela, escurecer(cor_atual, 0.45), pontos)
        pygame.draw.polygon(tela, cor_atual, self.calcular_pontos(
            (self.rect.centerx - 1, self.rect.centery - 2), self.raio * 0.90))

        self.desenhar_crateras(tela, cor_atual)
        pygame.draw.polygon(tela, escurecer(cor_atual, 0.35), pontos, width=2)
