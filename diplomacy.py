"""Diplomacia bilateral e permissões de fronteira, sem Pygame."""
from events import ON_FIRST_CONTACT, ON_DIPLOMACY

CUSTO_PRESENTE=10
BONUS_PRESENTE=15
INTERVALO_PRESENTE=10
HUMOR_ACORDO=10


def elegivel(a,b):
    return a is not None and b is not None and a.uid!=b.uid and a.tipo!='barbaro' and b.tipo!='barbaro'


def conhecidos(a,b):
    return elegivel(a,b) and b.uid in a.contatos_diplomaticos and a.uid in b.contatos_diplomaticos


def fronteiras_abertas(a,b):
    return conhecidos(a,b) and b.uid in a.fronteiras_abertas and a.uid in b.fronteiras_abertas


def estado(a,b):
    if not conhecidos(a,b): return 'Sem contato'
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


def propor_fronteiras(jogo,a,b):
    if not conhecidos(a,b): return False,'Primeiro estabeleça contato.'
    if fronteiras_abertas(a,b): return False,'Acordo já está ativo.'
    if b.humor_com(a.uid)<HUMOR_ACORDO: return False,'Proposta recusada: requer relação cordial (+10).'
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
    if tropas_em(jogo,a,b) or tropas_em(jogo,b,a):
        return False,'Retire as unidades de ambos os territórios antes de encerrar.'
    a.fronteiras_abertas.discard(b.uid)
    b.fronteiras_abertas.discard(a.uid)
    jogo.eventos.emitir(ON_DIPLOMACY,jogo.turno,acao='fronteiras_fechadas',origem=a.uid,destino=b.uid)
    return True,'Acordo encerrado.'


def pode_entrar(a,b):
    return a.id==b.id or a.tipo=='barbaro' or b.tipo=='barbaro' or fronteiras_abertas(a,b)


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


def processar_cpu(jogo):
    # Negociações automáticas somente entre CPUs; não aceitam acordos em nome do humano.
    povos=sorted((j for j in jogo.jogadores if not j.humano and j.tipo!='barbaro'),key=lambda j:j.uid)
    for i,a in enumerate(povos):
        for b in povos[i+1:]:
            if not conhecidos(a,b) or fronteiras_abertas(a,b): continue
            if b.humor_com(a.uid)>=HUMOR_ACORDO:
                propor_fronteiras(jogo,a,b)
            elif a.humor_com(b.uid)>=HUMOR_ACORDO:
                propor_fronteiras(jogo,b,a)
            elif jogo.turno%10==0 and a.ouro>=30:
                presentear(jogo,a,b)
                propor_fronteiras(jogo,a,b)
