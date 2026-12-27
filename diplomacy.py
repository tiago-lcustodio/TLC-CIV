"""Diplomacia bilateral e permissões de fronteira, sem Pygame."""
from events import ON_FIRST_CONTACT, ON_DIPLOMACY

CUSTO_PRESENTE=10
BONUS_PRESENTE=15
INTERVALO_PRESENTE=10
HUMOR_ACORDO=10
DURACAO_TREGUA=10
GUERRA_MINIMA=5


def elegivel(a,b):
    return a is not None and b is not None and a.uid!=b.uid and a.tipo!='barbaro' and b.tipo!='barbaro' and not getattr(a,'integrada_a',None) and not getattr(b,'integrada_a',None)


def conhecidos(a,b):
    return elegivel(a,b) and b.uid in a.contatos_diplomaticos and a.uid in b.contatos_diplomaticos


def fronteiras_abertas(a,b):
    return conhecidos(a,b) and not em_guerra(a,b) and b.uid in a.fronteiras_abertas and a.uid in b.fronteiras_abertas


def estado(a,b):
    if not conhecidos(a,b): return 'Sem contato'
    if em_guerra(a,b): return 'Em guerra'
    if aliados(a,b): return 'Aliança defensiva'
    if min(a.humor_com(b.uid),b.humor_com(a.uid))<=-25: return 'Rivalidade · Paz'
    return 'Paz · Fronteiras abertas' if fronteiras_abertas(a,b) else 'Paz · Fronteiras fechadas'


def detectar(a,b):
    return any((c.x,c.y) in a.visivel for c in b.cidades) or any(
        (u.x,u.y) in a.visivel for u in b.unidades if not u.esta_embarcada)


def registrar(jogo,a,b):
    if not elegivel(a,b): return False
    novo=not conhecidos(a,b)
    a.registrar_contato(b.uid,0)
    b.registrar_contato(a.uid,0)
    if novo:
        jogo.eventos.emitir(ON_FIRST_CONTACT,jogo.turno,jogador_a=a.uid,jogador_b=b.uid)
    return novo


def contatos_cpu(jogo):
    povos=[j for j in jogo.jogadores if not j.humano and j.tipo!='barbaro']
    for i,a in enumerate(povos):
        for b in povos[i+1:]:
            if not conhecidos(a,b) and (detectar(a,b) or detectar(b,a)):
                registrar(jogo,a,b)


def alterar_humor(a,b,delta):
    a.humor_relacoes[b.uid]=max(-100,min(100,a.humor_com(b.uid)+delta))


def pode_presentear(jogo,a,b):
    if not conhecidos(a,b): return False,'Primeiro estabeleça contato.'
    if em_guerra(a,b): return False,'Presentes indisponíveis durante a guerra.'
    if jogo.turno-a.ultimos_presentes.get(b.uid,-INTERVALO_PRESENTE)<INTERVALO_PRESENTE:
        return False,'Aguarde o intervalo de 10 turnos entre presentes.'
    if a.ouro<CUSTO_PRESENTE: return False,'Ouro insuficiente.'
    return True,''


def presentear(jogo,a,b):
    ok,motivo=pode_presentear(jogo,a,b)
    if not ok: return False,motivo
    if not a.gastar_recurso_global('ouro',CUSTO_PRESENTE): return False,'Ouro insuficiente.'
    b.ouro+=CUSTO_PRESENTE
    a.ultimos_presentes[b.uid]=jogo.turno
    alterar_humor(b,a,BONUS_PRESENTE)
    jogo.eventos.emitir(ON_DIPLOMACY,jogo.turno,acao='presente',origem=a.uid,destino=b.uid,ouro=CUSTO_PRESENTE)
    return True,f'Presente de {CUSTO_PRESENTE} ouro entregue. Relação: {b.humor_com(a.uid):+d}.'


def propor_fronteiras(jogo,a,b,consentimento_humano=False):
    if not conhecidos(a,b): return False,'Primeiro estabeleça contato.'
    if em_guerra(a,b): return False,'Negocie a paz primeiro.'
    if fronteiras_abertas(a,b): return False,'Acordo já está ativo.'
    if b.humano and not consentimento_humano: return False,'O jogador humano precisa consentir.'
    if not b.humano and b.humor_com(a.uid)<HUMOR_ACORDO: return False,'Proposta recusada: requer relação cordial (+10).'
    a.fronteiras_abertas.add(b.uid)
    b.fronteiras_abertas.add(a.uid)
    jogo.eventos.emitir(ON_DIPLOMACY,jogo.turno,acao='fronteiras_abertas',origem=a.uid,destino=b.uid)
    return True,'Acordo bilateral de fronteiras abertas firmado.'


