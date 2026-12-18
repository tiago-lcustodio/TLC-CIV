"""Conselheiros contextuais: diagnósticos do estado conhecido, sem alterar regras."""
from data import UNIDADES
import hashlib
import activities
import diplomatic_offers
import research

AREAS={
    'administracao':{'nome':'Administração','pessoa':'Helena','genero':'F','cor':(112,174,204)},
    'economia':{'nome':'Economia','pessoa':'Samira','genero':'F','cor':(211,181,92)},
    'ciencia':{'nome':'Ciência','pessoa':'Davi','genero':'M','cor':(119,160,218)},
    'militar':{'nome':'Militar','pessoa':'Valéria','genero':'F','cor':(205,119,107)},
    'diplomacia':{'nome':'Diplomacia','pessoa':'Artur','genero':'M','cor':(104,190,174)},
    'cultura':{'nome':'Cultura e Fé','pessoa':'Nádia','genero':'F','cor':(183,139,211)},
}


def inicializar(jogo,dados=None):
    dados=dados or {}
    padrao=jogo.configuracao.get('conselheiros_auto',True) is not False
    jogo.conselheiros_auto=dados.get('conselheiros_auto',padrao) is not False
    jogo._conselho_auto_pendente=False
    jogo._conselho_ultimo_turno=None
    jogo.conselhos_lidos=set(dados.get('conselhos_lidos',[]))


def _add(lista,prioridade,texto):
    if texto and texto not in (d['texto'] for d in lista):
        identificador=hashlib.sha1(texto.encode('utf-8')).hexdigest()[:12]
        lista.append({'id':identificador,'prioridade':prioridade,'texto':texto})


def dicas(jogo,area,jogador=None):
    j=jogador or jogo.jogador_humano
    lista=[]; cidades=list(j.cidades); unidades=list(j.unidades)
    if area=='administracao':
        if not cidades:_add(lista,100,'Funde sua primeira cidade com o Colono para iniciar pesquisa, produção e política.')
        sem=[c.nome for c in cidades if not c.producao_nome and not c.fila_producao and not c.governador]
        if sem:_add(lista,90,'Defina a produção de '+', '.join(sem[:3])+'.')
        instaveis=[c.nome for c in cidades if c.felicidade<=0 or c.em_revolta]
        if instaveis:_add(lista,95,'Atenção à estabilidade de '+', '.join(instaveis[:3])+': felicidade baixa pode interromper a cidade.')
        pendencias=activities.listar(jogo)
        if pendencias:_add(lista,70,f'Há {len(pendencias)} pendência(s) no painel de Atividades.')
    elif area=='economia':
        taxa=jogo.taxas_civilizacao(j).get('ouro',0)
        if taxa<0:_add(lista,100,f'O tesouro perde {-taxa} ouro por turno. Reveja manutenção, rotas e construções.')
        elif j.ouro<15:_add(lista,75,'Mantenha uma reserva de ouro para caravanas, modernizações e emergências.')
        if cidades and not any('Mercado' in c.construcoes for c in cidades):_add(lista,65,'Um Mercado permite despachar caravanas depois de pesquisar Comércio.')
        estoques=sum(j.recursos_estrategicos.values())
        if estoques:_add(lista,55,f'Você possui {estoques} recurso(s) estratégico(s) acumulado(s), negociáveis na diplomacia.')
    elif area=='ciencia':
        if cidades and not j.pesquisa_atual:_add(lista,100,'Escolha uma tecnologia; ciência sem pesquisa ativa fica acumulada.')
        disponiveis=research.disponiveis(j,jogo) if cidades else []
        if disponiveis:_add(lista,60,'Tecnologias disponíveis agora: '+', '.join(disponiveis[:4])+'.')
        if cidades and not any('Biblioteca' in c.construcoes for c in cidades):_add(lista,50,'Bibliotecas fortalecem a produção científica das cidades.')
    elif area=='militar':
        militares=[u for u in unidades if 'militar' in UNIDADES.get(u.tipo,{}).get('tags',[])]
        feridas=[u for u in militares if u.vida<u.vida_max]
        if j.guerras and len(militares)<max(2,len(cidades)):_add(lista,100,'Você está em guerra com poucas unidades militares para proteger suas cidades.')
        if feridas:_add(lista,80,f'{len(feridas)} unidade(s) militar(es) ferida(s): recue, fortifique ou proteja sua recuperação.')
        if cidades and not militares:_add(lista,90,'Seu território não possui força militar. Produza ao menos uma unidade defensiva.')
        if not j.guerras and militares:_add(lista,35,'Em paz, mantenha reservas próximas às fronteiras sem comprometer a economia.')
    elif area=='diplomacia':
        pend=diplomatic_offers.pendentes(jogo)
        if pend:_add(lista,100,f'Você possui {len(pend)} proposta(s) diplomática(s) aguardando resposta.')
        if j.guerras:_add(lista,85,f'Guerras ativas: {len(j.guerras)}. Compare forças antes de avançar ou negociar paz.')
        contatos=[p for p in jogo.jogadores if p is not j and p.uid in j.contatos_diplomaticos and p.tipo!='barbaro']
        cordiais=sum(p.humor_com(j.uid)>=10 for p in contatos)
        if contatos:_add(lista,45,f'Contatos conhecidos: {len(contatos)}; relações cordiais: {cordiais}.')
        else:_add(lista,30,'Explore o mundo para encontrar povos, cidades-estado e parceiros comerciais.')
    elif area=='cultura':
        if cidades and not any('Monumento' in c.construcoes for c in cidades):_add(lista,75,'Monumentos aceleram cultura e expansão territorial.')
        if cidades and not j.religiao_fundada and j.fe>=20:_add(lista,80,'Sua fé já permite fundar uma religião se uma cidade possuir Templo.')
        instaveis=[c.nome for c in cidades if c.lealdade<0]
        if instaveis:_add(lista,90,'Pressão de lealdade afeta '+', '.join(instaveis[:3])+'. Consulte Cultura e fronteiras.')
        if j.religiao_fundada:_add(lista,40,'Acompanhe a pressão religiosa e use Fé para difundir sua crença em cidades próximas.')
    return sorted(lista,key=lambda d:(-d['prioridade'],d['texto'])) or [{'id':'sem-urgencia','prioridade':0,'texto':'Nenhuma urgência nesta área. Continue acompanhando sua estratégia.'}]


def resumo_turno(jogo):
    resultado=[]
    for area in AREAS:
        dica=next((d for d in dicas(jogo,area)
                   if d.get('id',hashlib.sha1(d['texto'].encode('utf-8')).hexdigest()[:12])
                   not in getattr(jogo,'conselhos_lidos',set())),None)
        if dica and dica['prioridade']>=70:resultado.append((dica['prioridade'],area,dica['texto']))
    return sorted(resultado,key=lambda x:(-x[0],x[1]))


def preparar_turno(jogo):
    jogo._conselho_auto_pendente=bool(jogo.conselheiros_auto and resumo_turno(jogo))
    jogo._conselho_ultimo_turno=jogo.turno


def marcar_lido(jogo,identificador):
    if not hasattr(jogo,'conselhos_lidos'): jogo.conselhos_lidos=set()
    if identificador and identificador!='sem-urgencia': jogo.conselhos_lidos.add(identificador)
