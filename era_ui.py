"""Apresentação vetorial da passagem histórica para uma nova era."""
import pygame


SUBTITULOS={
    'Medieval':'Castelos, guildas e novas ordens transformam o mundo.',
    'Renascentista':'Arte, ciência e navegação ampliam os horizontes.',
    'Industrial':'Máquinas, fábricas e ferrovias aceleram a civilização.',
    'Contemporânea':'Tecnologia e conexões globais inauguram um novo tempo.',
}


def abrir(jogo,era,tecnologia=None):
    jogo.modal='nova_era'; jogo.nova_era={'era':era,'tecnologia':tecnologia}


def desenhar(jogo):
    era=jogo.nova_era['era']; w=min(760,jogo.largura_tela-30); h=min(490,jogo.altura_tela-30)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    sombra=pygame.Surface(jogo.tela.get_size(),pygame.SRCALPHA); sombra.fill((4,7,11,190)); jogo.tela.blit(sombra,(0,0))
    pygame.draw.rect(jogo.tela,(35,40,48),r,border_radius=12)
    pygame.draw.rect(jogo.tela,(213,174,92),r,2,border_radius=12)
    arte=pygame.Rect(r.x+22,r.y+22,r.width-44,210)
    pygame.draw.rect(jogo.tela,(30,55,72),arte,border_radius=8)
    # Horizonte e arquitetura mudam de perfil sem depender de imagens externas.
    pygame.draw.circle(jogo.tela,(225,177,83),(arte.centerx,arte.bottom-24),76)
    pygame.draw.rect(jogo.tela,(43,48,52),(arte.x,arte.bottom-48,arte.width,48))
    base=arte.bottom-48
    if era=='Medieval':
        pygame.draw.rect(jogo.tela,(68,67,66),(arte.centerx-100,base-85,200,85))
        for x in (arte.centerx-112,arte.centerx+72):
            pygame.draw.rect(jogo.tela,(78,76,73),(x,base-125,40,125))
            for dx in (0,14,28):pygame.draw.rect(jogo.tela,(78,76,73),(x+dx,base-136,10,18))
    elif era=='Renascentista':
        pygame.draw.rect(jogo.tela,(84,68,58),(arte.centerx-120,base-70,240,70))
        pygame.draw.ellipse(jogo.tela,(126,88,62),(arte.centerx-55,base-130,110,100))
        for x in range(arte.centerx-105,arte.centerx+106,35):pygame.draw.rect(jogo.tela,(215,180,122),(x,base-58,16,45))
    elif era=='Industrial':
        for x,hh in ((-120,80),(-45,115),(30,90),(100,135)):pygame.draw.rect(jogo.tela,(59,57,58),(arte.centerx+x,base-hh,55,hh))
        for x in (arte.centerx-80,arte.centerx+85):pygame.draw.rect(jogo.tela,(51,48,49),(x,base-165,24,165))
    else:
        for x,hh in ((-150,85),(-95,140),(-30,105),(35,175),(100,120)):pygame.draw.rect(jogo.tela,(42,51,61),(arte.centerx+x,base-hh,48,hh))
        pygame.draw.line(jogo.tela,(101,184,211),(arte.centerx+59,base-175),(arte.centerx+59,base-215),3)
    titulo=jogo.fonte_grande.render('UMA NOVA ERA SE INICIA',True,(239,205,130))
    jogo.tela.blit(titulo,titulo.get_rect(center=(r.centerx,r.y+258)))
    nome=jogo.fonte_grande.render(f'Você entrou na Era {era}',True,(244,242,232))
    jogo.tela.blit(nome,nome.get_rect(center=(r.centerx,r.y+302)))
    subt=jogo.fonte.render(SUBTITULOS.get(era,'Sua civilização alcançou um novo período histórico.'),True,(196,207,216))
    jogo.tela.blit(subt,subt.get_rect(center=(r.centerx,r.y+342)))
    if jogo.nova_era.get('tecnologia'):
        t=jogo.fonte_pequena.render('Marco tecnológico: '+jogo.nova_era['tecnologia'],True,(174,185,195))
        jogo.tela.blit(t,t.get_rect(center=(r.centerx,r.y+374)))
    jogo.rect_fechar_era=pygame.Rect(r.centerx-90,r.bottom-58,180,34); jogo.botao(jogo.rect_fechar_era,'CONTINUAR',True,(83,104,73))


def tratar_evento(jogo,e):
    fechar=(e.type==pygame.KEYDOWN and e.key in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_ESCAPE)) or (
        e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and getattr(jogo,'rect_fechar_era',pygame.Rect(0,0,0,0)).collidepoint(e.pos))
    if fechar:
        jogo.modal=None; jogo.nova_era=None
        jogo._abrir_proxima_saudacao(); jogo._abrir_atividades_auto()
