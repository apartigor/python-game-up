import pygame


def escurecer(cor, fator=0.6):
    """Retorna uma versão mais escura da cor recebida."""
    return tuple(max(0, min(255, int(canal * fator))) for canal in cor[:3])


def clarear(cor, fator=0.4):
    """Retorna uma versão mais clara da cor recebida."""
    return tuple(max(0, min(255, int(canal + (255 - canal) * fator))) for canal in cor[:3])


def misturar(cor_a, cor_b, proporcao):
    """Interpola duas cores (proporcao 0.0 = cor_a, 1.0 = cor_b)."""
    proporcao = max(0.0, min(1.0, proporcao))
    return tuple(
        int(a + (b - a) * proporcao)
        for a, b in zip(cor_a[:3], cor_b[:3])
    )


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
