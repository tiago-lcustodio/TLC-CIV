"""Conselho consultivo manual e apresentação automática de início de turno."""
import pygame
import advisors
import advisor_art
import panel_ui as ui


def abrir(jogo,area='administracao',automatico=False):
    jogo.modal='conselheiros'; jogo.menu_aberto=None
    jogo.cons_area=area if area in advisors.AREAS else 'administracao'
    jogo.cons_acoes=[]; jogo.cons_automatico=automatico
    jogo._conselho_auto_pendente=False
    if automatico:
        escolhido=getattr(jogo,'_conselho_auto_escolhido',None)
        if escolhido: jogo.cons_area=escolhido[1]
        dica=next((d for d in advisors.dicas(jogo,jogo.cons_area)
                   if not escolhido or d['texto']==escolhido[2]),None)
        if dica: advisors.marcar_lido(jogo,dica['id'])


def desenhar(jogo):
    w=min(900,jogo.largura_tela-30); h=min(630,jogo.altura_tela-30)
    r=pygame.Rect((jogo.largura_tela-w)//2,(jogo.altura_tela-h)//2,w,h)
    cor=ui.painel(jogo,r,'status'); x=r.x+18; util=w-36
    jogo.cons_acoes=[]
    def botao(rect,t,acao,valor=None,ativo=True,destaque=False):
        ui.botao(jogo,rect,t,ativo,destaque,'status')
        if ativo:jogo.cons_acoes.append((rect,acao,valor))
    ui.texto(jogo,'Conselho da civilização',x,r.y+12,util-210,jogo.fonte_grande,cor)
    botao(pygame.Rect(r.right-195,r.y+12,140,28),'Dicas: '+('Ligadas' if jogo.conselheiros_auto else 'Desligadas'),'auto')
    botao(pygame.Rect(r.right-45,r.y+12,30,28),'X','fechar')
    if w<560 or h<430:
        ui.texto(jogo,'Amplie a janela para consultar os conselheiros.',x,r.y+68,util); return
    areas=list(advisors.AREAS)
    aw=util//len(areas)
    for i,area in enumerate(areas):
        botao(pygame.Rect(x+i*aw,r.y+57,aw-4,31),advisors.AREAS[area]['nome'],'area',area,destaque=area==jogo.cons_area)
    d=advisors.AREAS[jogo.cons_area]
    jogo.tela.blit(advisor_art.retrato(jogo.cons_area,(120,154)),(x,r.y+111))
    ui.texto(jogo,d['pessoa'],x,r.y+276,120,jogo.fonte_negrito,d['cor'])
    ui.texto(jogo,'Conselheira' if d['genero']=='F' else 'Conselheiro',x,r.y+297,120,cor=ui.SUAVE)
    dicas=advisors.dicas(jogo,jogo.cons_area)
    yy=r.y+111; dx=x+140; largura=util-140
    for dica in dicas[:5]:
        altura=72
        ui.cartao(jogo,pygame.Rect(dx,yy,largura,altura),d['cor'] if dica['prioridade']>=70 else None)
        rotulo='Prioridade' if dica['prioridade']>=90 else 'Atenção' if dica['prioridade']>=70 else 'Orientação'
        ui.texto(jogo,rotulo,dx+12,yy+8,largura-24,jogo.fonte_negrito,d['cor'])
        jogo.desenhar_texto_quebrado(dica['texto'],jogo.fonte_pequena,ui.TEXTO,dx+12,yy+29,largura-24,2,yy+66)
        lida=dica['id'] in jogo.conselhos_lidos
        botao(pygame.Rect(dx+largura-92,yy+7,80,22),'Lida' if lida else 'Marcar lida','lida',dica['id'],ativo=not lida)
        yy+=80
        if yy+72>r.bottom-34:break
    if jogo.cons_automatico:
        ui.texto(jogo,'Resumo automático do início deste turno.',x,r.bottom-29,util,cor=ui.SUAVE)


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:jogo.modal=None; return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1:return
    for rect,acao,valor in jogo.cons_acoes:
        if not rect.collidepoint(e.pos):continue
        if acao=='fechar':jogo.modal=None
        elif acao=='area':jogo.cons_area=valor; jogo.cons_automatico=False
        elif acao=='auto':
            jogo.conselheiros_auto=not jogo.conselheiros_auto
            jogo.configuracao['conselheiros_auto']=jogo.conselheiros_auto
        elif acao=='lida': advisors.marcar_lido(jogo,valor)
        return
