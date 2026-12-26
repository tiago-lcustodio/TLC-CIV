from data import UNIDADES, CONSTRUCOES, MELHORIAS, TECNOLOGIAS


CATALOGOS = {
    'unidade': UNIDADES,
    'construcao': CONSTRUCOES,
    'melhoria': MELHORIAS,
    'tecnologia': TECNOLOGIAS,
}


def definicao(tipo, nome):
    return CATALOGOS.get(tipo, {}).get(nome, {})


def tags_de(tipo, nome):
    return set(definicao(tipo, nome).get('tags', []))


def tem_tag(tipo, nome, tag):
    return tag in tags_de(tipo, nome)


def itens_com_tag(tipo, tag):
    return [nome for nome, dados in CATALOGOS.get(tipo, {}).items() if tag in dados.get('tags', [])]


def manutencao_ouro(tipo, nome):
    return int(definicao(tipo, nome).get('manutencao_ouro', 0) or 0)


def regra_obsolescencia(tipo, nome):
    return dict(definicao(tipo, nome).get('obsolescencia', {}) or {})


def substituto_de(tipo, nome):
    return regra_obsolescencia(tipo, nome).get('substituido_por')


def esta_obsoleto(tipo, nome, jogador):
    regra = regra_obsolescencia(tipo, nome)
    tecnologia = regra.get('tecnologia')
    substituto = regra.get('substituido_por')
    if not tecnologia or not substituto:
        return False
    return jogador.possui_tecnologia(tecnologia)


def descricao_modificadores(dados):
    partes=[]
    for m in dados.get('modificadores',[]):
        valor=m.get('valor',0); op=m.get('operacao','somar')
        atributo=m.get('atributo','').replace('_por_turno','/t').replace('_',' ')
        atributo={'ciencia/t':'ciência/t','fe/t':'fé/t','producao/t':'produção/t'}.get(atributo,atributo)
        prefixo='×' if op=='multiplicar' else '-' if op=='subtrair' else '+' if valor>=0 else ''
        partes.append(f'{prefixo}{valor:g}{"%" if op=="percentual" else ""} {atributo}')
    return '; '.join(partes)


