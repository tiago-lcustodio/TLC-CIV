"""Guia de jogo e catálogo, derivados das regras e nunca do mapa oculto."""
from functools import lru_cache
import unicodedata
from data import (TECNOLOGIAS, UNIDADES, CONSTRUCOES, MELHORIAS, GOVERNOS,
                  POLITICAS, CIVILIZACOES, CRENCAS, RECURSOS_ESTRATEGICOS)
from catalog import descrever, descricao_modificadores
import agendas

CATEGORIAS=(
    ('Todos',None),('Tecnologias','tecnologia'),('Unidades','unidade'),
    ('Edifícios','construcao'),('Melhorias','melhoria'),('Governos','governo'),
    ('Políticas','politica'),('Povos','civilizacao'),('Crenças','crenca'),
    ('Recursos','recurso'))
TABELAS={'tecnologia':TECNOLOGIAS,'unidade':UNIDADES,'construcao':CONSTRUCOES,'melhoria':MELHORIAS,
         'governo':GOVERNOS,'politica':POLITICAS,'civilizacao':CIVILIZACOES,'crenca':CRENCAS,'recurso':RECURSOS_ESTRATEGICOS}
TITULOS={k:v for v,k in CATEGORIAS if k}

GUIA=[
 ('Fundar a primeira cidade','Selecione o Colono e pressione B ou clique em Fundar. Busque alimento, produção, costa e rios; não é preciso explorar tudo antes de estabelecer sua capital.',
  'Cidades produzem recursos e recrutam unidades. Um colono novo requer população 2 e consome um habitante.'),
 ('Escolher pesquisa e produção','Clique em Tecnologia e escolha uma pesquisa disponível. Dê dois cliques na cidade para escolher produção; confira seus custos e manutenção.',
  'A ciência desbloqueia unidades, edifícios, obras e políticas. Você pode pausar pesquisas sem perder a ciência investida.'),
 ('Explorar e melhorar o território','Selecione uma unidade e clique com o botão direito no destino. Trabalhadores fazem obras com B ou entram em automação com A.',
  'Melhorias só dão bônus quando trabalhadas pela população. Recursos estratégicos exigem tecnologia de descoberta e obra compatível.'),
 ('Administrar e crescer','Abra a cidade e Status Geral. Garanta alimento, felicidade, lealdade e saldo de ouro. Escolha políticas e governo ao desbloqueá-los.',
  'A expansão encarece colonos e administração; cidades ocupadas ou em revolta não funcionam normalmente.'),
 ('Conhecer outros povos','Explore até estabelecer contato. Em Diplomacia, negocie fronteiras, mapas, tecnologias e bens. Alianças defensivas exigem confiança.',
  'Paz e tratados são compromissos; uma aliança pode exigir que você defenda seu aliado contra um agressor.'),
 ('Comércio, crenças e cultura','Pesquise Comércio e construa Mercado. Abra Economia e escolha uma caravana. Em Religião, funde uma crença quando cumprir requisitos.',
  'Estradas surgem das rotas comerciais; cultura amplia fronteiras e caravanas difundem influência.'),
 ('Defender e vencer','Monte uma força adequada; arqueiros atacam até dois tiles. F fortifica e recupera vida em condições adequadas. Consulte Classificação → Caminhos de vitória.',
  'Além de pontos e domínio, há vitórias científica, cultural, religiosa, econômica e diplomática; suas metas devem durar cinco turnos.')
]
ATALHOS=[
 ('F1','Abrir guia de jogo'),('F2','Abrir enciclopédia'),('F3','Preferências'),('Esc','Fechar janela ou desmarcar unidade'),
 ('Setas / W D S','Mover a câmera; A tem função de obra'),
 ('Tab','Próxima unidade disponível'),('Espaço','Encerrar turno'),
 ('Botão direito','Mover/atacar com unidade selecionada; informações conforme contexto'),
 ('Duplo clique','Abrir cidade própria / informações do tile'),
 ('B','Fundar cidade ou abrir obras'),('A','Automatizar trabalhador'),('F','Fortificar'),
 ('G','Aguardar unidade'),('X','Cancelar rota'),('N','Avisos e registros'),('C / R','Camadas de cultura / religião'),
 ('Minimapa','Clique para centralizar a câmera')]


