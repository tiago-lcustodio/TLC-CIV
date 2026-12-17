"""Ordens persistentes do jogador e fila de unidades, sem Pygame."""
import diplomacy

EPS=1e-9


def _adjacentes(mundo,a,b):
    return mundo.adjacentes(a,b) if hasattr(mundo,'adjacentes') else max(abs(a[0]-b[0]),abs(a[1]-b[1]))==1


def disponivel(u):
    return (u.vida>0 and not u.esta_embarcada and not u.fortificada
            and not u.aguardando and not getattr(u,"automatizada",False) and not u.rota and u.movimento>EPS)


def proxima(jogador,atual=None):
    unidades=jogador.unidades
    inicio=unidades.index(atual)+1 if atual in unidades else 0
    return next((u for u in unidades[inicio:]+unidades[:inicio] if disponivel(u)),None)


def proxima_manual(jogador, atual=None):
    """Tab só avança se houver outra unidade livre; não repete a atual."""
    candidata=proxima(jogador,atual)
    return candidata if candidata is not atual else None


def bloqueios(jogo,u):
    origem=(u.x,u.y)
    bloqueados={(v.x,v.y) for v in jogo.unidades if v.dono_id!=u.dono_id and not v.esta_embarcada}
    bloqueados.update((c.x,c.y) for c in jogo.cidades if c.dono_id!=u.dono_id)
    bloqueados.update((a.x,a.y) for a in jogo.acampamentos_barbaros if a.ativo and a.dono_id!=u.dono_id)
    bloqueados.update(diplomacy.bloqueios_fronteira(jogo,jogo.jogador_por_id(u.dono_id),origem))
    bloqueados.discard(origem)
    return bloqueados


def ordenar(jogo,u,destino,fortificar=False):
    if u not in jogo.jogador_humano.unidades or u.esta_embarcada or u.vida<=0:
        return False,'Unidade indisponível.'
    destino=tuple(destino)
    origem=(u.x,u.y)
    if destino==origem:
        u.automatizada=False
        u.cancelar_rota()
        if fortificar and u.movimento>EPS: u.fortificar()
        return True,'Ordem de deslocamento cancelada.' if not fortificar else 'Unidade no destino.'
    bloqueados=bloqueios(jogo,u)
    if destino in bloqueados or not jogo.mundo.dentro(*destino) or not jogo.mundo.passavel_para(*destino,u.dominio):
        return False,'Destino bloqueado ou incompatível.'
    if _adjacentes(jogo.mundo,origem,destino):
        rota=[destino]
    else:
        rota=jogo.mundo.caminho(origem,destino,u.dominio,bloqueados=bloqueados)
    rota=diplomacy.limitar_rota(jogo,jogo.jogador_por_id(u.dono_id),origem,rota)
    if not rota or rota[-1]!=destino:
        return False,'Não há caminho permitido até o destino.'
    u.automatizada=False
    u.definir_rota(rota)
    u.fortificar_ao_chegar=bool(fortificar)
    return True,avancar(jogo,u)


def avancar(jogo,u):
    if not u.rota: return ''
    if u.esta_embarcada or u.fortificada or u.vida<=0:
        u.cancelar_rota()
        return 'Rota interrompida: unidade indisponível.'
    while u.rota:
        p=u.rota[0]; origem=(u.x,u.y)
        if (not _adjacentes(jogo.mundo,(u.x,u.y),p)
                or not jogo.mundo.dentro(*p)
                or not jogo.mundo.passavel_para(*p,u.dominio)
                or p in bloqueios(jogo,u)):
            u.cancelar_rota()
            return 'Rota interrompida: obstáculo, unidade estrangeira ou fronteira fechada.'
        custo=jogo.mundo.custo_movimento(origem,p,u.dominio)
        if custo<=0 or custo>u.movimento_max+EPS:
            u.cancelar_rota()
            return 'Rota interrompida: custo de movimento incompatível.'
        if u.movimento+EPS<custo: break
        if not u.mover_um_passo(custo): break
    if u.rota:
        return f'{u.tipo}: destino {u.rota[-1]} — {len(u.rota)} passo(s) restantes.'
    fortificar=u.fortificar_ao_chegar
    u.cancelar_rota()
    if fortificar:
        c=jogo.cidade_em(u.x,u.y)
        if c is not None and c.dono_id==u.dono_id:
            u.fortificar()
            return f'{u.tipo} chegou e está fortificado em {c.nome}.'
    return f'{u.tipo} chegou ao destino.'


def carregar_rota(mundo,u,raw,fortificar=False):
    """Aceita somente uma cadeia de coordenadas adjacentes e passáveis."""
    u.cancelar_rota()
    if u.esta_embarcada or u.fortificada or not isinstance(raw,list): return
    origem=(u.x,u.y); rota=[]
    for p in raw:
        if not isinstance(p,(list,tuple)) or len(p)!=2 or any(type(n) is not int for n in p): return
        p=tuple(p)
        if not _adjacentes(mundo,origem,p) or not mundo.dentro(*p) or not mundo.passavel_para(*p,u.dominio): return
        rota.append(p); origem=p
    if rota:
        u.definir_rota(rota)
        u.fortificar_ao_chegar=bool(fortificar)