def descrever(tipo,nome):
    """Descrição derivada das definições mecânicas (valores-base)."""
    from data import POLITICAS,GOVERNOS
    tipos={'construção':'construcao','política':'politica','pesquisa':'tecnologia'}
    tipo=tipos.get(tipo,tipo)
    if tipo=='comércio' and nome=='Caravanas':
        return 'Comércio + Mercado; Economia → Despachar; 10 ouro, trajeto terrestre até 18 passos; renda após chegada.'
    dados={'politica':POLITICAS,'governo':GOVERNOS}.get(tipo,CATALOGOS.get(tipo,{})).get(nome,{})
    if not dados: return ''
    if tipo=='unidade':
        partes=[f'F {dados["forca"]} / D {dados["defesa"]} · PV {dados["vida_max"]} · Mov {dados["movimento"]} · Alc {dados["alcance"]}',f'{dados["custo_producao"]} produção']
        papeis={'Colono':'funda cidade; requer 2 habitantes e consome 1','Trabalhador':'constrói 3 melhorias; pode automatizar (A)','Batedor':'exploração terrestre','Galé':'navegação costeira, pesca e transporte de 1 unidade','Trirreme':'navio costeiro, pesca e transporte de 1 unidade','Coca':'navio medieval costeiro, pesca e transporte de 2 unidades','Caravela':'navio oceânico, pesca e transporte de 2 unidades','Encouraçado':'navio industrial oceânico, ataque a alcance 2 e transporte de 2 unidades','Cruzador':'navio contemporâneo oceânico, alcance 3 e transporte de 2 unidades','Arqueiro':'ataque à distância','Besteiro':'ataque medieval à distância','Arcabuzeiro':'infantaria de pólvora com ataque à distância','Metralhadora':'infantaria industrial com ataque à distância','Forças Especiais':'infantaria contemporânea móvel com alcance 2','Catapulta':'cerco e ataque à distância','Trabuco':'cerco medieval à distância','Canhão':'artilharia de pólvora com alcance 3','Artilharia':'artilharia industrial com alcance 3','Artilharia de Foguetes':'artilharia contemporânea com alcance 4','Cavalaria':'unidade terrestre móvel','Cavaleiro':'cavalaria pesada móvel','Couraceiro':'cavalaria renascentista móvel','Cavalaria Moderna':'cavalaria industrial de movimento 3','Tanque':'blindado contemporâneo de movimento 3','Espadachim':'infantaria pesada','Homem de Armas':'infantaria medieval pesada','Mosqueteiro':'infantaria profissional de pólvora','Fuzileiro':'infantaria industrial de linha','Infantaria Mecanizada':'infantaria contemporânea de movimento 2','Lanceiro':'combate terrestre; modernizável após Táticas Militares','Guerreiro':'combate terrestre; modernizável após Metalurgia'}
        from strategic_resources import descrever_custo
        if descrever_custo(nome): partes.insert(1,'Insumos: '+descrever_custo(nome))
        if nome in papeis: partes.append(papeis[nome])
        if dados.get('manutencao_ouro'): partes.append(f'manutenção {dados["manutencao_ouro"]} ouro/t')
        return ' | '.join(partes)
    if tipo=='construcao':
        especiais={'Monumento':'+2 cultura/t','Templo':'+1 cultura/t; funda/difunde religião','Biblioteca':'+1 cultura/t','Academia':'+1 cultura/t; requer Biblioteca','Universidade':'+2 cultura/t; requer Academia','Catedral':'+2 cultura/t; requer Templo','Salão das Guildas':'+1 cultura/t; requer Oficina','Arena':'+1 cultura/t','Teatro':'+3 cultura/t; requer Arena','Ópera':'+5 cultura/t; requer Teatro','Centro de Mídia':'+6 cultura/t; requer Tipografia','Tipografia':'+3 cultura/t; requer Universidade','Observatório':'+1 cultura/t; requer Universidade','Centro de Pesquisa':'requer Observatório','Praça Pública':'+1 cultura/t','Mercado':'despacha caravanas em Economia','Casa da Moeda':'requer Mercado','Banco':'requer Casa da Moeda','Bolsa de Valores':'requer Banco','Centro Financeiro':'requer Bolsa de Valores','Fábrica':'requer Oficina','Usina Elétrica':'requer Fábrica','Usina Nuclear':'requer Usina Elétrica','Hospital':'requer Aqueduto','Hospital Moderno':'requer Hospital','Aeroporto':'requer Fábrica','Porto':'requer Mercado e cidade costeira','Doca':'requer Porto e cidade costeira','Estaleiro':'requer Doca e cidade costeira','Muralha':'+40 resistência e +5 defesa urbana','Castelo':'+40 resistência e +5 defesa urbana; requer Muralha','Fortaleza':'+60 resistência e +8 defesa urbana; requer Castelo'}
        return ' | '.join(x for x in (f'{dados["custo_producao"]} produção',descricao_modificadores(dados),especiais.get(nome,''),f'manutenção {dados["manutencao_ouro"]} ouro/t' if dados.get('manutencao_ouro') else '') if x)
    if tipo=='melhoria':
        efeito=dados.get('modificadores',{})
        return ' | '.join(x for x in (dados.get('descricao',''),descricao_modificadores(dados) if isinstance(efeito,list) else '',f'{dados["custo_ouro"]} ouro' if dados.get('custo_ouro') else '') if x) or 'Melhoria territorial; rendimento depende do terreno e recurso local.'
    if tipo in ('politica','governo'):
        return dados.get('efeito','')+(f' | {dados["vagas"]} vagas de políticas' if tipo=='governo' else '')
    if tipo=='tecnologia':
        return ' | '.join(x for x in (f'{dados["custo_ciencia"]} ciência',descricao_modificadores(dados)) if x)
    return ''


def nomes_cidade(civilizacao,cidades,quantidade=8):
    from data import CIVILIZACOES
    usados={c.nome.casefold() for c in cidades}
    nomes=[n for n in CIVILIZACOES.get(civilizacao,{}).get('cidades',[]) if n.casefold() not in usados]
    i=1
    while len(nomes)<quantidade:
        n=f'{civilizacao} {i}'
        if n.casefold() not in usados and n not in nomes: nomes.append(n)
        i+=1
    return nomes[:quantidade]
