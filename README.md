# Plataforma 2D com Pygame Zero

Este projeto é um jogo **Plataformer 2D** desenvolvido em **Python** utilizando a biblioteca **Pygame Zero**, inspirado em jogos clássicos de aventura. Ele implementa mecânicas de movimento, combate, coleta de itens, interação com elementos do cenário e um menu inicial com controle de áudio.

---

## 🎮 Funcionalidades implementadas

- **Menu principal com botões interativos**:
  - **Start** para iniciar o jogo
  - **Exit** para sair do jogo
  - Controle de som (**mute/unmute** para músicas e efeitos)
- **Sistema de HUD** (vidas e diamantes coletados)
- **Cenários criados com Tiled** (mapas carregados via CSV)
- **Sistema de física simples**:
  - Gravidade
  - Pulo
  - Colisão com plataformas
- **Mecânicas de combate**:
  - Ataque corpo a corpo
  - Dano ao jogador por inimigos ou armadilhas
  - Invulnerabilidade temporária após dano
- **Elementos interativos**:
  - Trampolins (aumentam o salto)
  - Alavancas que abrem portas
  - Coleta de diamantes
- **Sistema de fim de jogo**:
  - Tela de Game Over
  - Tela de Vitória
- **Efeitos de som e música de fundo**:
  - Música específica para menu, fase, vitória e derrota
  - Efeitos para ações (pulo, ataque, dano, coleta, trampolim, alavancas)
- **Efeitos visuais**:
  - Animações diversas para jogador e inimigos
  - Efeito de tremor de tela ao receber dano

*Todos os sprites e mapa editados ou criados à mão.

---

## 🛠️ Tecnologias utilizadas

- **Python 3.9+**
- **Pygame Zero**
- **Pygame**
- **Tiled** (para criação dos mapas)
- **Sprites personalizados** (personagens, inimigos, HUD)
- **Áudio**: efeitos sonoros e músicas integradas via Pygame Zero

---

## 🎯 Objetivo do jogo
O jogador deve **coletar todos os diamantes** espalhados pelo mapa e **alcançar a porta de saída**, que será desbloqueada ao interagir com as alavancas. É necessário evitar inimigos e armadilhas, utilizando pulo e ataques para sobreviver.

---
