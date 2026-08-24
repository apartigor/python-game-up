import pygame

from ElementoJogo import escurecer, misturar
from Nave import COR_NAVE

TAMANHO_FONTE = 9
TAMANHO_FONTE_TITULO = 13
ESCALA_PIXEL = 3

MARGEM = 12
ALTURA_PAINEL = 102
LARGURA_PAINEL_PONTOS = 207
LARGURA_ICONE_VIDA = 27

COR_PAINEL = (24, 26, 44)
COR_BORDA = (70, 80, 130)
COR_ROTULO = (120, 135, 180)
COR_PONTOS = (255, 226, 96)
COR_FLASH = (255, 255, 255)
COR_RECORDE = (150, 220, 255)
COR_VIDA_VAZIA = (60, 64, 88)
COR_GAME_OVER = (255, 80, 80)
COR_PULSO_FRACO = escurecer(COR_PONTOS, 0.65)

# Combo
FRAMES_COMBO = 150
DESTRUICOES_POR_NIVEL = 3
MULTIPLICADOR_MAXIMO = 5
CORES_COMBO = [
    (120, 230, 140),
    (255, 226, 96),
    (255, 150, 50),
    (255, 80, 90),
    (230, 120, 255)
]

FRAMES_FLUTUANTE = 45
VELOCIDADE_FLUTUANTE = 1.3
FRAMES_DANO = 12
FRAMES_AVISO_RECORDE = 300
DURACAO_PULSO = 60


