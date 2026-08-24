import pygame


def escurecer(cor, fator=0.6):
    """Retorna uma versão mais escura da cor recebida."""
    nova_cor = []

    for indice in range(3):
        nova_cor.append(int(cor[indice] * fator))

    return tuple(nova_cor)


def clarear(cor, fator=0.4):
    """Retorna uma versão mais clara da cor recebida."""
    nova_cor = []

    for indice in range(3):
        canal = cor[indice]
        nova_cor.append(int(canal + (255 - canal) * fator))

    return tuple(nova_cor)


def misturar(cor_a, cor_b, proporcao):
    """Interpola duas cores (proporção 0.0 = cor_a, 1.0 = cor_b)."""
    if proporcao < 0:
        proporcao = 0
    elif proporcao > 1:
        proporcao = 1

    nova_cor = []

    for indice in range(3):
        canal_a = cor_a[indice]
        canal_b = cor_b[indice]
        nova_cor.append(int(canal_a + (canal_b - canal_a) * proporcao))

    return tuple(nova_cor)


class ElementoJogo:
    """Classe base para todos os objetos do jogo."""
    def __init__(self, x, y, largura, altura, cor=(255, 255, 255), velocidade=5):
        self.rect = pygame.Rect(x, y, largura, altura)
        self.cor = cor
        self.velocidade = velocidade

    def mover(self):
        """Método de movimentação a ser sobrescrito ou estendido pelas subclasses."""
        pass

    def desenhar(self, tela):
        """Desenho padrão (retângulo) caso a subclasse não sobrescreva."""
        pygame.draw.rect(tela, self.cor, self.rect)
