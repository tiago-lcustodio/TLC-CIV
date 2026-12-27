"""Economia e planejamento de produção, sem dependência gráfica."""
import math
from catalog import manutencao_ouro
from data import UNIDADES, CONSTRUCOES, RENDIMENTOS_BASE_CIDADE, REGRAS_ENTORNO_CIDADE
from modifiers import MotorModificadores
import urban
import institutions


def estimar_turnos(custo, investido, taxa):
    restante = max(0, custo - investido)
    return 0 if restante == 0 else (math.ceil(restante / taxa) if taxa > 0 else None)


def progresso_legado(custo, total, restantes, taxa):
    return min(max(0, custo), max(0, total - restantes) * max(1, taxa))


def custo_administrativo(jogador):
    """As duas primeiras cidades não têm custo de administração adicional."""
    if jogador.tipo != 'civilizacao':
        return 0
    excesso=max(0,len(jogador.cidades)-2)
    return max(0,math.ceil(excesso*(excesso+1)//2*(1+institutions.efeito(jogador,'administracao_pct')/100)))


def custo_producao(categoria,nome,jogador):
    base=(UNIDADES if categoria=='unidade' else CONSTRUCOES)[nome]['custo_producao']
    # A logística de uma nova fundação aumenta ao longo da expansão. O custo
    # contratado de projetos em andamento permanece intacto.
    if categoria=='unidade' and nome=='Colono':
        base=math.ceil(base*(1+.25*max(0,len(jogador.cidades)-2)))
    if categoria=='unidade' and 'militar' in UNIDADES[nome].get('tags',[]):
        base=math.ceil(base*(1+max(-25,institutions.efeito(jogador,'treinamento_pct'))/100))
    return base


def custo_infraestrutura_ociosa(jogador):
    # Quatro melhorias excedentes custam 1 ouro/turno; uma reserva pequena é livre.
    return sum(max(0,len({(x,y) for _,x,y in c.melhorias if (x,y) in c.tiles_territorio})-c.populacao)//4
               for c in jogador.cidades)


def custo_manutencao(jogador):
    militar = sum(manutencao_ouro('unidade', u.tipo) for u in jogador.unidades)
    militar=max(0,int(MotorModificadores.aplicar(
        militar,'manutencao_militar',jogador.modificadores(),'jogador',{'jogador':jogador})))
    total = militar + custo_administrativo(jogador) + custo_infraestrutura_ociosa(jogador)
    for cidade in jogador.cidades:
        total += sum(manutencao_ouro('construcao', n) for n in cidade.construcoes)
        total += sum(manutencao_ouro('melhoria', n) for n, x, y in cidade.melhorias
                     if (x, y) in cidade.tiles_territorio)
    return total


def aplicar_manutencao(jogador, custo):
    # Déficit fica registrado no tesouro; não há destruição automática de unidades.
    jogador.ouro -= custo


def modificadores_entorno_cidade(self, cidade):
    contagem = {}
    for x, y in self.territorio_cidade(cidade):
        t = self.mundo.terreno(x, y)
        contagem[t] = contagem.get(t, 0) + 1
    mods, nomes = [], []
    for regra in REGRAS_ENTORNO_CIDADE:
        qtd = sum(contagem.get(t, 0) for t in regra['terrenos'])
        if qtd >= regra['minimo']:
            mods.extend(regra.get('modificadores', []))
            nomes.append(regra['nome'])
    return mods, nomes

def modificadores_cidade(self, cidade):
    jogador = self.jogador_por_id(cidade.dono_id)
    mods = list(jogador.modificadores()) if jogador else []
    for nome in cidade.construcoes:
        mods.extend(CONSTRUCOES.get(nome, {}).get('modificadores', []))
    entorno, _ = self.modificadores_entorno_cidade(cidade)
    mods.extend(entorno)
    mods.extend(cidade.modificadores_temporarios)
    return mods

def bonus_producao_populacao(populacao):
    """Um ponto por três níveis, limitado a três nesta etapa."""
    return min(3,max(0,populacao//3))


def melhorias_trabalhadas(jogo,cidade):
    """Fonte única para rendimentos, extração e pontuação."""
    if not cidade.melhorias: return [],[]
    alimento_base=RENDIMENTOS_BASE_CIDADE['alimento']+jogo.mundo.rendimentos_base_tile(cidade.x,cidade.y).get('alimento',0)
    alimento_base+=int(jogo.mundo.tile_adjacente_rio(cidade.x,cidade.y))
    territorio = jogo.territorio_cidade(cidade)
    from strategic_resources import filtrar_bonus
    localizar=getattr(jogo,"jogador_por_id",None)
    jogador=localizar(cidade.dono_id) if localizar else next((j for j in getattr(jogo,"jogadores",[]) if j.id==cidade.dono_id),None)
    contabilizados = set()
    candidatos=[]
    for tipo, x, y in cidade.melhorias:
        if (x,y) not in territorio or (x,y) in contabilizados or jogo.mundo.melhoria_em(x,y)!=tipo:
            continue
        contabilizados.add((x,y))
        bonus, fontes = filtrar_bonus(jogo.mundo,jogador,x,y,tipo,jogo.mundo.bonus_melhoria_tile(x,y))
        candidatos.append((tipo,x,y,bonus))
    ativos,inativos=urban.selecionar_melhorias(candidatos,cidade.populacao,alimento_base)
    return ativos,inativos


def detalhamento_rendimentos_cidade(self, cidade):
    jogador = self.jogador_por_id(cidade.dono_id)
    valores = dict(RENDIMENTOS_BASE_CIDADE)
    detalhes = []
    detalhes.append(('Base da cidade', dict(RENDIMENTOS_BASE_CIDADE)))
    bonus_pop=bonus_producao_populacao(cidade.populacao)
    if bonus_pop:
        valores['producao']+=bonus_pop
        detalhes.append(('População',{'producao':bonus_pop}))

    # Somente o tile central é usado automaticamente. Os demais precisam de melhoria.
    central = self.mundo.rendimentos_base_tile(cidade.x, cidade.y)
    for recurso, q in central.items():
        valores[recurso] = valores.get(recurso, 0) + q
    detalhes.append((f'Tile central: {self.mundo.terreno(cidade.x, cidade.y)}', central))

    if self.mundo.tile_adjacente_rio(cidade.x, cidade.y):
        valores['alimento'] += 1
        detalhes.append(('Cidade ribeirinha', {'alimento': 1}))

    ativos,inativos=melhorias_trabalhadas(self,cidade)
    for tipo,x,y,bonus in ativos:
        for recurso, q in bonus.items():
            valores[recurso] = valores.get(recurso, 0) + q
        from strategic_resources import variante_conhecida
        variante = variante_conhecida(self.mundo,jogador,x,y)
        rotulo = f'{tipo} ({x},{y})'
        if variante:
            ativada = tipo in variante.get('melhorias_ativadoras', [])
            rotulo += f' | {variante["nome"]}: ' + ('ATIVO' if ativada else 'não explorado')
        detalhes.append((rotulo, bonus))

    if inativos:
        detalhes.append((f'{len(inativos)} melhoria(s) sem população para explorar',{}))
    if self.cidade_conectada_capital(cidade):
        valores['ouro'] += 1
        valores['lealdade'] += 1
        detalhes.append(('Estrada até a Capital', {'ouro': 1, 'lealdade': 1}))

    import religion
    bonus=religion.bonus_cidade(self,cidade) if getattr(cidade,'pressao_religiosa',{}) else {}
    if bonus:
        for recurso,q in bonus.items(): valores[recurso]+=q
        detalhes.append((religion.nome_religiao(self,religion.predominante(cidade)),bonus))
    import culture
    pressao=culture.saldo_lealdade(self,cidade)
    if pressao:
        valores['lealdade']+=pressao
        detalhes.append(('Pressão cultural rival',{'lealdade':pressao}))
    mods = self.modificadores_cidade(cidade)
    finais = {
        'alimento': MotorModificadores.aplicar(valores['alimento'], 'alimento_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
        'producao': MotorModificadores.aplicar(valores['producao'], 'producao_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
        'fe': MotorModificadores.aplicar(valores['fe'], 'fe_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
        'ciencia': MotorModificadores.aplicar(valores['ciencia'], 'ciencia_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
        'ouro': MotorModificadores.aplicar(valores['ouro'], 'ouro_por_turno', mods, 'cidade', {'jogo':self,'cidade':cidade,'jogador':jogador}),
        'lealdade': MotorModificadores.aplicar(valores.get('lealdade',1),'lealdade_por_turno',mods,'cidade',{'jogo':self,'cidade':cidade,'jogador':jogador}),
        'felicidade': urban.felicidade(cidade,mods,getattr(self,'turno',0)),
    }
    if getattr(cidade,'ocupacao_ate',0)>getattr(self,'turno',0):
        anteriores=dict(finais)
        for chave in ('alimento','ouro','ciencia','fe'):
            finais[chave]=finais[chave]//2
        finais['producao']=0
        finais['lealdade']=0
        detalhes.append(('Ocupação militar',{k:finais[k]-v for k,v in anteriores.items() if finais[k]!=v}))
    if finais['felicidade']<=-5:
        finais['producao'] = 0
    finais['alimento_bruto']=finais['alimento']
    finais['consumo_alimento']=urban.consumo(cidade)
    finais['alimento']-=finais['consumo_alimento']
    finais['melhorias_ativas']=len(ativos)
    finais['melhorias_inativas']=len(inativos)
    detalhes.append(('Consumo da população',{'alimento':-finais['consumo_alimento']}))
    return finais, detalhes

def rendimentos_cidade(self, cidade):
    return self.detalhamento_rendimentos_cidade(cidade)[0]

def taxas_civilizacao(self, jogador):
    taxas = {k: 0 for k in ('alimento','producao','ouro','ciencia','fe','lealdade','felicidade')}
    for cidade in jogador.cidades:
        r = self.rendimentos_cidade(cidade)
        for chave in taxas:
            taxas[chave] += r.get(chave, 0)
    import trade
    taxas['ouro'] += trade.rendimentos(self).get(jogador.id,0)
    taxas['ouro'] -= self.custo_manutencao_jogador(jogador)
    return taxas