def normalizar(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',str(s).casefold()) if not unicodedata.combining(c))


def requisitos(tipo,d):
    partes=list(d.get('pre_requisitos',[]))
    if d.get('tecnologia'):partes.append(d['tecnologia'])
    for r in d.get('requisitos',[]):
        if r.get('id'):partes.append(str(r['id']))
        elif r.get('tipo')=='populacao':partes.append('População '+str(r.get('minimo',1)))
        elif r.get('tipo'):partes.append(str(r['tipo']).replace('_',' '))
    return ', '.join(dict.fromkeys(partes)) or 'Sem pré-requisito adicional'


@lru_cache(maxsize=None)
def ficha(tipo,nome):
    d=TABELAS[tipo][nome]
    partes=[]
    if d.get('era'):partes.append(('Era',d['era']))
    if tipo in ('tecnologia','unidade','construcao','melhoria','politica','governo'):
        partes.append(('Efeitos e características',descrever(tipo,nome)))
        partes.append(('Requisitos',requisitos(tipo,d)))
    if tipo=='tecnologia':
        desbloqueios=list(d.get('desbloqueia_unidades',[]))+list(d.get('desbloqueia_construcoes',[]))
        for item in d.get('desbloqueios',[]):
            if isinstance(item,dict): desbloqueios.append(str(item.get('id',item.get('nome',''))))
        desbloqueios+= [n for n,p in POLITICAS.items() if p.get('tecnologia')==nome]
        desbloqueios+= [n for n,p in GOVERNOS.items() if any(r.get('id')==nome for r in p.get('requisitos',[]))]
        desbloqueios+= [n for n,p in RECURSOS_ESTRATEGICOS.items() if p.get('tecnologia')==nome]
        partes.append(('Desbloqueia',', '.join(dict.fromkeys(filter(None,desbloqueios))) or 'Avanços posteriores'))
    if tipo=='melhoria':
        partes.append(('Rendimento-base',', '.join(f'+{v} {k}' for k,v in d.get('bonus',{}).items()) or 'Infraestrutura'))
        partes.append(('Terrenos',', '.join(d.get('terrenos',[]))))
    if tipo=='civilizacao':
        ag=agendas.AGENDAS_CIVILIZACAO.get(nome,{})
        partes.extend([('Agenda',ag.get('nome','')+' — '+ag.get('descricao','')),('Cidades',', '.join(d['cidades'][:8])),
                       ('Bônus',descricao_modificadores(d) or 'Sem bônus exclusivo adicional')])
    if tipo=='crenca':partes.append(('Efeito',d['efeito']))
    if tipo=='recurso':partes.extend([('Revelado por',d['tecnologia']),('Exploração',d['melhoria']),('Bônus',d['bonus_cidade'])])
    if d.get('descricao') and tipo!='civilizacao':partes.append(('Descrição',d['descricao']))
    obs=d.get('obsolescencia',{})
    if obs.get('substituido_por'):partes.append(('Substituído por',obs['substituido_por']+' ('+str(obs.get('tecnologia'))+')'))
    return tuple((k,v) for k,v in partes if v)


@lru_cache(maxsize=128)
def buscar(categoria=None,consulta=''):
    q=normalizar(consulta).split()
    itens=[]
    for tipo,tabela in TABELAS.items():
        if categoria and categoria!=tipo:continue
        for nome in tabela:
            texto=normalizar(nome+' '+TITULOS[tipo]+' '+' '.join(v for _,v in ficha(tipo,nome)))
            if all(p in texto for p in q):itens.append((tipo,nome))
    return tuple(sorted(itens,key=lambda n:(normalizar(n[1]),n[0])))


def progresso(jogo):
    """Sinaliza marcos já atingidos pela campanha real, sem mudar o estado."""
    if jogo is None:return (False,)*len(GUIA)
    j=jogo.jogador_humano
    return (bool(j.cidades),bool(len(j.tecnologias)>1 or j.pesquisa_atual) and any(c.producao_nome or c.construcoes for c in j.cidades),
            any(c.melhorias for c in j.cidades),bool(j.politicas),
            bool(j.contatos_diplomaticos),bool(j.rotas_comerciais or j.religiao_fundada),
            bool(jogo.resultado_partida))