class Hud:
    """Mostra a pontuacao, as vidas, o recorde e as telas de pausa e fim de jogo."""

    def __init__(self, largura_tela, altura_tela):
        self.largura_tela = largura_tela
        self.altura_tela = altura_tela

        self.fonte = pygame.font.SysFont("consolas", TAMANHO_FONTE, bold=True)
        self.fonte_titulo = pygame.font.SysFont("consolas", TAMANHO_FONTE_TITULO, bold=True)

        self.recorde = 0
        self.reiniciar()

    def reiniciar(self):
        """Zera os efeitos, mas mantem o recorde da sessao."""
        self.pontos = 0
        self.flutuantes = []
        self.combo = 0
        self.timer_combo = 0
        self.timer_recorde = 0
        self.timer_dano = 0
        self.frame = 0
        self.recorde_anterior = self.recorde

    def texto_pixel(self, mensagem, cor, titulo=False):
        """Renderiza sem antialias e amplia 3x para dar o aspecto pixelado."""
        if titulo:
            imagem = self.fonte_titulo.render(mensagem, False, cor)
        else:
            imagem = self.fonte.render(mensagem, False, cor)

        return pygame.transform.scale(
            imagem,
            (imagem.get_width() * ESCALA_PIXEL, imagem.get_height() * ESCALA_PIXEL)
        )

    def multiplicador(self):
        """Valor atual do combo, de 1x ate 5x."""
        if self.timer_combo <= 0:
            return 1

        return min(1 + self.combo // DESTRUICOES_POR_NIVEL, MULTIPLICADOR_MAXIMO)

    def cor_combo(self):
        return CORES_COMBO[self.multiplicador() - 1]

    def registrar_destruicao(self, posicao):
        """Avisa o HUD que um asteroide explodiu e devolve os pontos ganhos."""
        ganho = self.multiplicador()
        cor = self.cor_combo()

        if self.timer_combo > 0:
            self.combo += 1
        else:
            self.combo = 1

        self.timer_combo = FRAMES_COMBO

        self.flutuantes.append({
            "texto": "+" + str(ganho),
            "x": posicao[0],
            "y": posicao[1],
            "timer": FRAMES_FLUTUANTE,
            "cor": cor
        })

        return ganho

    def registrar_dano(self):
        """Colisao com a nave: derruba o combo e pisca o painel de vermelho."""
        self.combo = 0
        self.timer_combo = 0
        self.timer_dano = FRAMES_DANO

    def bateu_recorde(self):
        """Indica se a partida atual ja superou o recorde anterior da sessao."""
        return self.recorde_anterior > 0 and self.recorde > self.recorde_anterior

    def cor_pulso(self):
        """Sobe e desce a cor dentro de um ciclo fixo, formando um pulso suave."""
        metade = DURACAO_PULSO // 2
        ciclo = self.frame % DURACAO_PULSO

        if ciclo > metade:
            ciclo = DURACAO_PULSO - ciclo

        return misturar(COR_PULSO_FRACO, COR_FLASH, ciclo / metade)

    def atualizar(self, pontos):
        self.frame += 1
        self.pontos = pontos

        if self.timer_combo > 0:
            self.timer_combo -= 1

        if self.timer_recorde > 0:
            self.timer_recorde -= 1

        if self.timer_dano > 0:
            self.timer_dano -= 1

        for flutuante in self.flutuantes[:]:
            flutuante["y"] -= VELOCIDADE_FLUTUANTE
            flutuante["timer"] -= 1

            if flutuante["timer"] <= 0:
                self.flutuantes.remove(flutuante)

        if pontos > self.recorde:
            if self.recorde_anterior > 0 and self.recorde == self.recorde_anterior:
                self.timer_recorde = FRAMES_AVISO_RECORDE

            self.recorde = pontos

    def desenhar_centralizado(self, tela, imagem, centro_x, y):
        """Desenha uma imagem de texto centralizada na horizontal."""
        tela.blit(imagem, (centro_x - imagem.get_width() // 2, y))

    def desenhar_moldura(self, tela, rect, cor_borda):
        """Caixa escura com borda grossa."""
        pygame.draw.rect(tela, COR_PAINEL, rect)
        pygame.draw.rect(tela, cor_borda, rect, width=ESCALA_PIXEL)

    def desenhar_icone_nave(self, tela, x, y, cor):
        """Miniatura da nave usada como icone de vida."""
        pygame.draw.polygon(tela, cor, [
            (x + 9, y),
            (x + 18, y + 18),
            (x + 11, y + 14),
            (x + 7, y + 14),
            (x, y + 18)
        ])

    def desenhar_painel(self, tela):
        rect = pygame.Rect(MARGEM, MARGEM, LARGURA_PAINEL_PONTOS, ALTURA_PAINEL)

        if self.timer_dano > 0:
            self.desenhar_moldura(tela, rect, COR_GAME_OVER)
        else:
            self.desenhar_moldura(tela, rect, COR_BORDA)

        rotulo = self.texto_pixel("PONTOS", COR_ROTULO)
        tela.blit(rotulo, (rect.x + MARGEM, rect.y + 9))

        numero = self.texto_pixel("%06d" % self.pontos, COR_PONTOS, titulo=True)
        self.desenhar_centralizado(tela, numero, rect.centerx, rect.y + 48)

    def desenhar_vidas(self, tela, vidas, total):
        rect = pygame.Rect(0, 0, LARGURA_ICONE_VIDA * total + MARGEM * 2, ALTURA_PAINEL)
        rect.topright = (self.largura_tela - MARGEM, MARGEM)
        self.desenhar_moldura(tela, rect, COR_BORDA)

        rotulo = self.texto_pixel("VIDAS", COR_ROTULO)
        self.desenhar_centralizado(tela, rotulo, rect.centerx, rect.y + 9)

        # Ultima vida pisca para avisar o perigo
        piscando = vidas == 1 and (self.frame // 15) % 2 == 0
        base_x = rect.centerx - (LARGURA_ICONE_VIDA * total) // 2
        base_y = rect.centery + 6

        for indice in range(total):
            if indice >= vidas:
                cor = COR_VIDA_VAZIA
            elif piscando:
                cor = COR_FLASH
            else:
                cor = COR_NAVE

            self.desenhar_icone_nave(tela, base_x + LARGURA_ICONE_VIDA * indice, base_y, cor)

    def desenhar_recorde(self, tela):
        if self.timer_recorde > 0:
            texto = self.texto_pixel("NOVO RECORDE!", self.cor_pulso())
        else:
            texto = self.texto_pixel("RECORDE %06d" % self.recorde, COR_RECORDE)

        self.desenhar_centralizado(tela, texto, self.largura_tela // 2, MARGEM + 33)

    def desenhar_combo(self, tela):
        if self.timer_combo <= 0 or self.multiplicador() < 2:
            return

        cor = self.cor_combo()
        centro_x = self.largura_tela // 2
        topo = MARGEM + ALTURA_PAINEL + 9

        texto = self.texto_pixel("COMBO X%d" % self.multiplicador(), cor)
        self.desenhar_centralizado(tela, texto, centro_x, topo)

        # Barra que esvazia mostrando quanto falta para o combo expirar
        largura = 120
        y = topo + texto.get_height() + 3

        pygame.draw.rect(tela, escurecer(cor, 0.30), (centro_x - largura // 2, y, largura, 6))
        pygame.draw.rect(tela, cor, (centro_x - largura // 2, y,
                                     largura * self.timer_combo // FRAMES_COMBO, 6))

    def desenhar_flutuantes(self, tela):
        for flutuante in self.flutuantes:
            texto = self.texto_pixel(flutuante["texto"], flutuante["cor"], titulo=True)
            texto.set_alpha(255 * flutuante["timer"] // FRAMES_FLUTUANTE)
            self.desenhar_centralizado(tela, texto, flutuante["x"], flutuante["y"])

    def desenhar(self, tela, vidas, total_vidas):
        self.desenhar_flutuantes(tela)
        self.desenhar_painel(tela)
        self.desenhar_vidas(tela, vidas, total_vidas)
        self.desenhar_recorde(tela)
        self.desenhar_combo(tela)

    def desenhar_pausa(self, tela, opcoes, selecionada):
        """Escurece a partida e mostra o menu com a opcao atual destacada."""
        veu = pygame.Surface((self.largura_tela, self.altura_tela))
        veu.set_alpha(160)
        veu.fill((0, 0, 0))
        tela.blit(veu, (0, 0))

        rect = pygame.Rect(0, 0, 300, 192)
        rect.center = (self.largura_tela // 2, self.altura_tela // 2)
        self.desenhar_moldura(tela, rect, COR_BORDA)

        titulo = self.texto_pixel("PAUSA", COR_PONTOS, titulo=True)
        self.desenhar_centralizado(tela, titulo, rect.centerx, rect.y + 24)

        for indice, opcao in enumerate(opcoes):
            if indice == selecionada:
                texto = self.texto_pixel("> %s <" % opcao, COR_PONTOS)
            else:
                texto = self.texto_pixel(opcao, COR_ROTULO)

            self.desenhar_centralizado(tela, texto, rect.centerx, rect.y + 96 + indice * 36)

    def desenhar_game_over(self, tela, pontos):
        rect = pygame.Rect(0, 0, 276, 186)
        rect.center = (self.largura_tela // 2, self.altura_tela // 2)
        self.desenhar_moldura(tela, rect, COR_GAME_OVER)

        if self.bateu_recorde():
            aviso = self.texto_pixel("NOVO RECORDE!", self.cor_pulso())
        else:
            aviso = self.texto_pixel("RECORDE %06d" % self.recorde, COR_RECORDE)

        titulo = self.texto_pixel("GAME OVER", COR_GAME_OVER, titulo=True)
        marcador = self.texto_pixel("PONTOS %06d" % pontos, COR_PONTOS)
        dica = self.texto_pixel("PRESSIONE R", COR_ROTULO)

        self.desenhar_centralizado(tela, titulo, rect.centerx, rect.y + 24)
        self.desenhar_centralizado(tela, marcador, rect.centerx, rect.y + 78)
        self.desenhar_centralizado(tela, aviso, rect.centerx, rect.y + 108)
        self.desenhar_centralizado(tela, dica, rect.centerx, rect.y + 150)