def tropas_em(jogo,a,b):
    tiles=set()
    for c in b.cidades:
        tiles.update(jogo.territorio_cidade(c))
    return any((u.x,u.y) in tiles for u in a.unidades if not u.esta_embarcada)


def encerrar_fronteiras(jogo,a,b):
    if not fronteiras_abertas(a,b): return False,'Não há acordo ativo.'
    if aliados(a,b): return False,'Encerre a aliança defensiva primeiro.'
    if any(p.tipo=='cidade_estado' and p.pacto_estado and p.pacto_estado['patrono']==q.uid for p,q in ((a,b),(b,a))):
        return False,'Renuncie ao vínculo antes de fechar fronteiras.'
    if tropas_em(jogo,a,b) or tropas_em(jogo,b,a):
        return False,'Retire as unidades de ambos os territórios antes de encerrar.'
    a.fronteiras_abertas.discard(b.uid)
    b.fronteiras_abertas.discard(a.uid)
    import trade
    trade.cancelar_entre(jogo,a,b)
    jogo.eventos.emitir(ON_DIPLOMACY,jogo.turno,acao='fronteiras_fechadas',origem=a.uid,destino=b.uid)
    return True,'Acordo encerrado.'


def pode_entrar(a,b):
    return a.id==b.id or a.tipo=='barbaro' or b.tipo=='barbaro' or em_guerra(a,b) or fronteiras_abertas(a,b)


def bloqueios_fronteira(jogo,jogador,origem=None):
    """Expansão de fronteira ou save legado não aprisionam unidades.
    A unidade que já está em território fechado pode circular nele até sair.
    Não pode voltar a entrar após sair."""
    bloqueados=set()
    if jogador.tipo=='barbaro': return bloqueados
    territorios={}
    for c in jogo.cidades:
        if c.dono_id!=jogador.id:
            territorios.setdefault(c.dono_id,set()).update(jogo.territorio_cidade(c))
    for dono,tiles in territorios.items():
        outro=jogo.jogador_por_id(dono)
        if outro is not None and pode_entrar(jogador,outro): continue
        if origem in tiles: continue
        bloqueados.update(tiles)
    return bloqueados


def limitar_rota(jogo,jogador,origem,rota):
    """Uma ordem de vários passos também não pode reentrar após sair."""
    fechados=bloqueios_fronteira(jogo,jogador)
    permitidos=fechados-bloqueios_fronteira(jogo,jogador,origem)
    saida=[]
    for p in rota:
        if p in fechados and p not in permitidos:
            break
        saida.append(p)
        if p not in permitidos:
            permitidos.clear()
    return saida


def em_guerra(a,b):
    return conhecidos(a,b) and b.uid in a.guerras and a.uid in b.guerras


def tregua_restante(jogo,a,b):
    return max(0,max(a.treguas.get(b.uid,0),b.treguas.get(a.uid,0))-jogo.turno)


def pode_declarar(jogo,a,b):
    if not conhecidos(a,b): return False,'Primeiro estabeleça contato.'
    if em_guerra(a,b): return False,'Guerra já declarada.'
    if tregua_restante(jogo,a,b): return False,'Trégua vigente: aguarde o fim do tratado.'
    if not (a.cidades or a.unidades) or not (b.cidades or b.unidades):
        return False,'Um dos povos não possui entidades ativas.'
    return True,''


def _nome(j):
    return j.nome if j.tipo=='cidade_estado' else j.civilizacao


def _avisar(jogo,a,b,texto):
    if a.humano or b.humano:
        jogo.adicionar_notificacao(texto)


def declarar_guerra(jogo,a,b,defesa_estado=False,defesa_alianca=False):
    ok,motivo=pode_declarar(jogo,a,b)
    if not ok: return False,motivo
    import city_states
    if aliados(a,b): romper_alianca(jogo,a,b,'Aliança rompida pela declaração de guerra.')
    city_states.antes_guerra(jogo,a,b)
    a.fronteiras_abertas.discard(b.uid)
    b.fronteiras_abertas.discard(a.uid)
    a.guerras[b.uid]=b.guerras[a.uid]=jogo.turno
    import trade
    trade.cancelar_entre(jogo,a,b)
    alterar_humor(b,a,-60)
    alterar_humor(a,b,-30)
    jogo.eventos.emitir(ON_DIPLOMACY,jogo.turno,acao='guerra',origem=a.uid,destino=b.uid)
    texto=f'{_nome(a)} declarou guerra a {_nome(b)}.'
    _avisar(jogo,a,b,texto)
    if not defesa_estado and not defesa_alianca:
        city_states.defender(jogo,a,b)
        defender_aliados(jogo,a,b)
    return True,texto


