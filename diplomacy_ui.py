"""Interface paginada de contatos e acordos."""
import pygame
import panel_ui as ui
import leaders
import leader_art
import diplomacy
import city_states
import diplomatic_offers as ofertas
import diplomatic_trade
import agendas
import strategy
import negotiation_ui
from players import Jogador


def abrir(jogo):
    jogo.dip_pagina=0
    jogo.dip_foco=None
    jogo.dip_msg=''
    jogo.dip_confirmar=False
    jogo.dip_estado=False
    jogo.dip_integrar=False
    jogo.dip_acoes=[]
    jogo.dip_caixa=False
    jogo.dip_proposta=None
    jogo.dip_negociar=False
    jogo.dip_pactos=False


def abrir_propostas(jogo,id=None):
    jogo.modal='diplomacia'
    jogo.menu_aberto=None
    abrir(jogo)
    jogo.dip_caixa=True
    jogo.dip_proposta=id


def desenhar(jogo):
    largura=min(860,jogo.largura_tela-40)
    altura=min(620,jogo.altura_tela-40)
    caixa=pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    destaque=ui.painel(jogo,caixa,'diplomacia')
    j=jogo.jogador_humano
    x=caixa.x+20
    util=caixa.width-40
    jogo.dip_acoes=[]
    def txt(s,y,fonte=None,cor=(225,225,225),limite=None):
        jogo.desenhar_texto_quebrado(s,fonte or jogo.fonte_pequena,cor,x,y,util if limite is None else limite,0,y+27)
    def botao(rect,label,acao,valor=None,ativo=True):
        ui.botao(jogo,rect,label,ativo,tema='diplomacia')
        if ativo: jogo.dip_acoes.append((rect,acao,valor))
    txt('Diplomacia',caixa.y+15,jogo.fonte_grande,(245,235,190),util-55)
    botao(pygame.Rect(caixa.right-48,caixa.y+12,30,30),'X','fechar')
    if jogo.dip_caixa:
        desenhar_propostas(jogo,caixa,botao)
        return
    outro=jogo.jogador_por_uid(jogo.dip_foco) if jogo.dip_foco else None
    if outro and diplomacy.conhecidos(j,outro):
        if getattr(jogo,'dip_negociar',False):
            negotiation_ui.desenhar(jogo,caixa,j,outro,botao)
            return
        if getattr(jogo,'dip_pactos',False):
            desenhar_pactos(jogo,caixa,j,outro,botao)
            return
        if altura<560 or largura<340:
            txt('Amplie a janela para negociar.',caixa.y+70)
            botao(pygame.Rect(x,caixa.bottom-47,120,30),'Voltar','voltar')
            return
        if jogo.dip_estado and outro.tipo=='cidade_estado':
            if altura<525 or largura<420:
                txt('Amplie a janela para consultar os vínculos.',caixa.y+70)
                botao(pygame.Rect(x,caixa.bottom-47,120,30),'Voltar','voltar_estado')
                return
            desenhar_estado(jogo,caixa,j,outro,botao)
            return
        ui.cartao(jogo,pygame.Rect(x-4,caixa.y+55,util+8,170),outro.cor)
        txt(outro.nome if outro.tipo=='cidade_estado' else outro.civilizacao,caixa.y+62,jogo.fonte_grande)
        txt(f'Líder: {outro.lider_nome or "—"}',caixa.y+99,limite=util-110)
        humor=outro.humor_com(j.uid)
        postura='feliz' if humor>=25 else 'brava' if humor<=-20 or diplomacy.em_guerra(j,outro) else 'neutra'
        if util>=440:
            jogo.tela.blit(leader_art.retrato(outro.civilizacao,outro.lider_nome or outro.nome,outro.lider_genero,(88,110),postura),(caixa.right-119,caixa.y+65))
        ui.texto(jogo,leaders.descricao(outro),x,caixa.y+118,util-125 if util>=440 else util,cor=ui.SUAVE)
        if outro.tipo=='civilizacao':
            ui.texto(jogo,'Agendas: '+agendas.resumo(outro),x,caixa.y+137,util-125 if util>=440 else util,cor=(220,198,150))
        else:
            ui.texto(jogo,agendas.resumo(outro),x,caixa.y+137,util-125 if util>=440 else util,cor=(220,198,150))
        txt(f'Relação conosco: {Jogador.texto_humor(humor)} ({humor:+d})',caixa.y+156,limite=util-125 if util>=440 else util)
        # Escala visual de relação, não probabilidade de aceitar acordos.
        if util>=480:
            ui.barra(jogo,pygame.Rect(x,caixa.y+176,min(145,util-140),6),humor+100,200,ui.POSITIVO if humor>=0 else ui.ALERTA)
        guerra=diplomacy.em_guerra(j,outro)
        txt(diplomacy.estado(j,outro),caixa.y+184,cor=(240,140,125) if guerra else (180,220,190))
        tregua=diplomacy.tregua_restante(jogo,j,outro)
        txt(f'Tesouro: {j.ouro} ouro | Trégua: {tregua} turno(s)' if tregua else f'Tesouro: {j.ouro} ouro',caixa.y+202,limite=util-125 if util>=440 else util)
        y=caixa.y+227
        if guerra:
            txt(f'Guerra há {diplomacy.duracao_guerra(jogo,j,outro)} turno(s).',y)
            botao(pygame.Rect(x,y+33,util,32),'Propor tratado de paz','paz',outro.uid)
            txt('Paz restaura fronteiras fechadas e impõe trégua de 10 turnos.',y+70)
        elif jogo.dip_confirmar:
            txt('Confirmar declaração? Acordos de fronteira serão cancelados.',y,cor=(240,150,130))
            botao(pygame.Rect(x,y+34,util,32),'Confirmar declaração de guerra','guerra',outro.uid)
            botao(pygame.Rect(x,y+73,util,32),'Cancelar','cancelar')
        else:
            detalhes=agendas.detalhes(outro)
            if detalhes:
                for detalhe in detalhes:
                    txt(detalhe,y,cor=(220,198,150)); y+=30
            txt('Objetivo: '+strategy.descricao(outro)+' | Sua agenda: '+agendas.agenda_jogador(j),y,cor=ui.SUAVE); y+=30
            ok,motivo=diplomacy.pode_presentear(jogo,j,outro)
            ativo=diplomacy.fronteiras_abertas(j,outro)
            pode,_=diplomacy.pode_declarar(jogo,j,outro)
            opcoes=[('Enviar presente (10 ouro)','presente',ok),
                    ('Encerrar fronteiras' if ativo else 'Propor fronteiras abertas','encerrar' if ativo else 'propor',True),
                    ('Negociar recursos, mapas e tecnologia','negociar',True),
                    ('Relações e alianças','pactos',True),
                    ('Declarar guerra','confirmar',pode)]
            cw=(util-8)//2
            for i,(rotulo,acao,habilitado) in enumerate(opcoes):
                botao(pygame.Rect(x+(i%2)*(cw+8),y+(i//2)*38,cw,32),rotulo,acao,outro.uid,habilitado)
            txt(jogo.dip_msg or (motivo if not ok else ''),y+119,cor=(245,210,150))
        if guerra or jogo.dip_confirmar: txt(jogo.dip_msg,y+112,cor=(245,210,150))
        botao(pygame.Rect(x,caixa.bottom-47,120,30),'Voltar','voltar')
        if outro.tipo=='cidade_estado' and outro.cidades:
            botao(pygame.Rect(x+128,caixa.bottom-47,util-128,30),'Influência e vínculos','estado',outro.uid)
        return
    n=len(ofertas.pendentes(jogo))
    botao(pygame.Rect(caixa.right-184,caixa.y+53,164,30),f'Propostas recebidas ({n})','caixa')
    txt('Povos encontrados',caixa.y+59,limite=util-172)
    contatos=jogo.contatos_diplomacia_humano()
    linhas=max(1,(altura-155)//61)
    ultima=max(0,(len(contatos)-1)//linhas)
    jogo.dip_pagina=min(ultima,max(0,jogo.dip_pagina))
    y=caixa.y+91
    for outro in contatos[jogo.dip_pagina*linhas:(jogo.dip_pagina+1)*linhas]:
        nome=outro.nome if outro.tipo=='cidade_estado' else outro.civilizacao
        humor=outro.humor_com(j.uid)
        ui.cartao(jogo,pygame.Rect(x-4,y-3,util+8,55),outro.cor)
        jogo.tela.blit(leader_art.retrato(outro.civilizacao,outro.lider_nome or outro.nome,outro.lider_genero,(34,43)),(x,y+1))
        ui.texto(jogo,nome,x+43,y,util-178,jogo.fonte_negrito)
        tipo=city_states.situacao(jogo,outro) if outro.tipo=='cidade_estado' else 'Civilização'
        if outro.tipo=='cidade_estado': tipo='Estado: '+tipo
        ui.texto(jogo,f'{tipo} | {Jogador.texto_humor(humor)} ({humor:+d}) | {diplomacy.estado(j,outro)}',x+43,y+23,util-178,cor=ui.ALERTA if diplomacy.em_guerra(j,outro) else ui.SUAVE)
        botao(pygame.Rect(caixa.right-132,y+5,110,30),'Conversar','foco',outro.uid)
        y+=61
    if not contatos: txt('Nenhum contato diplomático ainda.',y)
    by=caixa.bottom-45
    botao(pygame.Rect(x,by,50,28),'<','pagina',-1,jogo.dip_pagina>0)
    botao(pygame.Rect(caixa.right-70,by,50,28),'>','pagina',1,jogo.dip_pagina<ultima)
    surf=jogo.fonte_pequena.render(f'{jogo.dip_pagina+1}/{ultima+1}',True,(220,220,220))
    jogo.tela.blit(surf,surf.get_rect(center=(caixa.centerx,by+14)))


def tratar_evento(jogo,e):
    if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:
        if jogo.dip_caixa and jogo.dip_proposta: jogo.dip_proposta=None; jogo.dip_msg=''
        elif jogo.dip_caixa: jogo.dip_caixa=False; jogo.dip_pagina=0; jogo.dip_msg=''
        elif getattr(jogo,'dip_negociar',False): jogo.dip_negociar=False; jogo.dip_msg=''
        elif getattr(jogo,'dip_pactos',False): jogo.dip_pactos=False; jogo.dip_msg=''
        elif jogo.dip_integrar: jogo.dip_integrar=False
        elif jogo.dip_estado: jogo.dip_estado=False; jogo.dip_msg=''
        elif jogo.dip_confirmar: jogo.dip_confirmar=False
        elif jogo.dip_foco: jogo.dip_foco=None; jogo.dip_msg=''
        else: jogo.modal=None
        return
    if e.type==pygame.MOUSEWHEEL and not jogo.dip_foco:
        jogo.dip_pagina=max(0,jogo.dip_pagina-e.y)
        return
    if e.type!=pygame.MOUSEBUTTONDOWN or e.button!=1: return
    for rect,acao,valor in jogo.dip_acoes:
        if not rect.collidepoint(e.pos): continue
        if acao=='fechar': jogo.modal=None
        elif acao=='caixa':
            jogo.dip_caixa=True; jogo.dip_proposta=None; jogo.dip_pagina=0; jogo.dip_msg=''
        elif acao=='contatos':
            jogo.dip_caixa=False; jogo.dip_proposta=None; jogo.dip_pagina=0; jogo.dip_msg=''
        elif acao=='ver_proposta':
            jogo.dip_proposta=valor; jogo.dip_msg=''
        elif acao=='voltar_propostas':
            jogo.dip_proposta=None; jogo.dip_msg=''
        elif acao in ('aceitar_proposta','recusar_proposta'):
            ok,jogo.dip_msg=ofertas.responder(jogo,valor,acao=='aceitar_proposta')
            if ok or not ofertas.buscar(jogo,valor): jogo.dip_proposta=None; jogo.dip_pagina=0
        elif acao=='voltar': jogo.dip_foco=None; jogo.dip_msg=''; jogo.dip_confirmar=False; jogo.dip_estado=False; jogo.dip_integrar=False
        elif acao=='pagina': jogo.dip_pagina=max(0,jogo.dip_pagina+valor)
        elif acao=='foco': jogo.dip_foco=valor; jogo.dip_msg=''; jogo.dip_confirmar=False; jogo.dip_estado=False; jogo.dip_integrar=False
        elif acao=='estado': jogo.dip_estado=True; jogo.dip_msg=''; jogo.dip_integrar=False
        elif acao=='voltar_estado': jogo.dip_estado=False; jogo.dip_msg=''; jogo.dip_integrar=False
        elif acao=='confirmar_integracao': jogo.dip_integrar=True
        elif acao=='cancelar_integracao': jogo.dip_integrar=False
        elif acao in ('protecao','vassalagem','integracao','renunciar'):
            outro=jogo.jogador_por_uid(valor)
            if outro:
                if acao=='renunciar': ok,jogo.dip_msg=city_states.renunciar(jogo,jogo.jogador_humano,outro)
                else: ok,jogo.dip_msg=city_states.firmar(jogo,jogo.jogador_humano,outro,acao)
                if ok and acao=='integracao': jogo.dip_foco=None; jogo.dip_estado=False
            jogo.dip_integrar=False
        elif acao=='negociar': negotiation_ui.abrir(jogo,jogo.jogador_por_uid(valor))
        elif acao=='voltar_negociar': jogo.dip_negociar=False; jogo.dip_msg=''
        elif acao=='termo':
            negotiation_ui.alterar(jogo,jogo.jogador_humano,jogo.jogador_por_uid(jogo.dip_foco),valor)
        elif acao=='confirmar_troca':
            a=jogo.jogador_humano; b=jogo.jogador_por_uid(jogo.dip_foco)
            ok,jogo.dip_msg=diplomatic_trade.negociar(jogo,a,b,*map(negotiation_ui.termos,jogo.dip_termos),True)
            if ok: jogo.dip_negociar=False
        elif acao=='pactos': jogo.dip_pactos=True; jogo.dip_msg=''
        elif acao=='voltar_pactos': jogo.dip_pactos=False; jogo.dip_msg=''
        elif acao in ('alianca','romper_alianca'):
            outro=jogo.jogador_por_uid(valor)
            fn=diplomacy.firmar_alianca if acao=='alianca' else diplomacy.romper_alianca
            _,jogo.dip_msg=fn(jogo,jogo.jogador_humano,outro)
        elif acao=='confirmar': jogo.dip_confirmar=True; jogo.dip_msg=''
        elif acao=='cancelar': jogo.dip_confirmar=False
        elif acao in ('trocar_mapas','comprar_tecnologia','comprar_recurso'):
            outro=jogo.jogador_por_uid(valor)
            fn={'trocar_mapas':diplomatic_trade.trocar_mapas,
                'comprar_tecnologia':diplomatic_trade.comprar_tecnologia,
                'comprar_recurso':diplomatic_trade.comprar_recurso}[acao]
            _,jogo.dip_msg=fn(jogo,jogo.jogador_humano,outro)
        else:
            outro=jogo.jogador_por_uid(valor)
            fn={'presente':diplomacy.presentear,'propor':diplomacy.propor_fronteiras,'encerrar':diplomacy.encerrar_fronteiras,'guerra':diplomacy.declarar_guerra,'paz':diplomacy.propor_paz}[acao]
            _,jogo.dip_msg=fn(jogo,jogo.jogador_humano,outro)
            jogo.dip_confirmar=False
        return


def desenhar_pactos(jogo,caixa,j,b,botao):
    x=caixa.x+20; util=caixa.width-40; y=caixa.y+58
    ui.texto(jogo,'Relações com '+b.civilizacao,x,y,util,jogo.fonte_negrito)
    ui.texto(jogo,f'Atitude deles: {b.humor_com(j.uid):+d} | Nossa: {j.humor_com(b.uid):+d}',x,y+27,util)
    razoes=diplomacy.razoes_relacao(jogo,b,j)
    ui.texto(jogo,'Fatores de atitude (a cada 5 turnos):',x,y+56,util,cor=ui.SUAVE)
    yy=y+82
    for nome,v in razoes.items():
        ui.texto(jogo,f'{nome}: {v:+d}',x,yy,util,cor=ui.POSITIVO if v>0 else ui.ALERTA); yy+=21
    if not razoes: ui.texto(jogo,'Nenhum fator ativo neste momento.',x,yy,util); yy+=21
    yy+=12
    jogo.desenhar_texto_quebrado('Aliança defensiva: ambos assumem compromisso automático de defender o aliado contra declaração de guerra de terceiro. Não obriga a participar de guerras ofensivas. Tréguas e alianças incompatíveis impedem intervenção.',
                    jogo.fonte_pequena,ui.TEXTO,x,yy,util,0,caixa.bottom-115)
    ok,motivo=diplomacy.verificar_alianca(jogo,j,b)
    ativo=diplomacy.aliados(j,b)
    ui.texto(jogo,jogo.dip_msg or ('Aliança ativa' if ativo else motivo or 'Elegível: confiança mútua e paz.'),x,caixa.bottom-105,util,cor=ui.SUAVE)
    botao(pygame.Rect(x,caixa.bottom-82,util,29),'Encerrar aliança' if ativo else 'Firmar aliança defensiva','romper_alianca' if ativo else 'alianca',b.uid,ativo or ok)
    botao(pygame.Rect(x,caixa.bottom-44,120,29),'Voltar','voltar_pactos')


def desenhar_estado(jogo,caixa,j,b,botao):
    x=caixa.x+20; util=caixa.width-40
    cor=ui.TEMAS['diplomacia']
    def txt(t,y,fonte=None,cor=ui.TEXTO):
        ui.texto(jogo,t,x,y,util,fonte,cor)
    txt(f'{b.nome} — {city_states.situacao(jogo,b)}',caixa.y+62,jogo.fonte_negrito)
    inf=city_states.influencia(j,b)
    txt(f'Influência: {inf}/100 | Relação: {b.humor_com(j.uid):+d}',caixa.y+86)
    ui.barra(jogo,pygame.Rect(x,caixa.y+109,util,8),inf,100,cor)
    txt('Fronteiras abertas e relação +10: +1/t; rota ativa: +1 adicional.',caixa.y+124,cor=ui.SUAVE)
    txt('Sem condições: -2/t; guerra zera. Vínculo exclusivo.',caixa.y+143,cor=ui.SUAVE)
    if b.pacto_estado:
        txt(f'Vínculo desde T{b.pacto_estado["desde"]} | {jogo.turno-b.pacto_estado["desde"]} turno(s)',caixa.y+163)
    y=caixa.y+188
    if jogo.dip_integrar:
        txt('Confirmar integração definitiva da cidade-estado?',y,jogo.fonte_negrito)
        txt('Cidades, território e unidades passam à civilização; sem saque.',y+24)
        ok,motivo=city_states.verificar(jogo,j,b,'integracao')
        botao(pygame.Rect(x,y+50,util,30),'Confirmar integração','integracao',b.uid,ok)
        botao(pygame.Rect(x,y+87,util,30),'Cancelar','cancelar_integracao')
        if motivo: txt(motivo,y+125,cor=ui.ALERTA)
    else:
        for tipo,rotulo,efeito in [('protecao','Oferecer proteção','Defesa automática contra declarações de guerra de terceiros.'),
                                   ('vassalagem','Propor vassalagem','Autonomia preservada; tributo de até 2 ouro/turno.'),
                                   ('integracao','Propor integração','Requer Organização Cívica, adjacência e estabilidade.')]:
            ok,motivo=city_states.verificar(jogo,j,b,tipo)
            ui.cartao(jogo,pygame.Rect(x-4,y-2,util+8,64),cor if ok else None)
            inf_min,hum_min,t_min=city_states.REQUISITOS[tipo]
            requisitos=f'{inf_min} influência | +{hum_min} relação'+(f' | {t_min} turnos' if t_min else '')
            botao(pygame.Rect(x+4,y+3,util-8,26),rotulo,'confirmar_integracao' if tipo=='integracao' else tipo,b.uid,ok)
            ui.texto(jogo,requisitos,x+5,y+31,util-10,cor=ui.SUAVE)
            ui.texto(jogo,efeito if ok else motivo,x+5,y+46,util-10,cor=ui.SUAVE if ok else ui.ALERTA)
            y+=68
        if b.pacto_estado and b.pacto_estado['patrono']==j.uid:
            botao(pygame.Rect(x,y,util,27),'Renunciar ao vínculo (-20 influência)','renunciar',b.uid)
            y+=30
    if jogo.dip_msg:
        txt(jogo.dip_msg,caixa.bottom-74,cor=ui.OURO)
    botao(pygame.Rect(x,caixa.bottom-42,140,28),'Voltar','voltar_estado')


def desenhar_propostas(jogo,caixa,botao):
    x=caixa.x+20; util=caixa.width-40
    def txt(t,y,fonte=None,cor=ui.TEXTO,w=None):
        ui.texto(jogo,t,x,y,util if w is None else w,fonte,cor)
    def bloco(t,y,maxy,cor=ui.TEXTO):
        jogo.desenhar_texto_quebrado(t,jogo.fonte_pequena,cor,x,y,util,1,maxy)
    botao(pygame.Rect(x,caixa.y+55,115,28),'Contatos','contatos')
    if caixa.height<360 or caixa.width<350:
        txt('Amplie a janela para negociar.',caixa.y+90)
        return
    oferta=ofertas.buscar(jogo,jogo.dip_proposta) if jogo.dip_proposta else None
    if oferta and oferta in ofertas.pendentes(jogo):
        if caixa.height<410 or caixa.width<420:
            txt('Amplie a janela para examinar os termos.',caixa.y+108)
            botao(pygame.Rect(x,caixa.bottom-45,115,30),'Voltar','voltar_propostas')
            return
        a=ofertas.obter(jogo,oferta['origem'])
        titulo,termos=ofertas.TIPOS[oferta['tipo']]
        ui.cartao(jogo,pygame.Rect(x,caixa.y+94,util,90),a.cor)
        jogo.tela.blit(leader_art.retrato(a.civilizacao,a.lider_nome or a.nome,a.lider_genero,(56,72)),(x+8,caixa.y+102))
        ui.texto(jogo,ofertas.nome(a),x+76,caixa.y+103,util-88,jogo.fonte_negrito,a.cor)
        ui.texto(jogo,a.lider_nome or a.nome,x+76,caixa.y+125,util-88)
        ui.texto(jogo,f'Enviada T{oferta["turno"]} · responda até T{oferta["expira"]-1}',x+76,caixa.y+148,util-88,cor=ui.SUAVE)
        txt(titulo,caixa.y+191,jogo.fonte_negrito)
        bloco(termos,caixa.y+214,caixa.bottom-111)
        ok,motivo=ofertas.verificar(jogo,oferta)
        if motivo: txt(motivo,caixa.bottom-105,cor=ui.ALERTA)
        if jogo.dip_msg: txt(jogo.dip_msg,caixa.bottom-84,cor=ui.OURO)
        largura=(util-8)//2
        botao(pygame.Rect(x,caixa.bottom-65,largura,31),'Aceitar','aceitar_proposta',oferta['id'],ok)
        botao(pygame.Rect(x+largura+8,caixa.bottom-65,largura,31),'Recusar','recusar_proposta',oferta['id'])
        botao(pygame.Rect(x,caixa.bottom-29,util,24),'Decidir depois','voltar_propostas')
        return
    jogo.dip_proposta=None
    txt('Propostas recebidas · nenhuma decisão é automática.',caixa.y+94,jogo.fonte_negrito)
    registros=ofertas.pendentes(jogo)
    y=caixa.y+123
    linhas=max(1,(caixa.bottom-65-y)//72)
    jogo.dip_pagina,ultima,faixa=ui.pagina(len(registros),linhas,jogo.dip_pagina)
    for r in registros[faixa]:
        a=ofertas.obter(jogo,r['origem'])
        if not a: continue
        ui.cartao(jogo,pygame.Rect(x,y,util,65),a.cor)
        jogo.tela.blit(leader_art.retrato(a.civilizacao,a.lider_nome or a.nome,a.lider_genero,(40,51)),(x+6,y+7))
        ui.texto(jogo,f'{ofertas.nome(a)} · {ofertas.TIPOS[r["tipo"]][0]}',x+53,y+9,util-150,jogo.fonte_negrito)
        ok,motivo=ofertas.verificar(jogo,r)
        ui.texto(jogo,f'Até T{r["expira"]-1}' if ok else motivo,x+53,y+35,util-150,cor=ui.SUAVE if ok else ui.ALERTA)
        botao(pygame.Rect(caixa.right-102,y+17,78,30),'Examinar','ver_proposta',r['id'])
        y+=72
    if not registros: txt('Nenhuma proposta pendente.',y)
    if jogo.dip_msg: txt(jogo.dip_msg,caixa.bottom-61,cor=ui.OURO)
    by=caixa.bottom-32
    botao(pygame.Rect(x,by,42,25),'<','pagina',-1,jogo.dip_pagina>0)
    botao(pygame.Rect(caixa.right-62,by,42,25),'>','pagina',1,jogo.dip_pagina<ultima)
    surf=jogo.fonte_pequena.render(f'{jogo.dip_pagina+1}/{ultima+1}',True,ui.SUAVE)
    jogo.tela.blit(surf,surf.get_rect(center=(caixa.centerx,by+12)))
