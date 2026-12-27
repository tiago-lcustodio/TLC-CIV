"""Editor bilateral de proposta diplomática; nada é transferido antes da confirmação."""
import pygame
import panel_ui as ui
import diplomatic_trade as dt


def abrir(jogo,outro):
    jogo.dip_negociar=True
    jogo.dip_termos=[{'ouro':0,'mapa':False,'tecnologia':None,'recurso':None,'quantidade':0} for _ in range(2)]
    jogo.dip_msg=''


def termos(raw):
    return {'ouro':raw['ouro'],'mapa':raw['mapa'],
            'tecnologias':[raw['tecnologia']] if raw['tecnologia'] else [],
            'recursos':{raw['recurso']:raw['quantidade']} if raw['recurso'] and raw['quantidade'] else {}}


def opcoes(jogo,a,b,campo):
    if campo=='tecnologia': return [None,*dt.tecnologias_transferiveis(a,b,jogo)]
    return [None,*sorted(r for r,q in a.recursos_estrategicos.items() if q>0)]


def alterar(jogo,a,b,valor):
    i,campo,d=valor
    origem,destino=(a,b) if i==0 else (b,a)
    t=jogo.dip_termos[i]
    if campo=='ouro': t[campo]=max(0,min(max(0,origem.ouro),t[campo]+d*5))
    elif campo=='mapa': t[campo]=not t[campo]
    elif campo=='quantidade':
        t[campo]=max(0,min(origem.recursos_estrategicos.get(t['recurso'],0),t[campo]+d))
    else:
        lista=opcoes(jogo,origem,destino,campo)
        indice=lista.index(t[campo]) if t[campo] in lista else 0
        t[campo]=lista[(indice+d)%len(lista)]
        if campo=='recurso': t['quantidade']=int(t[campo] is not None)
    jogo.dip_msg=''


def desenhar(jogo,caixa,a,b,botao):
    x=caixa.x+20; util=caixa.width-40; y=caixa.y+60
    if caixa.width<500 or caixa.height<500:
        ui.texto(jogo,'Amplie a janela para editar a negociação.',x,y,util)
        botao(pygame.Rect(x,caixa.bottom-46,130,30),'Voltar','voltar_negociar')
        return
    cw=(util-12)//2
    for i,(origem,destino) in enumerate(((a,b),(b,a))):
        t=jogo.dip_termos[i]
        xx=x+i*(cw+12)
        ui.cartao(jogo,pygame.Rect(xx,y,cw,255),origem.cor)
        ui.texto(jogo,('VOCÊ OFERECE' if i==0 else b.civilizacao.upper()+' OFERECE'),xx+8,y+8,cw-16,jogo.fonte_negrito)
        ui.texto(jogo,f'Tesouro: {origem.ouro} ouro',xx+8,y+30,cw-16,cor=ui.SUAVE)
        linhas=[('ouro','Ouro',str(t['ouro'])),('mapa','Mapa','Sim' if t['mapa'] else 'Não'),
                ('tecnologia','Tecnologia',t['tecnologia'] or 'Nenhuma'),
                ('recurso','Recurso',t['recurso'] or 'Nenhum'),
                ('quantidade','Quantidade',str(t['quantidade']))]
        for k,(campo,rotulo,valor) in enumerate(linhas):
            yy=y+52+40*k
            ui.texto(jogo,rotulo,xx+8,yy,cw-16,cor=ui.SUAVE)
            botao(pygame.Rect(xx+8,yy+17,25,21),'‹','termo',(i,campo,-1))
            botao(pygame.Rect(xx+cw-33,yy+17,25,21),'›','termo',(i,campo,1))
            ui.texto(jogo,valor,xx+38,yy+19,cw-76)
    ta,tb=map(termos,jogo.dip_termos)
    ok,motivo=dt.avaliar_proposta(jogo,a,b,ta,tb)
    yy=y+265
    jogo.desenhar_texto_quebrado('Você: '+dt.descricao_termos(ta)+' | Eles: '+dt.descricao_termos(tb),
                    jogo.fonte_pequena,ui.TEXTO,x,yy,util,0,yy+35)
    jogo.desenhar_texto_quebrado(jogo.dip_msg or motivo,jogo.fonte_pequena,ui.POSITIVO if ok else ui.ALERTA,
                    x,yy+39,util,0,caixa.bottom-50)
    botao(pygame.Rect(x,caixa.bottom-46,130,30),'Voltar','voltar_negociar')
    botao(pygame.Rect(x+142,caixa.bottom-46,util-142,30),'Confirmar proposta','confirmar_troca',ativo=ok)
