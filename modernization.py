"""Modernização explícita e transacional de unidades; mesma regra para humano/IA."""
from data import UNIDADES
from strategic_resources import verificar_unidade, consumir_unidade, descrever_custo
from entities import Unidade
from requirements import MotorRequisitos

def regra(u,jogador=None):
    """Resolve a cadeia até o melhor destino já pesquisado, somando seus custos."""
    atual=UNIDADES.get(u.tipo,{}).get('modernizacao') if u else None
    if not atual or jogador is None: return atual
    resolvida=dict(atual); visitados={u.tipo}
    while jogador.possui_tecnologia(resolvida['tecnologia']):
        destino=resolvida['destino']
        if destino in visitados: break
        visitados.add(destino)
        proxima=UNIDADES.get(destino,{}).get('modernizacao')
        if not proxima or not jogador.possui_tecnologia(proxima['tecnologia']): break
        resolvida={'destino':proxima['destino'],'tecnologia':proxima['tecnologia'],
                   'custo_ouro':resolvida['custo_ouro']+proxima['custo_ouro']}
    return resolvida

def verificar(jogo,jogador,u):
    r=regra(u,jogador) if u else None
    if not r: return False,'Sem modernização disponível para este tipo.'
    if u.dono_id!=jogador.id or u not in jogador.unidades or u.vida<=0:
        return False,'Unidade inválida ou de outra civilização.'
    if u.esta_embarcada or u.carga: return False,'Desembarque antes de modernizar.'
    if u.movimento<=0: return False,'Requer movimento disponível.'
    if not jogador.possui_tecnologia(r['tecnologia']): return False,f'Requer {r["tecnologia"]}.'
    c=jogo.cidade_em(u.x,u.y)
    if not c or c.dono_id!=jogador.id or c.em_revolta or c.ocupada(jogo.turno):
        return False,'Requer uma cidade própria estável.'
    destino=r['destino']
    if destino not in UNIDADES or UNIDADES[destino]['dominio']!=u.dominio:
        return False,'Destino de modernização incompatível.'
    ok,motivo=MotorRequisitos.verificar_item('unidade',destino,jogador,jogo,c)
    if not ok: return False,motivo
    ok,motivo=verificar_unidade(jogador,destino)
    if not ok: return False,motivo
    if jogador.ouro<r['custo_ouro']: return False,f'Requer {r["custo_ouro"]} ouro.'
    return True,''

def executar(jogo,jogador,u):
    ok,motivo=verificar(jogo,jogador,u)
    if not ok: return False,motivo
    r=regra(u,jogador); anterior=u.tipo
    novo=Unidade(r['destino'],u.x,u.y,u.dono_id,u.id)
    vida=max(1,u.vida*novo.vida_max//u.vida_max)
    if not jogador.gastar_recurso_global('ouro',r['custo_ouro']):
        return False,'Ouro insuficiente.'
    consumir_unidade(jogador,r['destino'])
    # Preserva identidade e referências, XP, nível, efeitos e fração de PV.
    for k in ('tipo','movimento_max','forca','defesa','vida_max','alcance','classe','melhorias_max'):
        setattr(u,k,getattr(novo,k))
    u.vida=min(u.vida_max,vida); u.movimento=0; u.fortificada=False
    u.aguardando=False; u.automatizada=False; u.cancelar_rota()
    return True,f'{anterior} modernizado para {u.tipo} por {r["custo_ouro"]} ouro.' + (f' Recursos: {descrever_custo(u.tipo)}.' if descrever_custo(u.tipo) else '')
