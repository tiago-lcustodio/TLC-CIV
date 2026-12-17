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


def declarar_guerra(jogo,a,b,defesa_estado=False):
    ok,motivo=pode_declarar(jogo,a,b)
    if not ok: return False,motivo
    import city_states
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
    if not defesa_estado: city_states.defender(jogo,a,b)
    return True,texto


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


def processar_guerras_cpu(jogo):
    import ai_quality
    povos=sorted((j for j in jogo.jogadores if j.tipo!='barbaro'),key=lambda j:j.uid)
    for i,a in enumerate(povos):
        for b in povos[i+1:]:
            if not conhecidos(a,b): continue
            if em_guerra(a,b):
                # CPU-CPU negocia diretamente; o humano recebe ofertas explícitas.
                if not a.humano and not b.humano and duracao_guerra(jogo,a,b)>=15:
                    propor_paz(jogo,a,b)
                continue
            if jogo.turno<50 or jogo.turno%10 or tregua_restante(jogo,a,b) or not vizinhos(jogo,a,b):
                continue
            if not fronteiras_abertas(a,b):
                alterar_humor(a,b,-5)
                alterar_humor(b,a,-5)
            for atacante,alvo in ((a,b),(b,a)):
                if atacante.humano or atacante.tipo!='civilizacao' or atacante.guerras:
                    continue
                from leaders import limites_guerra
                humor_min,razao=limites_guerra(atacante)
                if atacante.humor_com(alvo.uid)>humor_min or fronteiras_abertas(atacante,alvo):
                    continue
                forca=poder_militar(atacante)
                if forca>=30 and forca>=razao*max(1,poder_militar(alvo)):
                    if ai_quality.aproveitar(jogo,atacante) and declarar_guerra(jogo,atacante,alvo)[0]: break


def processar_cpu(jogo):
    processar_guerras_cpu(jogo)
    # Negociações diretas entre CPUs; ofertas ao humano ficam na caixa de propostas.
    povos=sorted((j for j in jogo.jogadores if not j.humano and j.tipo!='barbaro'),key=lambda j:j.uid)
    for i,a in enumerate(povos):
        for b in povos[i+1:]:
            if not conhecidos(a,b) or fronteiras_abertas(a,b) or em_guerra(a,b) or tregua_restante(jogo,a,b): continue
            if b.humor_com(a.uid)>=HUMOR_ACORDO:
                propor_fronteiras(jogo,a,b)
            elif a.humor_com(b.uid)>=HUMOR_ACORDO:
                propor_fronteiras(jogo,b,a)
            elif jogo.turno%10==0 and a.ouro>=30:
                presentear(jogo,a,b)
                propor_fronteiras(jogo,a,b)