def aliados(a,b):
    return conhecidos(a,b) and not em_guerra(a,b) and b.uid in a.aliancas and a.uid in b.aliancas


def verificar_alianca(jogo,a,b,consentimento_humano=False):
    if not conhecidos(a,b) or a.tipo!='civilizacao' or b.tipo!='civilizacao':
        return False,'Requer duas civilizações conhecidas.'
    if not a.cidades or not b.cidades: return False,'Requer cidades ativas.'
    if aliados(a,b): return False,'Aliança já ativa.'
    if not fronteiras_abertas(a,b): return False,'Requer fronteiras abertas.'
    if a.guerras or b.guerras: return False,'Aliança nova requer paz de ambos.'
    if min(a.humor_com(b.uid),b.humor_com(a.uid))<30: return False,'Requer relação mútua +30.'
    if b.humano and not consentimento_humano: return False,'O jogador humano precisa consentir.'
    return True,''


def firmar_alianca(jogo,a,b,consentimento_humano=False):
    ok,motivo=verificar_alianca(jogo,a,b,consentimento_humano)
    if not ok:return ok,motivo
    a.aliancas.add(b.uid); b.aliancas.add(a.uid)
    jogo.eventos.emitir(ON_DIPLOMACY,jogo.turno,acao='alianca',origem=a.uid,destino=b.uid)
    texto=f'{_nome(a)} e {_nome(b)} firmaram uma aliança defensiva.'
    _avisar(jogo,a,b,texto)
    return True,texto


def romper_alianca(jogo,a,b,motivo='Aliança defensiva encerrada.'):
    if b.uid not in a.aliancas and a.uid not in b.aliancas: return False,'Não há aliança ativa.'
    a.aliancas.discard(b.uid); b.aliancas.discard(a.uid)
    alterar_humor(b,a,-15)
    jogo.eventos.emitir(ON_DIPLOMACY,jogo.turno,acao='fim_alianca',origem=a.uid,destino=b.uid)
    _avisar(jogo,a,b,f'{_nome(a)} / {_nome(b)}: {motivo}')
    return True,motivo


def normalizar_aliancas(jogo):
    por_uid={j.uid:j for j in jogo.jogadores}
    for a in jogo.jogadores:
        a.aliancas={uid for uid in a.aliancas if uid in por_uid and por_uid[uid].tipo==a.tipo=='civilizacao'
                    and a.cidades and por_uid[uid].cidades and aliados(a,por_uid[uid])
                    and fronteiras_abertas(a,por_uid[uid])}


def defender_aliados(jogo,agressor,defensor):
    """Somente aliados diretos da parte atacada; nunca cadeia de guerras.
    Pactos existentes implicam consentimento prévio à defesa, inclusive humano."""
    for aliado in sorted(jogo.jogadores,key=lambda j:j.uid):
        if aliado is agressor or not aliados(defensor,aliado) or not aliado.cidades: continue
        if em_guerra(aliado,agressor): continue
        if aliados(aliado,agressor) or tregua_restante(jogo,aliado,agressor):
            romper_alianca(jogo,aliado,defensor,'Pacto rompido: compromisso incompatível com aliança ou trégua vigente.')
            continue
        if not conhecidos(aliado,agressor): registrar(jogo,aliado,agressor)
        ok,_=declarar_guerra(jogo,aliado,agressor,defesa_alianca=True)
        if not ok: romper_alianca(jogo,aliado,defensor,'Aliado não pôde intervir.')


