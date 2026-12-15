"""Validação e execução de obras compartilhadas por humano e IA."""
from data import MELHORIAS
from requirements import MotorRequisitos
from world import VIZINHOS_8
from catalog import tem_tag


def verificar(jogo,jogador,u,tipo,tile):
    if u is None or u.dono_id!=jogador.id or u not in jogador.unidades:
        return False,'Unidade inválida ou de outra civilização.'
    if u.esta_embarcada or u.movimento<=0:
        return False,'A unidade precisa de movimento disponível.'
    x,y=tile
    pos=(u.x,u.y)
    terreno=jogo.mundo.terreno(x,y)
    if tipo=='Estrada':
        return False,'Estradas são criadas por comércio local e caravanas.'
    if tipo not in MELHORIAS:
        return False,'Melhoria desconhecida.'
    if tipo=='Barco de Pesca':
        if not tem_tag('unidade',u.tipo,'trabalho_naval') or tile!=pos or terreno!='Água Rasa':
            return False,'Requer embarcação apta à pesca sobre Água Rasa.'
    else:
        if u.tipo!='Trabalhador' or not u.melhorias_restantes:
            return False,'Requer Trabalhador com obras restantes.'
        if not jogo.mundo.passavel(*pos):
            return False,'O Trabalhador precisa estar em terra passável.'
        if tile!=pos and not (tipo=='Mina' and terreno=='Montanha' and
                              max(abs(x-u.x),abs(y-u.y))==1):
            return False,'Requer unidade no local; minas em montanhas podem ser adjacentes.'
        if tile!=pos and tile not in jogador.visivel:
            return False,'A montanha precisa estar visível.'
    cidade=jogo.cidade_dona_tile(x,y)
    if cidade is None or cidade.dono_id!=jogador.id:
        return False,'Requer território próprio.'
    if jogo.mundo.melhoria_em(x,y):
        return False,'Já existe melhoria neste quadrado.'
    if not jogo.mundo.pode_construir_melhoria(x,y,tipo):
        return False,'Terreno incompatível.'
    for outra in jogo.unidades_em(x,y):
        if outra.dono_id!=jogador.id:
            return False,'Quadrado ocupado por outra civilização.'
    if jogo.acampamento_em(x,y):
        return False,'Quadrado ocupado por acampamento bárbaro.'
    ok,motivo=MotorRequisitos.verificar_item('melhoria',tipo,jogador,jogo,cidade,tile)
    if not ok:
        return ok,motivo
    custo=MELHORIAS[tipo].get('custo_ouro',0)
    if custo and jogador.ouro<custo:
        return False,f'Requer {custo} de ouro.'
    return True,''


def opcoes(jogo,jogador,u):
    if u is None:
        return []
    pos=(u.x,u.y)
    if tem_tag('unidade',u.tipo,'trabalho_naval'):
        candidatos=[('Barco de Pesca',pos)]
    elif u.tipo=='Trabalhador':
        candidatos=[(n,pos) for n in ('Fazenda','Pasto','Mina')]
        candidatos.extend(('Mina',(u.x+dx,u.y+dy)) for dx,dy in VIZINHOS_8
                          if jogo.mundo.terreno(u.x+dx,u.y+dy)=='Montanha'
                          and (u.x+dx,u.y+dy) in jogador.visivel)
    else:
        return []
    return [(tipo,tile,*verificar(jogo,jogador,u,tipo,tile))
            for tipo,tile in candidatos]


def executar(jogo,jogador,u,tipo,tile):
    ok,motivo=verificar(jogo,jogador,u,tipo,tile)
    if not ok:
        return False,motivo
    x,y=tile
    cidade=jogo.cidade_dona_tile(x,y)
    custo=MELHORIAS[tipo].get('custo_ouro',0)
    if not jogo.mundo.construir_melhoria(x,y,tipo):
        return False,'Não foi possível construir a melhoria.'
    if custo and not jogador.gastar_recurso_global('ouro',custo):
        jogo.mundo.melhorias.pop(tile,None)
        return False,'Ouro insuficiente.'
    cidade.melhorias.append((tipo,x,y))
    u.movimento=0
    u.cancelar_rota()
    texto=f'{tipo}: obra concluída em ({x}, {y}).'
    if u.tipo=='Trabalhador':
        if u.registrar_melhoria():
            jogo._remover_unidade(u)
            texto+=' Trabalhador concluiu suas 3 obras.'
        else:
            texto+=f' Restam {u.melhorias_restantes} obras.'
    else:
        texto+=f' Custo: {MELHORIAS[tipo]["custo_ouro"]} ouro.'
    return True,texto
