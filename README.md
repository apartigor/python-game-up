# Space Shooter

Trabalho de Tópicos Especiais em Software — Prof. Rhafael Freitas da Costa.
Jogo feito em Python com a biblioteca Pygame.

## Como rodar

1. Criar o ambiente virtual:

```
python3 -m venv .venv
```

2. Ativar o ambiente virtual:

```
source .venv/bin/activate     (mac)
.venv\Scripts\activate        (Windows)
```

3. Instalar as dependências:

```
pip install -r requirements.txt
```

4. Rodar o jogo:

```
python Main.py
```

## Controles

- Setas ou `A` / `D`: move a nave
- `Espaço`: atira
- `Esc`: pausa
- `R`: reinicia a partida depois do game over

## Arquivos

- `Main.py`: laço principal, colisões e estados do jogo
- `Nave.py`: nave do jogador, movimento e tiros
- `Asteroid.py`: asteroides, sorteio da posição e dano
- `ElementoJogo.py`: classe base dos elementos e funções de cor
- `Hud.py`: placar, vidas e telas de pausa e de fim de jogo