def razoes_relacao(jogo,a,b):
    """Avaliação transparente da conduta bilateral: pontos por ciclo diplomático."""
    import strategy
    import trade
    if not conhecidos(a,b): return {}
    if em_guerra(a,b): return {'Guerra ativa':-4}
    motivos={}
    if aliados(a,b): motivos['Aliança defensiva']=3
    if fronteiras_abertas(a,b): motivos['Fronteiras abertas']=2
    objetivo=strategy.objetivo(a)
    if a.cidades and b.cidades and proximos(jogo,a,b) and not aliados(a,b):
        if objetivo in ('expansao','militar'):
            motivos['Competição territorial']=-4 if objetivo=='militar' else -3
        elif not fronteiras_abertas(a,b):
            motivos['Disputa de fronteira']=-2
    if objetivo=='militar' and a.cidades and b.cidades and proximos(jogo,a,b) and not aliados(a,b) and poder_militar(a)>1.2*max(1,poder_militar(b)):
        motivos['Ambição militar diante de rival vulnerável']=-3
    if set(a.guerras)&set(b.guerras): motivos['Inimigo comum']=2
    rotas=any(r.get('parceiro')==q.uid and trade.estado(jogo,p,r)[0]=='ativa'
              for p,q in ((a,b),(b,a)) for r in p.rotas_comerciais)
    if rotas: motivos['Comércio ativo']=2+(strategy.objetivo(a)=='ouro')
    alvo=strategy.objetivo(a)
    if alvo=='ciencia' and len(b.tecnologias)>=len(a.tecnologias): motivos['Admiração científica']=1
    if alvo=='religiao' and a.religiao_fundada and b.religiao_fundada:
        import religion
        comun=sum(religion.predominante(c)==a.uid for c in b.cidades)
        motivos['Afinidade religiosa' if comun else 'Competição religiosa']=1 if comun else -1
    if alvo=='militar' and poder_militar(b)>=poder_militar(a)*1.25: motivos['Respeito à força']=1
    if alvo=='ouro' and not rotas and a.cidades and b.cidades and fronteiras_abertas(a,b):
        motivos['Potencial mercantil']=1
    return motivos


def atualizar_relacoes(jogo):
    if jogo.turno%5: return
    pares=[j for j in jogo.jogadores if j.tipo!='barbaro' and j.cidades]
    # Snapshot para evitar dependência da ordem.
    deltas=[(a,b,sum(razoes_relacao(jogo,a,b).values())) for a in pares for b in pares if a is not b and conhecidos(a,b)]
    for a,b,d in deltas:
        if d: alterar_humor(a,b,d)
    for i,a in enumerate(pares):
        for b in pares[i+1:]:
            if aliados(a,b) and min(a.humor_com(b.uid),b.humor_com(a.uid))<0:
                romper_alianca(jogo,a,b,'Perda de confiança.')


def poder_militar(j):
    return sum(max(0,u.forca)*max(0,u.vida)/max(1,u.vida_max)
               for u in j.unidades if not u.esta_embarcada and u.alcance>0)


def duracao_guerra(jogo,a,b):
    return jogo.turno-min(a.guerras.get(b.uid,jogo.turno),b.guerras.get(a.uid,jogo.turno))


def pode_paz(jogo,a,b,consentimento_humano=False):
    if not em_guerra(a,b): return False,'Não há guerra ativa.'
    duracao=duracao_guerra(jogo,a,b)
    if duracao<GUERRA_MINIMA: return False,f'Guerra recente: aguarde {GUERRA_MINIMA-duracao} turno(s).'
    if b.humano and not consentimento_humano: return False,'O jogador humano precisa consentir.'
    if not b.humano and duracao<15 and poder_militar(b)>poder_militar(a):
        return False,'Proposta recusada: o adversário ainda acredita ter vantagem.'
    return True,''


def propor_paz(jogo,a,b,consentimento_humano=False):
    ok,motivo=pode_paz(jogo,a,b,consentimento_humano)
    if not ok: return False,motivo
    a.guerras.pop(b.uid,None)
    b.guerras.pop(a.uid,None)
    a.fronteiras_abertas.discard(b.uid)
    b.fronteiras_abertas.discard(a.uid)
    fim=jogo.turno+DURACAO_TREGUA
    a.treguas[b.uid]=b.treguas[a.uid]=fim
    alterar_humor(a,b,10)
    alterar_humor(b,a,10)
    jogo.eventos.emitir(ON_DIPLOMACY,jogo.turno,acao='paz',origem=a.uid,destino=b.uid,tregua_ate=fim)
    texto=f'{_nome(a)} e {_nome(b)} firmaram paz. Trégua até o turno {fim}.'
    _avisar(jogo,a,b,texto)
    return True,texto


def vizinhos(jogo,a,b):
    ta=set()
    tb=set()
    for c in a.cidades: ta.update(jogo.territorio_cidade(c))
    for c in b.cidades: tb.update(jogo.territorio_cidade(c))
    mundo=getattr(jogo,'mundo',None)
    if hasattr(mundo,'vizinhos'):
        return any(p in tb for x,y in ta for p in mundo.vizinhos(x,y,diagonais=False))
    return any((x+dx,y+dy) in tb for x,y in ta for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))


