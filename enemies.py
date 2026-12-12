import math
import pygame
from entidade import Entidade
from settings import TEMPO_TROCA_DANCA
import visual

QUADROS_DANCA = 17
ESCALA_DANCA = 0.5
_quadros_danca = None


def quadros_danca():
    global _quadros_danca
    if _quadros_danca is None:
        quadros = []
        for i in range(QUADROS_DANCA):
            img = visual.carregar_sprite_escala(f"esqueleto_danca/danca_{i:02d}.png", ESCALA_DANCA)
            if img is None:
                quadros = []
                break
            quadros.append((img, pygame.transform.flip(img, True, False)))
        _quadros_danca = quadros
    return _quadros_danca

RAIO_LOOP = 40
PERIODO_LOOP = 1400


class Inimigo(Entidade):

    def __init__(self, x, y, largura, altura, sprite=None, tamanho_sprite=None):
        super().__init__(x, y, largura, altura, sprite, tamanho_sprite)
        self.vivo = True
        self.dancando = False

    def atualizar(self, solidos):
        pass 


class Esqueleto(Inimigo):
    def __init__(self, x, y):
        super().__init__(x, y, 32, 44, "esqueleto.png", (54, 56))
        self.direcao = -1
        self._defasagem = int(x) // 40

    def bateu_parede(self):        
        self.direcao *= -1

    def atualizar(self, solidos):
        if self.dancando:
            self.vel_x = 0
            self.aplicar_gravidade(0.8, 14)
            self.mover(solidos)
            return
        self.vel_x = self.direcao * 1.2
        self.olhando_direita = self.direcao > 0
        self.aplicar_gravidade(0.8, 14)
        self.mover(solidos)
        if self.no_chao:           
            frente_x = self.rect.right + 1 if self.direcao > 0 else self.rect.left - 3
            ponto = pygame.Rect(frente_x, self.rect.bottom + 2, 2, 2)
            if ponto.collidelist(solidos) == -1:
                self.direcao *= -1

    def desenhar(self, tela, cam_x, t):
        quadros = quadros_danca() if self.dancando else []
        if not quadros:
            super().desenhar(tela, cam_x, t)
            return
        passo = t // TEMPO_TROCA_DANCA + self._defasagem
        normal, virado = quadros[passo % len(quadros)]
        imagem = virado if passo % 2 else normal
        r = self.rect.move(-cam_x, 0)
        tela.blit(imagem, imagem.get_rect(midbottom=r.midbottom))

    def desenhar_formas(self, tela, r, t):
        visual.desenhar_esqueleto(tela, r, t)


class Morcego(Inimigo):
    def __init__(self, x, y):
        super().__init__(x, y, 36, 24, "morcego.png", (48, 40))
        self.x_inicial = x
        self.y_inicial = y
        self.direcao = 1
        self._danca_t0 = None
        self._danca_cx = 0.0
        self._danca_cy = 0.0
        self.angulo_danca = 0.0

    def atualizar(self, solidos):
        if self.dancando:
            agora = pygame.time.get_ticks()
            if self._danca_t0 is None:
                self._danca_t0 = agora
                self._danca_cx, self._danca_cy = self.x, self.y
            self.angulo_danca = (agora - self._danca_t0) / PERIODO_LOOP * 2 * math.pi
            self.x = self._danca_cx + RAIO_LOOP * math.sin(self.angulo_danca)
            self.y = self._danca_cy - RAIO_LOOP + RAIO_LOOP * math.cos(self.angulo_danca)
            self.rect.x = round(self.x)
            self.rect.y = round(self.y)
            return
        if self._danca_t0 is not None:
            self._danca_t0 = None
            self.x = self._danca_cx
            self.angulo_danca = 0.0
        self.x += self.direcao * 2
        if abs(self.x - self.x_inicial) > 120:
            self.direcao *= -1
        self.olhando_direita = self.direcao > 0
        self.y = self.y_inicial + math.sin(pygame.time.get_ticks() / 300) * 25
        self.rect.x = round(self.x)
        self.rect.y = round(self.y)

    def desenhar(self, tela, cam_x, t):
        if not (self.dancando and self.sprite and self._danca_t0 is not None):
            super().desenhar(tela, cam_x, t)
            return
        r = self.rect.move(-cam_x, 0)
        imagem = self.sprite if self.olhando_direita else visual.virar(self.sprite)
        graus = math.degrees(self.angulo_danca) % 360
        imagem = pygame.transform.rotate(imagem, graus)
        tela.blit(imagem, imagem.get_rect(center=(r.centerx, r.bottom - self.sprite.get_height() // 2)))

    def desenhar_formas(self, tela, r, t):
        visual.desenhar_morcego(tela, r, t)
