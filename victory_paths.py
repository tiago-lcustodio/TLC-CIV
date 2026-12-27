"""Condições estratégicas adicionais, simétricas e verificáveis por turno."""
import math
from data import TECNOLOGIAS, ERAS

MODOS=('Todas','Clássica','Científica','Cultural','Religiosa','Econômica','Diplomática')
ROTULOS={'cientifica':'Científica','cultural':'Cultural','religiosa':'Religiosa',
         'economica':'Econômica','diplomatica':'Diplomática'}
DURACAO=5


def habilitadas(jogo):
    modo=getattr(jogo,'configuracao',{}).get('modo_vitoria','Clássica')
    return tuple(k for k,v in ROTULOS.items() if modo in ('Todas',v))


def _criterio(nome,atual,meta):
    return {'nome':nome,'atual':atual,'meta':meta,'ok':atual>=meta}


def _era(j,minimo):
    return _criterio('Era: '+minimo,int(ERAS.index(j.era)>=ERAS.index(minimo)),1)


def objetivos(jogo,j):
    import victory
    import religion
    import diplomacy
    import trade
    import culture
    rivais=[a for a in victory.concorrentes(jogo) if a is not j and victory.viavel(a)]
    estrangeiras=[c for a in rivais for c in a.cidades]
    cidades=j.cidades+estrangeiras
    estaveis=[c for c in j.cidades if not c.em_revolta and not c.ocupada(jogo.turno)]
    nc=len(j.cidades)
    caminhos={}
    def guardar(k,criterios):
        if k not in habilitadas(jogo): return
        criterios=[_criterio('Cidades próprias estáveis',len(estaveis),min(2,max(1,nc))),*criterios]
        if k!='cientifica': criterios.insert(1,_criterio('Civilizações rivais ativas',len(rivais),1))
        caminhos[k]={'criterios':criterios,'ok':all(c['ok'] for c in criterios),
                     'sequencia':getattr(j,'vitoria_sequencias',{}).get(k,0)}
    total=len(TECNOLOGIAS)-1
    guardar('cientifica',[_era(j,'Contemporânea'),
        _criterio('Tecnologias concluídas',len((j.tecnologias & TECNOLOGIAS.keys())-{'Conhecimento Inicial'}),math.ceil(total*.90)),
        _criterio('Centros de Pesquisa concluídos',sum('Centro de Pesquisa' in c.construcoes for c in estaveis),1)])
    # Prestígio cultural depende de influência externa efetiva e patrimônio próprio.
    influenciadas=0
    for c in estrangeiras:
        dono=next(a for a in rivais if a.id==c.dono_id)
        nossa=c.pressao_cultural.get(j.uid,0); local=c.pressao_cultural.get(dono.uid,0)
        influenciadas+=int(nossa>=12 and nossa>=math.ceil(.75*local))
    guardar('cultural',[_era(j,'Renascentista'),
        _criterio('Cidades estrangeiras influenciadas',influenciadas,max(1,math.ceil(len(estrangeiras)*.60))),
        _criterio('Cidades com Teatro, Ópera ou Centro de Mídia',sum(bool({'Teatro','Ópera','Centro de Mídia'}&set(c.construcoes)) for c in estaveis),min(2,max(1,nc))),
        _criterio('Cultura média (×10)',int(10*sum(culture.taxa(jogo,c) for c in estaveis)/max(1,nc)),60)])
    seguidores=sum(religion.predominante(c)==j.uid for c in cidades)
    povos=sum(bool(a.cidades) and sum(religion.predominante(c)==j.uid for c in a.cidades)>len(a.cidades)/2 for a in rivais)
    guardar('religiosa',[_era(j,'Renascentista'),
        _criterio('Religião fundada',int(bool(j.religiao_fundada)),1),
        _criterio('Cidades seguidoras',seguidores,max(3,math.ceil(len(cidades)*2/3))),
        _criterio('Rivais com maioria seguidora',povos,max(1,math.ceil(len(rivais)*2/3)))])
    parceiros=set(); rotas=0; receita=0
    if {'economica','diplomatica'} & set(habilitadas(jogo)):
        for dono,r in trade.relacionadas(jogo,j):
            parceiro=r.get('parceiro') if dono is j else dono.uid
            if r.get('tipo')=='local' or parceiro==j.uid or trade.estado(jogo,dono,r)[0]!='ativa':continue
            rotas+=1; parceiros.add(parceiro); receita+=trade.ganho(j,dono,r)
    guardar('economica',[_era(j,'Industrial'),
        _criterio('Caravanas internacionais ativas',rotas,max(4,min(6,nc))),
        _criterio('Civilizações parceiras',len(parceiros&{a.uid for a in rivais}),max(min(2,len(rivais)),math.ceil(len(rivais)/2))),
        _criterio('Renda comercial externa por turno',receita,16),
        _criterio('Tesouro',j.ouro,max(250,50*nc)),
        _criterio('Saldo líquido positivo',int(getattr(jogo,'taxas_civilizacao',lambda a:{'ouro':0})(j).get('ouro',0)>0) if 'economica' in habilitadas(jogo) else 0,1)])
    aliados=sum(diplomacy.aliados(j,a) for a in rivais)
    estados=[a for a in jogo.jogadores if a.tipo=='cidade_estado' and a.cidades and not a.integrada_a]
    protegidas=sum(a.pacto_estado is not None and a.pacto_estado['patrono']==j.uid for a in estados)
    guardar('diplomatica',[_era(j,'Industrial'),
        _criterio('Paz com todos',int(not j.guerras),1),
        _criterio('Alianças defensivas',aliados,max(1,math.ceil(len(rivais)*2/3))),
        _criterio('Rivais com confiança mútua +30',sum(min(j.humor_com(a.uid),a.humor_com(j.uid))>=30 for a in rivais),max(1,math.ceil(len(rivais)*2/3))),
        _criterio('Cidades-estado protegidas/vassalas',protegidas,min(2,len(estados))),
        _criterio('Civilizações parceiras por caravanas',len(parceiros&{a.uid for a in rivais}),max(min(2,len(rivais)),math.ceil(len(rivais)/2)))])
    return caminhos


def atualizar(jogo):
    """Somente no fechamento global; chamadas repetidas não avançam contadores."""
    if not habilitadas(jogo) or getattr(jogo,'vitoria_ultimo_turno',None)==jogo.turno:return
    import victory
    jogo.vitoria_ultimo_turno=jogo.turno
    for j in victory.concorrentes(jogo):
        if not victory.viavel(j):
            j.vitoria_sequencias={}
            continue
        if ERAS.index(j.era)<ERAS.index('Renascentista'):
            j.vitoria_sequencias={}
            continue
        dados=objetivos(jogo,j)
        j.vitoria_sequencias={k:min(DURACAO,v['sequencia']+1) if v['ok'] else 0 for k,v in dados.items()}


def conquistas(jogo):
    import victory
    tipos=set(habilitadas(jogo))
    return {j.uid:sorted(k for k,n in j.vitoria_sequencias.items() if n>=DURACAO and k in tipos)
            for j in victory.concorrentes(jogo) if victory.viavel(j) and any(n>=DURACAO and k in tipos for k,n in j.vitoria_sequencias.items())}


def carregar(raw):
    return {k:min(DURACAO,n) for k,n in raw.items() if k in ROTULOS and type(n) is int and n>=0} if isinstance(raw,dict) else {}