def proximos(jogo,a,b):
    if vizinhos(jogo,a,b):return True
    mundo=getattr(jogo,'mundo',None)
    if not hasattr(mundo,'distancia'):return False
    return any(mundo.distancia(c,d)<=9 and ((d.x,d.y) in a.explorado or (c.x,c.y) in b.explorado)
               for c in a.cidades for d in b.cidades)


def disposto_fronteiras(jogo,a,b):
    import strategy
    if strategy.objetivo(a)=='militar' and a.cidades and b.cidades and proximos(jogo,a,b):
        return a.humor_com(b.uid)>=15
    return a.humor_com(b.uid)>=-5


def processar_guerras_cpu(jogo):
    import ai_quality
    import strategy
    from leaders import limites_guerra
    povos=sorted((j for j in jogo.jogadores if j.tipo!='barbaro' and (j.cidades or j.unidades)),key=lambda j:j.uid)
    for i,a in enumerate(povos):
        for b in povos[i+1:]:
            if not conhecidos(a,b): continue
            if em_guerra(a,b):
                if not a.humano and not b.humano and jogo.turno%3==0:
                    for origem,destino in ((a,b),(b,a)):
                        if deseja_paz(jogo,origem,destino) and propor_paz(jogo,origem,destino)[0]: break
                continue
            if jogo.turno<20 or jogo.turno%5 or tregua_restante(jogo,a,b) or aliados(a,b): continue
            if not proximos(jogo,a,b): continue
            for atacante,alvo in ((a,b),(b,a)):
                if atacante.humano or atacante.tipo!='civilizacao' or atacante.guerras or not atacante.cidades or not alvo.cidades:
                    continue
                humor_min,razao=limites_guerra(atacante)
                agressivo=strategy.objetivo(atacante)=='militar'
                if atacante.humor_com(alvo.uid)>humor_min+(10 if agressivo else 0): continue
                if fronteiras_abertas(atacante,alvo) and (not agressivo or atacante.humor_com(alvo.uid)>-15): continue
                if agressivo: razao=max(1.10,razao-.20)
                forca=poder_militar(atacante)
                apoio=sum(poder_militar(j)*.6 for j in povos if aliados(j,alvo) and j is not atacante)
                if atacante.ouro>=0 and forca>=max(24,razao*(poder_militar(alvo)+apoio)):
                    if ai_quality.aproveitar(jogo,atacante) and declarar_guerra(jogo,atacante,alvo)[0]: break


def deseja_paz(jogo,a,b):
    import strategy
    dur=duracao_guerra(jogo,a,b)
    if dur<GUERRA_MINIMA:return False
    forca=poder_militar(a); rival=poder_militar(b)
    return (a.ouro<0 or forca<max(1,rival)*.70 or dur>=(24 if strategy.objetivo(a)=='militar' else 14)
            or not a.cidades)


def processar_cpu(jogo):
    import strategy
    import ai_quality
    normalizar_aliancas(jogo)
    atualizar_relacoes(jogo)
    processar_guerras_cpu(jogo)
    povos=sorted((j for j in jogo.jogadores if not j.humano and j.tipo!='barbaro'),key=lambda j:j.uid)
    for i,a in enumerate(povos):
        for b in povos[i+1:]:
            if not conhecidos(a,b) or em_guerra(a,b) or tregua_restante(jogo,a,b): continue
            if fronteiras_abertas(a,b):
                if jogo.turno%5==0 and verificar_alianca(jogo,a,b)[0]:
                    if ai_quality.aproveitar(jogo,a): firmar_alianca(jogo,a,b)
                continue
            # Rivalidades não são apagadas por presentes automáticos.
            if min(a.humor_com(b.uid),b.humor_com(a.uid))<-10 or not disposto_fronteiras(jogo,a,b) or not disposto_fronteiras(jogo,b,a): continue
            if b.humor_com(a.uid)>=HUMOR_ACORDO:
                propor_fronteiras(jogo,a,b)
            elif a.humor_com(b.uid)>=HUMOR_ACORDO:
                propor_fronteiras(jogo,b,a)
            elif jogo.turno%10==0 and a.ouro>=30 and ai_quality.aproveitar(jogo,a):
                presentear(jogo,a,b)
                propor_fronteiras(jogo,a,b)
    import diplomatic_trade
    diplomatic_trade.processar_cpu(jogo)
