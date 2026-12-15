"""Pendências derivadas do estado; não executa ações nem altera a partida."""
import research
import combat
from data import UNIDADES, CONSTRUCOES, TECNOLOGIAS


def listar(jogo):
    j=jogo.jogador_humano
    if getattr(jogo,'resultado_partida',None) is not None: return []
    itens=[]
    def add(tipo,titulo,detalhe,alvo=None):
        itens.append(dict(tipo=tipo,titulo=titulo,detalhe=detalhe,alvo=alvo))
    if not j.cidades:
        colonos=[u for u in j.unidades if u.tipo=='Colono' and not u.esta_embarcada]
        if colonos: add('unidade','Fundar primeira cidade','Desbloqueia pesquisa, política, religião e economia.',colonos[0].id)
    else:
        opcoes=research.disponiveis(j,jogo)
        if not j.pesquisa_atual and opcoes:
            sugestao=min(opcoes,key=lambda n:(TECNOLOGIAS[n]['custo_ciencia'],n))
            add('tecnologia','Escolher pesquisa',f'Sugestão: {sugestao}. Escolha livre.')
    for c in j.cidades:
        if c.em_revolta: add('cidade',f'{c.nome}: revolta','Produção suspensa. Verifique felicidade.',c.id)
        elif c.ocupada(jogo.turno): add('cidade',f'{c.nome}: ocupação',f'Termina no turno {c.ocupacao_ate}.',c.id)
        elif c.felicidade<0 or c.lealdade<0: add('cidade',f'{c.nome}: instabilidade','Verifique felicidade e lealdade.',c.id)
        if c.resistencia<c.resistencia_max:
            add('cidade',f'{c.nome}: danos urbanos',f'Resistência {c.resistencia}/{c.resistencia_max}.',c.id)
        if not c.em_revolta and not c.ocupada(jogo.turno):
            if not c.producao_nome:
                add('cidade',f'{c.nome}: escolher produção','Retome um projeto ou escolha unidade/edifício.',c.id)
            elif c.producao_investida>=c.custo_producao_atual:
                add('cidade',f'{c.nome}: produção aguardando','Verifique espaço livre ou população.',c.id)
    if j.cidades and j.ouro<0: add('economia','Tesouro deficitário',f'Saldo: {j.ouro} ouro.')
    for u in j.unidades:
        if u.esta_embarcada: continue
        if u.vida<u.vida_max:
            add('unidade',f'{u.tipo}: ferido',f'{u.vida}/{u.vida_max} PV. Fortificar permite recuperar vida.',u.id)
        if any(v.dono_id!=j.id and (v.x,v.y) in j.visivel and not v.esta_embarcada and combat.hostis(jogo,j.id,v.dono_id) and combat.distancia(u,v)<=2 for v in jogo.unidades):
            add('unidade',f'{u.tipo}: inimigo próximo','Unidade hostil visível a até dois tiles.',u.id)
    return itens
